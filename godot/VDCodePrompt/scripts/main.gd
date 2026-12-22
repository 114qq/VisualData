extends Control
const MAX_PAYLOAD_BYTES := 3313
var prompt_edit: TextEdit
var status_label: Label
var decode_status: Label
var decoded_preview: TextEdit
var current_image_path := ""
func _ready() -> void:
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
	subtitle.text = "Local-first · Plain mode · M001 · Experimental Godot UI"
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
	prompt_edit.placeholder_text = "Paste your prompt here. Codec bridge is not connected yet."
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
	open_button.text = "Open VDCode PNG…"
	open_button.pressed.connect(_on_open_image_pressed)
	decode_actions.add_child(open_button)
	decoded_preview = TextEdit.new()
	decoded_preview.editable = false
	decoded_preview.size_flags_vertical = Control.SIZE_EXPAND_FILL
	decoded_preview.placeholder_text = "Decoded content will appear here after bridge implementation."
	decode_page.add_child(decoded_preview)
	decode_status = Label.new()
	decode_page.add_child(decode_status)
	decode_status.text = "Decoder bridge not connected."
func _update_count() -> void:
	if prompt_edit == null or status_label == null:
		return
	var byte_count := prompt_edit.text.to_utf8_buffer().size()
	status_label.text = "%d UTF-8 bytes · %s current source limit (%d bytes)" % [byte_count, "within" if byte_count <= MAX_PAYLOAD_BYTES else "over", MAX_PAYLOAD_BYTES]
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
		var bytes := file.get_buffer(file.get_length())
		prompt_edit.text = bytes.get_string_from_utf8()
		_show_message("Import note", "The current Godot editor is a text view; byte-exact BOM and newline preservation is not yet guaranteed. Use the Python client for exact-byte workflows.")
	)
	dialog.popup_centered_ratio()
func _on_generate_pressed() -> void:
	_show_message("Not connected yet", "Godot UI scaffold only. The M001 codec bridge is not implemented, so no VDCode image was generated.")
func _on_open_image_pressed() -> void:
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	dialog.add_filter("*.png,*.jpg,*.jpeg,*.bmp", "Images")
	add_child(dialog)
	dialog.file_selected.connect(func(path: String):
		current_image_path = path
		decode_status.text = "Selected: %s · decoder bridge not connected" % path
	)
	dialog.popup_centered_ratio()
func _show_message(caption: String, message: String) -> void:
	var dialog := AcceptDialog.new()
	dialog.title = caption
	dialog.dialog_text = message
	add_child(dialog)
	dialog.popup_centered()
