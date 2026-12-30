extends "res://scripts/main.gd"

# Two visual presentations share the exact same Prompt/Decode handlers and
# codec bridge from main.gd.
enum VisualStyle { PROFESSIONAL, SIMPLE }

const DesktopHelp = preload("res://scripts/desktop_help.gd")
const CopyJob = preload("res://scripts/desktop_copy_job.gd")
const CompareJob = preload("res://scripts/desktop_compare_job.gd")
const CreateJob = preload("res://scripts/desktop_create_job.gd")
const FocusTextEdit = preload("res://scripts/focus_text_edit.gd")
const InterfaceLanguages = preload("res://scripts/interface_languages.gd")
const CardImageInspector = preload("res://scripts/card_image_inspector.gd")
const CARD_IMAGE_EXTENSIONS := ["png", "jpg", "jpeg", "bmp"]
const MAX_CLIPBOARD_PIXELS := 16000000
const COPY_CLOSE_GRACE_MS := 2000

var visual_style = VisualStyle.SIMPLE
var current_page := "create"
var _show_welcome := false
var cached_prompt_text := ""
var interface_languages := InterfaceLanguages.new()
var language_selector: OptionButton
var cancel_button: Button
var compare_button: Button
var copy_digest_button: Button
var compare_note: Label
var _compare_job: CompareJob
var _comparison := {}
var _active_copy: CopyJob
var _auto_quit_before_copy := false
var _copy_close_until := 0
var _preview_copy: Button
var _preview_save: Button
var _preview_feedback: Label
var _source_buttons: Array[Button] = []
var _create_generation := 0
var _active_create: CreateJob
# A cancelled launcher can return after the next request. Keep polling it
# until its child exits. Cap overlapping work at two jobs.
var _create_jobs: Array[CreateJob] = []

const COLOR_CANVAS := Color("#F3F6F8")
const COLOR_SURFACE := Color("#FFFFFF")
const COLOR_INK := Color("#172B3A")
const COLOR_MUTED := Color("#526B7A")
const COLOR_ACCENT := Color("#167D91")
const COLOR_ACCENT_HOVER := Color("#126A7B")
const COLOR_BORDER := Color("#DCE5E9")
const COLOR_SIDEBAR := Color("#142B3A")
const COLOR_SIDEBAR_TEXT := Color("#DCE8EC")

func _ready() -> void:
	interface_languages.load_catalog()
	TranslationServer.set_locale(interface_languages.saved_locale())
	_show_welcome = interface_languages.first_preview_launch()
	super._ready()
	get_window().files_dropped.connect(_on_image_files_dropped)

func _notification(what: int) -> void:
	if what != NOTIFICATION_WM_CLOSE_REQUEST or _active_copy == null or not _auto_quit_before_copy:
		return
	# A launcher may still be inside OS.execute_with_pipe. Keep polling until
	# we own its handles and can reap its child, even after closing the preview.
	if _copy_close_until == 0:
		_copy_close_until = Time.get_ticks_msec() + COPY_CLOSE_GRACE_MS
		_active_copy.cancel()
		_copy_close_message("Stopping image copy…")

func _copy_close_message(message: String) -> void:
	if is_instance_valid(_preview_feedback) and _active_copy.generation == _create_generation \
			and _preview_feedback.is_visible_in_tree():
		_preview_feedback.text = tr(message)
	elif is_instance_valid(status_label):
		status_label.text = tr(message)

func _exit_tree() -> void:
	if _active_copy != null:
		# Forced scene removal cannot poll another frame. Join before freeing.
		get_tree().auto_accept_quit = _auto_quit_before_copy
		_active_copy.close()
		_active_copy = null
	if _compare_job != null:
		_compare_job.close()
		_compare_job = null
	_create_generation += 1
	_active_create = null
	for job in _create_jobs:
		job.cancel()
	for job in _create_jobs:
		job.close()
	_create_jobs.clear()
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
	_focus_language_selector.call_deferred()

