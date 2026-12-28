extends SceneTree

const APP_SCENE := preload("res://scenes/main_redesign.tscn")
const Waiter := preload("res://tests/decode_test_waiter.gd")
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(condition: bool, description: String) -> void:
	print("PASS: " if condition else "FAIL: ", description)
	if not condition:
		failures += 1

func _capture(name: String) -> void:
	var directory := OS.get_environment("VDCODE_INSPECTION_SCREENSHOTS")
	if directory.is_empty() or DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var screenshot := root.get_texture().get_image()
	_check(screenshot.save_png(directory.path_join(name + ".png")) == OK, "rendered " + name)

func _run() -> void:
	root.size = Vector2i(1000, 720)
	var app = APP_SCENE.instantiate()
	root.add_child(app)
	app._toggle_visual_style() # Explicitly open the existing professional inspector.
	TranslationServer.set_locale("zh_CN")
	app._set_page("decode")
	await process_frame
	var card: String = app.temp_dir.path_join("inspection-%d.png" % Time.get_ticks_usec())
	var payload := "VisualData · 读取测试\r\n\r\nGodot 4.6.3\r\nVDCode M001".to_utf8_buffer()
	var encoded: Dictionary = app._encode_card(payload, card)
	if encoded.get("status") != "verified":
		printerr("Could not create inspection fixture: ", encoded)
		quit(2)
		return
	var image := Image.load_from_file(card)
	app._decode_image_path(card)
	_check(await Waiter.wait_for_idle(app), "card decode completed")
	DirAccess.remove_absolute(card)
	await process_frame
	await process_frame
	var inspector = app.read_inspector
	_check(inspector.visible and inspector.grid == 64 and inspector.region == Rect2i(72, 144, 576, 576)
		and inspector.rotation_ccw == 0 and app.read_details.trials == 32, "verified portrait region and rotation")
	_check(inspector.canvas.image.get_data() == image.get_data(), "preview is the source sampler raster")
	_check(inspector.sample_patch(Vector2i(73, 146)) == Rect2i(74, 146, 4, 4)
		and inspector.sample_patch(Vector2i(0, 0)) == Rect2i(), "exact sample patch and no patch outside symbol")
	_check(app.decoded_bytes == payload and not app.save_button.disabled, "verified CRLF payload still savable")
	await _capture("read-card")
	inspector.grid_toggle.button_pressed = false
	_check(not inspector._overlay.visible and app.decoded_bytes == payload, "hiding the overlay preserves bytes")
	inspector.grid_toggle.button_pressed = true
	inspector.canvas.zoom_at(2.0, inspector.canvas.size * 0.5)
	inspector.canvas._sample(inspector.canvas.size * 0.5)
	await _capture("read-zoom")
	root.size = Vector2i(800, 600)
	await process_frame
	await process_frame
	var bounds := Rect2(Vector2.ZERO, Vector2(root.size))
	for control in [inspector.canvas, inspector.grid_toggle, app.save_button, app.decode_status]:
		_check(bounds.encloses(control.get_global_rect()), "inside 800x600 viewport: " + control.get_class())
	_check(not inspector.canvas.get_global_rect().intersects(app.decoded_preview.get_global_rect()),
		"input and output remain side by side in a small window")
	var symbol := image.get_region(inspector.region)
	symbol.rotate_90(CLOCKWISE)
	app._decode_clipboard_image(symbol)
	_check(not inspector.visible and inspector.canvas.image == null and app.save_button.disabled,
		"new request clears prior pixels and disables saving immediately")
	_check(await Waiter.wait_for_idle(app), "rotated symbol decode completed")
	_check(inspector.region == Rect2i(0, 0, 576, 576) and inspector.rotation_ccw == 90
		and app.decoded_bytes == payload, "rotation is the correction applied by the decoder")
	await _capture("read-rotated")
	app._toggle_visual_style()
	_check(app.read_inspector == null and app.decoded_bytes == payload, "Simple view keeps the exact payload")
	app._toggle_visual_style()
	inspector = app.read_inspector
	_check(inspector.rotation_ccw == 90, "switching back restores the verified geometry")
	var crop := symbol.get_region(Rect2i(0, 0, 400, 576))
	app._decode_clipboard_image(crop)
	_check(await Waiter.wait_for_idle(app), "cropped image decode completed")
	_check(inspector.visible and inspector.canvas.image.get_size() == crop.get_size()
		and app.read_details.trials == 16 and inspector.region == Rect2i() and not inspector.grid_toggle.visible,
		"rejection shows current pixels and trials without any verified geometry")
	_check(app.decoded_preview.text.is_empty() and app.save_button.disabled and app.decoded_bytes.is_empty(),
		"rejected input cannot expose the previous payload")
	await _capture("read-rejected")
	app._decode_image_path(card)
	_check(await Waiter.wait_for_idle(app), "missing file handled")
	_check(not inspector.visible and inspector.canvas.image == null and app.read_details.is_empty(),
		"unreadable file clears inspection")
	app.free()
	print("Read inspection failures: ", failures)
	quit(0 if failures == 0 else 1)
