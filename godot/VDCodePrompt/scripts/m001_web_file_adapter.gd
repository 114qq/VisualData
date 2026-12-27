extends Node

# Browser-only file picker and download adapter. File bytes stay in memory;
# no browser file path is exposed to the GDScript application.
signal file_selected(purpose: String, file_name: String, bytes: PackedByteArray)
signal file_failed(purpose: String, reason: String)
signal file_cancelled(purpose: String)

var _window: JavaScriptObject
var _callback_ref: JavaScriptObject
var _request_callback_ref: JavaScriptObject
var _save_smoke_callback_ref: JavaScriptObject
var _pending_purpose := ""
var _pending_request := ""
var _request_number := 0
var _pending_max_bytes := 0
const MAX_BROWSER_FILE_BYTES := 16000000

func _ready() -> void:
	if not OS.has_feature("web"):
		return
	_window = JavaScriptBridge.get_interface("window")
	_callback_ref = JavaScriptBridge.create_callback(_on_browser_file_result)
	_request_callback_ref = JavaScriptBridge.create_callback(_on_browser_pick_request)
	_window.__vdcodeFileCallback = _callback_ref
	# Host-page entry point; only the two supported file purposes are accepted.
	_window.__vdcodeRequestFile = _request_callback_ref
	_window.__vdcodeFileAdapterStatus = "ready"
	_window.__vdcodeFileAdapterBytes = 0
	_window.__vdcodeFileAdapterPurpose = ""
	_window.__vdcodeWebDecodeStatus = "idle"
	_window.__vdcodeWebDecodedBytes = 0
	_window.__vdcodeLastDownloadStatus = "idle"
	_window.__vdcodeLastDownloadBytes = 0
	JavaScriptBridge.eval("""
window.__vdcodeOpenFile = function(purpose, accept, maxBytes, request) {
	const input = document.createElement("input");
	input.type = "file";
	input.accept = accept;
	input.style.position = "fixed";
	input.style.left = "-10000px";
	input.style.top = "0";
	let completed = false;
	const finish = function(state, fileName, reason, buffer) {
		if (completed) return;
		completed = true;
		try {
			if (typeof window.__vdcodeFileCallback === "function") {
				window.__vdcodeFileCallback(state, purpose, fileName || "", reason || "", buffer || null, request);
			}
		} finally {
			input.remove();
		}
	};
	input.addEventListener("change", function() {
		const file = input.files && input.files.length ? input.files[0] : null;
		if (!file) {
			finish("cancelled", "", "", null);
			return;
		}
		if (file.size > maxBytes) {
			finish("failed", file.name, "Selected file is empty or exceeds the size limit.", null);
			return;
		}
		const reader = new FileReader();
		reader.onload = function() {
			finish("selected", file.name, "", reader.result);
		};
		reader.onerror = function() {
			finish("failed", file.name, "The browser could not read the selected file.", null);
		};
		reader.readAsArrayBuffer(file);
	}, { once: true });
	input.addEventListener("cancel", function() {
		finish("cancelled", "", "", null);
	}, { once: true });
	document.body.appendChild(input);
	input.click();
};
window.__vdcodeDownloadEmpty = function(fileName, mimeType) {
	const blob = new Blob([], { type: mimeType || "application/octet-stream" });
	const url = URL.createObjectURL(blob);
	const anchor = document.createElement("a");
	anchor.href = url;
	anchor.download = fileName;
	anchor.style.display = "none";
	document.body.appendChild(anchor);
	anchor.click();
	anchor.remove();
	window.setTimeout(function() { URL.revokeObjectURL(url); }, 1000);
};
""", true)

func install_smoke_hooks(save_callback: Callable) -> void:
	if not OS.has_feature("web") or not OS.has_feature("native-m001-smoke") or _window == null:
		return
	_save_smoke_callback_ref = JavaScriptBridge.create_callback(save_callback)
	_window.__vdcodeRequestSaveForSmoke = _save_smoke_callback_ref

func set_smoke_save_position(position: Vector2) -> void:
	if OS.has_feature("native-m001-smoke") and _window != null:
		_window.__vdcodeSmokeSaveX = position.x
		_window.__vdcodeSmokeSaveY = position.y

func set_smoke_inspector_zoom(zoom: float) -> void:
	if OS.has_feature("native-m001-smoke") and _window != null:
		_window.__vdcodeSmokeInspectorZoom = zoom

func set_smoke_read_state(view: Control, save_disabled: bool, text_empty: bool) -> void:
	if OS.has_feature("native-m001-smoke") and _window != null:
		_window.__vdcodeSmokeReadState = JSON.stringify({
			"visible": view.is_visible_in_tree(),
			"grid": view.grid,
			"overlay": view.grid_toggle.button_pressed,
			"save_disabled": save_disabled,
			"text_empty": text_empty,
		})

