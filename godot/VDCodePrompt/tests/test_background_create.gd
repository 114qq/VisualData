extends SceneTree

const Job = preload("res://scripts/desktop_create_job.gd")
const Waiter = preload("res://tests/decode_test_waiter.gd")

class SlowPreparation extends Job:
	func _stage_source(raw: PackedByteArray, path: String) -> String:
		OS.delay_msec(300)
		return super._stage_source(raw, path)

class SlowLaunch extends Job:
	func _open_pipes(executable: String, arguments: PackedStringArray) -> Dictionary:
		OS.delay_msec(500)
		return super._open_pipes(executable, arguments)

class HeldVerification extends Job:
	var gate := Semaphore.new()

	func _verify(raw: PackedByteArray, path: String, result: Dictionary) -> Dictionary:
		var verified := super._verify(raw, path, result)
		gate.wait()
		return verified

class FixtureApp extends "res://scripts/main_redesign.gd":
	var scenario := "sample"
	var delay := ""
	var previews: Array[PackedByteArray] = []

	func _bridge_command(arguments: PackedStringArray) -> Dictionary:
		if not arguments.is_empty():
			return super._bridge_command(arguments)
		return {
			"executable": _python_executable(),
			"arguments": PackedStringArray([ProjectSettings.globalize_path("res://tests/create_job_fixture.py"), scenario]),
		}

	func _make_create_job(request_id: int, raw: PackedByteArray) -> CreateJob:
		match delay:
			"prepare":
				return SlowPreparation.new(request_id, raw)
			"launch":
				return SlowLaunch.new(request_id, raw)
			"verify":
				return HeldVerification.new(request_id, raw)
		return super._make_create_job(request_id, raw)

	func _show_card_preview(raw: PackedByteArray, png: PackedByteArray, image: Image) -> void:
		previews.append(raw)
		super._show_card_preview(raw, png, image)

var failures := 0
var app: FixtureApp
var sample := PackedByteArray([0, 255, 128, 13, 10, 65, 0])

func _initialize() -> void:
	call_deferred("_run")

func _check(ok: bool, label: String) -> void:
	print("PASS: " if ok else "FAIL: ", label)
	if not ok:
		failures += 1

func _until(condition: Callable, timeout_ms := 12000) -> bool:
	var deadline := Time.get_ticks_msec() + timeout_ms
	while not condition.call() and Time.get_ticks_msec() < deadline:
		await process_frame
	return condition.call()

func _clean(job: Job) -> bool:
	return not DirAccess.dir_exists_absolute(job.workspace) and (job.process_id <= 0 or not OS.is_process_running(job.process_id))

func _dismiss() -> void:
	for child in app.get_children():
		if child is AcceptDialog:
			child.hide()
			child.queue_free()
	app.previews.clear()

func _start(scenario: String, raw: PackedByteArray, delay := "") -> Job:
	app.scenario = scenario
	app.delay = delay
	app._accept_source(raw, "fixture.bin", true)
	app.generate_button.pressed.emit()
	return app._active_create

func _slow_success() -> void:
	var start := Time.get_ticks_msec()
	var job := _start("slow", sample)
	var submitted := Time.get_ticks_msec() - start
	var previous := start
	var frames := 0
	var max_gap := 0
	var phases := {}
	app._on_generate_pressed()
	_check(app._active_create == job and app._create_jobs.size() == 1, "duplicate Create ignored")
	_check(app.cancel_button.visible and app.generate_button.disabled and app._source_buttons[1].disabled,
		"cancel available and source controls locked")
	while app.is_processing() and Time.get_ticks_msec() - start < 20000:
		phases[job.stage] = true
		await process_frame
		var now := Time.get_ticks_msec()
		max_gap = maxi(max_gap, now - previous)
		previous = now
		frames += 1
		if frames == 5:
			for index in app.language_selector.item_count:
				if app.language_selector.get_item_metadata(index) == "zh_CN":
					app._select_interface_language(index)
					break
			_check(app._active_create == job and app._create_generation == job.generation
				and job.source == sample and app.cancel_button.visible and app.cancel_button.text == "取消",
				"language rebuild retains job, snapshot, token and translated Cancel")
			app._toggle_visual_style()
			_check(app._active_create == job and app.generate_button.disabled, "density switch retains running job")
	print("slow create elapsed_ms=", Time.get_ticks_msec() - start, " handler_ms=", submitted,
		" frames=", frames, " max_gap_ms=", max_gap)
	_check(not app.is_processing() and submitted < 500 and frames > 60 and max_gap < 700,
		"two-second fixture does not block frame processing")
	_check(phases.size() == 3, "observed prepare, encode/read-back and digest verification")
	_check(app.previews.size() == 1 and app.previews[0] == sample and not app.generate_button.disabled and _clean(job),
		"verified binary preview published once and workspace removed")
	_dismiss()
	app._toggle_visual_style()
	await process_frame

