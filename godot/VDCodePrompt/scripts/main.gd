extends Control

const MAX_PAYLOAD_BYTES := 3313
var prompt_edit: TextEdit
var status_label: Label
var decoded_preview: TextEdit
var decode_status: Label
var save_button: Button
var decode_generation := 0
var decoded_bytes := PackedByteArray()
var has_decoded_payload := false
var temp_dir := ""

func _ready() -> void:
	temp_dir = OS.get_user_data_dir().path_join("vdcode_prompt")
	DirAccess.make_dir_recursive_absolute(temp_dir)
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

	var generate_button := Button.new()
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
	decode_status.text = "Ready. All processing stays on this device."

func _update_count() -> void:
	if prompt_edit == null or status_label == null:
		return
	var byte_count := prompt_edit.text.to_utf8_buffer().size()
	var fits := byte_count <= MAX_PAYLOAD_BYTES
	status_label.text = "%d UTF-8 bytes · %s single-image source limit (%d bytes)" % [
		byte_count, "within" if fits else "over", MAX_PAYLOAD_BYTES
	]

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
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.txt", "UTF-8 text")
	add_child(dialog)
	dialog.file_selected.connect(func(path: String):
		var file := FileAccess.open(path, FileAccess.READ)
		if file == null:
			_show_message("Import failed", "Could not read selected file.")
			return
		var raw := file.get_buffer(file.get_length())
		var decoded := raw.get_string_from_utf8()
		if decoded.to_utf8_buffer() != raw:
			_show_message("Import failed", "Selected file is not valid UTF-8. The Python client supports exact-byte workflows.")
			return
		prompt_edit.text = decoded
		_show_message("Import note", "The Godot text editor may normalize line endings or BOM. Use the Python client when exact source-byte preservation is required.")
	)
	dialog.popup_centered_ratio()

func _on_generate_pressed() -> void:
	var raw := prompt_edit.text.to_utf8_buffer()
	if raw.size() > MAX_PAYLOAD_BYTES:
		_show_message("Prompt too large", "This single-image source limit is %d bytes. Nothing was truncated." % MAX_PAYLOAD_BYTES)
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

func _clear_decoded_result() -> void:
	decode_generation += 1
	has_decoded_payload = false
	decoded_bytes = PackedByteArray()
	decoded_preview.text = ""
	save_button.disabled = true
	decode_status.text = "Decoding image…"

func _on_open_image_pressed() -> void:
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
			_show_message("Decode failed", str(result.get("reason", "Unknown bridge error")))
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
		var decoded_text := decoded_bytes.get_string_from_utf8()
		if decoded_text.to_utf8_buffer() == decoded_bytes:
			decoded_preview.text = decoded_text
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

func _on_save_exact_pressed() -> void:
	if not has_decoded_payload:
		_show_message("Nothing to save", "Decode an image first.")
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
