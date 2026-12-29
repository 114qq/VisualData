extends SceneTree

const APP_SCENE := preload("res://scenes/main_redesign.tscn")
const DecodeTestWaiter = preload("res://tests/decode_test_waiter.gd")
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(condition: bool, label: String) -> void:
	print("PASS: " if condition else "FAIL: ", label)
	if not condition:
		failures += 1

func _dismiss(app: Control) -> void:
	for child in app.get_children():
		if child is AcceptDialog:
			child.hide()

func _run() -> void:
	var app = APP_SCENE.instantiate()
	root.add_child(app)
	app._toggle_visual_style() # Explicitly open the existing professional inspector.
	await process_frame
	var directory: String = app.temp_dir.path_join("image-intake-" + str(Time.get_ticks_usec()))
	if DirAccess.make_dir_recursive_absolute(directory) != OK:
		quit(2)
		return
	var payload := PackedByteArray([239, 187, 191])
	payload.append_array("Synthetic screenshot café\r\n".to_utf8_buffer())
	var source := directory.path_join("source.bin")
	var card := directory.path_join("card.png")
	var invalid := directory.path_join("invalid.png")
	var file := FileAccess.open(source, FileAccess.WRITE)
	if file == null or not file.store_buffer(payload):
		quit(2)
		return
	file.close()
	var result: Dictionary = app._run_bridge(PackedStringArray(["encode", "--input", source, "--output", card]))
	if result.get("status") != "verified":
		printerr("Image intake fixture generation failed: ", result)
		quit(2)
		return
	var image := Image.load_from_file(card)
	var plain := Image.create(32, 32, false, Image.FORMAT_RGB8)
	plain.fill(Color.WHITE)
	if plain.save_png(invalid) != OK:
		quit(2)
		return

	for style in ["Professional", "Simple"]:
		app._set_page("create")
		root.files_dropped.emit(PackedStringArray([card]))
		_check(await DecodeTestWaiter.wait_for_idle(app), style + " dropped decode finished")
		_check(app.current_page == "decode" and app.has_decoded_payload
			and app.decoded_bytes == payload and not app.save_button.disabled,
			style + " dropped image opens Read and recovers exact bytes")
		root.files_dropped.emit(PackedStringArray([card, invalid]))
		_check(app.has_decoded_payload and app.decoded_bytes == payload,
			style + " multiple files are rejected without replacing the result")
		_dismiss(app)
		root.files_dropped.emit(PackedStringArray([invalid]))
		_check(await DecodeTestWaiter.wait_for_idle(app), style + " invalid dropped decode finished")
		_check(not app.has_decoded_payload and app.decoded_preview.text.is_empty()
			and app.save_button.disabled, style + " invalid dropped card clears stale output")
		_dismiss(app)

		app._decode_clipboard_image(image)
		_check(await DecodeTestWaiter.wait_for_idle(app), style + " clipboard decode finished")
		_check(app.has_decoded_payload and app.decoded_bytes == payload and not app.save_button.disabled,
			style + " clipboard pixels recover exact BOM and CRLF bytes")
		app._decode_clipboard_image(Image.new())
		_check(app.has_decoded_payload and app.decoded_bytes == payload,
			style + " no clipboard image leaves the result intact")
		_dismiss(app)
		app._decode_clipboard_image(plain)
		_check(await DecodeTestWaiter.wait_for_idle(app), style + " invalid clipboard decode finished")
		_check(not app.has_decoded_payload and app.decoded_preview.text.is_empty()
			and app.save_button.disabled, style + " invalid clipboard card clears stale output")
		_dismiss(app)
		app._toggle_visual_style()

	for path in [source, card, invalid]:
		DirAccess.remove_absolute(path)
	DirAccess.remove_absolute(directory)
	print("Read image intake failures: ", failures)
	quit(0 if failures == 0 else 1)