func _focus_language_selector() -> void:
	# Switching density can rebuild the controls again before the next frame.
	if is_instance_valid(language_selector) and language_selector.is_inside_tree():
		language_selector.grab_focus()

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
	if _active_copy != null:
		_active_copy.cancel()
	_preview_copy = null
	_preview_feedback = null
	_preview_save = null
	if prompt_edit != null:
		cached_prompt_text = prompt_edit.text
	var saved_prompt := cached_prompt_text

	for child in get_children():
		remove_child(child)
		child.queue_free()

	_source_buttons.clear()
	cancel_button = null
	prompt_edit = null
	capacity_meter = null
	file_summary = null
	read_thumbnail = null
	generate_button = null
	status_label = null
	decoded_preview = null
	read_inspector = null
	compare_button = null
	copy_digest_button = null
	compare_note = null
	decode_status = null
	save_button = null

	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(root)

	_build_shell(root, saved_prompt)
	_update_count()

func _action(parent: Container, caption: String, callback: Callable, kind := "secondary") -> Button:
	var button := Button.new()
	button.text = tr(caption)
	_style_button(button, kind)
	button.pressed.connect(callback)
	parent.add_child(button)
	return button

func _build_shell(root: Control, saved_prompt: String) -> void:
	_add_canvas_background(root)
	var layout := VBoxContainer.new()
	layout.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layout.add_theme_constant_override("separation", 0)
	root.add_child(layout)

	var bar := PanelContainer.new()
	bar.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SIDEBAR, Color.TRANSPARENT, 0, 12))
	layout.add_child(bar)
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 8)
	bar.add_child(header)
	var help := _action(header, DesktopHelp.EDITION + "   ?", _open_help, "nav")
	help.name = "ProductHelp"
	help.tooltip_text = tr("About and help")
	help.accessibility_name = DesktopHelp.EDITION + " · " + help.tooltip_text
	help.add_theme_font_size_override("font_size", 15)
	for page in ["create", "decode"]:
		var label := "Create" if page == "create" else "Read"
		var tab := _action(header, label, _set_page.bind(page), "primary" if page == current_page else "nav")
		tab.custom_minimum_size.x = 68
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(spacer)
	var professional: bool = visual_style == VisualStyle.PROFESSIONAL
	_action(header, "Simple" if professional else "Advanced inspection", _toggle_visual_style, "nav_active")
	_add_language_selector(header)

	var margin := MarginContainer.new()
	margin.size_flags_vertical = Control.SIZE_EXPAND_FILL
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 16)
	layout.add_child(margin)
	var page_content := VBoxContainer.new()
	page_content.add_theme_constant_override("separation", 10)
	margin.add_child(page_content)
	if current_page == "decode":
		_build_decode_page(page_content, professional, root, margin)
	else:
		_build_create_page(page_content, saved_prompt)
	var carrier_note := CardProfile.CARRIER + " · " + tr(CardProfile.PROTECTION)
	page_content.add_child(_make_label(carrier_note, 12, Color("#83531F"), false))
	page_content.add_child(_make_label(CardProfile.RECOVERY, 12, COLOR_MUTED, false))

