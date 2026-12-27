extends "res://scripts/main.gd"

# Two visual presentations share the exact same Prompt/Decode handlers and
# codec bridge from main.gd.
enum VisualStyle { PROFESSIONAL, SIMPLE }

const FocusTextEdit = preload("res://scripts/focus_text_edit.gd")
const InterfaceLanguages = preload("res://scripts/interface_languages.gd")
const CardImageInspector = preload("res://scripts/card_image_inspector.gd")
const CARD_IMAGE_EXTENSIONS := ["png", "jpg", "jpeg", "bmp"]
const MAX_CLIPBOARD_PIXELS := 16000000

var visual_style = VisualStyle.PROFESSIONAL
var current_page := "create"
var cached_prompt_text := ""
var interface_languages := InterfaceLanguages.new()
var language_selector: OptionButton

const COLOR_CANVAS := Color("#F3F6F8")
const COLOR_SURFACE := Color("#FFFFFF")
const COLOR_INK := Color("#172B3A")
const COLOR_MUTED := Color("#667985")
const COLOR_ACCENT := Color("#167D91")
const COLOR_ACCENT_HOVER := Color("#126A7B")
const COLOR_BORDER := Color("#DCE5E9")
const COLOR_SIDEBAR := Color("#142B3A")
const COLOR_SIDEBAR_TEXT := Color("#DCE8EC")

func _ready() -> void:
	interface_languages.load_catalog()
	TranslationServer.set_locale(interface_languages.saved_locale())
	super._ready()
	get_window().files_dropped.connect(_on_image_files_dropped)

func _exit_tree() -> void:
	super._exit_tree()
	interface_languages.unload_catalog()

func _add_language_selector(parent: HBoxContainer) -> void:
	language_selector = OptionButton.new()
	language_selector.name = "LanguageSelector"
	language_selector.tooltip_text = tr("Interface language")
	language_selector.accessibility_name = tr("Interface language")
	language_selector.custom_minimum_size = Vector2(100, 40)
	_style_button(language_selector, "secondary")
	for locale in interface_languages.names:
		var index := language_selector.item_count
		language_selector.add_item(interface_languages.names[locale])
		language_selector.set_item_auto_translate_mode(index, Node.AUTO_TRANSLATE_MODE_DISABLED)
		language_selector.set_item_metadata(index, locale)
		if locale == TranslationServer.get_locale():
			language_selector.select(index)
	language_selector.item_selected.connect(_select_interface_language)
	parent.add_child(language_selector)

func _select_interface_language(index: int) -> void:
	var locale: String = language_selector.get_item_metadata(index)
	TranslationServer.set_locale(locale)
	if interface_languages.save_locale(locale) != OK:
		push_warning("Could not save the interface language preference.")
	_build_ui()
	language_selector.grab_focus.call_deferred()

func _input(event: InputEvent) -> void:
	if current_page != "decode" or _has_open_dialog() or not DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
		return
	if event.is_action_pressed("ui_paste", false, true):
		get_viewport().set_input_as_handled()
		_on_paste_image_pressed()

func _on_image_files_dropped(paths: PackedStringArray) -> void:
	if paths.is_empty() or _has_open_dialog():
		return
	if paths.size() != 1 or not CARD_IMAGE_EXTENSIONS.has(paths[0].get_extension().to_lower()):
		_show_message("Drop a card image", "Drop one PNG, JPG, JPEG or BMP file at a time.")
		return
	if current_page != "decode":
		_set_page("decode")
	_decode_image_path(paths[0])

func _on_paste_image_pressed() -> void:
	if not DisplayServer.clipboard_has_image():
		_show_message("No image to paste", "Copy a screenshot of the complete VDCode card, then paste it here.")
		return
	_decode_clipboard_image(DisplayServer.clipboard_get_image())

func _decode_clipboard_image(image: Image) -> void:
	if image == null or image.is_empty():
		_show_message("No image to paste", "Copy a screenshot of the complete VDCode card, then paste it here.")
		return
	if image.get_width() * image.get_height() > MAX_CLIPBOARD_PIXELS:
		_clear_decoded_result()
		_show_decode_failure("The screenshot is too large. Crop around the complete VDCode card and try again.")
		return
	_request_decode("", image)

