extends SceneTree

const APP_SCENE := preload("res://scenes/main_redesign.tscn")
const DecodeTestWaiter = preload("res://tests/decode_test_waiter.gd")
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(condition: bool, label: String) -> void:
	print("PASS: " if condition else "FAIL: ", label)
	if not condition:
		failures += 1

func _choose(app: Control, locale: String) -> void:
	var selector: OptionButton = app.language_selector
	for index in selector.item_count:
		if selector.get_item_metadata(index) == locale:
			selector.select(index)
			selector.item_selected.emit(index)
			return
	_check(false, "Language is available: " + locale)

func _check_share_layouts(app: Control) -> void:
	var original := root.size
	root.size = Vector2i(640, 480)
	var image := Image.create(720, 900, false, Image.FORMAT_L8)
	for locale in app.interface_languages.names:
		_choose(app, locale)
		for layout in ["simple", "advanced"]:
			await process_frame
			app._show_card_preview(PackedByteArray(), PackedByteArray(), image)
			var preview := app.get_child(-1) as AcceptDialog
			await process_frame
			await process_frame
			var hint := preview.find_child("ShareHint", true, false) as Label
			print("Share preview ", locale, " ", layout, " ", preview.position, " ", preview.size)
			_check(hint != null and hint.is_visible_in_tree() and hint.text.contains("PNG")
				and Rect2i(Vector2i.ZERO, root.size).encloses(Rect2i(preview.position, preview.size)),
				"%s %s sharing guidance fits the small viewport" % [locale, layout])
			preview.hide()
			preview.queue_free()
			app._toggle_visual_style()
	root.size = original
	await process_frame

func _run() -> void:
	root.size = Vector2i(1000, 720)
	var preferences := "user://language-test-%d.cfg" % Time.get_ticks_usec()
	var app = APP_SCENE.instantiate()
	app.interface_languages.preferences_path = preferences
	root.add_child(app)
	app._toggle_visual_style() # Explicitly open the existing professional inspector.
	await process_frame
	_check(TranslationServer.get_locale() == "en" and app.generate_button.text == "Generate card",
		"English is the default with no saved preference")
	_check(app.language_selector.item_count == app.interface_languages.names.size(),
		"Language menu lists the catalog's languages")

	app.prompt_edit.text = "Synthetic content"
	app.imported_display = app.prompt_edit.text
	var raw := PackedByteArray([239, 187, 191])
	raw.append_array("Synthetic content\r\n".to_utf8_buffer())
	app.imported_bytes = raw
	app.has_import_snapshot = true
	_choose(app, "zh_CN")
	await process_frame
	_check(app.generate_button.text == "生成卡片" and app.status_label.text.contains("保留导入的字节"),
		"Simplified Chinese updates the editor and formatted byte count")
	_check(app.prompt_edit.text == "Synthetic content" and app._prompt_bytes() == raw,
		"Language changes preserve the editor and original imported bytes")

	app._on_generate_pressed()
	_check(await DecodeTestWaiter.wait_for_idle(app), "generation finished before localized preview")
	var preview := app.get_child(-1) as AcceptDialog
	_check(preview != null and preview.title == "VDCode 卡片预览" and preview.ok_button_text == "关闭",
		"Card preview uses the selected language")
	if preview == null:
		quit(1)
		return
	var hint := preview.find_child("ShareHint", true, false) as Label
	_check(hint != null and hint.text.contains("文件附件"), "Preview recommends the original PNG attachment")
	preview.hide()
	var output: String = app.temp_dir.path_join("language-card-%d.png" % Time.get_ticks_usec())
	var result: Dictionary = app._encode_card(raw, output)
	_check(result.get("status") == "verified", "Actual codec created an image fixture")

	app._set_page("decode")
	app._decode_image_path(output)
	_check(await DecodeTestWaiter.wait_for_idle(app), "Read page decoding finished")
	var recovered: String = app.decoded_preview.text
	_check(app.has_decoded_payload and app.decoded_bytes == raw
		and app.decode_status.text.begins_with("已验证"), "Read page verifies in Simplified Chinese")
	_check(app.read_inspector.grid_toggle.text == "网格" and app.read_inspector.summary.text.contains("逆时针"),
		"Simplified Chinese inspection uses the verified result")
	_choose(app, "ja")
	await process_frame
	var read_hint := app.find_child("ReadHint", true, false) as Label
	_check(read_hint != null and read_hint.text.contains("元の PNG") and read_hint.text.contains("圧縮"),
		"Japanese Read distinguishes original PNG files from compressed photos")
	_check(app.current_page == "decode" and app.save_button.text == "復元バイト列を保存"
		and app.decode_status.text.begins_with("検証済み") and not app.save_button.disabled,
		"Japanese re-renders the existing Read page and verification status")
	_check(app.decoded_preview.text == recovered and app.decoded_bytes == raw,
		"Language change preserves verified text and exact bytes")
	_check(app.read_inspector.grid_toggle.text == "グリッド" and app.read_inspector.grid == 64,
		"Japanese inspection preserves the verified grid")
	app._toggle_visual_style()
	_check(app.save_button.text == "復元バイト列を保存" and app.language_selector.text == "日本語",
		"Simple layout also reflects the selected language")
	app._show_decode_failure("Could not read bridge output.")
	var failure := app.get_child(-1) as AcceptDialog
	_check(failure != null and failure.title == "デコードに失敗しました"
		and failure.dialog_text == "コーデックの出力を読み込めませんでした。", "Decode failure is localized")

	app.free()
	var restarted = APP_SCENE.instantiate()
	restarted.interface_languages.preferences_path = preferences
	root.add_child(restarted)
	await process_frame
	_check(restarted.generate_button.text == "カードを生成" and restarted.language_selector.text == "日本語",
		"A new scene restores the saved language preference")
	_choose(restarted, "en")
	await process_frame
	_check(restarted.generate_button.text == "Generate card", "Can switch back to English")
	await _check_share_layouts(restarted)
	restarted.interface_languages.save_locale("unknown")
	_check(restarted.interface_languages.saved_locale() == "en", "Unknown saved locale falls back to English")

	DirAccess.remove_absolute(preferences)
	DirAccess.remove_absolute(output)
	print("Interface language failures: ", failures)
	quit(0 if failures == 0 else 1)
