extends Node

## Shared by the source runner and the separate exported QA scene.

const CardProfile := preload("res://scripts/desktop_card_profile.gd")
const AppScene := preload("res://scenes/main_redesign.tscn")
const DecodeTestWaiter := preload("res://tests/decode_test_waiter.gd")

var app
var directory: String
var failures := 0

var root: Window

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
	await get_tree().process_frame

func _capture(page: String) -> void:
	var target := OS.get_environment("VDCODE_WORKFLOW_SCREENSHOTS")
	if target.is_empty() or DisplayServer.get_name() == "headless":
		return
	await get_tree().process_frame
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var raster := root.get_texture().get_image()
	var filename := "%s-%dx%d.png" % [page, root.size.x, root.size.y]
	_check(raster.get_size() == root.size and raster.save_png(target.path_join(filename)) == OK, "rendered " + filename)

func _layout(page: String) -> void:
	for dimensions in [Vector2i(1000, 720), Vector2i(640, 480)]:
		root.size = dimensions
		await get_tree().process_frame
		await get_tree().process_frame
		await get_tree().process_frame
		var bounds := Rect2(Vector2.ZERO, Vector2(dimensions))
		var controls := [app.language_selector]
		if page == "create":
			controls.append_array([app.generate_button, app.capacity_label, app.status_label, app.file_summary if app.is_file_source else app.prompt_edit])
		else:
			controls.append_array([app.save_button, app.decoded_preview, app.decode_status, app.read_thumbnail])
		for control in controls:
			_check(control.is_visible_in_tree() and bounds.encloses(control.get_global_rect()), "%s %s in %s" % [page, control.get_class(), dimensions])
		await _capture(page)
	root.size = Vector2i(1000, 720)
	await get_tree().process_frame

func _save_preview(path: String) -> void:
	var start := Time.get_ticks_msec()
	var previous := start
	var gap := 0
	var frames := 0
	app.generate_button.pressed.emit()
	if not _check(app._active_create != null and app.generate_button.disabled and app.cancel_button.visible,
			"Create submitted without waiting for the codec"):
		return
	if path.ends_with("binary.bin.png") and not OS.get_environment("VDCODE_WORKFLOW_SCREENSHOTS").is_empty():
		await _capture("creating")
	while app.is_processing() and Time.get_ticks_msec() - start < 30000:
		await get_tree().process_frame
		var now := Time.get_ticks_msec()
		gap = maxi(gap, now - previous)
		previous = now
		frames += 1
	print("Create ", path.get_file(), " elapsed_ms=", Time.get_ticks_msec() - start, " frames=", frames, " max_gap_ms=", gap)
	if not _check(not app.is_processing() and frames > 1 and not app.generate_button.disabled,
			"Create completed while frames continued"):
		return
	var preview := app.get_child(-1) as AcceptDialog
	if not _check(preview != null and preview.visible, "generation opens a preview"):
		return
	if path.ends_with("binary.bin.png"):
		print("Preview viewport=", root.size, " position=", preview.position, " size=", preview.size)
		_check(Rect2i(Vector2i.ZERO, root.size).encloses(Rect2i(preview.position, preview.size)),
			"verified card preview fits " + str(root.size))
		await _capture("preview")
	for button in preview.get_ok_button().get_parent().get_children():
		if button is Button and button.text == app.tr("Save PNG…"):
			button.pressed.emit()
			await get_tree().process_frame
			await _save_selected(path)
			_check(app._preview_feedback.text == app.tr("VDCode PNG saved."), "PNG save confirmed")
			_dismiss()
			return
	_check(false, "verified preview has a Save PNG action")

func _save_selected(path: String) -> void:
	var start := Time.get_ticks_usec()
	if not _select(path):
		return
	var elapsed := Time.get_ticks_usec() - start
	_check(app._active_save != null, "save handler returned before the writer")
	if path.get_file() == "binary.bin.recovered":
		await _capture("saving")
	_check(await DecodeTestWaiter.wait_for_idle(app), "save completed")
	print("Save ", path.get_file(), " handler_usec=", elapsed, " total_usec=", Time.get_ticks_usec() - start)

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
	if name == "binary.bin":
		await _layout("create")
		root.size = Vector2i(640, 480)
		await get_tree().process_frame
		await _save_preview(directory.path_join("narrow-binary.bin.png"))
		root.size = Vector2i(1000, 720)
		await get_tree().process_frame
	var card := directory.path_join(name + ".png")
	await _save_preview(card)
	if not _check(FileAccess.file_exists(card), name + " PNG saved"):
		return
	app._set_page("decode")
	app._decode_image_path(card)
	if not _check(await DecodeTestWaiter.wait_for_idle(app) and app.has_decoded_payload
			and app.decoded_bytes == expected, name + " saved PNG reopens locally"):
		return
	# Transfer only the saved PNG. The receiver has a new, unrelated filename.
	# No network or third-party platform is exercised here.
	var received := directory.path_join("受信-%d.png" % Time.get_ticks_usec())
	if not _check(DirAccess.copy_absolute(card, received) == OK
			and FileAccess.get_file_as_bytes(received) == FileAccess.get_file_as_bytes(card),
			name + " original PNG attachment copied unchanged"):
		return
	app._on_image_files_dropped(PackedStringArray([received]))
	_check(app.current_page == "decode" and app._active_decode != null, name + " dropped attachment starts Read")
	_check(app.save_button.disabled and app.decoded_bytes.is_empty() and app.decoded_preview.text.is_empty(),
		name + " new read invalidates the previous result immediately")
	if not _check(await DecodeTestWaiter.wait_for_idle(app), name + " read completed"):
		return
	if not _check(app.has_decoded_payload and not app.save_button.disabled
			and app.decoded_bytes == expected, name + " verified and recovered exactly"):
		return
	if name == "binary.bin":
		await _layout("read")
	var output := directory.path_join(name + ".recovered")
	app._on_save_exact_pressed()
	await _save_selected(output)
	_check(FileAccess.file_exists(output) and FileAccess.get_file_as_bytes(output) == expected,
		name + " exported file matches input including its exact length")
	if name == "binary.bin":
		var target := OS.get_environment("VDCODE_WORKFLOW_SCREENSHOTS")
		if not target.is_empty():
			for path in [directory.path_join(name), card, output]:
				_check(DirAccess.copy_absolute(path, target.path_join(path.get_file())) == OK, "copied " + path.get_file())
		var prior := FileAccess.get_file_as_bytes(card)
		app._on_save_exact_pressed()
		await _save_selected(card)
		var refusal := app.get_child(-1) as AcceptDialog
		_check(refusal != null and refusal.title == app.tr("Save refused")
			and FileAccess.get_file_as_bytes(card) == prior, "existing destination refused and unchanged")
		_dismiss()

