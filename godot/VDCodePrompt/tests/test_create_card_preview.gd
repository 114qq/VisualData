extends SceneTree

const APP_SCENE := preload("res://scenes/main_redesign.tscn")
const CardImageInspector := preload("res://scripts/card_image_inspector.gd")
const Waiter := preload("res://tests/decode_test_waiter.gd")
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(condition: bool, label: String) -> void:
	print("PASS: " if condition else "FAIL: ", label)
	if not condition:
		failures += 1

func _run() -> void:
	root.size = Vector2i(800, 600)
	var app = APP_SCENE.instantiate()
	root.add_child(app)
	app._toggle_visual_style() # Explicitly open the existing professional inspector.
	await process_frame
	var payload := PackedByteArray([239, 187, 191])
	payload.append_array("Synthetic preview café\r\n".to_utf8_buffer())
	app.prompt_edit.text = "Synthetic preview café\n"
	app.imported_display = app.prompt_edit.text
	app.imported_bytes = payload
	app.has_import_snapshot = true

	var reference: String = app.temp_dir.path_join("reference-%d.png" % Time.get_ticks_usec())
	var generated: Dictionary = app._encode_card(payload, reference)
	var expected_png := FileAccess.get_file_as_bytes(reference)
	_check(generated.get("status") == "verified", "independent synchronous reference succeeded")
	DirAccess.remove_absolute(reference)
	_check(not expected_png.is_empty(), "Real codec produced a preview PNG")
	app._on_generate_pressed()
	_check(await Waiter.wait_for_idle(app), "background generation completed")
	await process_frame
	var preview := app.get_child(-1) as AcceptDialog
	if preview == null or not preview.visible:
		_check(false, "Generate opens the verified card preview automatically")
		quit(1)
		return
	_check(true, "Generate opens the verified card preview automatically")
	_check(Rect2i(Vector2i.ZERO, root.size).encloses(Rect2i(preview.position, preview.size)),
		"Professional preview fits a smaller desktop viewport")
	var inspector := preview.get_child(-1).get_child(1) as CardImageInspector
	var expected := Image.new()
	if expected.load_png_from_buffer(expected_png) != OK or inspector == null:
		_check(false, "Professional preview contains the image inspector")
		quit(1)
		return
	_check(inspector.canvas.image.get_data() == expected.get_data(),
		"Professional inspector contains the original generated card pixels")
	var save: Button
	for node in preview.get_ok_button().get_parent().get_children():
		if node is Button and node.text.begins_with("Save PNG"):
			save = node
	_check(save != null, "Save PNG is offered on the preview")
	if save == null:
		quit(1)
		return

	save.pressed.emit()
	await process_frame
	var picker := app.get_child(-1) as FileDialog
	picker.hide()
	picker.canceled.emit()
	await process_frame
	await process_frame
	_check(preview.visible, "Canceling Save returns to the same preview")

	app.prompt_edit.text = "Changed following generation"
	var output: String = app.temp_dir.path_join("saved-preview-%d.png" % Time.get_ticks_usec())
	save.pressed.emit()
	await process_frame
	picker = app.get_child(-1) as FileDialog
	picker.hide()
	picker.file_selected.emit(output)
	_check(app._active_save != null and save.disabled, "Save PNG submits once and disables duplicate requests")
	_check(await Waiter.wait_for_idle(app), "PNG save completed")
	await process_frame
	await process_frame
	_check(preview.visible, "Saving returns to the same preview")
	_check(FileAccess.get_file_as_bytes(output) == expected_png,
		"Save writes the same PNG, with imported BOM and CRLF intact")
	var distinct_png := expected_png.duplicate()
	distinct_png.append_array("preview-only fixture bytes".to_utf8_buffer())
	app._start_save(app.SaveJob.PNG, distinct_png, output, app._create_generation)
	_check(await Waiter.wait_for_idle(app) and app._preview_feedback.text == app.tr("The selected file already exists. Choose a new filename.")
		and FileAccess.get_file_as_bytes(output) == expected_png,
		"Saving a different PNG preserves the existing destination")
	DirAccess.remove_absolute(output)
	app._start_save(app.SaveJob.PNG, distinct_png, output, app._create_generation)
	_check(await Waiter.wait_for_idle(app) and app._preview_feedback.text == app.tr("VDCode PNG saved.")
		and FileAccess.get_file_as_bytes(output) == distinct_png,
		"Saving writes the supplied PNG bytes without re-encoding")
	DirAccess.remove_absolute(output)
	preview.hide()
	app._toggle_visual_style()
	app._on_generate_pressed()
	_check(await Waiter.wait_for_idle(app), "background generation completed")
	await process_frame
	var simple_preview := app.get_child(-1) as AcceptDialog
	_check(simple_preview != null and simple_preview.get_child(-1).get_child(1) is TextureRect,
		"Simple preview presents a direct image")
	if simple_preview != null:
		simple_preview.hide()
	print("Create preview failures: ", failures)
	quit(0 if failures == 0 else 1)