func _fit_reader(root: Control, margin: MarginContainer, page: VBoxContainer, title: Label, prompt: Label) -> void:
	# Keep the file extension, plaintext warning and recovery note in view.
	var compact := root.size.y < 580
	title.visible = not compact
	prompt.visible = not compact
	page.add_theme_constant_override("separation", 4 if compact else 10)
	for side in ["top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 5 if compact else 16)

func _open_help() -> void:
	if _has_open_dialog():
		return
	var help := DesktopHelp.new()
	var trigger := find_child("ProductHelp", true, false) as Button
	add_child(help)
	help.visibility_changed.connect(func():
		if not help.visible:
			help.queue_free()
			if is_instance_valid(trigger) and trigger.is_inside_tree():
				trigger.grab_focus.call_deferred()
	)
	var available := Vector2i(get_viewport_rect().size * 0.9)
	help.popup_centered(Vector2i(500, 330).min(available))

func _build_welcome(container: VBoxContainer) -> void:
	if not _show_welcome:
		return
	var tip := PanelContainer.new()
	tip.name = "Welcome"
	tip.add_theme_stylebox_override("panel", _make_panel_style(Color("#E3F6F1"), Color("#A0D6CE"), 10, 6))
	container.add_child(tip)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	tip.add_child(row)
	var note := _make_label("Create a PNG or read one to recover the original bytes. Cards are not encrypted.", 14, COLOR_INK, false)
	note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(note)
	_action(row, "Got it", func():
		_show_welcome = false
		tip.hide()
		if is_instance_valid(prompt_edit) and prompt_edit.is_visible_in_tree():
			prompt_edit.grab_focus()
		else:
			language_selector.grab_focus()
	)

func _build_create_page(container: VBoxContainer, saved_prompt: String) -> void:
	container.add_child(_make_label("Create a card", 23, COLOR_INK, true))
	_build_welcome(container)
	var panel := PanelContainer.new()
	panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	panel.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SURFACE, COLOR_BORDER, 14, 14))
	container.add_child(panel)
	var editor := VBoxContainer.new()
	editor.add_theme_constant_override("separation", 10)
	panel.add_child(editor)
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 8)
	editor.add_child(header)
	source_title = _make_label("", 15, COLOR_INK, true)
	source_title.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	source_title.autowrap_mode = TextServer.AUTOWRAP_OFF
	source_title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	source_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(source_title)
	edit_text_button = _action(header, "New text", _new_text)
	_source_buttons.append(edit_text_button)
	_source_buttons.append(_action(header, "Import file", _on_file_import_pressed))
	_source_buttons.append(_action(header, "Import text file", _on_import_pressed))

	prompt_edit = FocusTextEdit.new()
	prompt_edit.placeholder_text = tr("Type text here or import a file of any type.")
	prompt_edit.size_flags_vertical = Control.SIZE_EXPAND_FILL
	prompt_edit.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	prompt_edit.text = saved_prompt
	_style_text_edit(prompt_edit)
	prompt_edit.text_changed.connect(_update_count)
	editor.add_child(prompt_edit)
	file_summary = _make_label("", 14, COLOR_INK, false)
	file_summary.size_flags_vertical = Control.SIZE_EXPAND_FILL
	file_summary.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	file_summary.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	editor.add_child(file_summary)

	capacity_meter = ProgressBar.new()
	capacity_meter.show_percentage = false
	capacity_meter.max_value = MAX_PAYLOAD_BYTES
	capacity_meter.custom_minimum_size.y = 6
	capacity_meter.add_theme_stylebox_override("background", _make_panel_style(COLOR_BORDER, Color.TRANSPARENT, 3, 0))
	capacity_meter.add_theme_stylebox_override("fill", _make_panel_style(COLOR_ACCENT, Color.TRANSPARENT, 3, 0))
	editor.add_child(capacity_meter)
	var footer := HBoxContainer.new()
	footer.add_theme_constant_override("separation", 12)
	editor.add_child(footer)
	var labels := VBoxContainer.new()
	labels.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	footer.add_child(labels)
	capacity_label = _make_label("", 14, COLOR_ACCENT, true)
	labels.add_child(capacity_label)
	status_label = _make_label("", 12, COLOR_MUTED, false)
	labels.add_child(status_label)
	generate_button = _action(footer, "Generate card", _on_generate_pressed, "primary")
	generate_button.custom_minimum_size = Vector2(148, 42)
	cancel_button = _action(footer, "Cancel", _cancel_create)
	cancel_button.custom_minimum_size = generate_button.custom_minimum_size

