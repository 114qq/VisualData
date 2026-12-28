extends SceneTree

const Waiter = preload("res://tests/decode_test_waiter.gd")
const CopyJob = preload("res://scripts/desktop_copy_job.gd")

# The local test always directs the real launcher to a non-clipboard fixture.
class FixtureApp extends "res://scripts/main_redesign.gd":
	var mode := "ok"
	var expected := ""

	func _supports_image_copy() -> bool:
		return true

	func _image_copy_command() -> Dictionary:
		if mode == "unavailable":
			return {"status": "failure"}
		return {"executable": _python_executable(), "arguments": PackedStringArray([
			ProjectSettings.globalize_path("res://tests/copy_job_fixture.py"), mode, expected])}

var app: FixtureApp
var failures := 0
var png: PackedByteArray
var picture: Image

func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, label: String) -> void:
	print("PASS: " if ok else "FAIL: ", label)
	if not ok:
		failures += 1

func _preview() -> AcceptDialog:
	app._create_generation += 1
	app._show_card_preview(PackedByteArray([0, 255, 128, 13, 10, 65, 0]), png, picture)
	return app.get_child(-1) as AcceptDialog

func _capture() -> void:
	var path := OS.get_environment("VDCODE_WORKFLOW_SCREENSHOTS")
	if path.is_empty() or DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var name := "copy-%dx%d.png" % [root.size.x, root.size.y]
	check(root.get_texture().get_image().save_png(path.path_join(name)) == OK, "rendered " + name)

func _clean(job: CopyJob) -> bool:
	return not DirAccess.dir_exists_absolute(job.workspace) and (job.process_id < 1 or Waiter.process_has_exited(job.process_id))

func _wait_started(job: CopyJob) -> bool:
	var deadline := Time.get_ticks_msec() + 10000
	while app._active_copy == job and Time.get_ticks_msec() < deadline:
		if job.process_id > 0 and FileAccess.file_exists(job.workspace.path_join("ready")):
			return true
		await process_frame
	return false

func _slow() -> void:
	app.mode = "slow"
	var dialog := _preview()
	await process_frame
	var start := Time.get_ticks_usec()
	app._preview_copy.pressed.emit()
	var elapsed := Time.get_ticks_usec() - start
	var job := app._active_copy
	if job == null:
		check(false, "copy started")
		return
	check(app._preview_copy.disabled and app._preview_save.disabled
		and app._preview_copy.text == "正在复制图片…"
		and app._preview_feedback.text == "复制完成前请保持预览窗口打开。", "localized busy state")
	app._preview_copy.pressed.emit()
	app._preview_save.pressed.emit()
	check(app._active_copy == job and dialog.visible and app.get_child(-1) == dialog, "one publisher per preview")
	var frames := 0
	var last := start
	var gap := 0
	while app.is_processing() and Time.get_ticks_usec() - start < 15000000:
		await process_frame
		frames += 1
		var now := Time.get_ticks_usec()
		gap = maxi(gap, now - last)
		last = now
		if frames == 8:
			await _capture()
	print("Slow copy handler_usec=", elapsed, " total_usec=", last - start, " frames=", frames, " max_gap_usec=", gap)
	check(elapsed < 500000 and frames > 25 and gap < 700000 and not app.is_processing(), "no synchronous helper wait")
	check(app._preview_feedback.text == app.tr("Image copied to clipboard.") and _clean(job)
		and not app._preview_copy.disabled and not app._preview_save.disabled, "acknowledged, released and cleaned")
	dialog.hide()
	dialog.confirmed.emit()
	await process_frame

func _failure_paths() -> void:
	TranslationServer.set_locale("ja")
	var dialog := _preview()
	for mode in ["wrong", "quiet", "error", "overflow", "unavailable"]:
		app.mode = mode
		app._preview_copy.pressed.emit()
		var job := app._active_copy
		check(await Waiter.wait_for_idle(app) and (job == null or _clean(job))
			and app._preview_feedback.text == app.tr("Could not confirm image copy. Try again or save as PNG.")
			and not app._preview_save.disabled and not app._preview_copy.disabled, mode + " cannot claim success, retry available")
	app.mode = "ok"
	app._preview_copy.pressed.emit()
	check(await Waiter.wait_for_idle(app) and app._preview_feedback.text == app.tr("Image copied to clipboard."), "successful retry")
	dialog.hide()
	dialog.confirmed.emit()
	await process_frame

func _held(action: String) -> void:
	app.mode = "held"
	var dialog := _preview()
	app._preview_copy.pressed.emit()
	var job := app._active_copy
	if job == null or not await _wait_started(job):
		check(false, "waiting for child in " + action)
		return
	match action:
		"replace":
			dialog.hide()
			dialog.canceled.emit()
			var next := _preview()
			check(await Waiter.wait_for_idle(app) and _clean(job) and app._preview_feedback.text.is_empty()
				and not app._preview_copy.disabled, "late result cannot overwrite new preview")
			next.hide()
			next.confirmed.emit()
		"timeout":
			job._deadline = 0
			check(await Waiter.wait_for_idle(app) and _clean(job) and not app._preview_copy.disabled
				and app._preview_feedback.text == app.tr("Could not confirm image copy. Try again or save as PNG."), "timeout is unconfirmed")
			dialog.hide()
			dialog.canceled.emit()
		"rebuild":
			app._toggle_visual_style()
			check(await Waiter.wait_for_idle(app) and _clean(job) and app._preview_copy == null, "rebuild reaps child")
		"shutdown":
			app.free()
			check(_clean(job), "shutdown reaps child")
	await process_frame

func _run() -> void:
	app = FixtureApp.new()
	app.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(app)
	TranslationServer.set_locale("zh_CN")
	app._build_ui()
	var path := ProjectSettings.globalize_path("res://").path_join("../../packaging/samples/binary.bin.png")
	png = FileAccess.get_file_as_bytes(path)
	picture = Image.new()
	if png.is_empty() or picture.load_png_from_buffer(png) != OK:
		printerr("FAIL: missing packaged sample")
		quit(2)
		return
	app.expected = app.CardProfile._digest(png)
	root.size = Vector2i(640, 480)
	await process_frame
	await _slow()
	if DisplayServer.get_name() != "headless":
		root.size = Vector2i(1000, 720)
		app._toggle_visual_style()
		await process_frame
		await _slow()
	await _failure_paths()
	for action in ["replace", "timeout", "rebuild", "shutdown"]:
		await _held(action)
	if is_instance_valid(app):
		app.free()
	print("Background copy failures: ", failures)
	quit(0 if failures == 0 else 1)