func _cancel_during(phase: String) -> void:
	var job := _start("running", sample, phase)
	if phase == "launch":
		_check(await _until(func(): return job._launcher != null), "reached delayed process launch")
	if phase == "active" or phase == "page":
		_check(await _until(func(): return FileAccess.file_exists(job.workspace.path_join("started"))),
			phase + " reached live process with partial file")
	var start := Time.get_ticks_msec()
	if phase == "page":
		app._set_page("decode")
	else:
		app.cancel_button.pressed.emit()
	var handler := Time.get_ticks_msec() - start
	_check(app._active_create == null and app._create_generation != job.generation,
		phase + " cancellation revokes publication immediately")
	_check(await Waiter.wait_for_idle(app, 5000), phase + " cancellation finishes")
	print(phase, " cancel_handler_ms=", handler, " cancel_to_exit_and_cleanup_ms=", Time.get_ticks_msec() - start)
	_check(handler < 250 and app.previews.is_empty() and _clean(job), phase + " no preview, process or workspace")
	if phase == "prepare":
		_check(job.process_id < 0, "cancelled preparation never launches")
	else:
		_check(job.process_id > 0, phase + " collected PID before cleanup")
	if phase == "page":
		_check(app.current_page == "decode" and app.save_button.disabled, "Read cannot save cancelled Create")
		app._set_page("create")
	_check(not app.generate_button.disabled and not app.cancel_button.visible, phase + " controls restored")

func _late_result() -> void:
	var older := _start("sample", sample, "verify") as HeldVerification
	var ready := await _until(func(): return older.stage == Job.Stage.VERIFYING)
	_check(ready, "A reached verification barrier")
	app._cancel_create()
	var newer := _start("real", PackedByteArray())
	var published := await _until(func(): return app._active_create == null)
	_check(published and app.previews.size() == 1 and app.previews[0].is_empty() and _clean(newer),
		"B publishes the verified empty payload while A is pending")
	var preview := app.get_child(-1) as AcceptDialog
	older.gate.post()
	_check(await Waiter.wait_for_idle(app) and _clean(older), "late A process and workspace reaped")
	_check(app.previews.size() == 1 and app.previews[0].is_empty() and preview != null
		and app.get_child(-1) == preview and preview.visible, "late A cannot replace B or expose another Save")
	_dismiss()
	await process_frame

func _reject(scenario: String) -> void:
	var raw := PackedByteArray([7, 6, 5, 4, 3, 2, 1]) if scenario == "wrong" else sample
	var job := _start(scenario, raw)
	_check(await Waiter.wait_for_idle(app, 10000), scenario + " completed")
	var dialog := app.get_child(-1) as AcceptDialog
	_check(app.previews.is_empty() and dialog != null and dialog.title == app.tr("Generation failed")
		and _clean(job) and not app.generate_button.disabled, scenario + " blocked, cleaned, retry available")
	if scenario in ["stdout", "stderr"]:
		_check(job._overflow and job._stdout.size() <= Job.MAX_REPLY_BYTES and job._stderr.size() <= Job.MAX_REPLY_BYTES,
			scenario + " oversize detected without accepting a truncated reply")
	_dismiss()
	await process_frame

func _run() -> void:
	root.size = Vector2i(640, 480)
	app = FixtureApp.new()
	var preferences := "user://create-job-%d.cfg" % Time.get_ticks_usec()
	app.interface_languages.preferences_path = preferences
	root.add_child(app)
	await process_frame
	await _slow_success()
	for phase in ["prepare", "launch", "active", "page"]:
		await _cancel_during(phase)
	await _late_result()
	for scenario in ["wrong", "failure", "nonzero", "signature", "dimensions", "truncated", "large", "bad_length", "stdout", "stderr"]:
		await _reject(scenario)
	var closing := _start("running", sample)
	_check(await _until(func(): return FileAccess.file_exists(closing.workspace.path_join("started"))),
		"shutdown fixture active")
	var start := Time.get_ticks_msec()
	app.free()
	print("shutdown_ms=", Time.get_ticks_msec() - start)
	_check(_clean(closing), "shutdown stops active Create and removes its files")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(preferences))
	print("Background create failures: ", failures)
	quit(0 if failures == 0 else 1)
