extends "res://scripts/desktop_codec_job.gd"

## Save owns the confirmed snapshot until the writer exits. Never kill a
## publisher on overflow, UI rebuild or shutdown. A malformed receipt does
## not prove the destination was untouched.
const MAX_PNG_BYTES := 16000000
const PNG := "save-png"
const BYTES := "save-bytes"
const UNCONFIRMED := "unconfirmed"
const SAVED := "verified"
const EXISTS := "output_exists"

var operation: String
var destination: String
var _source: PackedByteArray

func _init(kind: String, raw: PackedByteArray, path: String, revision: int) -> void:
	operation = kind
	destination = path
	generation = revision
	_source = raw.duplicate()

func byte_count() -> int:
	return _source.size()

func _prepare() -> Dictionary:
	if operation not in [PNG, BYTES] or not destination.is_absolute_path() \
			or _source.size() > (MAX_PNG_BYTES if operation == PNG else CardProfile.CAPACITY_BYTES):
		return _finish(_failure("Invalid save request."))
	_preparation = Thread.new()
	if _preparation.start(_stage.bind(workspace.path_join("snapshot.bin"))) != OK:
		_preparation = null
		return _finish(_failure("Could not prepare the source file."))
	return {}

func _stage(path: String) -> String:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null or not file.store_buffer(_source) or file.get_position() != _source.size():
		return "Could not prepare the source file."
	file.close()
	return ""

func _arguments() -> PackedStringArray:
	return PackedStringArray([operation, "--input", workspace.path_join("snapshot.bin"), "--output", destination])

func _handle_reply(reply: Dictionary, exit_code: int) -> Dictionary:
	var failed := exit_code != 0 and str(reply.get("status")) == "failure"
	if failed and str(reply.get("code")) == EXISTS:
		return _finish({"status": EXISTS})
	if not failed:
		if exit_code != 0 or str(reply.get("status")) != SAVED or str(reply.get("operation")) != operation \
				or typeof(reply.get("output_bytes")) not in [TYPE_INT, TYPE_FLOAT] \
				or reply.output_bytes != _source.size():
			return _finish({"status": UNCONFIRMED})
	stage = Stage.VERIFYING
	_verification = Thread.new()
	if _verification.start(_check_destination.bind(failed)) != OK:
		_verification = null
		return _finish({"status": UNCONFIRMED})
	return {}

func _check_destination(failed: bool) -> Dictionary:
	if failed:
		# A cleanup error may have occurred after the file was published.
		return {"status": UNCONFIRMED if FileAccess.file_exists(destination) else "failure"}
	# Both open and read can stall on a slow volume. Never trust the receipt
	# alone, including for a successful zero-byte publication.
	var file := FileAccess.open(destination, FileAccess.READ)
	if file == null or file.get_length() != _source.size():
		return {"status": UNCONFIRMED}
	var same := file.get_buffer(_source.size()) == _source and file.get_length() == _source.size()
	file.close()
	return {"status": SAVED if same else UNCONFIRMED}

func _finish(result: Dictionary) -> Dictionary:
	if process_id > 0 and result.has("message"):
		result = {"status": UNCONFIRMED}
	return super._finish(result)

func _stop_process() -> void:
	# The sidecar may already have completed its atomic rename/link.
	pass