func _update_count() -> void:
	super._update_count()
	if generate_button == null or cancel_button == null:
		return
	var busy := _active_create != null
	prompt_edit.editable = not busy and not is_file_source
	for button in _source_buttons:
		button.disabled = busy
	cancel_button.visible = busy
	generate_button.visible = not busy
	generate_button.disabled = generate_button.disabled or busy or _create_jobs.size() >= 2
	if busy:
		match _active_create.stage:
			CreateJob.Stage.PREPARING:
				status_label.text = tr("Preparing source bytes…")
			CreateJob.Stage.RUNNING:
				status_label.text = tr("Generating and reading back the PNG…")
			CreateJob.Stage.VERIFYING:
				status_label.text = tr("Checking bytes and SHA-256…")
	elif _create_jobs.size() >= 2:
		status_label.text = tr("Finishing cancellation…")

func _refresh_processing() -> void:
	set_process(_active_decode != null or _active_save != null or _compare_job != null \
		or _active_copy != null or not _create_jobs.is_empty())

func _process(delta: float) -> void:
	super._process(delta)
	if _active_copy != null:
		if _copy_close_until > 0 and Time.get_ticks_msec() >= _copy_close_until:
			_copy_close_until = 0
			_copy_close_message("Copy is still stopping. Close again when it finishes.")
		var copied := _active_copy.poll()
		if not copied.is_empty():
			_complete_image_copy(copied)
	if _compare_job != null:
		_advance_comparison()
	for job in _create_jobs.duplicate():
		var previous_stage: int = job.stage
		var result: Dictionary = job.poll()
		if not result.is_empty():
			_complete_create(job, result)
		elif job == _active_create and previous_stage != job.stage:
			_update_count()

func _make_create_job(request_id: int, raw: PackedByteArray) -> CreateJob:
	return CreateJob.new(request_id, raw)

func _on_generate_pressed() -> void:
	if current_page != "create" or _active_create != null or _create_jobs.size() >= 2 or _has_open_dialog():
		return
	_update_count()
	var raw := _prompt_bytes()
	if not _can_generate(raw):
		return
	_create_generation += 1
	var job := _make_create_job(_create_generation, raw)
	_active_create = job
	_create_jobs.append(job)
	_update_count()
	_refresh_processing()
	var result := job.start(_bridge_command(PackedStringArray()))
	if not result.is_empty():
		_complete_create(job, result)

func _cancel_create() -> void:
	if _active_create == null:
		return
	_create_generation += 1
	var job := _active_create
	_active_create = null
	job.cancel()
	_update_count()
	if _create_jobs.size() < 2:
		status_label.text = tr("Generation cancelled.")

func _complete_create(job: CreateJob, result: Dictionary) -> void:
	var at_limit := _create_jobs.size() >= 2
	_create_jobs.erase(job)
	_refresh_processing()
	if job != _active_create or job.generation != _create_generation:
		if at_limit and _active_create == null:
			_update_count()
		return
	_active_create = null
	_update_count()
	if result.get("status") != "verified":
		status_label.text = tr("Generation failed")
		_show_message("Generation failed", result.get("message", "Could not generate a VDCode card. Check the local codec and try again."))
		return
	_show_card_preview(job.source, result["png"], result["image"])

