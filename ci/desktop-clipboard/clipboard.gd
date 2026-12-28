extends Node

# Separate test entry point for the exact, unmodified product PCK.
const APP := "res://scenes/main_redesign.tscn"
var app

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3 or OS.get_environment("GITHUB_ACTIONS") != "true" \
			or OS.get_environment("VD_HOSTED_ENV") != "github-hosted" \
			or OS.get_environment("VD_CLIPBOARD_TRIAL") != "synthetic-on-disposable-runner":
		printerr("FAIL isolated runner required")
		get_tree().quit(2)
		return
	var pack := OS.get_executable_path().get_base_dir().path_join("Product.pck")
	if not OS.has_feature("template") or ResourceLoader.exists(APP) or FileAccess.get_sha256(pack) != args[2] \
			or not ProjectSettings.load_resource_pack(pack):
		printerr("FAIL release pack")
		get_tree().quit(3)
		return
	print("Display ", DisplayServer.get_name(), " · PCK ", args[2])
	if DisplayServer.get_name().to_lower() not in ["windows", "x11"] or not DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
		printerr("FAIL clipboard unsupported")
		get_tree().quit(4)
		return
	app = load(APP).instantiate()
	add_child(app)
	TranslationServer.set_locale("en")
	app._toggle_visual_style()
	# Give the desktop time to map the application window.
	await get_tree().create_timer(0.5).timeout
	for name in ["binary", "empty"]:
		var expected := PackedByteArray([0, 255, 128, 13, 10, 65, 0]) if name == "binary" else PackedByteArray()
		var error := await _copy(name, expected, args[0], args[1])
		if not error.is_empty():
			printerr("FAIL ", name, " ", error)
			get_tree().quit(5)
			return
	var image_error := await _image_trial(args[0], args[1])
	if not image_error.is_empty():
		printerr("FAIL image ", image_error)
		get_tree().quit(6)
		return
	print("Clipboard trial completed")
	get_tree().quit(0)

func _copy(name: String, expected: PackedByteArray, inputs: String, output: String) -> String:
	get_window().files_dropped.emit(PackedStringArray([inputs.path_join(name + ".png")]))
	if app.copy_digest_button == null or not app.copy_digest_button.disabled:
		return "previous result still available"
	if not await _idle() or not app.has_decoded_payload or app.decoded_bytes != expected or app.copy_digest_button.disabled:
		return "verification"
	app.copy_digest_button.pressed.emit()
	if app.copy_digest_button.text != app.tr("Copied"):
		return "product did not confirm clipboard write"
	var error := await _sync(name, output)
	if error.is_empty():
		print("PASS ", name, " confirmed by another process")
	return error

func _sync(name: String, output: String) -> String:
	var signal_file := FileAccess.open(output.path_join(name + ".ready"), FileAccess.WRITE)
	if signal_file == null:
		return "could not signal reader"
	signal_file.close()
	# X11 transfers the selection while its owner is processing events.
	var deadline := Time.get_ticks_msec() + 20000
	while not FileAccess.file_exists(output.path_join(name + ".ok")):
		if Time.get_ticks_msec() >= deadline:
			return "external reader did not confirm"
		await get_tree().process_frame
	return ""

func _image_trial(inputs: String, output: String) -> String:
	var raw := PackedByteArray([0, 255, 128, 13, 10, 65, 0])
	if OS.get_name() == "Windows":
		app._set_page("create")
		app._on_file_import_pressed()
		var picker := app.get_child(-1) as FileDialog
		if picker == null:
			return "missing file picker"
		picker.hide()
		picker.file_selected.emit(inputs.path_join("binary.bin"))
		await get_tree().process_frame
		if app.import_failed or app._prompt_bytes() != raw or app.generate_button.disabled:
			return "source import"
		app.generate_button.pressed.emit()
		if not await _idle():
			return "creation timeout"
		var preview := app.get_child(-1) as AcceptDialog
		if preview == null or preview.title != app.tr("VDCode card preview"):
			return "no verified preview"
		var copy: Button
		for button in preview.get_ok_button().get_parent().get_children():
			if button is Button and button.text == app.tr("Copy image"):
				copy = button
		if copy == null:
			return "copy button missing"
		var quit_policy := get_tree().auto_accept_quit
		var start := Time.get_ticks_usec()
		copy.pressed.emit()
		if get_tree().auto_accept_quit:
			return "copy did not protect a pending close"
		var submitted := Time.get_ticks_usec() - start
		# Both pinned and in-workflow #69 packages acknowledge asynchronously.
		if app.get("_active_copy") == null or not copy.disabled or not app._preview_save.disabled:
			return "copy did not return with a single pending publisher"
		var frames := 0
		var last := start
		var gap := 0
		while app.is_processing() and last - start < 40000000:
			await get_tree().process_frame
			frames += 1
			var now := Time.get_ticks_usec()
			gap = maxi(gap, now - last)
			last = now
		print("Windows Copy image handler_usec=", submitted, " total_usec=", last - start,
			" frames=", frames, " max_gap_usec=", gap)
		if get_tree().auto_accept_quit != quit_policy:
			return "copy did not restore window close policy"
		if frames < 1 or app.is_processing() or copy.disabled or app._preview_save.disabled:
			return "copy did not release controls"
		if app._preview_feedback.text != app.tr("Image copied to clipboard."):
			return "preview did not confirm image copy"
		preview.hide()
		preview.confirmed.emit()
		await get_tree().process_frame
		app._set_page("decode")
	# Windows waits for an independent image reader. Linux waits for the
	# external PNG owner. Both start from a different, empty Read result.
	var error := await _sync("image", output)
	if not error.is_empty():
		return error
	var before: int = app.decode_generation
	app._on_paste_image_pressed()
	if app.decode_generation == before:
		return "Paste did not start a new decode"
	if not await _idle() or not app.has_decoded_payload or app.decoded_bytes != raw:
		return "paste did not recover the original seven bytes"
	print("PASS Paste recovered 00 ff 80 0d 0a 41 00")
	return ""

func _idle() -> bool:
	var deadline := Time.get_ticks_msec() + 30000
	while app.is_processing() and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	return not app.is_processing()