func _build_ui() -> void:
	if prompt_edit != null:
		cached_prompt_text = prompt_edit.text
	var saved_prompt := cached_prompt_text

	for child in get_children():
		remove_child(child)
		child.queue_free()

	prompt_edit = null
	generate_button = null
	status_label = null
	decoded_preview = null
	read_inspector = null
	decode_status = null
	save_button = null

	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(root)

	if visual_style == VisualStyle.PROFESSIONAL:
		_build_professional_shell(root, saved_prompt)
	else:
		_build_simple_shell(root, saved_prompt)

	_update_count()

func _build_professional_shell(root: Control, saved_prompt: String) -> void:
	_add_canvas_background(root)

	var frame := HBoxContainer.new()
	frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	frame.add_theme_constant_override("separation", 0)
	root.add_child(frame)

	var sidebar := PanelContainer.new()
	sidebar.custom_minimum_size = Vector2(208, 0)
	sidebar.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SIDEBAR, COLOR_SIDEBAR, 0, 0))
	frame.add_child(sidebar)

	var sidebar_margin := MarginContainer.new()
	sidebar_margin.add_theme_constant_override("margin_left", 20)
	sidebar_margin.add_theme_constant_override("margin_right", 16)
	sidebar_margin.add_theme_constant_override("margin_top", 24)
	sidebar_margin.add_theme_constant_override("margin_bottom", 18)
	sidebar.add_child(sidebar_margin)

	var sidebar_content := VBoxContainer.new()
	sidebar_content.add_theme_constant_override("separation", 12)
	sidebar_margin.add_child(sidebar_content)

	var brand := _make_label("VDCode", 28, Color("#FFFFFF"), true)
	sidebar_content.add_child(brand)
	var brand_subtitle := _make_label("VISUAL DATA CODE", 10, Color("#9DB4BE"), true)
	sidebar_content.add_child(brand_subtitle)

	var brand_rule := HSeparator.new()
	sidebar_content.add_child(brand_rule)

	sidebar_content.add_child(_make_label("WORKSPACE", 10, Color("#8FA9B4"), true))
	_add_professional_nav(sidebar_content, "Create a card", "create")
	_add_professional_nav(sidebar_content, "Read a card", "decode")
	_add_professional_nav(sidebar_content, "About VDCode", "about")

	var sidebar_spacer := Control.new()
	sidebar_spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sidebar_content.add_child(sidebar_spacer)
	sidebar_content.add_child(_make_label("PRIVATE BY DESIGN", 10, Color("#9DB4BE"), true))
	sidebar_content.add_child(_make_label("Files are processed locally.\nNothing is uploaded.", 12, COLOR_SIDEBAR_TEXT, false))

	var main_column := VBoxContainer.new()
	main_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	main_column.add_theme_constant_override("separation", 0)
	frame.add_child(main_column)

	var top_bar := HBoxContainer.new()
	top_bar.custom_minimum_size = Vector2(0, 68)
	top_bar.add_theme_constant_override("separation", 12)
	main_column.add_child(top_bar)

	var top_margin := MarginContainer.new()
	top_margin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_margin.add_theme_constant_override("margin_left", 28)
	top_margin.add_theme_constant_override("margin_right", 28)
	top_margin.add_theme_constant_override("margin_top", 12)
	top_margin.add_theme_constant_override("margin_bottom", 8)
	top_bar.add_child(top_margin)

	var top_content := HBoxContainer.new()
	top_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_content.alignment = BoxContainer.ALIGNMENT_CENTER
	top_margin.add_child(top_content)

	var location_label := _make_label("VDCode  /  " + _page_title(), 13, COLOR_MUTED, false)
	location_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_content.add_child(location_label)
	_add_language_selector(top_content)

	var style_button := Button.new()
	style_button.text = tr("Switch to simple")
	style_button.custom_minimum_size = Vector2(142, 40)
	_style_button(style_button, "secondary")
	style_button.pressed.connect(_toggle_visual_style)
	top_content.add_child(style_button)

	var content_margin := MarginContainer.new()
	content_margin.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content_margin.add_theme_constant_override("margin_left", 28)
	content_margin.add_theme_constant_override("margin_right", 28)
	content_margin.add_theme_constant_override("margin_top", 12)
	content_margin.add_theme_constant_override("margin_bottom", 24)
	main_column.add_child(content_margin)

	var page_content := VBoxContainer.new()
	page_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	page_content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	page_content.add_theme_constant_override("separation", 16)
	content_margin.add_child(page_content)

	_build_current_page(page_content, saved_prompt, true)

