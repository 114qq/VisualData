extends SceneTree

const APP := preload("res://scenes/main_redesign.tscn")
const Help := preload("res://scripts/desktop_help.gd")
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
	print("PASS: " if ok else "FAIL: ", label)

func settle() -> void:
	for frame in 5:
		await process_frame

func _run() -> void:
	# Exporting selected scenes alone does not include this nested preload.
	var presets := ConfigFile.new()
	check(presets.load("res://export_presets.cfg") == OK, "Desktop export presets are readable")
	for section in ["preset.0", "preset.1"]:
		var files := str(presets.get_value(section, "include_filter", "")).split(",")
		check("scripts/desktop_help.gd" in files, section + " includes the help script")
	var prefix := "user://preview-help-%d" % Time.get_ticks_usec()
	var revision := prefix + ".txt"
	var commit := "0123456789abcdef0123456789abcdef01234567"
	check(Help.read_commit(revision) == "", "Absent metadata stays unknown")
	for value in [commit, "not a revision", "g".repeat(40), commit + "\n" + commit]:
		var f := FileAccess.open(revision, FileAccess.WRITE)
		f.store_line(value)
		f.close()
		check(Help.read_commit(revision) == (commit if value == commit else ""), "Source metadata guard")
	DirAccess.remove_absolute(revision)
	for language in ["en", "zh_CN", "ja"]:
		var prefs: String = prefix + "-" + language + ".cfg"
		var app = APP.instantiate()
		app.interface_languages.preferences_path = prefs
		app.interface_languages.save_locale(language)
		root.size = Vector2i(640, 480)
		root.add_child(app)
		await settle()
		var tip := app.find_child("Welcome", true, false) as PanelContainer
		var help := app.find_child("ProductHelp", true, false) as Button
		var bounds := Rect2(Vector2.ZERO, Vector2(root.size))
		check(tip != null and tip.visible and not app._has_open_dialog(), language + " non-blocking first run")
		check(bounds.encloses(app.language_selector.get_global_rect()) and bounds.encloses(app.generate_button.get_global_rect()), language + " compact layout")
		check(help != null and help.text.contains("VDCode") and help.text.contains("0.1 Preview") and not help.accessibility_name.is_empty(), language + " product identity")
		app.prompt_edit.text = "synthetic input"
		tip.get_child(0).get_child(1).pressed.emit()
		await settle()
		check(not tip.visible and app.prompt_edit.has_focus(), language + " dismiss returns to input")
		help.grab_focus()
		help.pressed.emit()
		await settle()
		var topics := app.find_child("HelpTopics", true, false) as OptionButton
		var answer := app.find_child("HelpAnswer", true, false) as Label
		check(topics != null and topics.item_count == 4 and app._has_open_dialog(), language + " local help")
		var dialog := topics.get_window()
		check(dialog.size.x <= root.size.x and dialog.size.y <= root.size.y - 40, language + " help fits compact window")
		for i in topics.item_count:
			topics.select(i)
			topics.item_selected.emit(i)
			await settle()
			var source: String = Help.TOPICS.values()[i]
			check(answer.text == app.tr(source) and (language == "en" or source != answer.text), language + " translated topic %d" % i)
		topics.get_window().hide()
		await settle()
		check(help.has_focus() and app.prompt_edit.text == "synthetic input", language + " close preserves text and focus")
		app._toggle_visual_style()
		await settle()
		check(app.find_child("Welcome", true, false) == null, language + " stays dismissed after rebuild")
		app.queue_free()
		await settle()
		var next = APP.instantiate()
		next.interface_languages.preferences_path = prefs
		root.add_child(next)
		await settle()
		check(next.find_child("Welcome", true, false) == null and TranslationServer.get_locale() == language, language + " returning user keeps locale")
		next.queue_free()
		await settle()
		DirAccess.remove_absolute(prefs)
	print("Preview help failures: ", failures)
	quit(0 if failures == 0 else 1)
