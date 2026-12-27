extends Control

const MAX_PAYLOAD_BYTES := 3313
const DesktopDecodeJob = preload("res://scripts/desktop_decode_job.gd")
const ReadInspector = preload("res://scripts/read_inspector.gd")
var prompt_edit: TextEdit
var generate_button: Button
var imported_bytes := PackedByteArray()
var imported_display := ""
var has_import_snapshot := false
var import_failed := false
var status_label: Label
var decoded_preview: TextEdit
var decode_status: Label
var decode_status_source := "Ready. All processing stays on this device."
var decode_status_args: Array = []
var save_button: Button
var decode_generation := 0
var decoded_bytes := PackedByteArray()
var has_decoded_payload := false
var read_inspector: ReadInspector
var read_image: Image
var read_details := {}
var temp_dir := ""
var _active_decode: DesktopDecodeJob
var _next_decode: DesktopDecodeJob

func _ready() -> void:
	temp_dir = OS.get_user_data_dir().path_join("vdcode_prompt")
	DirAccess.make_dir_recursive_absolute(temp_dir)
	_build_ui()
	_update_count()
	set_process(false)

func _process(_delta: float) -> void:
	_advance_decode()

func _exit_tree() -> void:
	_next_decode = null
	if _active_decode != null:
		_active_decode.close()
		_active_decode = null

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
	subtitle.text = "Local-first · Plain mode · M001 · Python codec bridge"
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

	decoded_preview = TextEdit.new()
	decoded_preview.editable = false
	decoded_preview.size_flags_vertical = Control.SIZE_EXPAND_FILL
	decoded_preview.placeholder_text = "Decoded text appears here."
	decode_page.add_child(decoded_preview)

	decode_status = Label.new()
	decode_page.add_child(decode_status)
	_refresh_decode_status()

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
		status_label.text = tr("Import failed. No current prompt to generate. Import a valid file or enter new text.")
		return
	var byte_count := _prompt_bytes().size()
	var fits := byte_count <= MAX_PAYLOAD_BYTES
	var mode := tr("Original imported bytes (BOM/line endings preserved)") if has_import_snapshot else tr("Editor UTF-8 bytes (no BOM added)")
	var count_template := "%d UTF-8 bytes · within single-image source limit (%d bytes) · %s"
	if not fits:
		count_template = "%d UTF-8 bytes · over single-image source limit (%d bytes) · %s"
	status_label.text = tr(count_template) % [byte_count, MAX_PAYLOAD_BYTES, mode]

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
	_set_decode_status("Import failed. No current payload to save.")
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

func _bridge_command(arguments: PackedStringArray) -> Dictionary:
	var codec_path := _bundled_codec_executable()
	var executable := codec_path
	var final_args := arguments
	if not FileAccess.file_exists(codec_path):
		if not OS.has_feature("editor"):
			return {"status": "failure", "reason": "Bundled VDCode codec is missing. Please repair or reinstall VDCode."}
		executable = _python_executable()
		final_args = PackedStringArray([ProjectSettings.globalize_path("res://../../vdcode_codec_bridge.py")])
		final_args.append_array(arguments)
	return {"executable": executable, "arguments": final_args}

func _run_bridge(arguments: PackedStringArray) -> Dictionary:
	var command := _bridge_command(arguments)
	if not command.has("executable"):
		return command
	var output: Array = []
	var exit_code := OS.execute(command["executable"], command["arguments"], output, true)
	if exit_code != 0:
		var detail := "\n".join(output)
		var diagnostic := JSON.new()
		if diagnostic.parse(detail) == OK and diagnostic.data is Dictionary:
			if diagnostic.data.get("status") == "failure":
				return diagnostic.data
		return {"status": "failure", "reason": detail if detail != "" else "Codec process exited with code %d" % exit_code}
	if output.is_empty():
		return {"status": "failure", "reason": "Codec process returned no status"}
	var parsed = JSON.parse_string(str(output[0]))
	if typeof(parsed) != TYPE_DICTIONARY:
		return {"status": "failure", "reason": "Codec process returned invalid JSON"}
	return parsed

