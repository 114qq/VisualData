extends RefCounted

## One read-only comparison per window. The worker owns the snapshot and never
## touches the UI. A new decode invalidates the result even for identical bytes.
var generation: int
var filename: String
var _worker := Thread.new()

func start(path: String, payload: PackedByteArray, revision: int) -> Error:
	generation = revision
	filename = path.get_file()
	return _worker.start(_compare.bind(path, payload.duplicate()))

func poll() -> Dictionary:
	if _worker.is_alive():
		return {}
	var result = _worker.wait_to_finish()
	return result if result is Dictionary else {"status": "error"}

func close() -> void:
	if _worker.is_started():
		_worker.wait_to_finish()

func _compare(path: String, expected: PackedByteArray) -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return {"status": "error"}
	var length := file.get_length()
	if length < 0 or file.get_error() != OK:
		return {"status": "error"}
	if length != expected.size():
		return {"status": "length", "length": length}
	# Read at most one extra byte, including for an empty payload. Detect a
	# short read or a growing file instead of reporting a match on a prefix.
	var actual := file.get_buffer(expected.size() + 1)
	if file.get_error() not in [OK, ERR_FILE_EOF] or actual.size() != expected.size() or file.get_length() != length:
		return {"status": "error"}
	for i in expected.size():
		if expected[i] != actual[i]:
			return {"status": "difference", "byte": i + 1}
	return {"status": "match"}
