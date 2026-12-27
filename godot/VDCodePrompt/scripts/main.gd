extends Control

const MAX_PAYLOAD_BYTES := 3313
const MAX_WEB_FILE_BYTES := 16000000
const CardImageInspector = preload("res://scripts/card_image_inspector.gd")
const ReadInspector = preload("res://scripts/read_inspector.gd")
var native_backend
var prompt_edit: TextEdit
var generate_button: Button
var imported_bytes := PackedByteArray()
var imported_display := ""
var has_import_snapshot := false
var import_failed := false
var status_label: Label
var decoded_preview: TextEdit
var decode_status: Label
var save_button: Button
var decode_generation := 0
var decoded_bytes := PackedByteArray()
var has_decoded_payload := false
var temp_dir := ""
var web_file_adapter: Node
var web_inspect_tabs: TabContainer
var web_inspect_index := -1
var web_inspector: CardImageInspector
var read_inspector: ReadInspector
var web_download_png: Button
var web_preview_png := PackedByteArray()

func _ready() -> void:
	temp_dir = OS.get_user_data_dir().path_join("vdcode_prompt")
	DirAccess.make_dir_recursive_absolute(temp_dir)
	if OS.has_feature("web"):
		# These modules are loaded only by Web exports. Desktop release exports use
		# the existing Python/bundled codec path and do not depend on browser scripts.
		native_backend = load("res://scripts/m001_native_backend.gd")
		var web_adapter_script = load("res://scripts/m001_web_file_adapter.gd")
		if native_backend == null or web_adapter_script == null:
			push_error("Native Web codec resources are missing from this export.")
		else:
			web_file_adapter = web_adapter_script.new()
			add_child(web_file_adapter)
			web_file_adapter.file_selected.connect(_on_web_file_selected)
			web_file_adapter.file_failed.connect(_on_web_file_failed)
			web_file_adapter.file_cancelled.connect(_on_web_file_cancelled)
	_build_ui()
	_update_count()

func _build_ui() -> void:
	var root := VBoxContainer.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 12)
	root.offset_left = 24
	root.offset_top = 20
	root.offset_right = -24
	root.offset_bottom = -20
	add_child(root)

	var title := Label.new()
	title.text = "VDCode Prompt"
	title.add_theme_font_size_override("font_size", 28)
	root.add_child(title)

	var subtitle := Label.new()
	subtitle.text = "Local-first · Plain mode · M001 · Native browser codec" if OS.has_feature("web") else "Local-first · Plain mode · M001 · Python codec bridge"
	root.add_child(subtitle)

	var tabs := TabContainer.new()
	tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(tabs)

	var create_page := VBoxContainer.new()
	create_page.name = "Create"
	tabs.add_child(create_page)
	var create_actions := HBoxContainer.new()
	create_page.add_child(create_actions)

	var import_button := Button.new()
	import_button.text = "Import UTF-8 text…"
	import_button.pressed.connect(_on_import_pressed)
	create_actions.add_child(import_button)

	generate_button = Button.new()
	generate_button.text = "Generate VDCode PNG…"
	generate_button.pressed.connect(_on_generate_pressed)
	create_actions.add_child(generate_button)

	prompt_edit = TextEdit.new()
	prompt_edit.placeholder_text = "Paste your prompt here."
	prompt_edit.size_flags_vertical = Control.SIZE_EXPAND_FILL
	prompt_edit.text_changed.connect(_update_count)
	create_page.add_child(prompt_edit)

	status_label = Label.new()
	status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	status_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	create_page.add_child(status_label)

	var decode_page := VBoxContainer.new()
	decode_page.name = "Decode"
	tabs.add_child(decode_page)
	var decode_actions := HBoxContainer.new()
	decode_page.add_child(decode_actions)

	var open_button := Button.new()
	open_button.text = "Open VDCode image…"
	open_button.pressed.connect(_on_open_image_pressed)
	decode_actions.add_child(open_button)

	save_button = Button.new()
	save_button.disabled = true
	save_button.text = "Save exact recovered bytes…"
	save_button.pressed.connect(_on_save_exact_pressed)
	decode_actions.add_child(save_button)

	var read_area: Container = decode_page
	if OS.has_feature("web"):
		var split := HSplitContainer.new()
		split.size_flags_vertical = Control.SIZE_EXPAND_FILL
		split.add_theme_constant_override("separation", 12)
		decode_page.add_child(split)
		read_inspector = ReadInspector.new()
		split.add_child(read_inspector)
		read_area = split

	decoded_preview = TextEdit.new()
	decoded_preview.editable = false
	decoded_preview.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	decoded_preview.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	decoded_preview.size_flags_vertical = Control.SIZE_EXPAND_FILL
	decoded_preview.placeholder_text = "Decoded text appears here."
	read_area.add_child(decoded_preview)

	decode_status = Label.new()
	decode_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	decode_status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	decode_page.add_child(decode_status)
	decode_status.text = "Ready. All processing stays on this device."
	if OS.has_feature("web"):
		_build_web_inspector(tabs)
	if OS.has_feature("native-m001-smoke") and web_file_adapter != null:
		web_file_adapter.install_smoke_hooks(_on_web_save_smoke_request.bind(tabs))