func _build_simple_shell(root: Control, saved_prompt: String) -> void:
	_add_canvas_background(root)

	var outer_margin := MarginContainer.new()
	outer_margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	outer_margin.add_theme_constant_override("margin_left", 26)
	outer_margin.add_theme_constant_override("margin_right", 26)
	outer_margin.add_theme_constant_override("margin_top", 20)
	outer_margin.add_theme_constant_override("margin_bottom", 20)
	root.add_child(outer_margin)

	var layout := VBoxContainer.new()
	layout.add_theme_constant_override("separation", 14)
	outer_margin.add_child(layout)

	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 12)
	layout.add_child(header)

	var brand_stack := VBoxContainer.new()
	brand_stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	brand_stack.add_theme_constant_override("separation", 0)
	header.add_child(brand_stack)
	_add_language_selector(header)
	brand_stack.add_child(_make_label("VDCode", 26, COLOR_INK, true))
	brand_stack.add_child(_make_label("Visual Data Code · Local file tool", 12, COLOR_MUTED, false))

	var style_button := Button.new()
	style_button.text = tr("Switch to professional")
	style_button.custom_minimum_size = Vector2(176, 40)
	_style_button(style_button, "secondary")
	style_button.pressed.connect(_toggle_visual_style)
	header.add_child(style_button)

	var navigation := HBoxContainer.new()
	navigation.add_theme_constant_override("separation", 8)
	layout.add_child(navigation)
	_add_simple_nav(navigation, "Create", "create")
	_add_simple_nav(navigation, "Read", "decode")
	_add_simple_nav(navigation, "About", "about")

	var divider := HSeparator.new()
	layout.add_child(divider)

	var page_content := VBoxContainer.new()
	page_content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	page_content.add_theme_constant_override("separation", 14)
	layout.add_child(page_content)

	_build_current_page(page_content, saved_prompt, false)

	var footer := _make_label("Local processing · No account · No upload", 11, COLOR_MUTED, false)
	layout.add_child(footer)

func _build_current_page(container: VBoxContainer, saved_prompt: String, professional: bool) -> void:
	match current_page:
		"create":
			_build_create_page(container, saved_prompt, professional)
		"decode":
			_build_decode_page(container, professional)
		_:
			_build_about_page(container, professional)

func _build_create_page(container: VBoxContainer, saved_prompt: String, professional: bool) -> void:
	var heading := _make_label("Create a prompt card", 26 if professional else 23, COLOR_INK, true)
	container.add_child(heading)
	container.add_child(_make_label("Turn text into a visual card that can be saved and shared.", 13, COLOR_MUTED, false))

	var editor_card := PanelContainer.new()
	editor_card.size_flags_vertical = Control.SIZE_EXPAND_FILL
	editor_card.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SURFACE, COLOR_BORDER, 16, 18))
	container.add_child(editor_card)

	var editor_content := VBoxContainer.new()
	editor_content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	editor_content.add_theme_constant_override("separation", 12)
	editor_card.add_child(editor_content)

	var editor_header := HBoxContainer.new()
	editor_content.add_child(editor_header)
	var editor_title := _make_label("Your content", 16, COLOR_INK, true)
	editor_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	editor_header.add_child(editor_title)

	var import_button := Button.new()
	import_button.text = tr("Import text file")
	import_button.custom_minimum_size = Vector2(142, 38)
	_style_button(import_button, "secondary")
	import_button.pressed.connect(_on_import_pressed)
	editor_header.add_child(import_button)

	prompt_edit = FocusTextEdit.new()
	prompt_edit.placeholder_text = tr("Paste or type your prompt here…")
	prompt_edit.size_flags_vertical = Control.SIZE_EXPAND_FILL
	prompt_edit.custom_minimum_size = Vector2(0, 220 if professional else 190)
	prompt_edit.text = saved_prompt
	_style_text_edit(prompt_edit)
	prompt_edit.text_changed.connect(_update_count)
	editor_content.add_child(prompt_edit)

	var footer := HBoxContainer.new()
	footer.add_theme_constant_override("separation", 14)
	editor_content.add_child(footer)

	status_label = _make_label("", 12, COLOR_MUTED, false)
	status_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	footer.add_child(status_label)

	generate_button = Button.new()
	generate_button.text = tr("Generate card")
	generate_button.custom_minimum_size = Vector2(160, 44)
	_style_button(generate_button, "primary")
	generate_button.pressed.connect(_on_generate_pressed)
	footer.add_child(generate_button)

	if professional:
		var note := PanelContainer.new()
		note.add_theme_stylebox_override("panel", _make_panel_style(Color("#EAF3F5"), Color("#D4E5E9"), 12, 14))
		container.add_child(note)
		var note_text := _make_label("Plain mode is not encrypted. Anyone with the card may be able to read its contents.", 12, Color("#315866"), false)
		note_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		note.add_child(note_text)
	else:
		var plain_note := _make_label("Plain mode is not encrypted. Do not put secrets in a plain card.", 11, Color("#8A5B27"), false)
		container.add_child(plain_note)

