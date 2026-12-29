extends "res://scripts/main_redesign.gd"

## The browser owns text input, accessibility, file gestures and layout. Godot
## owns the original byte buffers, verification and the interactive inspector.
const Native = preload("res://scripts/m001_native_backend.gd")
const BrowserFiles = preload("res://scripts/m001_web_file_adapter.gd")
var files := BrowserFiles.new()
var host: JavaScriptObject
var _callback: JavaScriptObject
var _source := PackedByteArray()
var _has_file := false
var _png := PackedByteArray()

func _ready() -> void:
	set_process(false)
	set_process_input(false)
	read_inspector = ReadInspector.new()
	add_child(read_inspector)
	read_inspector.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_style_read_inspector()
	# Accessible, localized controls outside the canvas work with mobile IMEs.
	read_inspector.toolbar.hide()
	read_inspector.summary.get_parent().hide()
	read_inspector.pixel_readout.hide()
	read_inspector.frame.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SIDEBAR, Color.TRANSPARENT, 0, 2))
	if not OS.has_feature("web"):
		return
	host = JavaScriptBridge.get_interface("VisualData")
	files.connect_host(host)
	files.selected.connect(_selected)
	files.failed.connect(_failed)
	_callback = JavaScriptBridge.create_callback(_action_from_page)
	host.ready(_callback, MAX_PAYLOAD_BYTES)

func _reset() -> void:
	files.cancel()
	_png = PackedByteArray()
	decoded_bytes = PackedByteArray()
	has_decoded_payload = false
	read_inspector.clear_result()

func _action_from_page(args: Array) -> void:
	if args.is_empty():
		return
	var view := read_inspector.canvas
	match str(args[0]):
		"clear", "read", "file":
			_reset()
			_source = PackedByteArray()
			_has_file = false
			if args[0] != "clear":
				files.pick(args[0], Native.MAX_IMAGE_FILE_BYTES if args[0] == "read" else MAX_PAYLOAD_BYTES)
		"text":
			_reset()
			_has_file = false
			_source = PackedByteArray()
			if args.size() == 2 and JavaScriptBridge.is_js_buffer(args[1]):
				_generate(JavaScriptBridge.js_buffer_to_packed_byte_array(args[1]))
		"generate":
			_reset()
			if _has_file:
				_generate(_source)
		"png":
			if not _png.is_empty():
				files.download_buffer(_png, "VisualData.png", "image/png")
		"bytes":
			if has_decoded_payload:
				files.download_buffer(decoded_bytes, "recovered.bin", "application/octet-stream")
		"fit":
			view.fit_image()
		"in", "out":
			view.zoom_by(1.25 if args[0] == "in" else 0.8, view.size * 0.5)
		"grid":
			read_inspector.grid_toggle.button_pressed = bool(args[1]) and read_inspector.grid > 0

func _selected(purpose: String, file_name: String, data: PackedByteArray) -> void:
	if purpose == "file":
		_source = data
		_has_file = true
		host.imported(file_name, data.size())
		return
	if data.size() < 24 or data.slice(0, 8).hex_encode() != "89504e470d0a1a0a":
		_failed(purpose, "invalid")
		return
	var inspection := {}
	var result := Native.decode_image_bytes(data, inspection)
	if result.get("status") != "verified":
		_failed(purpose, "invalid")
		return
	var payload: PackedByteArray = result["payload"]
	if payload.size() != int(result.output_bytes) or CardProfile._digest(payload) != str(result.output_sha256):
		_failed(purpose, "invalid")
		return
	decoded_bytes = payload
	has_decoded_payload = true
	read_inspector.show_result(inspection.image, inspection)
	read_inspector.grid_toggle.button_pressed = false
	var text := ""
	if result.utf8 and not payload.has(0):
		text = payload.get_string_from_utf8()
	host.recovered(payload.size(), result.output_sha256, text, result.grid, inspection.rotation_ccw)

func _generate(raw: PackedByteArray) -> void:
	if raw.size() > MAX_PAYLOAD_BYTES:
		_failed("file", "large")
		return
	var result := Native.encode_bytes(raw)
	var png: PackedByteArray = result.get("png", PackedByteArray())
	var image := Image.new()
	if not CardProfile.verified_preview(raw, png, result) or image.load_png_from_buffer(png) != OK:
		_failed("file", "invalid")
		return
	_png = png
	read_inspector.show_result(image, {})
	host.generated(raw.size(), result.input_sha256, image.get_width(), image.get_height())

func _failed(purpose: String, reason: String) -> void:
	_reset()
	host.failed(purpose, reason)