func _update_count() -> void:
	if prompt_edit == null or status_label == null:
		return
	# TextEdit may emit text_changed after programmatic assignment; compare the
	# actual displayed snapshot so an untouched import keeps its original bytes.
	if has_import_snapshot and prompt_edit.text != imported_display:
		has_import_snapshot = false
		imported_bytes = PackedByteArray()
	if import_failed and not prompt_edit.text.is_empty():
		import_failed = false
	generate_button.disabled = import_failed
	if import_failed:
		status_label.text = "Import failed. No current prompt to generate. Import a valid file or enter new text."
		return
	var byte_count := _prompt_bytes().size()
	var fits := byte_count <= MAX_PAYLOAD_BYTES
	var mode := "Original imported bytes (BOM/line endings preserved)" if has_import_snapshot else "Editor UTF-8 bytes (no BOM added)"
	status_label.text = "%d UTF-8 bytes · %s single-image source limit (%d bytes) · %s" % [
		byte_count, "within" if fits else "over", MAX_PAYLOAD_BYTES, mode
	]

func _prompt_bytes() -> PackedByteArray:
	if has_import_snapshot and prompt_edit.text == imported_display:
		return imported_bytes
	return prompt_edit.text.to_utf8_buffer()

# Validate Unicode scalar values directly. The engine's display conversion may
# remove a leading BOM or replace malformed input, so equality is not validation.
func _is_valid_utf8(raw: PackedByteArray) -> bool:
	var index := 0
	while index < raw.size():
		var first := raw[index]
		var length := 1
		var lower := 0x80
		var upper := 0xbf
		if first < 0x80:
			index += 1
			continue
		elif first >= 0xc2 and first <= 0xdf:
			length = 2
		elif first >= 0xe0 and first <= 0xef:
			length = 3
			if first == 0xe0:
				lower = 0xa0 # No overlong sequences.
			elif first == 0xed:
				upper = 0x9f # No surrogate code points.
		elif first >= 0xf0 and first <= 0xf4:
			length = 4
			if first == 0xf0:
				lower = 0x90 # No overlong sequences.
			elif first == 0xf4:
				upper = 0x8f # At most U+10FFFF.
		else:
			return false
		if index + length > raw.size():
			return false
		if raw[index + 1] < lower or raw[index + 1] > upper:
			return false
		for continuation in range(index + 2, index + length):
			if raw[continuation] < 0x80 or raw[continuation] > 0xbf:
				return false
		index += length
	return true