func _show_card_preview(raw: PackedByteArray, png: PackedByteArray, image: Image) -> void:
	var dialog := AcceptDialog.new()
	dialog.title = tr("VDCode card preview")
	dialog.ok_button_text = tr("Close")
	add_child(dialog)

	var content := VBoxContainer.new()
	dialog.add_child(content)
	var info := Label.new()
	info.text = tr("Verified PNG · %d bytes · SHA-256 matched") % raw.size()
	content.add_child(info)
	var professional: bool = visual_style == VisualStyle.PROFESSIONAL
	if professional:
		var inspector := CardImageInspector.new()
		inspector.size_flags_vertical = Control.SIZE_EXPAND_FILL
		content.add_child(inspector)
		# Allow a second toolbar row and feedback on a 480px-tall display.
		# The expanding canvas still fills the rest of a larger preview.
		inspector.canvas.custom_minimum_size.y = 165
		inspector.set_image(image)
	else:
		var picture := TextureRect.new()
		picture.texture = ImageTexture.create_from_image(image)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.size_flags_vertical = Control.SIZE_EXPAND_FILL
		picture.custom_minimum_size = Vector2(0, 250)
		content.add_child(picture)
	var share_hint := Label.new()
	share_hint.text = tr("Send the original PNG as a file attachment.")
	share_hint.add_theme_font_size_override("font_size", 14)
	share_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	share_hint.name = "ShareHint"
	share_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	# AcceptDialog measures the wrapped label before the first container
	# layout. Seed a usable width so it doesn't reserve one line per glyph.
	share_hint.size.x = 320
	content.add_child(share_hint)
	var feedback := Label.new()
	feedback.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(feedback)

	_preview_copy = null
	if _supports_image_copy():
		_preview_copy = dialog.add_button(tr("Copy image"), true)
		_preview_copy.pressed.connect(_start_image_copy.bind(dialog, png, _create_generation))
		dialog.visibility_changed.connect(_cancel_hidden_copy.bind(dialog, _create_generation))
	_preview_feedback = feedback
	_preview_save = dialog.add_button(tr("Save PNG…"), true)
	_preview_save.pressed.connect(_choose_card_save.bind(dialog, png, _create_generation))
	_refresh_save_controls()
	dialog.confirmed.connect(dialog.queue_free)
	dialog.canceled.connect(dialog.queue_free)
	dialog.popup_centered_clamped(Vector2i(650, 590) if professional else Vector2i(430, 510), 0.92)

func _choose_card_save(preview: AcceptDialog, png: PackedByteArray, revision: int) -> void:
	if _save_busy() or revision != _create_generation:
		return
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
		picker.queue_free()
		if revision != _create_generation or not is_instance_valid(preview) or not preview.is_inside_tree():
			return
		_preview_feedback.text = ""
		preview.popup_centered_clamped.call_deferred(preview_size, 0.92)
		_start_save(SaveJob.PNG, png, path, revision)
	, CONNECT_ONE_SHOT)
	picker.canceled.connect(func():
		picker.queue_free()
		preview.popup_centered_clamped.call_deferred(preview_size, 0.92)
	)
	picker.popup_centered_ratio.call_deferred()

func _save_busy() -> bool:
	# Only one publisher can own the window's close policy, even when
	# switching to Read while the old preview is still being cancelled.
	return super._save_busy() or _active_copy != null

func _refresh_save_controls() -> void:
	super._refresh_save_controls()
	var busy := _save_busy()
	if is_instance_valid(_preview_copy) and _preview_copy.is_inside_tree():
		_preview_copy.disabled = busy
		var copying := _active_copy != null and _active_copy.generation == _create_generation
		_preview_copy.text = tr("Copying image…") if copying else tr("Copy image")
	if is_instance_valid(_preview_save) and _preview_save.is_inside_tree():
		_preview_save.disabled = busy
		var current := _active_save != null and _active_save.operation == SaveJob.PNG \
			and _active_save.generation == _create_generation
		_preview_save.text = _save_progress() if current else tr("Save PNG…")

func _report_save(job: SaveJob, status: String) -> void:
	if job.operation != SaveJob.PNG or job.generation != _create_generation \
			or not is_instance_valid(_preview_feedback) or not _preview_feedback.is_inside_tree():
		super._report_save(job, status)
		return
	match status:
		SaveJob.SAVED:
			_preview_feedback.text = tr("VDCode PNG saved.")
		SaveJob.EXISTS:
			_preview_feedback.text = tr("The selected file already exists. Choose a new filename.")
		SaveJob.UNCONFIRMED:
			_preview_feedback.text = tr("Check the destination file before retrying.")
		_:
			_preview_feedback.text = tr("Could not save the PNG. Choose an unused filename and try again.")