func _verify_preview_contract() -> void:
	var input := PackedByteArray([0, 255, 128])
	var png := directory.path_join("contract.png")
	var result: Dictionary = app._encode_card(input, png)
	var original := FileAccess.get_file_as_bytes(png)
	_check(CardProfile.verified_preview(input, original, result), "actual bridge output matches both SHA-256 checks")
	_check(not CardProfile.verified_preview(input, original + PackedByteArray([1]), result),
		"a modified PNG cannot be previewed even when the payload digest matches")
	result.erase("verified_sha256")
	_check(not CardProfile.verified_preview(input, original, result), "an unverified codec response cannot enable Save")

func _reject_import(name: String, invalid: PackedByteArray, as_file: bool) -> void:
	_check(app.has_decoded_payload, name + " starts with a verified result")
	await _import(name, invalid, as_file)
	_check(app.import_failed and app.generate_button.disabled and app._prompt_bytes().is_empty(),
		name + " invalid input clears the previous source and blocks generation")
	app._set_page("decode")
	_check(not app.has_decoded_payload and app.decoded_bytes.is_empty()
		and app.save_button.disabled and app.decoded_preview.text.is_empty(), name + " clears stale Read output")

func run() -> int:
	root = get_tree().root
	root.size = Vector2i(1000, 720)
	app = AppScene.instantiate()
	app.interface_languages.preferences_path = "user://workflow-test-%d.cfg" % Time.get_ticks_usec()
	root.add_child(app)
	if OS.has_feature("template"):
		_check(not OS.has_feature("editor") and FileAccess.file_exists(app._bundled_codec_executable()),
			"release template has a bundled codec")
		_check(app._bridge_command(PackedStringArray()).get("executable") == app._bundled_codec_executable(),
			"export resolves the installation-relative codec")
	await get_tree().process_frame
	directory = app.temp_dir.path_join("workflow-%d" % Time.get_ticks_usec())
	if DirAccess.make_dir_absolute(directory) != OK:
		printerr("Failed to create an isolated workflow test directory")
		app.free()
		return 2
	if not OS.get_environment("VDCODE_WORKFLOW_SCREENSHOTS").is_empty():
		TranslationServer.set_locale("zh_CN")
	var text := PackedByteArray([239, 187, 191]) + "VisualData 中文\r\nsecond line\n".to_utf8_buffer()
	_check(app.visual_style == app.VisualStyle.SIMPLE, "first run opens the simple desktop view")
	_verify_preview_contract()
	app.prompt_edit.text = "A".repeat(3312) + "界"
	app._update_count()
	_check(app.generate_button.disabled and app._prompt_bytes().size() == 3315 and app.capacity_label.text.contains("3315"),
		"typed UTF-8 over capacity stays intact and cannot be generated")
	app._new_text()
	_check(app.prompt_edit.visible and app._prompt_bytes().is_empty() and not app.generate_button.disabled,
		"explicit new text resets the editor and permits an empty source")
	await _round_trip("utf8.txt", text, false)
	await _round_trip("empty.bin", PackedByteArray(), true)
	var maximum := PackedByteArray()
	for index in range(3313):
		maximum.append(index % 256)
	await _round_trip("maximum.bin", maximum, true)
	await _reject_import("oversized.bin", maximum + PackedByteArray([0]), true)
	await _round_trip("binary.bin", PackedByteArray([0, 255, 128, 13, 10, 65, 0]), true)
	await _reject_import("invalid.txt", PackedByteArray([192, 175]), false)
	app._set_page("create")
	app._new_text()
	app._accept_source(PackedByteArray([65, 0, 66]), "nul.txt", false)
	_check(app.is_file_source and app.prompt_edit.text.is_empty() and app._prompt_bytes() == PackedByteArray([65, 0, 66]),
		"text import with a NUL stays outside the editor")
	app.edit_text_button.pressed.emit()
	_check(app.prompt_edit.visible and not app.is_file_source and app._prompt_bytes().is_empty(),
		"new text after file import cannot reuse file bytes")
	app.free()
	for filename in DirAccess.get_files_at(directory):
		DirAccess.remove_absolute(directory.path_join(filename))
	DirAccess.remove_absolute(directory)
	print("Product workflow failures: ", failures)
	return failures