func _reject_import(reason: String) -> void:
	has_import_snapshot = false
	imported_bytes = PackedByteArray()
	imported_display = ""
	import_failed = true
	prompt_edit.text = ""
	_clear_decoded_result()
	decode_status.text = "Import failed. No current payload to save."
	_update_count()
	_show_message("Import failed", reason)

func _bundled_codec_executable() -> String:
	var executable_dir := OS.get_executable_path().get_base_dir()
	if OS.get_name() == "Windows":
		return executable_dir.path_join("codec").path_join("vdcode-codec.exe")
	if OS.get_name() == "macOS":
		return executable_dir.path_join("..").path_join("Resources").path_join("codec").path_join("vdcode-codec")
	return executable_dir.path_join("codec").path_join("vdcode-codec")

func _python_executable() -> String:
	var configured := OS.get_environment("VDCODE_PYTHON")
	if configured != "":
		return configured
	return "python" if OS.get_name() == "Windows" else "python3"

func _run_bridge(arguments: PackedStringArray) -> Dictionary:
	var output: Array = []
	var codec_path := _bundled_codec_executable()
	var executable := codec_path
	var final_args := arguments
	if not FileAccess.file_exists(codec_path):
		if not OS.has_feature("editor"):
			return {"status": "failure", "reason": "Bundled VDCode codec is missing. Please repair or reinstall VDCode."}
		executable = _python_executable()
		final_args = PackedStringArray([ProjectSettings.globalize_path("res://../../vdcode_codec_bridge.py")])
		final_args.append_array(arguments)
	var exit_code := OS.execute(executable, final_args, output, true)
	if exit_code != 0:
		var detail := "\n".join(output)
		return {"status": "failure", "reason": detail if detail != "" else "Codec process exited with code %d" % exit_code}
	if output.is_empty():
		return {"status": "failure", "reason": "Codec process returned no status"}
	var parsed = JSON.parse_string(str(output[0]))
	if typeof(parsed) != TYPE_DICTIONARY:
		return {"status": "failure", "reason": "Codec process returned invalid JSON"}
	return parsed

func _new_temp_path(suffix: String) -> String:
	return temp_dir.path_join("%d_%s" % [Time.get_ticks_usec(), suffix])

func _on_import_pressed() -> void:
	if OS.has_feature("web"):
		if not web_file_adapter.pick_file("import_text", ".txt,text/plain", MAX_WEB_FILE_BYTES):
			_show_message("Import unavailable", "The browser file picker is not available.")
		return
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.txt", "UTF-8 text")
	add_child(dialog)
	dialog.file_selected.connect(func(path: String):
		var file := FileAccess.open(path, FileAccess.READ)
		if file == null:
			_reject_import("Could not read selected file.")
			return
		var length := file.get_length()
		var raw := file.get_buffer(length)
		file.close()
		if raw.size() != length:
			_reject_import("Selected file could not be read completely.")
			return
		_accept_import_bytes(raw)
	)
	dialog.popup_centered_ratio()

func _accept_import_bytes(raw: PackedByteArray) -> void:
	if not _is_valid_utf8(raw):
		_reject_import("Selected file is not valid UTF-8.")
		return
	has_import_snapshot = false
	import_failed = false
	prompt_edit.text = raw.get_string_from_utf8()
	imported_display = prompt_edit.text
	imported_bytes = raw
	has_import_snapshot = true
	_update_count()
	_show_message("Import note", "Unedited imports generate the exact original bytes, including BOM and line endings. Editing switches to the editor's UTF-8 text and line endings; no BOM is added.")

func _on_web_file_selected(purpose: String, file_name: String, raw: PackedByteArray) -> void:
	match purpose:
		"import_text":
			_accept_import_bytes(raw)
		"decode_image":
			_decode_web_image_bytes(raw)

func _on_web_file_failed(purpose: String, reason: String) -> void:
	if purpose == "import_text":
		_reject_import(reason)
	elif purpose == "decode_image":
		_clear_decoded_result()
		web_file_adapter.set_decode_status("failed", 0)
		decode_status.text = "Decode failed. No current payload to save."
		_show_message("Decode failed", _decode_failure_message(reason))