func _supports_image_copy() -> bool:
	return OS.get_name() == "Windows"

func _image_copy_command() -> Dictionary:
	if OS.get_name() != "Windows":
		return {"status": "failure"}
	var powershell := OS.get_environment("SystemRoot").path_join("System32/WindowsPowerShell/v1.0/powershell.exe")
	if not powershell.is_absolute_path() or not FileAccess.file_exists(powershell):
		return {"status": "failure"}
	return {"executable": powershell, "arguments": PackedStringArray()}

func _make_copy_job(revision: int, png: PackedByteArray) -> CopyJob:
	return CopyJob.new(revision, png)

func _start_image_copy(preview: AcceptDialog, png: PackedByteArray, revision: int) -> void:
	if _save_busy() or revision != _create_generation \
			or not preview.visible or not preview.is_inside_tree():
		return
	_preview_feedback.text = tr("Keep the preview open until the image is copied.")
	_active_copy = _make_copy_job(revision, png)
	_auto_quit_before_copy = get_tree().auto_accept_quit
	get_tree().auto_accept_quit = false
	_refresh_save_controls()
	_refresh_processing()
	var result := _active_copy.start(_image_copy_command())
	if not result.is_empty():
		_complete_image_copy(result)

func _cancel_hidden_copy(preview: AcceptDialog, revision: int) -> void:
	if not preview.visible and _active_copy != null and _active_copy.generation == revision:
		_active_copy.cancel()

func _complete_image_copy(result: Dictionary) -> void:
	var revision := _active_copy.generation
	var close_requested := Time.get_ticks_msec() < _copy_close_until
	_copy_close_until = 0
	get_tree().auto_accept_quit = _auto_quit_before_copy
	_active_copy = null
	_refresh_save_controls()
	_refresh_processing()
	if is_instance_valid(status_label) and status_label.text in [tr("Stopping image copy…"),
			tr("Copy is still stopping. Close again when it finishes.")]:
		_update_count()
	if close_requested and not is_processing():
		_quit_after_copy_cleanup()
		return
	if revision != _create_generation or not is_instance_valid(_preview_feedback) \
			or not _preview_feedback.is_visible_in_tree():
		return
	if result.get("status") == "copied":
		_preview_feedback.text = tr("Image copied to clipboard.")
	else:
		_preview_feedback.text = tr("Could not confirm image copy. Try again or save as PNG.")

func _quit_after_copy_cleanup() -> void:
	get_tree().quit()