func _on_generate_pressed() -> void:
	_update_count()
	var raw := _prompt_bytes()
	if not _can_generate(raw):
		return
	var generated := _render_card_preview(raw)
	if generated.is_empty():
		_show_message("Generation failed", "Could not generate a VDCode card. Check the local codec and try again.")
		return
	_show_card_preview(raw, generated["png"], generated["image"])

func _render_card_preview(raw: PackedByteArray) -> Dictionary:
	# Keep the intermediate PNG inside a uniquely named directory. The codec
	# refuses existing output files, so its output path must start absent.
	var reservation := FileAccess.create_temp(FileAccess.WRITE, "vdcode-preview", "tmp", true)
	if reservation == null:
		return {}
	var reservation_path := reservation.get_path_absolute()
	reservation.close()
	var directory := reservation_path + ".preview"
	if DirAccess.make_dir_absolute(directory) != OK:
		DirAccess.remove_absolute(reservation_path)
		return {}
	var output_path := directory.path_join("card.png")
	var result := _encode_card(raw, output_path)
	var png := FileAccess.get_file_as_bytes(output_path) if result.get("status") == "verified" else PackedByteArray()
	DirAccess.remove_absolute(output_path)
	DirAccess.remove_absolute(directory)
	DirAccess.remove_absolute(reservation_path)
	var image := Image.new()
	if png.is_empty() or image.load_png_from_buffer(png) != OK:
		return {}
	return {"png": png, "image": image}

func _show_card_preview(raw: PackedByteArray, png: PackedByteArray, image: Image) -> void:
	var dialog := AcceptDialog.new()
	dialog.title = tr("VDCode card preview")
	dialog.ok_button_text = tr("Close")
	add_child(dialog)

	var content := VBoxContainer.new()
	dialog.add_child(content)
	var info := Label.new()
	info.text = tr("Generated locally · %d UTF-8 bytes") % raw.size()
	content.add_child(info)
	var professional: bool = visual_style == VisualStyle.PROFESSIONAL
	if professional:
		var inspector := CardImageInspector.new()
		inspector.size_flags_vertical = Control.SIZE_EXPAND_FILL
		content.add_child(inspector)
		inspector.set_image(image)
	else:
		var picture := TextureRect.new()
		picture.texture = ImageTexture.create_from_image(image)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.size_flags_vertical = Control.SIZE_EXPAND_FILL
		picture.custom_minimum_size = Vector2(0, 290)
		content.add_child(picture)
	var feedback := Label.new()
	feedback.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(feedback)

	if OS.get_name() == "Windows":
		var copy_button := dialog.add_button(tr("Copy image"), true)
		copy_button.pressed.connect(func():
			if _copy_card_to_clipboard(png):
				feedback.text = tr("Image copied to clipboard.")
			else:
				feedback.text = tr("Could not copy the image. You can still save it as a PNG.")
		)
	var save_button_for_card := dialog.add_button(tr("Save PNG…"), true)
	save_button_for_card.pressed.connect(_choose_card_save.bind(dialog, feedback, png))
	dialog.confirmed.connect(dialog.queue_free)
	dialog.canceled.connect(dialog.queue_free)
	dialog.popup_centered_clamped(Vector2i(650, 590) if professional else Vector2i(430, 510), 0.92)