func _on_web_file_cancelled(purpose: String) -> void:
	if purpose == "decode_image" and not has_decoded_payload:
		decode_status.text = "Ready. All processing stays on this device."

func _decode_web_image_bytes(raw: PackedByteArray) -> void:
	# The host page can open the file picker directly, bypassing the UI button.
	_clear_decoded_result()
	var inspection := {}
	var result: Dictionary = native_backend.decode_image_bytes(raw, inspection)
	var image: Image = inspection.get("image")
	if result.get("status", "") != "verified":
		web_file_adapter.set_decode_status("failed", 0)
		decode_status.text = "Decode failed. No current payload to save."
		if image != null:
			read_inspector.show_result(image, {"trials": inspection["trials"]})
		else:
			_show_message("Decode failed", _decode_failure_message(str(result.get("reason", ""))))
		return
	read_inspector.show_result(image, inspection)
	decoded_bytes = result["payload"]
	web_file_adapter.set_decode_status("verified", decoded_bytes.size())
	has_decoded_payload = true
	save_button.disabled = false
	if _is_valid_utf8(decoded_bytes):
		decoded_preview.text = decoded_bytes.get_string_from_utf8()
		decode_status.text = "Verified · %d bytes · SHA-256 %s" % [
			decoded_bytes.size(), str(result.get("output_sha256", ""))
		]
	else:
		decoded_preview.text = "[Payload is not valid UTF-8. Use Save exact recovered bytes.]"
		decode_status.text = "Verified binary payload · %d bytes · SHA-256 %s" % [
			decoded_bytes.size(), str(result.get("output_sha256", ""))
		]

func _on_generate_pressed() -> void:
	_update_count()
	if import_failed:
		_show_message("Generation unavailable", "Import a valid UTF-8 file or enter new text first.")
		return
	var raw := _prompt_bytes()
	if raw.size() > MAX_PAYLOAD_BYTES:
		_show_message("Prompt too large", "This single-image source limit is %d bytes. Nothing was truncated." % MAX_PAYLOAD_BYTES)
		return
	if OS.has_feature("web"):
		var native_result: Dictionary = native_backend.encode_bytes(raw)
		if native_result.get("status", "") != "verified":
			_show_message("Generation failed", str(native_result.get("reason", "Native browser encoder failed.")))
			return
		if not _inspect_web_png(native_result["png"]):
			_show_message("Generation failed", "The generated PNG could not be opened for inspection.")
			return
		status_label.text = "Created locally · %d bytes · SHA-256 %s" % [
			int(native_result.get("input_bytes", 0)), str(native_result.get("input_sha256", ""))
		]
		return
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_SAVE_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.png", "PNG image")
	add_child(dialog)
	dialog.file_selected.connect(func(path: String):
		var input_path := _new_temp_path("prompt.bin")
		var input_file := FileAccess.open(input_path, FileAccess.WRITE)
		if input_file == null:
			_show_message("Generation failed", "Could not create temporary input file.")
			return
		input_file.store_buffer(raw)
		input_file.close()
		var args := PackedStringArray([
			"encode", "--input", input_path, "--output", path
		])
		var result := _run_bridge(args)
		DirAccess.remove_absolute(input_path)
		if result.get("status", "") != "verified":
			_show_message("Generation failed", str(result.get("reason", "Unknown bridge error")))
			return
		status_label.text = "Created locally · %d bytes · SHA-256 %s" % [
			int(result.get("input_bytes", 0)), str(result.get("input_sha256", ""))
		]
		_show_message("VDCode created", "PNG generated locally. No prompt content was uploaded.")
	)
	dialog.popup_centered_ratio()

