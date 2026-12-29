extends Node

const Waiter = preload("res://tests/decode_test_waiter.gd")
const DesktopWorkflowChecks := preload("res://tests/desktop_workflow_checks.gd")
const UI_SCENE := preload("res://scenes/main_redesign.tscn")
const CardImageInspector := preload("res://scripts/card_image_inspector.gd")
var failures := 0
var directory: String
var files: Array[String] = []

func check(condition: bool, label: String) -> void:
	if condition:
		print("PASS: ", label)
	else:
		failures += 1
		printerr("FAIL: ", label)

func _ready() -> void:
	get_tree().root.size = Vector2i(1000, 720)
	var app = UI_SCENE.instantiate()
	add_child(app)
	app._toggle_visual_style() # Explicitly open the existing professional inspector.
	check(OS.has_feature("template") and not OS.has_feature("editor"), "official exported runtime (not editor)")
	var codec_path: String = app._bundled_codec_executable()
	var folder := OS.get_executable_path().get_base_dir()
	if OS.get_name() == "Linux":
		check(codec_path == folder.path_join("codec/vdcode-codec"), "install-relative Linux codec path")
	else:
		check(codec_path == folder.path_join("codec/vdcode-codec.exe") and OS.get_name() == "Windows",
			"install-relative Windows codec path")
	print("Runtime version: ", Engine.get_version_info().get("string", "unknown"))
	if OS.get_cmdline_user_args().has("--missing-codec"):
		check(not FileAccess.file_exists(codec_path), "codec intentionally absent in separate test copy")
		var result: Dictionary = app._run_bridge(PackedStringArray(["--help"]))
		check(result.get("status") == "failure" and "repair or reinstall" in str(result.get("reason", "")), "missing codec repair message and no Python fallback")
		_finish()
		return
	check(FileAccess.file_exists(codec_path), "bundled sibling codec present")
	directory = OS.get_executable_path().get_base_dir().path_join("acceptance " + str(Time.get_ticks_usec()))
	check(DirAccess.make_dir_recursive_absolute(directory) == OK, "fresh installation-local fixture directory")
	var samples := {
		"empty": PackedByteArray(),
		"binary": PackedByteArray([0, 255, 128, 13, 10, 65, 0]),
		"bom": PackedByteArray([239, 187, 191]) + "with BOM".to_utf8_buffer(),
		"crlf-lf": "line1\r\nline2\n\n".to_utf8_buffer(),
		"chinese": "中文提示词".to_utf8_buffer(),
		"emoji": "emoji 🚀".to_utf8_buffer(),
		"combining": "e\u0301".to_utf8_buffer(),
	}
	for name in samples:
		var expected: PackedByteArray = samples[name]
		var input := directory.path_join(name + " 输入.bin")
		var card := directory.path_join(name + " 图.png")
		var output := directory.path_join(name + " 输出.bin")
		files.append_array([input, card, output])
		var f := FileAccess.open(input, FileAccess.WRITE)
		if f == null:
			check(false, name + " fixture write")
			continue
		f.store_buffer(expected)
		f.close()
		var enc: Dictionary = app._run_bridge(PackedStringArray(["encode", "--input", input, "--output", card]))
		check(enc.get("status") == "verified" and int(enc.get("input_bytes", -1)) == expected.size(), name + " bundled encode")
		var dec: Dictionary = app._run_bridge(PackedStringArray(["decode", "--image", card, "--output", output]))
		var hash_context := HashingContext.new()
		hash_context.start(HashingContext.HASH_SHA256)
		if not expected.is_empty():
			hash_context.update(expected)
		var expected_hash := hash_context.finish().hex_encode()
		check(dec.get("status") == "verified" and FileAccess.file_exists(output) and FileAccess.get_file_as_bytes(output) == expected and dec.get("output_sha256") == expected_hash, name + " bundled decode, exact bytes and SHA-256")
		print("fixture ", name, " bytes=", expected.size(), " sha256=", expected_hash)
		if name == "crlf-lf":
			await check_recovered_file_save(app, card, expected)
			await check_professional_preview(app)
	app.free()
	var checks := DesktopWorkflowChecks.new()
	add_child(checks)
	failures += await checks.run()
	_finish()

