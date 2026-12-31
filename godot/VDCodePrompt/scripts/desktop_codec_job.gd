extends RefCounted

## A job owns a private workspace and exactly one direct child process.
## The main thread polls the pipes. Worker threads never access the scene tree.
const CardProfile = preload("res://scripts/desktop_card_profile.gd")
const MAX_REPLY_BYTES := 16384
enum Stage { PREPARING, RUNNING, VERIFYING }

var generation: int
var workspace := ""
var process_id := -1
var stage := Stage.PREPARING
var _command: Dictionary
var _preparation: Thread
var _launcher: Thread
var _verification: Thread
var _pipes: Dictionary = {}
var _stdout := PackedByteArray()
var _stderr := PackedByteArray()
var _cancelled := false
var _overflow := false
var _reaped_on_kill := false

func start(command: Dictionary) -> Dictionary:
	if not command.has("executable"):
		return command
	_command = command
	var reservation := FileAccess.create_temp(FileAccess.WRITE, "vdcode-job", "tmp")
	if reservation == null:
		return _failure("Could not create a temporary workspace.")
	var directory := reservation.get_path_absolute() + ".job"
	if DirAccess.make_dir_absolute(directory) != OK:
		return _failure("Could not create a temporary workspace.")
	workspace = directory
	return _prepare()

func _prepare() -> Dictionary:
	return _launch()

func _arguments() -> PackedStringArray:
	return PackedStringArray()

func _handle_reply(_result: Dictionary, _exit_code: int) -> Dictionary:
	return _finish(_failure("Invalid codec response."))

func cancel() -> void:
	_cancelled = true
	_stop_process()

func _stop_process() -> void:
	if _running() and OS.kill(process_id) == OK:
		# Godot 4.6.3 OS_Unix::kill waits for this child. Querying the PID
		# again calls waitpid on a reaped child and reports ECHILD.
		_reaped_on_kill = OS.get_name() == "Linux"

func _running() -> bool:
	return not _reaped_on_kill and not _pipes.is_empty() and process_id > 0 and OS.is_process_running(process_id)

func close() -> void:
	if _launcher != null:
		_collect_launch()
	cancel()
	if _preparation != null:
		_preparation.wait_to_finish()
		_preparation = null
	if _verification != null:
		_verification.wait_to_finish()
		_verification = null
	# Shutdown only. Normal cancellation is reaped by poll without blocking.
	var deadline := Time.get_ticks_msec() + 2000
	while _running():
		if Time.get_ticks_msec() >= deadline:
			push_warning("Codec still running at shutdown. Workspace retained.")
			return
		OS.delay_msec(5)
	_finish({"status": "cancelled"})

func poll() -> Dictionary:
	if _preparation != null:
		if _preparation.is_alive():
			return {}
		var message: String = _preparation.wait_to_finish()
		_preparation = null
		if _cancelled:
			return _finish({"status": "cancelled"})
		if not message.is_empty():
			return _finish(_failure(message))
		return _launch()

	if _verification != null:
		if _verification.is_alive():
			return {}
		var verified: Variant = _verification.wait_to_finish()
		_verification = null
		if not verified is Dictionary or verified.is_empty():
			return _finish(_failure("Invalid codec response."))
		return _finish({"status": "cancelled"} if _cancelled else verified)

	if _launcher != null:
		if _launcher.is_alive():
			return {}
		_collect_launch()
		if _pipes.is_empty():
			return _finish(_failure("Could not start the local VDCode codec."))
		if _cancelled:
			_stop_process()

	_drain_pipes()
	if _running():
		if _overflow:
			_stop_process()
		return {}
	_drain_pipes()
	if _cancelled:
		return _finish({"status": "cancelled"})
	if _overflow:
		return _finish(_failure("Codec response exceeded the size limit."))

	var exit_code := OS.get_process_exit_code(process_id)
	_pipes.clear()
	var json := JSON.new()
	var reply := _stdout if exit_code == 0 else _stderr
	if json.parse(reply.get_string_from_utf8()) != OK or not json.data is Dictionary:
		return _finish(_failure("Invalid codec response."))
	# Use a local message. Import diagnostics may contain installation paths.
	if exit_code != 0 and str(json.data.get("status")) == "failure" \
			and str(json.data.get("code")) == "codec_unavailable":
		return _finish(_failure("VDCode could not load its image libraries. Extract the full package again or reinstall VDCode."))
	return _handle_reply(json.data, exit_code)

func _launch() -> Dictionary:
	stage = Stage.RUNNING
	var arguments: PackedStringArray = _command["arguments"].duplicate()
	arguments.append_array(_arguments())
	# Non-blocking pipes only cover I/O. Windows process creation can itself
	# stall under load, so collect the handles on the main thread once ready.
	_launcher = Thread.new()
	if _launcher.start(_open_pipes.bind(_command["executable"], arguments)) != OK:
		_launcher = null
		return _finish(_failure("Could not start the local VDCode codec."))
	return {}

func _open_pipes(executable: String, arguments: PackedStringArray) -> Dictionary:
	return OS.execute_with_pipe(executable, arguments, false)

func _collect_launch() -> void:
	_pipes = _launcher.wait_to_finish()
	_launcher = null
	process_id = _pipes.get("pid", -1)

func _drain_pipes() -> void:
	for channel in ["stdio", "stderr"]:
		var pipe: FileAccess = _pipes[channel]
		var buffer := _stdout if channel == "stdio" else _stderr
		# Probe one byte beyond the cap even if a complete JSON prefix fits.
		# A large response must never be silently truncated into a success.
		for _i in 3:
			var chunk := pipe.get_buffer(8192)
			if buffer.size() + chunk.size() > MAX_REPLY_BYTES:
				_overflow = true
				break
			buffer.append_array(chunk)
			if chunk.size() < 8192:
				break
		if channel == "stdio":
			_stdout = buffer
		else:
			_stderr = buffer

func _finish(result: Dictionary) -> Dictionary:
	_pipes.clear()
	if not workspace.is_empty():
		_remove_workspace(workspace)
	return result

static func _remove_workspace(path: String) -> void:
	# Only called for the job directory we created. A killed writer may leave a
	# staging directory inside it. Remove entries without following links.
	var directory := DirAccess.open(path)
	if directory == null:
		return
	directory.include_hidden = true
	for file in directory.get_files():
		directory.remove(file)
	for child in directory.get_directories():
		if directory.is_link(child):
			directory.remove(child)
		else:
			_remove_workspace(path.path_join(child))
	DirAccess.remove_absolute(path)

static func _failure(message: String) -> Dictionary:
	return {"status": "failure", "message": message}
