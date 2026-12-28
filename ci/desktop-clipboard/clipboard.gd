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
	print("Clipboard trial completed")
	get_tree().quit(0)

func _copy(name: String, expected: PackedByteArray, inputs: String, output: String) -> String:
	get_window().files_dropped.emit(PackedStringArray([inputs.path_join(name + ".png")]))
	if app.copy_digest_button == null or not app.copy_digest_button.disabled:
		return "previous result still available"
	var deadline := Time.get_ticks_msec() + 30000
	while app.is_processing() and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	if app.is_processing() or not app.has_decoded_payload or app.decoded_bytes != expected or app.copy_digest_button.disabled:
		return "verification"
	app.copy_digest_button.pressed.emit()
	if app.copy_digest_button.text != app.tr("Copied"):
		return "product did not confirm clipboard write"
	var signal_file := FileAccess.open(output.path_join(name + ".ready"), FileAccess.WRITE)
	if signal_file == null:
		return "could not signal reader"
	signal_file.close()
	# X11 transfers the selection while its owner is processing events.
	deadline = Time.get_ticks_msec() + 20000
	while not FileAccess.file_exists(output.path_join(name + ".ok")):
		if Time.get_ticks_msec() >= deadline:
			return "external reader did not confirm"
		await get_tree().process_frame
	print("PASS ", name, " confirmed by another process")
	return ""