func _on_import_pressed() -> void:
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.txt", tr("UTF-8 text"))
	_localize_file_dialog(dialog, "Import text file")
	add_child(dialog)
	dialog.file_selected.connect(func(path: String):
		var file := FileAccess.open(path, FileAccess.READ)
		if file == null:
			_reject_import("Could not read selected file.")
			return
		var length := file.get_length()
		var raw := file.get_buffer(length)
		file.close()
		if raw.size() != length or not _is_valid_utf8(raw):
			_reject_import("Selected file could not be read completely or is not valid UTF-8.")
			return
		has_import_snapshot = false
		import_failed = false
		prompt_edit.text = raw.get_string_from_utf8()
		imported_display = prompt_edit.text
		imported_bytes = raw
		has_import_snapshot = true
		_update_count()
		_show_message("Import note", "Unedited imports generate the exact original bytes, including BOM and line endings. Editing switches to the editor's UTF-8 text and line endings; no BOM is added.")
	)
	dialog.popup_centered_ratio()

func _can_generate(raw: PackedByteArray) -> bool:
	if import_failed:
		_show_message("Generation unavailable", "Import a valid UTF-8 file or enter new text first.")
		return false
	if raw.size() > MAX_PAYLOAD_BYTES:
		_show_message("Prompt too large", tr("This single-image source limit is %d bytes. Nothing was truncated.") % MAX_PAYLOAD_BYTES)
		return false
	return true

func _encode_card(raw: PackedByteArray, output_path: String) -> Dictionary:
	return _run_bridge_with_bytes("encode", raw, output_path)

func _run_bridge_with_bytes(operation: String, raw: PackedByteArray, output_path: String) -> Dictionary:
	var input := FileAccess.create_temp(FileAccess.WRITE, "vdcode-input", "bin", true)
	if input == null:
		return {"status": "failure", "reason": "Could not create temporary input file."}
	var input_path := input.get_path_absolute()
	var written := input.store_buffer(raw)
	input.close()
	var result := {"status": "failure", "reason": "Could not write temporary input file."}
	if written:
		result = _run_bridge(PackedStringArray([operation, "--input", input_path, "--output", output_path]))
	DirAccess.remove_absolute(input_path)
	return result

func _on_generate_pressed() -> void:
	_update_count()
	var raw := _prompt_bytes()
	if not _can_generate(raw):
		return
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_SAVE_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.png", tr("PNG image"))
	_localize_file_dialog(dialog, "Save PNG…")
	add_child(dialog)
	dialog.file_selected.connect(func(path: String):
		var result := _encode_card(raw, path)
		if result.get("status", "") != "verified":
			_show_message("Generation failed", str(result.get("reason", "Unknown bridge error")))
			return
		status_label.text = "Created locally · %d bytes · SHA-256 %s" % [
			int(result.get("input_bytes", 0)), str(result.get("input_sha256", ""))
		]
		_show_message("VDCode created", "PNG generated locally. No prompt content was uploaded.")
	)
	dialog.popup_centered_ratio()

func _clear_decoded_result() -> void:
	decode_generation += 1
	_next_decode = null
	if _active_decode != null:
		_active_decode.cancel()
	has_decoded_payload = false
	decoded_bytes = PackedByteArray()
	read_image = null
	read_details = {}
	_refresh_decoded_controls()
	_set_decode_status("Decoding image…")

func _decode_failure_message(reason: String) -> String:
	# Only display known messages, since arbitrary diagnostics can include local paths.
	match reason:
		"invalid or oversized raster image":
			return "This image is invalid or too large. Try the original VDCode PNG."
		"Bundled VDCode codec is missing. Please repair or reinstall VDCode.":
			return reason
		_:
			return "Could not verify this VDCode image. Try the original VDCode PNG."

func _on_open_image_pressed() -> void:
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.png,*.jpg,*.jpeg,*.bmp", tr("Images"))
	_localize_file_dialog(dialog, "Open image")
	add_child(dialog)
	dialog.canceled.connect(dialog.queue_free)
	dialog.file_selected.connect(func(path: String):
		dialog.hide()
		dialog.queue_free()
		_decode_image_path(path)
	)
	dialog.popup_centered_ratio()

func _decode_image_path(path: String) -> void:
	_request_decode(path)

func _request_decode(path: String, image: Image = null) -> void:
	_clear_decoded_result()
	_next_decode = DesktopDecodeJob.new(decode_generation, path, image)
	_advance_decode()