func check_recovered_file_save(app: Control, card: String, expected: PackedByteArray) -> void:
	app._set_page("decode")
	var started := Time.get_ticks_msec()
	app._decode_image_path(card)
	var frames := 0
	var previous_frame := started
	var max_gap := 0
	while app.is_processing() and Time.get_ticks_msec() - started < 30000:
		await get_tree().process_frame
		var now := Time.get_ticks_msec()
		max_gap = maxi(max_gap, now - previous_frame)
		previous_frame = now
		frames += 1
	print("exported decode elapsed_ms=", Time.get_ticks_msec() - started, " processed_frames=", frames, " max_frame_gap_ms=", max_gap)
	check(not app.is_processing() and frames > 10, "exported Read page continued processing frames during codec work")
	check(app.has_decoded_payload and app.decoded_bytes == expected, "exported Read page recovered exact bytes")
	check(app.read_inspector.visible and app.read_inspector.grid == 64
		and app.read_inspector.region == Rect2i(72, 144, 576, 576)
		and app.read_inspector.canvas.image.get_size() == Vector2i(720, 900),
		"exported Read page exposes verified card geometry and actual sampler input")
	app._on_save_exact_pressed()
	var picker := app.get_child(-1) as FileDialog
	check(picker != null, "exported Read page opened the Save dialog")
	if picker == null:
		return
	var destination := directory.path_join("saved CRLF.bin")
	files.append(destination)
	picker.hide()
	picker.file_selected.emit(destination)
	check(await Waiter.wait_for_idle(app), "exported Save completed")
	check(FileAccess.file_exists(destination) and FileAccess.get_file_as_bytes(destination) == expected,
		"exported Save dialog published recovered bytes using the bundled codec")

func check_professional_preview(app: Control) -> void:
	app._set_page("create")
	app.prompt_edit.text = "Professional inspector fixture"
	await check_create_cancel(app)
	app._on_generate_pressed()
	check(await Waiter.wait_for_idle(app), "exported Create job completed")
	await get_tree().process_frame
	var preview := app.get_child(-1) as AcceptDialog
	var inspector: CardImageInspector
	if preview != null:
		inspector = preview.get_child(-1).get_child(1) as CardImageInspector
	check(inspector != null and inspector.canvas.image.get_size() == Vector2i(720, 900),
		"exported Professional preview contains a native inspector and the source raster")
	if inspector != null:
		inspector.canvas.zoom_at(1.0, inspector.canvas.size * 0.5)
		check(is_equal_approx(inspector.canvas.zoom, 1.0), "exported inspector can switch to actual pixels")
	if preview != null:
		preview.hide()

func check_create_cancel(app: Control) -> void:
	app.generate_button.pressed.emit()
	var job = app._active_create
	var deadline := Time.get_ticks_msec() + 10000
	while job != null and job.process_id < 0 and app.is_processing() and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	var live: bool = job != null and job.process_id > 0 and OS.is_process_running(job.process_id)
	check(live, "exported Create started the bundled process")
	if not live:
		return
	var start := Time.get_ticks_msec()
	app.cancel_button.pressed.emit()
	var idle := await Waiter.wait_for_idle(app, 5000)
	print("exported cancel_to_exit_and_cleanup_ms=", Time.get_ticks_msec() - start)
	check(idle and Waiter.process_has_exited(job.process_id) and not DirAccess.dir_exists_absolute(job.workspace),
		"exported cancellation removed the process and workspace")
	check(not app._has_open_dialog() and not app.generate_button.disabled, "exported cancellation allows retry without a stale preview")

func _finish() -> void:
	for path in files:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(path)
	if not directory.is_empty():
		DirAccess.remove_absolute(directory)
	print("Export acceptance failures: ", failures)
	get_tree().quit(0 if failures == 0 else 1)
