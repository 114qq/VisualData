extends RefCounted

const MAX_CLIPBOARD_PNG_BYTES := 16000000
const MAX_REPLY_BYTES := 16384

var generation: int
var workspace := ""
var process_id := -1
var _path: String
var _image: Image
var _command: Dictionary
var _preparation: Thread
var _pipes: Dictionary = {}
var _stdout := PackedByteArray()
var _stderr := PackedByteArray()
var _cancelled := false

func _init(request_generation: int, path: String, image: Image) -> void:
	generation = request_generation
	_path = path
	_image = image

func start(command: Dictionary) -> Dictionary:
	if not command.has("executable"):
		return command
	_command = command
	var reservation := FileAccess.create_temp(FileAccess.WRITE, "vdcode-decode", "tmp")
	if reservation == null:
		return _failure("Could not create a temporary file for decoding.")
	var directory := reservation.get_path_absolute() + ".job"
	if DirAccess.make_dir_absolute(directory) != OK:
		return _failure("Could not create a temporary file for decoding.")
	workspace = directory
	if _image == null:
		return _launch(_path)

	_preparation = Thread.new()
	var error := _preparation.start(_stage_image.bind(_image, workspace.path_join("clipboard.png")))
	_image = null
	if error != OK:
		_preparation = null
		return _finish(_failure("Could not prepare the screenshot. Crop around the complete card and try again."))
	return {}

func cancel() -> void:
	_cancelled = true
	if process_id > 0 and OS.is_process_running(process_id):
		OS.kill(process_id)

func close() -> void:
	cancel()
	if _preparation != null:
		_preparation.wait_to_finish()
		_preparation = null
	# A termination signal may need a moment to release the subprocess's files.
	var deadline := Time.get_ticks_msec() + 200
	while process_id > 0 and OS.is_process_running(process_id) and Time.get_ticks_msec() < deadline:
		OS.delay_msec(5)
	if process_id <= 0 or not OS.is_process_running(process_id):
		_finish({"status": "cancelled"})
	else:
		push_warning("Could not stop the VDCode decode process during shutdown.")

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
		return _launch(workspace.path_join("clipboard.png"))

	_drain_pipes()
	if OS.is_process_running(process_id):
		return {}
	_drain_pipes()
	if _cancelled:
		return _finish({"status": "cancelled"})

	var exit_code := OS.get_process_exit_code(process_id)
	var json := JSON.new()
	var reply := _stdout if exit_code == 0 else _stderr
	if json.parse(reply.get_string_from_utf8()) != OK or not json.data is Dictionary:
		return _finish(_failure("Could not verify this VDCode image. Try the original VDCode PNG."))
	var result: Dictionary = json.data
	if exit_code != 0 or result.get("status") != "verified":
		return _finish({"status": "failure", "reason": str(result.get("reason", ""))})
	return _finish(_read_payload(result))

func _launch(path: String) -> Dictionary:
	var arguments: PackedStringArray = _command["arguments"].duplicate()
	arguments.append_array(["decode", "--image", path, "--output", workspace.path_join("decoded.bin")])
	_pipes = OS.execute_with_pipe(_command["executable"], arguments, false)
	if _pipes.is_empty():
		return _finish(_failure("Could not start the local VDCode codec."))
	process_id = _pipes["pid"]
	return {}

func _drain_pipes() -> void:
	for channel in ["stdio", "stderr"]:
		var pipe: FileAccess = _pipes[channel]
		var chunk := pipe.get_buffer(8192)
		var buffer := _stdout if channel == "stdio" else _stderr
		var remaining := MAX_REPLY_BYTES - buffer.size()
		if remaining > 0:
			buffer.append_array(chunk.slice(0, remaining))
		if channel == "stdio":
			_stdout = buffer
		else:
			_stderr = buffer

func _read_payload(result: Dictionary) -> Dictionary:
	var file := FileAccess.open(workspace.path_join("decoded.bin"), FileAccess.READ)
	if file == null or file.get_length() != int(result.get("output_bytes", -1)):
		return _failure("Could not read bridge output.")
	var bytes := file.get_buffer(file.get_length())
	file.close()
	var hash := HashingContext.new()
	hash.start(HashingContext.HASH_SHA256)
	if not bytes.is_empty():
		hash.update(bytes)
	if bytes.size() != int(result["output_bytes"]) or hash.finish().hex_encode() != result.get("output_sha256", ""):
		return _failure("Could not read bridge output.")
	return {"status": "verified", "bytes": bytes, "sha256": result["output_sha256"]}

func _finish(result: Dictionary) -> Dictionary:
	_pipes.clear()
	if not workspace.is_empty():
		_remove_workspace(workspace)
	return result

static func _stage_image(image: Image, path: String) -> String:
	# This thread works on its own clipboard image and files. It never touches UI nodes.
	var png := image.save_png_to_buffer()
	if png.is_empty() or png.size() > MAX_CLIPBOARD_PNG_BYTES:
		return "Could not prepare the screenshot. Crop around the complete card and try again."
	var output := FileAccess.open(path, FileAccess.WRITE)
	if output == null:
		return "Could not create a temporary file for the screenshot."
	var written := output.store_buffer(png)
	output.close()
	return "" if written else "Could not write a temporary file for the screenshot."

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