func _build_decode_page(container: VBoxContainer, professional: bool, root: Control, margin: MarginContainer) -> void:
	var title := _make_label("Read a card", 23, COLOR_INK, true)
	container.add_child(title)
	var action_card := PanelContainer.new()
	action_card.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SURFACE, COLOR_BORDER, 14, 8 if professional else 12))
	container.add_child(action_card)

	var action_content := HBoxContainer.new()
	action_content.add_theme_constant_override("separation", 14)
	action_card.add_child(action_content)

	var action_text := VBoxContainer.new()
	action_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	action_text.add_theme_constant_override("separation", 4)
	action_content.add_child(action_text)
	var prompt := _make_label("Choose a card image", 15, COLOR_INK, true)
	action_text.add_child(prompt)
	if professional:
		var fit := _fit_reader.bind(root, margin, container, title, prompt)
		root.resized.connect(fit)
		fit.call()
	var formats := _make_label("Open or drop the original PNG. Compressed photos may fail.", 12, COLOR_MUTED, false)
	formats.name = "ReadHint"
	formats.tooltip_text = tr("Drop a PNG, JPG or BMP, or paste a screenshot.")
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

	var split := HSplitContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 12)
	container.add_child(split)
	if professional:
		read_inspector = ReadInspector.new()
		split.add_child(read_inspector)
		_style_read_inspector()
		read_inspector.size_flags_stretch_ratio = 1.15
	else:
		read_thumbnail = TextureRect.new()
		read_thumbnail.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		read_thumbnail.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		read_thumbnail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		read_thumbnail.size_flags_stretch_ratio = 0.66
		split.add_child(read_thumbnail)
	var result_card := PanelContainer.new()
	result_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	result_card.size_flags_vertical = Control.SIZE_EXPAND_FILL
	result_card.add_theme_stylebox_override("panel", _make_panel_style(COLOR_SURFACE, COLOR_BORDER, 14, 12))
	split.add_child(result_card)

	var result_content := VBoxContainer.new()
	result_content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	result_content.add_theme_constant_override("separation", 5 if professional else 10)
	result_card.add_child(result_content)

	var result_header := HFlowContainer.new()
	result_content.add_child(result_header)
	var result_title := _make_label("Recovered content", 15, COLOR_INK, true)
	result_title.custom_minimum_size.x = 90 if professional else 118
	result_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	result_header.add_child(result_title)

	save_button = Button.new()
	save_button.text = tr("Save exact bytes")
	save_button.custom_minimum_size = Vector2(144, 38)
	_style_button(save_button, "secondary")
	save_button.pressed.connect(_on_save_exact_pressed)
	result_header.add_child(save_button)
	var reminder := _make_label("The card stores no filename. Choose the original extension when saving.", 12, COLOR_MUTED, false)
	result_content.add_child(reminder)

	decoded_preview = FocusTextEdit.new()
	decoded_preview.editable = false
	decoded_preview.placeholder_text = tr("Verified content will appear here.")
	decoded_preview.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	decoded_preview.size_flags_vertical = Control.SIZE_EXPAND_FILL
	decoded_preview.custom_minimum_size = Vector2(0, 54)
	_style_text_edit(decoded_preview)
	result_content.add_child(decoded_preview)

	decode_status = _make_label("", 12, COLOR_MUTED, false)
	_refresh_decode_status()
	decode_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	result_content.add_child(decode_status)
	if professional:
		decode_status.max_lines_visible = 3
		decode_status.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_build_byte_tools(result_content)
	_refresh_decoded_controls()

func _refresh_decode_status() -> void:
	super._refresh_decode_status()
	if decode_status == null or visual_style != VisualStyle.PROFESSIONAL:
		return
	decode_status.tooltip_text = decode_status.text
	if has_decoded_payload and decode_status_source.ends_with("SHA-256 %s") and decode_status_args.size() == 2:
		var digest := str(decode_status_args[1])
		decode_status.text = tr(decode_status_source) % [decode_status_args[0],
			"\n" + digest.left(32) + "\n" + digest.substr(32)]

func _build_byte_tools(parent: VBoxContainer) -> void:
	var actions := HBoxContainer.new()
	actions.add_theme_constant_override("separation", 6)
	parent.add_child(actions)
	compare_button = _action(actions, "Compare file…", _choose_reference_file)
	copy_digest_button = _action(actions, "Copy SHA-256", _copy_digest)
	var reset := Timer.new()
	reset.name = "ResetCaption"
	reset.one_shot = true
	copy_digest_button.add_child(reset)
	reset.timeout.connect(_reset_copy_caption)
	for button in [compare_button, copy_digest_button]:
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	compare_note = _make_label("", 12, COLOR_INK, false)
	compare_note.autowrap_mode = TextServer.AUTOWRAP_OFF
	compare_note.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	compare_note.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	parent.add_child(compare_note)

func _refresh_decoded_controls() -> void:
	super._refresh_decoded_controls()
	if not has_decoded_payload:
		_comparison = {}
	_refresh_byte_tools()

