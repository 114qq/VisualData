extends SceneTree

const Waiter = preload("res://tests/decode_test_waiter.gd")
const CopyJob = preload("res://scripts/desktop_copy_job.gd")

# Stall either side of process creation. The watchdog lets the test report a
# regression instead of deadlocking the suite if a close handler joins early.
class HeldCopy extends CopyJob:
	var before_launch := true
	var entered := Semaphore.new()
	var release := Semaphore.new()
	var watchdog := false

	func _hold() -> void:
		var limit := Time.get_ticks_msec() + 5000
		entered.post()
		while not release.try_wait():
			if Time.get_ticks_msec() >= limit:
				watchdog = true
				return
			OS.delay_msec(2)

	func _stage(path: String) -> String:
		if before_launch:
			_hold()
		return super._stage(path)

	func _open_pipes(executable: String, arguments: PackedStringArray) -> Dictionary:
		var pipes := super._open_pipes(executable, arguments)
		_hold()
		return pipes

# The local test always directs the real launcher to a non-clipboard fixture.
class FixtureApp extends "res://scripts/main_redesign.gd":
	var mode := "ok"
	var expected := ""
	var barrier := ""
	var quit_count := 0
	var last_result := ""

	func _complete_image_copy(result: Dictionary) -> void:
		last_result = result.get("status", "")
		super._complete_image_copy(result)

	func _make_copy_job(revision: int, data: PackedByteArray) -> CopyJob:
		if barrier.is_empty():
			return super._make_copy_job(revision, data)
		var job := HeldCopy.new(revision, data)
		job.before_launch = barrier == "stage"
		return job

	func _quit_after_copy_cleanup() -> void:
		quit_count += 1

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
	check(elapsed < 100000 and frames > 25 and gap < 250000 and not app.is_processing(), "no synchronous helper wait")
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

func _delayed_close(phase: String, expire: bool) -> void:
	app.mode = "held"
	app.barrier = phase
	app.last_result = ""
	var before := app.quit_count
	var dialog := _preview()
	app._preview_copy.pressed.emit()
	var job := app._active_copy as HeldCopy
	if job == null:
		check(false, phase + " missing delayed job")
		return
	var limit := Time.get_ticks_msec() + 10000
	while not job.entered.try_wait():
		if app._active_copy != job or Time.get_ticks_msec() >= limit:
			job.release.post()
			check(false, phase + " never entered barrier")
			return
		await process_frame
	var worker: Thread = job._preparation if phase == "stage" else job._launcher
	check(worker.is_alive() and job.process_id == -1 and not auto_accept_quit,
		phase + " held before the main thread receives any PID")
	var start := Time.get_ticks_usec()
	root.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	var elapsed := Time.get_ticks_usec() - start
	var requested := app._copy_close_until
	root.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	check(job._cancelled and requested > 0 and requested == app._copy_close_until and elapsed < 100000,
		phase + " repeated close requests cancel once without joining")
	if expire:
		# Move only the close grace deadline, leaving the worker held.
		app._copy_close_until = 1
	var ticks := 0
	for frame in 8:
		await process_frame
		if app.quit_count != before or app._active_copy != job or not worker.is_alive():
			check(false, phase + " stopped advancing before release")
			break
		ticks += 1
	print("Close ", phase, " expire=", expire, " handler_usec=", elapsed, " held_frames=", ticks)
	check(not auto_accept_quit and app._save_busy() and DirAccess.dir_exists_absolute(job.workspace)
		and (app._copy_close_until == 0) == expire, phase + " workspace retained while frames advance")
	var child_count := app.get_child_count()
	app._on_save_exact_pressed()
	check(app.get_child_count() == child_count and app._active_save == null,
		phase + " a second publisher cannot take over the pending close")
	job.release.post()
	var idle := await Waiter.wait_for_idle(app)
	check(idle and not job.watchdog and not worker.is_started() and _clean(job) and auto_accept_quit,
		phase + " joins finished worker and reaps any late child before restoring quit")
	# The WM notification can already have freed the preview. Check the job
	# receipt, not the contents of a label owned by the closed dialog.
	check((job.process_id > 0) == (phase == "launch") and app.quit_count == before + (0 if expire else 1)
		and app.last_result == "cancelled",
		phase + " no late success or surprise quit after grace expires")
	app.barrier = ""
	if is_instance_valid(dialog):
		dialog.hide()
		dialog.queue_free()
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
	await _delayed_close("stage", false)
	await _delayed_close("launch", false)
	await _delayed_close("launch", true)
	auto_accept_quit = false
	await _held("replace")
	check(not auto_accept_quit, "copy restores an embedding host's disabled auto-quit")
	auto_accept_quit = true
	for action in ["replace", "timeout", "rebuild", "shutdown"]:
		await _held(action)
	if is_instance_valid(app):
		app.free()
	print("Background copy failures: ", failures)
	quit(0 if failures == 0 else 1)
