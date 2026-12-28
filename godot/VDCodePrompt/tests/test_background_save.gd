extends SceneTree

const Job = preload("res://scripts/desktop_save_job.gd")
const Waiter = preload("res://tests/decode_test_waiter.gd")

class HeldReadback extends Job:
	var gate := Semaphore.new()

	func _check_destination(failed: bool) -> Dictionary:
		gate.wait()
		return super._check_destination(failed)

class FixtureApp extends "res://scripts/main_redesign.gd":
	var mode := ""
	var quit_count := 0
	var results: Array[String] = []

	func _bridge_command(args: PackedStringArray) -> Dictionary:
		if mode.is_empty():
			return super._bridge_command(args)
		return {
			"executable": _python_executable(),
			"arguments": PackedStringArray([ProjectSettings.globalize_path("res://tests/save_job_fixture.py"), mode]),
		}

	func _make_save_job(operation: String, raw: PackedByteArray, path: String, revision: int) -> SaveJob:
		if mode == "after_receipt":
			return HeldReadback.new(operation, raw, path, revision)
		return super._make_save_job(operation, raw, path, revision)

	func _report_save(job: SaveJob, status: String) -> void:
		results.append(status)
		super._report_save(job, status)

	func _quit_after_successful_save() -> void:
		quit_count += 1

var failures := 0
var app: FixtureApp
var folder: String
var payload := PackedByteArray([0, 255, 128, 13, 10, 65, 0])

func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, label: String) -> void:
	print("PASS: " if ok else "FAIL: ", label)
	if not ok:
		failures += 1

func _dismiss() -> void:
	for child in app.get_children():
		if child is AcceptDialog:
			child.hide()
			child.queue_free()

func _read_fixture(raw: PackedByteArray) -> void:
	app._set_page("decode")
	app._clear_decoded_result()
	app.has_decoded_payload = true
	app.decoded_bytes = raw.duplicate()
	app._refresh_decoded_controls()
	app._set_decode_status("Verified fixture")

func _save_as(path: String) -> void:
	app.save_button.pressed.emit()
	var picker := app.get_child(-1) as FileDialog
	if picker == null:
		check(false, "Save opened a picker")
		return
	picker.hide()
	picker.file_selected.emit(path)

func _wait_published(job: Job) -> bool:
	var deadline := Time.get_ticks_msec() + 10000
	while not FileAccess.file_exists(job.workspace.path_join("published")):
		if Time.get_ticks_msec() >= deadline or app._active_save != job:
			return false
		await process_frame
	return true

func _release(job: Job) -> void:
	var marker := FileAccess.open(job.workspace.path_join("release"), FileAccess.WRITE)
	if marker != null:
		marker.close()

func _clean(job: Job) -> bool:
	return Waiter.process_has_exited(job.process_id) and not DirAccess.dir_exists_absolute(job.workspace)

func _slow() -> void:
	app.mode = "slow"
	_read_fixture(payload)
	var target := folder.path_join("测试 item $ [1].bin")
	var start := Time.get_ticks_msec()
	_save_as(target)
	var submitted := Time.get_ticks_msec() - start
	var job := app._active_save
	check(job != null and app.save_button.disabled and not auto_accept_quit, "busy until receipt")
	if job == null:
		return
	app._on_save_exact_pressed()
	app._start_save(Job.BYTES, PackedByteArray(), folder.path_join("duplicate.bin"), 0)
	check(app._active_save == job and not app._has_open_dialog(), "duplicate command ignored")
	app.decoded_bytes[0] = 55
	var frames := 0
	var previous := start
	var gap := 0
	while app.is_processing() and Time.get_ticks_msec() - start < 15000:
		await process_frame
		frames += 1
		var now := Time.get_ticks_msec()
		gap = maxi(gap, now - previous)
		previous = now
		if frames == 6:
			for index in app.language_selector.item_count:
				if app.language_selector.get_item_metadata(index) == "zh_CN":
					app._select_interface_language(index)
					break
			app._toggle_visual_style()
			check(app._active_save == job and app.save_button.disabled and app.save_button.text == "正在保存…",
				"language and layout preserve the active job")
	print("slow save elapsed_ms=", Time.get_ticks_msec() - start, " submit_ms=", submitted, " frames=", frames, " max_gap_ms=", gap)
	check(submitted < 500 and frames > 40 and gap < 700 and not app.is_processing(), "slow save leaves the UI responsive")
	check(FileAccess.file_exists(target) and FileAccess.get_file_as_bytes(target) == payload
		and not FileAccess.file_exists(folder.path_join("duplicate.bin")), "exact snapshot, one output")
	check(app.results.back() == Job.SAVED and not app._has_open_dialog() and auto_accept_quit and not app.save_button.disabled and _clean(job), "controls restored, workspace and process gone")