func _choose_card_save(preview: AcceptDialog, feedback: Label, png: PackedByteArray) -> void:
	var preview_size := preview.size
	preview.hide()
	var picker := FileDialog.new()
	picker.file_mode = FileDialog.FILE_MODE_SAVE_FILE
	picker.access = FileDialog.ACCESS_FILESYSTEM
	picker.add_filter("*.png", tr("PNG image"))
	_localize_file_dialog(picker, "Save PNG…")
	picker.current_file = "vdcode.png"
	add_child(picker)
	picker.file_selected.connect(func(path: String):
		feedback.text = tr("VDCode PNG saved.") if _save_preview_png(png, path) else tr("Could not save the PNG. Choose an unused filename and try again.")
		picker.queue_free()
		preview.popup_centered_clamped.call_deferred(preview_size, 0.92)
	)
	picker.canceled.connect(func():
		picker.queue_free()
		preview.popup_centered_clamped.call_deferred(preview_size, 0.92)
	)
	picker.popup_centered_ratio.call_deferred()

func _save_preview_png(png: PackedByteArray, path: String) -> bool:
	var result := _run_bridge_with_bytes("save-png", png, path)
	return result.get("status") == "verified"

func _copy_card_to_clipboard(png: PackedByteArray) -> bool:
	# Godot 4.6 can read clipboard pixels but has no bitmap clipboard setter.
	if OS.get_name() != "Windows":
		return false
	var file := FileAccess.create_temp(FileAccess.WRITE, "vdcode-copy", "png", true)
	if file == null:
		return false
	var path := file.get_path_absolute()
	var written := file.store_buffer(png)
	file.close()
	var exit_code := -1
	if written:
		var path_data := Marshalls.raw_to_base64(path.to_utf8_buffer())
		var command := """
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$path = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('%s'))
$image = [System.Drawing.Image]::FromFile($path)
try { [System.Windows.Forms.Clipboard]::SetImage($image) } finally { $image.Dispose() }
""" % path_data
		var encoded := Marshalls.raw_to_base64(command.to_utf16_buffer())
		exit_code = OS.execute("powershell.exe", PackedStringArray([
			"-NoLogo", "-NoProfile", "-NonInteractive", "-STA", "-EncodedCommand", encoded
		]), [], true)
	DirAccess.remove_absolute(path)
	return exit_code == 0

func _build_decode_page(container: VBoxContainer, professional: bool) -> void:
	if not professional:
		container.add_child(_make_label("Read a VDCode card", 23, COLOR_INK, true))
		container.add_child(_make_label("Open a card image to check it and view its recovered content.", 13, COLOR_MUTED, false))

	var action_card := PanelContainer.new()
	action_card.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SURFACE, COLOR_BORDER, 16, 18))
	container.add_child(action_card)

	var action_content := HBoxContainer.new()
	action_content.add_theme_constant_override("separation", 14)
	action_card.add_child(action_content)

	var action_text := VBoxContainer.new()
	action_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	action_text.add_theme_constant_override("separation", 4)
	action_content.add_child(action_text)
	action_text.add_child(_make_label("Choose a card image", 15, COLOR_INK, true))
	var formats := _make_label("Drop a PNG, JPG or BMP, or paste a screenshot.", 12, COLOR_MUTED, false)
	action_text.add_child(formats)

	var open_button := Button.new()
	open_button.text = tr("Open image")
	open_button.custom_minimum_size = Vector2(136, 42)
	_style_button(open_button, "primary")
	open_button.pressed.connect(_on_open_image_pressed)
	action_content.add_child(open_button)

	if DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
		var paste_button := Button.new()
		paste_button.text = tr("Paste screenshot")
		paste_button.custom_minimum_size = Vector2(136, 42)
		_style_button(paste_button, "secondary")
		paste_button.pressed.connect(_on_paste_image_pressed)
		action_content.add_child(paste_button)

	var results: Container = container
	if professional:
		var split := HSplitContainer.new()
		split.size_flags_vertical = Control.SIZE_EXPAND_FILL
		split.add_theme_constant_override("separation", 12)
		container.add_child(split)
		read_inspector = ReadInspector.new()
		split.add_child(read_inspector)
		_style_read_inspector()
		read_inspector.size_flags_stretch_ratio = 1.15
		results = split

	var result_card := PanelContainer.new()
	result_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	result_card.size_flags_vertical = Control.SIZE_EXPAND_FILL
	result_card.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SURFACE, COLOR_BORDER, 16, 18))
	results.add_child(result_card)

	var result_content := VBoxContainer.new()
	result_content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	result_content.add_theme_constant_override("separation", 10)
	result_card.add_child(result_content)

	var result_header := HFlowContainer.new()
	result_content.add_child(result_header)
	var result_title := _make_label("Recovered content", 15, COLOR_INK, true)
	result_title.custom_minimum_size.x = 118
	result_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	result_header.add_child(result_title)

	save_button = Button.new()
	save_button.text = tr("Save exact bytes")
	save_button.custom_minimum_size = Vector2(144, 38)
	_style_button(save_button, "secondary")
	save_button.pressed.connect(_on_save_exact_pressed)
	result_header.add_child(save_button)

	decoded_preview = FocusTextEdit.new()
	decoded_preview.editable = false
	decoded_preview.placeholder_text = tr("Verified content will appear here.")
	decoded_preview.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	decoded_preview.size_flags_vertical = Control.SIZE_EXPAND_FILL
	decoded_preview.custom_minimum_size = Vector2(0, 170)
	_style_text_edit(decoded_preview)
	result_content.add_child(decoded_preview)
	_refresh_decoded_controls()

	decode_status = _make_label("", 12, COLOR_MUTED, false)
	_refresh_decode_status()
	decode_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	result_content.add_child(decode_status)