func _advance_decode() -> void:
	if _active_decode != null:
		var result := _active_decode.poll()
		if result.is_empty():
			return
		_complete_decode(result)
	if _next_decode != null:
		_active_decode = _next_decode
		_next_decode = null
		var result := _active_decode.start(_bridge_command(PackedStringArray()))
		if not result.is_empty():
			_complete_decode(result)
	set_process(_active_decode != null)

func _complete_decode(result: Dictionary) -> void:
	var generation := _active_decode.generation
	_active_decode = null
	if generation != decode_generation or result.get("status") == "cancelled":
		return
	read_image = result.get("image")
	read_details = result.get("inspection", {})
	if result.get("status", "") != "verified":
		_refresh_decoded_controls()
		var message := str(result.get("message", ""))
		if message.is_empty():
			message = _decode_failure_message(str(result.get("reason", "")))
		_show_decode_failure(message)
		return
	decoded_bytes = result["bytes"]
	has_decoded_payload = true
	_refresh_decoded_controls()
	if _is_valid_utf8(decoded_bytes):
		_set_decode_status("Verified · %d bytes · SHA-256 %s", [decoded_bytes.size(), result["sha256"]])
	else:
		_set_decode_status("Verified binary payload · %d bytes · SHA-256 %s", [decoded_bytes.size(), result["sha256"]])

func _refresh_decoded_controls() -> void:
	if save_button == null or decoded_preview == null:
		return
	if read_inspector != null:
		read_inspector.show_result(read_image, read_details)
	save_button.disabled = not has_decoded_payload
	if not has_decoded_payload:
		decoded_preview.text = ""
	elif _is_valid_utf8(decoded_bytes):
		decoded_preview.text = decoded_bytes.get_string_from_utf8()
	else:
		decoded_preview.text = tr("[Payload is not valid UTF-8. Use Save exact recovered bytes.]")

func _show_decode_failure(message: String) -> void:
	if read_inspector != null and read_inspector.visible and not has_decoded_payload:
		_set_decode_status("Decode failed. No current payload to save.")
		return
	if decode_status == null or _has_open_dialog():
		_set_decode_status(message)
		return
	_set_decode_status("Decode failed. No current payload to save.")
	_show_message("Decode failed", message)

func _has_open_dialog() -> bool:
	for child in get_children():
		if child is AcceptDialog and child.visible:
			return true
	return false

func _on_save_exact_pressed() -> void:
	if not has_decoded_payload:
		_show_message("Nothing to save", "Decode an image first.")
		return
	var generation := decode_generation
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_SAVE_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.*", tr("All files"))
	_localize_file_dialog(dialog, "Save exact bytes")
	add_child(dialog)
	dialog.canceled.connect(dialog.queue_free)
	dialog.file_selected.connect(func(path: String):
		dialog.queue_free()
		if generation != decode_generation or not has_decoded_payload:
			_show_message("Save canceled", "The decoded result changed. Start a new save for the current result.")
			return
		var result := _run_bridge_with_bytes("save-bytes", decoded_bytes, path)
		if result.get("code") == "output_exists":
			_show_message("Save refused", "The selected file already exists. Choose a new filename.")
			return
		if result.get("status") != "verified":
			_show_message("Save failed", "Could not create output file.")
			return
		_set_decode_status("Exact recovered bytes saved · %d bytes", [decoded_bytes.size()])
	)
	dialog.popup_centered_ratio()

func _set_decode_status(source: String, args: Array = []) -> void:
	decode_status_source = source
	decode_status_args = args
	_refresh_decode_status()

func _refresh_decode_status() -> void:
	if decode_status == null:
		return
	var caption := tr(decode_status_source)
	if not decode_status_args.is_empty():
		caption = caption % decode_status_args
	decode_status.text = caption

func _localize_file_dialog(dialog: FileDialog, caption: String) -> void:
	dialog.mode_overrides_title = false
	dialog.title = tr(caption)
	if dialog.file_mode == FileDialog.FILE_MODE_SAVE_FILE:
		# The bridge only creates new files, so skip the dialog's overwrite prompt.
		dialog.overwrite_warning_enabled = false
		dialog.ok_button_text = tr("Save")
	else:
		dialog.ok_button_text = tr("Open")
	dialog.cancel_button_text = tr("Cancel")

func _show_message(caption: String, message: String) -> void:
	var dialog := AcceptDialog.new()
	dialog.title = tr(caption)
	dialog.dialog_text = tr(message)
	dialog.ok_button_text = tr("OK")
	add_child(dialog)
	dialog.popup_centered()