func _held_save(close_requested: bool) -> void:
	app.mode = "held"
	_read_fixture(payload)
	var target := folder.path_join("held-%s.bin" % close_requested)
	_save_as(target)
	var job := app._active_save
	if job == null or not await _wait_published(job):
		check(false, "writer reached acknowledgement barrier")
		return
	check(FileAccess.get_file_as_bytes(target) == payload and app._active_save == job, "published bytes exist before acknowledgement")
	if close_requested:
		root.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
		check(app.quit_count == 0 and app._quit_after_save and not auto_accept_quit, "window close deferred while writer active")
	else:
		app._set_page("create")
		_read_fixture(PackedByteArray([22]))
		app._set_decode_status("New result")
		check(app.save_button.text == app.tr("Save exact bytes") and app.save_button.disabled,
			"new content does not claim an earlier file is saving")
	_release(job)
	check(await Waiter.wait_for_idle(app) and app.results.back() == Job.SAVED
		and _clean(job) and auto_accept_quit, "late receipt confirmed, never reported cancelled")
	if close_requested:
		check(app.quit_count == 1, "quit requested exactly once after confirmation")
	else:
		check(app.decoded_bytes == PackedByteArray([22]) and app.decode_status.text == "New result"
			and not app.save_button.disabled, "old save cannot change the new Read result")

func _reject(mode: String, raw: PackedByteArray) -> void:
	app.mode = mode
	_read_fixture(raw)
	var target := folder.path_join(mode + ".bin")
	_save_as(target)
	var job := app._active_save
	if job == null:
		check(false, "expected an asynchronous " + mode + " job")
		return
	if mode == "lost":
		root.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
	var done := await Waiter.wait_for_idle(app)
	var error := app.get_child(-1) as AcceptDialog
	var expected := "failure" if mode == "denied" else Job.UNCONFIRMED
	check(done and app.results.back() == expected and error != null and error.visible and _clean(job)
		and not app.save_button.disabled and app.decode_status.text == "Verified fixture", mode + " preserves retry without reporting success")
	if mode == "lost":
		check(FileAccess.get_file_as_bytes(target) == raw and auto_accept_quit and app.quit_count == 0,
			"lost receipt leaves the published file intact and cancels the pending quit")
	if mode == "oversize":
		check(job._overflow and FileAccess.file_exists(folder.path_join("oversize.done")), "oversized reply rejected without killing the publisher")
	_dismiss()
	await process_frame

func _png_during_read() -> void:
	# Submit through the real preview and picker, then discard the whole UI
	# and read a different card before the save acknowledgement arrives.
	app.mode = "held"
	app._set_page("create")
	var sample := ProjectSettings.globalize_path("res://../../packaging/samples/binary.bin.png")
	var png := FileAccess.get_file_as_bytes(sample)
	var image := Image.new()
	if image.load_png_from_buffer(png) != OK:
		check(false, "valid sample PNG")
		return
	app._show_card_preview(payload, png, image)
	app._preview_save.pressed.emit()
	await process_frame
	var picker := app.get_child(-1) as FileDialog
	var target := folder.path_join("saved card.png")
	picker.hide()
	picker.file_selected.emit(target)
	var job := app._active_save
	if job == null or not await _wait_published(job):
		check(false, "preview writer reached acknowledgement barrier")
		return
	check(app._preview_save.disabled and FileAccess.get_file_as_bytes(target) == png,
		"verified preview saved exactly and locked until acknowledgement")
	app.mode = ""
	app._set_page("decode")
	app._decode_image_path(sample)
	var deadline := Time.get_ticks_msec() + 8000
	while app._active_decode != null and Time.get_ticks_msec() < deadline:
		await process_frame
	check(app._active_save == job and app.has_decoded_payload and app.decoded_bytes == payload,
		"actual Read completes independently of an unacknowledged PNG")
	var saved_status := app.decode_status.text
	_release(job)
	check(await Waiter.wait_for_idle(app) and app.results.back() == Job.SAVED and _clean(job)
		and app.decode_status.text == saved_status and not app.save_button.disabled,
		"late PNG receipt cannot touch a discarded preview or change Read status")

