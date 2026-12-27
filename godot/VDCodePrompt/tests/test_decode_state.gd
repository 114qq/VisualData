extends SceneTree

const DecodeTestWaiter = preload("res://tests/decode_test_waiter.gd")

var failures := 0
var app
var directory: String
var files: Array[String] = []

func _initialize() -> void:
	call_deferred("_run")

func check(condition: bool, description: String) -> void:
	if condition:
		print("PASS: ", description)
	else:
		failures += 1
		printerr("FAIL: ", description)

func fixture(name: String, bytes: PackedByteArray) -> String:
	var input := directory.path_join(name + ".bin")
	var output := directory.path_join(name + ".png")
	files.append_array([input, output])
	var file := FileAccess.open(input, FileAccess.WRITE)
	if file == null:
		return ""
	file.store_buffer(bytes)
	file.close()
	var result: Dictionary = app._run_bridge(PackedStringArray(["encode", "--input", input, "--output", output]))
	if result.get("status", "") != "verified":
		printerr("Fixture bridge failed: ", result)
		return ""
	return output

func dismiss_messages() -> void:
	for child in app.get_children():
		if child is AcceptDialog and not child is FileDialog:
			child.hide()
			child.queue_free()

func select(path: String, keep_message := false) -> void:
	app._on_open_image_pressed()
	var dialog = app.get_child(app.get_child_count() - 1)
	dialog.hide()
	dialog.file_selected.emit(path)
	dialog.queue_free()
	check(await DecodeTestWaiter.wait_for_idle(app), "image selection finished")
	if not keep_message:
		dismiss_messages()

func save_dialog():
	app._on_save_exact_pressed()
	return app.get_child(app.get_child_count() - 1)

func _run() -> void:
	app = load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	await process_frame
	directory = app.temp_dir.path_join("decode-state-test-" + str(Time.get_ticks_usec()))
	DirAccess.make_dir_recursive_absolute(directory)
	var first := fixture("first", "old synthetic prompt".to_utf8_buffer())
	var second := fixture("second", "new synthetic prompt".to_utf8_buffer())
	var empty := fixture("empty", PackedByteArray())
	var binary := fixture("binary", PackedByteArray([255, 0]))
	if first.is_empty() or second.is_empty() or empty.is_empty() or binary.is_empty():
		printerr("Actual codec fixture setup failed")
		quit(2)
		return
	var invalid := directory.path_join("invalid.png")
	files.append(invalid)
	var file := FileAccess.open(invalid, FileAccess.WRITE)
	file.store_string("not an image")
	file.close()

	check(not app.has_decoded_payload and app.save_button.disabled, "initial save disabled")
	await select(first)
	check(app.has_decoded_payload and app.decoded_preview.text == "old synthetic prompt", "initial source UI decode")
	app._on_open_image_pressed()
	var cancel_dialog = app.get_child(app.get_child_count() - 1)
	cancel_dialog.hide()
	cancel_dialog.canceled.emit()
	cancel_dialog.queue_free()
	check(app.has_decoded_payload and app.decoded_preview.text == "old synthetic prompt", "cancel retains previous success")
	await select(invalid, true)
	var invalid_message = app.get_child(app.get_child_count() - 1)
	check(invalid_message is AcceptDialog and not invalid_message is FileDialog
		and invalid_message.dialog_text == "This image is invalid or too large. Try the original VDCode PNG.",
		"invalid image reports an actionable message instead of codec JSON")
	dismiss_messages()
	check(app._decode_failure_message("unrecognized diagnostic with synthetic/private/path") ==
		"Could not verify this VDCode image. Try the original VDCode PNG.",
		"unknown codec diagnostic is not displayed")
	check(not app.has_decoded_payload and app.decoded_bytes.is_empty(), "failed decode invalidates payload")
	check(app.decoded_preview.text.is_empty() and app.decode_status.text.begins_with("Decode failed"), "failed decode clears preview and success status")
	var button = app.get("save_button")
	check(button != null and button.disabled, "save disabled after failed decode")

	await select(empty)
	check(app.has_decoded_payload and app.decoded_bytes.is_empty(), "empty payload is successful")
	if app.has_decoded_payload:
		var empty_target := directory.path_join("empty-save.bin")
		files.append(empty_target)
		var empty_dialog = save_dialog()
		empty_dialog.hide()
		empty_dialog.file_selected.emit(empty_target)
		check(await DecodeTestWaiter.wait_for_idle(app), "empty save returned")
		check(FileAccess.file_exists(empty_target) and FileAccess.get_file_as_bytes(empty_target).is_empty(), "empty exact save")
	await select(binary)
	check(app.has_decoded_payload and app.decoded_bytes == PackedByteArray([255, 0]), "binary recovered exactly")
	if app.has_decoded_payload:
		var before_save: String = app.decode_status.text
		var unavailable_dialog = save_dialog()
		check(not unavailable_dialog.overwrite_warning_enabled, "save picker does not offer overwrite")
		unavailable_dialog.hide()
		var unavailable_target := directory.path_join("absent-folder/binary-save.bin")
		unavailable_dialog.file_selected.emit(unavailable_target)
		check(await DecodeTestWaiter.wait_for_idle(app), "unavailable save returned")
		var save_error = app.get_child(app.get_child_count() - 1)
		check(save_error is AcceptDialog and not save_error is FileDialog and save_error.title == "Save failed"
			and app.decode_status.text == before_save and not FileAccess.file_exists(unavailable_target),
			"destination write failure leaves the verified result available for retry")
		dismiss_messages()
		var binary_target := directory.path_join("binary-save.bin")
		files.append(binary_target)
		var binary_dialog = save_dialog()
		binary_dialog.hide()
		binary_dialog.file_selected.emit(binary_target)
		check(await DecodeTestWaiter.wait_for_idle(app), "binary save returned")
		check(FileAccess.file_exists(binary_target) and FileAccess.get_file_as_bytes(binary_target) == PackedByteArray([255, 0]), "binary exact save after retry")
		var existing_dialog = save_dialog()
		existing_dialog.hide()
		existing_dialog.file_selected.emit(invalid)
		check(await DecodeTestWaiter.wait_for_idle(app), "existing save returned")
		var refused = app.get_child(app.get_child_count() - 1)
		check(refused is AcceptDialog and not refused is FileDialog and refused.title == "Save refused",
			"existing destination reaches application-level refusal")
		check(FileAccess.get_file_as_string(invalid) == "not an image", "existing destination bytes remain intact")
		dismiss_messages()

	await select(first)
	var stale_dialog = save_dialog()
	stale_dialog.hide()
	await select(second)
	var stale_target := directory.path_join("stale-save.bin")
	files.append(stale_target)
	stale_dialog.file_selected.emit(stale_target)
	check(not FileAccess.file_exists(stale_target), "stale save dialog cannot export newer object")
	check(app.has_decoded_payload and app.decoded_preview.text == "new synthetic prompt", "newer result remains usable")
	stale_dialog.queue_free()
	dismiss_messages()

	var failed_dialog = save_dialog()
	failed_dialog.hide()
	await select(invalid)
	var failed_target := directory.path_join("failed-save.bin")
	files.append(failed_target)
	failed_dialog.file_selected.emit(failed_target)
	check(not FileAccess.file_exists(failed_target), "stale save dialog cannot export after failed decode")
	check(not app.has_decoded_payload and app.save_button.disabled, "failed result remains unavailable")
	failed_dialog.queue_free()
	dismiss_messages()

	for path in files:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(path)
	DirAccess.remove_absolute(directory)
	print("Godot decode state failures: ", failures)
	quit(0 if failures == 0 else 1)