func _style_read_inspector() -> void:
	read_inspector.summary.add_theme_color_override("font_color", COLOR_INK)
	read_inspector.metadata.add_theme_color_override("font_color", COLOR_MUTED)
	read_inspector.pixel_readout.add_theme_color_override("font_color", COLOR_INK)
	read_inspector.frame.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SIDEBAR, COLOR_BORDER, 10, 6))
	for control in read_inspector.toolbar.get_children():
		if control is Button:
			_style_button(control, "secondary")
	var toggle := read_inspector.grid_toggle
	_style_button(toggle, "secondary")
	toggle.add_theme_stylebox_override("pressed", _make_panel_style(COLOR_ACCENT, COLOR_ACCENT, 9, 10))
	toggle.add_theme_color_override("font_pressed_color", Color.WHITE)
	toggle.add_theme_color_override("font_hover_pressed_color", Color.WHITE)

func _build_about_page(container: VBoxContainer, professional: bool) -> void:
	container.add_child(_make_label("About VDCode", 26 if professional else 23, COLOR_INK, true))
	container.add_child(_make_label("A local-first visual data tool.", 13, COLOR_MUTED, false))

	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SURFACE, COLOR_BORDER, 16, 18))
	container.add_child(card)

	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 12)
	card.add_child(content)
	content.add_child(_make_label("Create", 16, COLOR_INK, true))
	content.add_child(_make_label("Convert text into a VDCode image, then save the image locally.", 13, COLOR_MUTED, false))
	content.add_child(_make_label("Read", 16, COLOR_INK, true))
	content.add_child(_make_label("Open a compatible image, verify it and view or save the recovered bytes.", 13, COLOR_MUTED, false))
	content.add_child(_make_label("Privacy", 16, COLOR_INK, true))
	content.add_child(_make_label("Processing happens on this device. Plain-mode cards are not encrypted. Do not put secrets in a plain card.", 13, COLOR_MUTED, false))
	content.add_child(_make_label("Safety", 16, COLOR_INK, true))
	content.add_child(_make_label("Recovered text is displayed as inert text. VDCode does not execute prompts or automatically open links.", 13, COLOR_MUTED, false))

func _add_professional_nav(parent: VBoxContainer, caption: String, page: String) -> void:
	var button := Button.new()
	button.text = tr(caption)
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.custom_minimum_size = Vector2(0, 44)
	button.toggle_mode = true
	button.button_pressed = current_page == page
	_style_button(button, "nav_active" if current_page == page else "nav")
	button.pressed.connect(_set_page.bind(page))
	parent.add_child(button)

func _add_simple_nav(parent: HBoxContainer, caption: String, page: String) -> void:
	var button := Button.new()
	button.text = tr(caption)
	button.custom_minimum_size = Vector2(112, 38)
	button.toggle_mode = true
	button.button_pressed = current_page == page
	_style_button(button, "primary" if current_page == page else "secondary")
	button.pressed.connect(_set_page.bind(page))
	parent.add_child(button)