func _build_web_inspector(tabs: TabContainer) -> void:
	web_inspect_tabs = tabs
	web_inspect_index = tabs.get_tab_count()
	var page := VBoxContainer.new()
	page.name = "Inspect"
	page.add_theme_constant_override("separation", 10)
	tabs.add_child(page)

	web_inspector = CardImageInspector.new()
	web_inspector.size_flags_vertical = Control.SIZE_EXPAND_FILL
	page.add_child(web_inspector)
	if OS.has_feature("native-m001-smoke") and web_file_adapter != null:
		web_inspector.canvas.zoom_changed.connect(web_file_adapter.set_smoke_inspector_zoom)
	web_download_png = Button.new()
	web_download_png.text = "Download PNG"
	web_download_png.size_flags_horizontal = Control.SIZE_SHRINK_END
	web_download_png.pressed.connect(_download_web_preview)
	page.add_child(web_download_png)
	tabs.set_tab_hidden(web_inspect_index, true)

func _inspect_web_png(png: PackedByteArray) -> bool:
	var image := Image.new()
	if image.load_png_from_buffer(png) != OK:
		return false
	web_preview_png = png
	web_inspector.set_image(image)
	web_inspect_tabs.set_tab_hidden(web_inspect_index, false)
	web_inspect_tabs.current_tab = web_inspect_index
	return true

func _download_web_preview() -> void:
	if web_preview_png.is_empty() or not web_file_adapter.download_buffer(web_preview_png, "vdcode.png", "image/png"):
		_show_message("Download failed", "The browser could not start the PNG download.")

func _clear_decoded_result() -> void:
	decode_generation += 1
	has_decoded_payload = false
	decoded_bytes = PackedByteArray()
	decoded_preview.text = ""
	if read_inspector != null:
		read_inspector.clear_result()
	save_button.disabled = true
	decode_status.text = "Decoding image…"

func _decode_failure_message(reason: String) -> String:
	# The bridge reports expected failures as JSON on stderr and exits nonzero.
	# Only display known messages, since arbitrary diagnostics can include local paths.
	if reason.begins_with("{"):
		var diagnostic := JSON.new()
		if diagnostic.parse(reason) == OK and diagnostic.data is Dictionary:
			if diagnostic.data.get("status") == "failure":
				reason = str(diagnostic.data.get("reason", ""))
	match reason:
		"invalid or oversized raster image":
			return "This image is invalid or too large. Try the original VDCode PNG."
		"Bundled VDCode codec is missing. Please repair or reinstall VDCode.":
			return reason
		_:
			return "Could not verify this VDCode image. Try the original VDCode PNG."

func _on_open_image_pressed() -> void:
	if OS.has_feature("web"):
		if web_file_adapter.pick_file("decode_image", ".png,.jpg,.jpeg,.bmp,image/png,image/jpeg,image/bmp", MAX_WEB_FILE_BYTES):
			_clear_decoded_result()
		else:
			decode_status.text = "Browser file picker is not available."
		return
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.png,*.jpg,*.jpeg,*.bmp", "Images")
	add_child(dialog)
	dialog.file_selected.connect(func(path: String):
		_clear_decoded_result()
		var output_path := _new_temp_path("decoded.bin")
		var args := PackedStringArray([
			"decode", "--image", path, "--output", output_path
		])
		var result := _run_bridge(args)
		if result.get("status", "") != "verified":
			decode_status.text = "Decode failed. No current payload to save."
			_show_message("Decode failed", _decode_failure_message(str(result.get("reason", ""))))
			return
		var file := FileAccess.open(output_path, FileAccess.READ)
		if file == null:
			decode_status.text = "Decode failed. No current payload to save."
			_show_message("Decode failed", "Could not read bridge output.")
			return
		decoded_bytes = file.get_buffer(file.get_length())
		file.close()
		DirAccess.remove_absolute(output_path)
		has_decoded_payload = true
		save_button.disabled = false
		if _is_valid_utf8(decoded_bytes):
			decoded_preview.text = decoded_bytes.get_string_from_utf8()
			decode_status.text = "Verified · %d bytes · SHA-256 %s" % [
				decoded_bytes.size(), str(result.get("output_sha256", ""))
			]
		else:
			decoded_preview.text = "[Payload is not valid UTF-8. Use Save exact recovered bytes.]"
			decode_status.text = "Verified binary payload · %d bytes · SHA-256 %s" % [
				decoded_bytes.size(), str(result.get("output_sha256", ""))
			]
	)
	dialog.popup_centered_ratio()