func set_decode_status(status: String, byte_count: int) -> void:
	if _window == null:
		return
	_window.__vdcodeWebDecodeStatus = status
	_window.__vdcodeWebDecodedBytes = byte_count

func pick_file(purpose: String, accept: String, max_bytes: int) -> bool:
	if not OS.has_feature("web") or _window == null or purpose.is_empty() or max_bytes <= 0:
		return false
	if not _pending_request.is_empty():
		return false
	_request_number += 1
	_pending_request = "%d:%d" % [get_instance_id(), _request_number]
	_pending_purpose = purpose
	_pending_max_bytes = max_bytes
	# This call must remain synchronous with the button press so the browser
	# considers input.click() to be part of the user's activation.
	_window.__vdcodeOpenFile(purpose, accept, max_bytes, _pending_request)
	return true

func download_buffer(bytes: PackedByteArray, file_name: String, mime_type: String) -> bool:
	if not OS.has_feature("web") or file_name.is_empty() or _window == null:
		return false
	# Call from a button press; browsers may block downloads without user activation.
	# JavaScriptBridge.download_buffer rejects empty buffers, so use a zero-byte Blob.
	if bytes.is_empty():
		_window.__vdcodeDownloadEmpty(file_name, mime_type)
	else:
		JavaScriptBridge.download_buffer(bytes, file_name, mime_type)
	_window.__vdcodeLastDownloadStatus = "called"
	_window.__vdcodeLastDownloadBytes = bytes.size()
	return true

func _on_browser_pick_request(args: Array) -> void:
	if args.is_empty():
		return
	match str(args[0]):
		"import_text":
			pick_file("import_text", ".txt,text/plain", MAX_BROWSER_FILE_BYTES)
		"decode_image":
			pick_file("decode_image", ".png,.jpg,.jpeg,.bmp,image/png,image/jpeg,image/bmp", MAX_BROWSER_FILE_BYTES)

func _on_browser_file_result(args: Array) -> void:
	if args.size() < 6 or _pending_request.is_empty():
		return
	var state := str(args[0])
	var purpose := str(args[1])
	var file_name := str(args[2])
	var reason := str(args[3])
	if str(args[5]) != _pending_request or purpose != _pending_purpose:
		return
	var max_bytes := _pending_max_bytes
	_pending_request = ""
	_pending_purpose = ""
	_pending_max_bytes = 0
	match state:
		"cancelled":
			_window.__vdcodeFileAdapterStatus = "cancelled"
			_window.__vdcodeFileAdapterPurpose = purpose
			_window.__vdcodeFileAdapterBytes = 0
			file_cancelled.emit(purpose)
		"failed":
			_window.__vdcodeFileAdapterStatus = "failed"
			_window.__vdcodeFileAdapterPurpose = purpose
			_window.__vdcodeFileAdapterBytes = 0
			file_failed.emit(purpose, reason if not reason.is_empty() else "Selected file could not be read.")
		"selected":
			if args[4] == null or not JavaScriptBridge.is_js_buffer(args[4]):
				file_failed.emit(purpose, "Browser returned an invalid file buffer.")
				return
			var bytes := JavaScriptBridge.js_buffer_to_packed_byte_array(args[4])
			if bytes.size() > max_bytes or (bytes.is_empty() and purpose != "import_text"):
				_window.__vdcodeFileAdapterStatus = "failed"
				_window.__vdcodeFileAdapterPurpose = purpose
				_window.__vdcodeFileAdapterBytes = 0
				file_failed.emit(purpose, "Selected file is empty or exceeds the size limit.")
				return
			_window.__vdcodeFileAdapterStatus = "selected"
			_window.__vdcodeFileAdapterPurpose = purpose
			_window.__vdcodeFileAdapterBytes = bytes.size()
			file_selected.emit(purpose, file_name, bytes)
		_:
			_window.__vdcodeFileAdapterStatus = "failed"
			_window.__vdcodeFileAdapterPurpose = purpose
			_window.__vdcodeFileAdapterBytes = 0
			file_failed.emit(purpose, "Browser file selection failed.")

func _exit_tree() -> void:
	if OS.has_feature("web") and _window != null:
		_window.__vdcodeFileCallback = null
		_window.__vdcodeRequestFile = null
		_window.__vdcodeOpenFile = null
		_window.__vdcodeDownloadEmpty = null
		_window.__vdcodeRequestSaveForSmoke = null
		if OS.has_feature("native-m001-smoke"):
			_window.__vdcodeSmokeSaveX = null
			_window.__vdcodeSmokeSaveY = null
			_window.__vdcodeSmokeInspectorZoom = null
			_window.__vdcodeSmokeReadState = null