func _set_page(page: String) -> void:
	current_page = page
	_build_ui()

func _toggle_visual_style() -> void:
	visual_style = VisualStyle.SIMPLE if visual_style == VisualStyle.PROFESSIONAL else VisualStyle.PROFESSIONAL
	_build_ui()

func _page_title() -> String:
	match current_page:
		"create":
			return tr("Create")
		"decode":
			return tr("Read")
		_:
			return tr("About")

func _add_canvas_background(root: Control) -> void:
	var background := ColorRect.new()
	background.color = COLOR_CANVAS
	background.mouse_filter = Control.MOUSE_FILTER_IGNORE
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(background)

func _make_label(caption: String, font_size: int, font_color: Color, bold: bool) -> Label:
	var label := Label.new()
	label.text = tr(caption)
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", font_color)
	if bold:
		label.add_theme_constant_override("outline_size", 1)
		label.add_theme_color_override("font_outline_color", font_color)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return label

func _make_panel_style(background: Color, border: Color, radius: int, padding: int) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = background
	style.border_color = border
	style.set_border_width_all(1 if border.a > 0.0 else 0)
	style.set_corner_radius_all(radius)
	style.content_margin_left = padding
	style.content_margin_right = padding
	style.content_margin_top = padding
	style.content_margin_bottom = padding
	return style

func _style_button(button: Button, kind: String) -> void:
	var background := COLOR_SURFACE
	var hover := Color("#EDF3F5")
	var pressed := Color("#E2ECEF")
	var border := COLOR_BORDER
	var foreground := COLOR_INK

	match kind:
		"primary":
			background = COLOR_ACCENT
			hover = COLOR_ACCENT_HOVER
			pressed = Color("#0D5968")
			border = COLOR_ACCENT
			foreground = Color("#FFFFFF")
		"nav":
			background = COLOR_SIDEBAR
			hover = Color("#203D4D")
			pressed = Color("#24495B")
			border = COLOR_SIDEBAR
			foreground = COLOR_SIDEBAR_TEXT
		"nav_active":
			background = Color("#24495B")
			hover = Color("#2A5265")
			pressed = Color("#2A5265")
			border = Color("#3C6B7D")
			foreground = Color("#FFFFFF")

	button.add_theme_stylebox_override("normal", _make_panel_style(background, border, 9, 10))
	button.add_theme_stylebox_override("hover", _make_panel_style(hover, border, 9, 10))
	button.add_theme_stylebox_override("pressed", _make_panel_style(pressed, border, 9, 10))
	button.add_theme_stylebox_override("disabled", _make_panel_style(Color("#E9EEF0"), Color("#E9EEF0"), 9, 10))
	var focus_style := _make_panel_style(background, COLOR_ACCENT, 9, 10)
	focus_style.set_border_width_all(2)
	button.add_theme_stylebox_override("focus", focus_style)
	button.add_theme_color_override("font_color", foreground)
	button.add_theme_color_override("font_hover_color", foreground)
	button.add_theme_color_override("font_focus_color", foreground)
	button.add_theme_color_override("font_pressed_color", foreground)
	button.add_theme_color_override("font_disabled_color", Color("#9AA8AE"))
	button.add_theme_font_size_override("font_size", 13)
	button.focus_mode = Control.FOCUS_ALL

func _style_text_edit(edit: TextEdit) -> void:
	edit.add_theme_stylebox_override("normal", _make_panel_style(Color("#FBFCFD"), COLOR_BORDER, 10, 12))
	edit.add_theme_stylebox_override("read_only", _make_panel_style(Color("#F6F9FA"), COLOR_BORDER, 10, 12))
	var focus_style := _make_panel_style(Color("#FBFCFD"), COLOR_ACCENT, 10, 12)
	focus_style.set_border_width_all(2)
	edit.add_theme_stylebox_override("focus", focus_style)
	edit.add_theme_color_override("font_color", COLOR_INK)
	edit.add_theme_color_override("font_placeholder_color", COLOR_MUTED)
	edit.add_theme_color_override("font_readonly_color", COLOR_INK)
	edit.add_theme_color_override("caret_color", COLOR_ACCENT)
	edit.add_theme_font_size_override("font_size", 14)
	edit.focus_mode = Control.FOCUS_ALL