func _refresh_byte_tools() -> void:
	if compare_button == null:
		return
	compare_button.disabled = not has_decoded_payload or _compare_job != null
	copy_digest_button.disabled = not has_decoded_payload
	copy_digest_button.text = tr("Copy SHA-256")
	compare_note.visible = has_decoded_payload and not _comparison.is_empty()
	if not compare_note.visible:
		compare_note.text = ""
		compare_note.tooltip_text = ""
		return
	var message: String
	var color := COLOR_MUTED
	match _comparison.status:
		"pending":
			message = tr("Comparing…")
		"match":
			message = tr("Identical · %d bytes") % decoded_bytes.size()
			color = Color("#08664D")
		"length":
			message = tr("File %d B · card %d B") % [_comparison.length, decoded_bytes.size()]
			color = Color("#983919")
		"difference":
			message = tr("First difference at byte %d") % _comparison.byte
			color = Color("#983919")
		_:
			message = tr("Could not read file. Try again.")
			color = Color("#983919")
	compare_note.text = message + " · " + _comparison.filename
	compare_note.tooltip_text = compare_note.text
	compare_note.add_theme_color_override("font_color", color)

func _can_check_bytes() -> bool:
	return current_page == "decode" and visual_style == VisualStyle.PROFESSIONAL \
		and has_decoded_payload and not _has_open_dialog()

func _choose_reference_file() -> void:
	if not _can_check_bytes() or _compare_job != null:
		return
	var generation := decode_generation
	var dialog := FileDialog.new()
	dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	dialog.access = FileDialog.ACCESS_FILESYSTEM
	_localize_file_dialog(dialog, "Compare file…")
	add_child(dialog)
	_comparison = {}
	_refresh_byte_tools()
	dialog.canceled.connect(dialog.queue_free)
	dialog.file_selected.connect(func(path: String):
		dialog.hide()
		dialog.queue_free()
		if generation != decode_generation or not _can_check_bytes() or _compare_job != null:
			return
		_compare_job = CompareJob.new()
		_comparison = {"status": "pending", "filename": path.get_file()}
		if _compare_job.start(path, decoded_bytes, generation) != OK:
			_compare_job = null
			_comparison.status = "error"
		_refresh_byte_tools()
		_refresh_processing()
	, CONNECT_ONE_SHOT)
	dialog.popup_centered_ratio()

func _advance_comparison() -> void:
	var result := _compare_job.poll()
	if result.is_empty():
		return
	if _compare_job.generation == decode_generation and has_decoded_payload:
		_comparison = result
		_comparison.filename = _compare_job.filename
	_compare_job = null
	_refresh_byte_tools()
	_refresh_processing()

func _reset_copy_caption() -> void:
	if copy_digest_button != null:
		copy_digest_button.text = tr("Copy SHA-256")

func _copy_digest() -> void:
	if not _can_check_bytes():
		return
	var digest := CardProfile._digest(decoded_bytes)
	if not _write_digest(digest):
		_reset_copy_caption()
		_show_message("Copy SHA-256", "Could not confirm clipboard copy.")
		return
	copy_digest_button.text = tr("Copied")
	copy_digest_button.get_node("ResetCaption").start(1.8)

func _write_digest(digest: String) -> bool:
	if not DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
		return false
	DisplayServer.clipboard_set(digest)
	return DisplayServer.clipboard_get() == digest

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

func _set_page(page: String) -> void:
	if page == "decode":
		_cancel_create()
	current_page = "decode" if page == "decode" else "create"
	_build_ui()

func _toggle_visual_style() -> void:
	visual_style = VisualStyle.SIMPLE if visual_style == VisualStyle.PROFESSIONAL else VisualStyle.PROFESSIONAL
	_build_ui()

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
	var ring := Color("#9EEFDA") if kind in ["nav", "nav_active"] else Color("#0D5968")
	var focus_style := _make_panel_style(background, ring, 9, 10)
	focus_style.set_border_width_all(3)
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
