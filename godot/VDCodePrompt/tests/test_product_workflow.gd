extends SceneTree

const AppScene := preload("res://scenes/main_redesign.tscn")
const DecodeTestWaiter := preload("res://tests/decode_test_waiter.gd")

var app
var directory: String
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(condition: bool, label: String) -> bool:
	print("PASS: " if condition else "FAIL: ", label)
	if not condition:
		failures += 1
	return condition

func _select(path: String) -> bool:
	var picker := app.get_child(-1) as FileDialog
	if picker == null:
		return _check(false, "expected a file picker for " + path.get_file())
	picker.hide()
	picker.file_selected.emit(path)
	picker.queue_free()
	return true

func _dismiss() -> void:
	for child in app.get_children():
		if child is AcceptDialog:
			child.hide()
			child.queue_free()

func _import(name: String, data: PackedByteArray, as_file: bool) -> void:
	app._set_page("create")
	var source := directory.path_join(name)
	var file := FileAccess.open(source, FileAccess.WRITE)
	if not _check(file != null and file.store_buffer(data), name + " fixture written"):
		return
	file.close()
	if as_file:
		app._on_file_import_pressed()
	else:
		app._on_import_pressed()
	_select(source)
	_dismiss()
	await process_frame

func _save_preview(path: String) -> void:
	app.generate_button.pressed.emit()
	await process_frame
	await process_frame
	await process_frame
	var preview := app.get_child(-1) as AcceptDialog
	if not _check(preview != null and preview.visible, "generation opens a preview"):
		return
	for button in preview.get_ok_button().get_parent().get_children():
		if button is Button and button.text == app.tr("Save PNG…"):
			button.pressed.emit()
			await process_frame
			_select(path)
			await process_frame
			await process_frame
			_dismiss()
			return
	_check(false, "verified preview has a Save PNG action")

func _round_trip(name: String, expected: PackedByteArray, as_file: bool) -> void:
	await _import(name, expected, as_file)
	if not _check(not app.import_failed and app.is_file_source == as_file
			and not app.generate_button.disabled and app._prompt_bytes() == expected, name + " exact source bytes"):
		return
	var capacity: String = app.capacity_label.text
	_check(capacity.contains("3313") and capacity.contains(str(3313 - expected.size())),
		name + " capacity and remaining bytes: " + capacity)
	if as_file:
		_check(app.prompt_edit.text.is_empty() and not app.prompt_edit.visible, name + " kept outside the text editor")
		app._toggle_visual_style()
		_check(app.is_file_source and app._prompt_bytes() == expected, name + " survives switching layout")
		app._toggle_visual_style()
	var card := directory.path_join(name + ".png")
	await _save_preview(card)
	if not _check(FileAccess.file_exists(card), name + " PNG saved"):
		return
	app._set_page("decode")
	app._decode_image_path(card)
	_check(app.save_button.disabled and app.decoded_bytes.is_empty() and app.decoded_preview.text.is_empty(),
		name + " new read invalidates the previous result immediately")
	if not _check(await DecodeTestWaiter.wait_for_idle(app), name + " read completed"):
		return
	if not _check(app.has_decoded_payload and not app.save_button.disabled
			and app.decoded_bytes == expected, name + " verified and recovered exactly"):
		return
	var output := directory.path_join(name + ".recovered")
	app._on_save_exact_pressed()
	_select(output)
	_check(FileAccess.file_exists(output) and FileAccess.get_file_as_bytes(output) == expected,
		name + " exported file matches input including its exact length")
	if name == "binary.bin":
		var prior := FileAccess.get_file_as_bytes(card)
		app._on_save_exact_pressed()
		_select(card)
		var refusal := app.get_child(-1) as AcceptDialog
		_check(refusal != null and refusal.title == app.tr("Save refused")
			and FileAccess.get_file_as_bytes(card) == prior, "existing destination refused and unchanged")
		_dismiss()

func _reject_import(name: String, invalid: PackedByteArray, as_file: bool) -> void:
	_check(app.has_decoded_payload, name + " starts with a verified result")
	await _import(name, invalid, as_file)
	_check(app.import_failed and app.generate_button.disabled and app._prompt_bytes().is_empty(),
		name + " invalid input clears the previous source and blocks generation")
	app._set_page("decode")
	_check(not app.has_decoded_payload and app.decoded_bytes.is_empty()
		and app.save_button.disabled and app.decoded_preview.text.is_empty(), name + " clears stale Read output")

func _run() -> void:
	root.size = Vector2i(1000, 720)
	app = AppScene.instantiate()
	app.interface_languages.preferences_path = "user://workflow-test-%d.cfg" % Time.get_ticks_usec()
	root.add_child(app)
	await process_frame
	directory = app.temp_dir.path_join("workflow-%d" % Time.get_ticks_usec())
	if DirAccess.make_dir_absolute(directory) != OK:
		printerr("Failed to create an isolated workflow test directory")
		quit(2)
		return
	var text := PackedByteArray([239, 187, 191]) + "VisualData 中文\r\nsecond line\n".to_utf8_buffer()
	await _round_trip("utf8.txt", text, false)
	await _round_trip("empty.bin", PackedByteArray(), true)
	var maximum := PackedByteArray()
	for index in range(3313):
		maximum.append(index % 256)
	await _round_trip("maximum.bin", maximum, true)
	await _reject_import("oversized.bin", maximum + PackedByteArray([0]), true)
	await _round_trip("binary.bin", PackedByteArray([0, 255, 128, 13, 10, 65, 0]), true)
	await _reject_import("invalid.txt", PackedByteArray([192, 175]), false)
	app.free()
	for filename in DirAccess.get_files_at(directory):
		DirAccess.remove_absolute(directory.path_join(filename))
	DirAccess.remove_absolute(directory)
	print("Product workflow failures: ", failures)
	quit(0 if failures == 0 else 1)