func _on_web_save_smoke_request(args: Array, tabs: TabContainer) -> void:
	if not args.is_empty() and str(args[0]) == "read-state":
		web_file_adapter.set_smoke_read_state(read_inspector, save_button.disabled, decoded_preview.text.is_empty())
		return
	if not args.is_empty() and str(args[0]) == "read-grid":
		tabs.current_tab = 1
		await get_tree().process_frame
		await get_tree().process_frame
		if read_inspector.grid_toggle.is_visible_in_tree():
			var position := read_inspector.grid_toggle.get_global_rect().get_center() / get_viewport_rect().size
			web_file_adapter.set_smoke_save_position(position)
		return
	if not args.is_empty() and str(args[0]) == "preview":
		tabs.current_tab = 0
		_on_generate_pressed()
		await get_tree().process_frame
		await get_tree().process_frame
		if web_download_png.is_visible_in_tree():
			var position := web_download_png.get_global_rect().get_center() / get_viewport_rect().size
			web_file_adapter.set_smoke_save_position(position)
		return
	if not args.is_empty() and str(args[0]) == "preview-canvas" and web_inspector.is_visible_in_tree():
		var position := web_inspector.canvas.get_global_rect().get_center() / get_viewport_rect().size
		web_file_adapter.set_smoke_save_position(position)
		return
	if not args.is_empty() and str(args[0]) == "canvas":
		tabs.current_tab = 1
		await get_tree().process_frame
		await get_tree().process_frame
		if save_button.is_visible_in_tree() and not save_button.disabled:
			var position := save_button.get_global_rect().get_center() / get_viewport_rect().size
			web_file_adapter.set_smoke_save_position(position)
		return
	# Test-preset-only DOM bridge presses the actual Godot Save button signal.
	# The connected production handler performs the download.
	if save_button != null and not save_button.disabled:
		save_button.emit_signal("pressed")

func _on_save_exact_pressed() -> void:
	if not has_decoded_payload:
		_show_message("Nothing to save", "Decode an image first.")
		return
	if OS.has_feature("web"):
		if not web_file_adapter.download_buffer(decoded_bytes, "vdcode-recovered.bin", "application/octet-stream"):
			_show_message("Save failed", "The browser could not start the recovered-byte download.")
			return
		decode_status.text = "Exact recovered bytes downloaded · %d bytes" % decoded_bytes.size()
		return
	var generation := decode_generation
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_SAVE_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.*", "All files")
	add_child(dialog)
	dialog.file_selected.connect(func(path: String):
		if generation != decode_generation or not has_decoded_payload:
			_show_message("Save canceled", "The decoded result changed. Start a new save for the current result.")
			return
		if FileAccess.file_exists(path):
			_show_message("Save refused", "The selected file already exists. Choose a new filename.")
			return
		var file := FileAccess.open(path, FileAccess.WRITE)
		if file == null:
			_show_message("Save failed", "Could not create output file.")
			return
		file.store_buffer(decoded_bytes)
		file.close()
		decode_status.text = "Exact recovered bytes saved · %d bytes" % decoded_bytes.size()
	)
	dialog.popup_centered_ratio()

func _show_message(caption: String, message: String) -> void:
	var dialog := AcceptDialog.new()
	dialog.title = caption
	dialog.dialog_text = message
	add_child(dialog)
	dialog.popup_centered()
