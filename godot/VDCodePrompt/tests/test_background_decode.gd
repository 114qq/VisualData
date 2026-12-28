extends SceneTree

const DecodeTestWaiter = preload("res://tests/decode_test_waiter.gd")

class DelayedLaunch extends "res://scripts/desktop_decode_job.gd":
	func _open_pipes(executable: String, arguments: PackedStringArray) -> Dictionary:
		OS.delay_msec(1200)
		return super._open_pipes(executable, arguments)

class FixtureApp extends "res://scripts/main_redesign.gd":
	func _bridge_command(arguments: PackedStringArray) -> Dictionary:
		if not arguments.is_empty():
			return super._bridge_command(arguments)
		return {
			"executable": _python_executable(),
			"arguments": PackedStringArray([ProjectSettings.globalize_path("res://tests/slow_decode_fixture.py")]),
		}

var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(condition: bool, message: String) -> void:
	print("PASS: " if condition else "FAIL: ", message)
	if not condition:
		failures += 1

func _wait_for_start(workspace: String) -> bool:
	var deadline := Time.get_ticks_msec() + 10000
	while not FileAccess.file_exists(workspace.path_join("started")) and Time.get_ticks_msec() < deadline:
		await process_frame
	return FileAccess.file_exists(workspace.path_join("started"))

func _run() -> void:
	Engine.max_fps = 60
	var app := FixtureApp.new()
	root.add_child(app)
	await process_frame
	app.prompt_edit.text = "Synthetic draft"
	app._set_page("decode")
	await _check_launch_cancellation(app)
	var started := Time.get_ticks_msec()
	root.files_dropped.emit(PackedStringArray(["slow.png"]))
	var handler_msec := Time.get_ticks_msec() - started
	if app._active_decode == null:
		_check(false, "slow fixture starts a background process")
		quit(1)
		return
	_check(app.save_button.disabled and not app.has_decoded_payload, "pending decode disables Save")
	var first_workspace := app._active_decode.workspace
	var frames := 0
	var previous := started
	var max_gap := 0
	while app.is_processing() and Time.get_ticks_msec() - started < 10000:
		await process_frame
		var now := Time.get_ticks_msec()
		max_gap = maxi(max_gap, now - previous)
		previous = now
		frames += 1
		if frames == 6:
			app._toggle_visual_style()
			_check(app.save_button.disabled and app.decode_status.text == app.tr("Decoding image…"),
				"layout can switch while a decode is pending")
			app._set_page("create")
	print("slow fixture handler_ms=", handler_msec, " frames=", frames, " max_frame_gap_ms=", max_gap)
	_check(not app.is_processing() and handler_msec < 1000 and frames > 60 and max_gap < 1000,
		"three-second codec work leaves the event loop running")
	app._set_page("decode")
	_check(app.decoded_preview.text == "slow\n" and app.decoded_bytes == "slow\r\n".to_utf8_buffer()
		and not app.save_button.disabled, "completion on another page is shown when returning to Read")
	_check(not DirAccess.dir_exists_absolute(first_workspace), "successful job directory was removed")
	app._set_page("create")
	_check(app.prompt_edit.text == "Synthetic draft", "switching views retained the editor draft")

	root.files_dropped.emit(PackedStringArray(["slow.png"]))
	var previous_job := app._active_decode
	_check(await _wait_for_start(previous_job.workspace), "first process started before replacement")
	root.files_dropped.emit(PackedStringArray(["latest.png"]))
	_check(await DecodeTestWaiter.wait_for_idle(app), "latest decode completed")
	_check(app.decoded_bytes == "latest\r\n".to_utf8_buffer() and not app.save_button.disabled,
		"new selection wins after an earlier selection")
	_check(DecodeTestWaiter.process_has_exited(previous_job.process_id)
		and not DirAccess.dir_exists_absolute(previous_job.workspace),
		"superseded process and partial stage were removed")

	root.files_dropped.emit(PackedStringArray(["invalid.png"]))
	var invalid_workspace := app._active_decode.workspace
	_check(await DecodeTestWaiter.wait_for_idle(app), "failed decode finished")
	_check(app.save_button.disabled and app.decoded_preview.text.is_empty()
		and not DirAccess.dir_exists_absolute(invalid_workspace), "failure clears the result and temporary files")
	for child in app.get_children():
		if child is AcceptDialog:
			child.hide()

	root.files_dropped.emit(PackedStringArray(["bad-digest.png"]))
	_check(await DecodeTestWaiter.wait_for_idle(app), "wrong digest response finished")
	_check(app.save_button.disabled and app.decoded_bytes.is_empty(), "wrong-digest output cannot be saved")
	for child in app.get_children():
		if child is AcceptDialog:
			child.hide()

	root.files_dropped.emit(PackedStringArray(["closing.png"]))
	var closing_job := app._active_decode
	_check(await _wait_for_start(closing_job.workspace), "exit fixture was running")
	var close_started := Time.get_ticks_msec()
	app.queue_free()
	await process_frame
	await process_frame
	var close_msec := Time.get_ticks_msec() - close_started
	print("close fixture elapsed_ms=", close_msec)
	_check(close_msec < 1000 and DecodeTestWaiter.process_has_exited(closing_job.process_id)
		and not DirAccess.dir_exists_absolute(closing_job.workspace), "closing stops the active process and removes its workspace")
	print("Background decode failures: ", failures)
	quit(0 if failures == 0 else 1)

func _check_launch_cancellation(app: FixtureApp) -> void:
	var job := DelayedLaunch.new(1, "closing.png", null)
	var started := Time.get_ticks_msec()
	var result := job.start(app._bridge_command(PackedStringArray()))
	var submitted := Time.get_ticks_msec() - started
	job.cancel()
	var frames := 0
	while result.is_empty() and Time.get_ticks_msec() - started < 10000:
		await process_frame
		frames += 1
		result = job.poll()
	print("delayed launch handler_ms=", submitted, " frames=", frames)
	_check(submitted < 1000 and frames > 10, "a 1200 ms process launch runs off the UI thread")
	_check(result.get("status") == "cancelled" and job.process_id > 0
		and DecodeTestWaiter.process_has_exited(job.process_id) and not DirAccess.dir_exists_absolute(job.workspace),
		"cancelling during startup reaps the new process and its workspace")
	if result.is_empty():
		job.close()

	var closing := DelayedLaunch.new(2, "closing.png", null)
	closing.start(app._bridge_command(PackedStringArray()))
	closing.close()
	_check(closing.process_id > 0 and DecodeTestWaiter.process_has_exited(closing.process_id)
		and not DirAccess.dir_exists_absolute(closing.workspace),
		"closing during startup joins the launcher and removes the subprocess")