func _race() -> void:
	app.mode = ""
	var path := folder.path_join("one winner.bin")
	var first := Job.new(Job.BYTES, payload, path, 1)
	var second := Job.new(Job.BYTES, PackedByteArray([2]), path, 2)
	var command := app._bridge_command(PackedStringArray())
	var a := first.start(command)
	var b := second.start(command)
	var deadline := Time.get_ticks_msec() + 15000
	while (a.is_empty() or b.is_empty()) and Time.get_ticks_msec() < deadline:
		if a.is_empty():
			a = first.poll()
		if b.is_empty():
			b = second.poll()
		await process_frame
	var winner: bool = a.get("status") == Job.SAVED
	check(b.get("status") == (Job.EXISTS if winner else Job.SAVED)
		and a.get("status") == (Job.SAVED if winner else Job.EXISTS)
		and FileAccess.get_file_as_bytes(path) == (payload if winner else PackedByteArray([2])),
		"two real publishers targeting one name yield exactly one intact winner")
	check(_clean(first) and _clean(second), "both competing writers reaped")

func _publication_boundaries() -> void:
	for mode in ["after_receipt", "held_lost"]:
		app.mode = mode
		_read_fixture(payload)
		var target := folder.path_join(mode + ".bin")
		_save_as(target)
		var job := app._active_save
		var count := app.results.size()
		if mode == "after_receipt":
			var deadline := Time.get_ticks_msec() + 10000
			while app._active_save == job and job.stage != Job.Stage.VERIFYING and Time.get_ticks_msec() < deadline:
				await process_frame
			check(job.stage == Job.Stage.VERIFYING and FileAccess.get_file_as_bytes(target) == payload,
				"valid receipt before readback")
			var file := FileAccess.open(target, FileAccess.WRITE)
			file.store_8(7)
			file.close()
			(job as HeldReadback).gate.post()
		else:
			check(await _wait_published(job), "writer awaiting release")
			root.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
			await process_frame
			check(app._quit_after_save and not auto_accept_quit and app.quit_count == 0
				and app._active_save == job and DirAccess.dir_exists_absolute(job.workspace)
				and job._running(), "close preserves live writer and workspace")
			_release(job)
		check(await Waiter.wait_for_idle(app) and app.results.size() == count + 1
			and app.results.back() == Job.UNCONFIRMED and _clean(job) and auto_accept_quit
			and app.quit_count == 0 and not app._quit_after_save and not app.save_button.disabled
			and FileAccess.get_file_as_bytes(target) == (PackedByteArray([7]) if mode == "after_receipt" else payload),
			mode + " no success, no quit, output retained")
		_dismiss()
		await process_frame

func _run() -> void:
	app = FixtureApp.new()
	var config := "user://save-job-%d.cfg" % Time.get_ticks_usec()
	app.interface_languages.preferences_path = config
	root.add_child(app)
	await process_frame
	folder = app.temp_dir.path_join("save-job-%d" % Time.get_ticks_usec())
	if DirAccess.make_dir_absolute(folder) != OK:
		quit(2)
		return
	await _slow()
	await _held_save(false)
	for mode in ["denied", "lost", "late_failure", "duplicate", "bad_length", "wrong_operation", "lie", "absent", "oversize"]:
		await _reject(mode, PackedByteArray() if mode == "absent" else payload)
	await _png_during_read()
	await _race()
	await _publication_boundaries()
	await _held_save(true)
	app.free()
	check(DirAccess.get_directories_at(folder).is_empty(), "no staging directories left")
	for name in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(folder.path_join(name))
	DirAccess.remove_absolute(folder)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(config))
	print("Background save failures: ", failures)
	quit(0 if failures == 0 else 1)
