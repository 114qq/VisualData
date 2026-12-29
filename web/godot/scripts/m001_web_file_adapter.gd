extends RefCounted

## Browser file lifecycle from #45. Keep the user gesture synchronous, use one
## active request and reject stale completions before copying an ArrayBuffer.
signal selected(purpose: String, name: String, bytes: PackedByteArray)
signal failed(purpose: String, reason: String)

var _host: JavaScriptObject
var _callback: JavaScriptObject
var _serial := 0
var _pending := ""
var _limit := 0

func connect_host(host: JavaScriptObject) -> void:
	_host = host
	_callback = JavaScriptBridge.create_callback(_finish)

func cancel() -> void:
	_pending = ""
	_serial += 1

func pick(purpose: String, limit: int) -> void:
	cancel()
	_pending = purpose
	_limit = limit
	_host.pick(purpose, limit, _serial, _callback)

func _finish(args: Array) -> void:
	if args.size() != 5 or _pending.is_empty() or int(args[0]) != _serial or str(args[1]) != _pending:
		return
	var purpose := _pending
	_pending = ""
	var status := str(args[2])
	if status != "selected" or not JavaScriptBridge.is_js_buffer(args[4]):
		failed.emit(purpose, status)
		return
	var data := JavaScriptBridge.js_buffer_to_packed_byte_array(args[4])
	if data.size() > _limit or (data.is_empty() and purpose == "read"):
		failed.emit(purpose, "invalid")
		return
	selected.emit(purpose, str(args[3]), data)

func download_buffer(data: PackedByteArray, file_name: String, mime_type: String) -> void:
	# Godot rejects an empty download buffer. Empty files are valid M001 inputs.
	if data.is_empty():
		_host.emptyDownload(file_name)
	else:
		JavaScriptBridge.download_buffer(data, file_name, mime_type)
