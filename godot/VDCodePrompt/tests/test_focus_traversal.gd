extends SceneTree

const APP_SCENE := preload("res://scenes/main_redesign.tscn")
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(condition: bool, description: String) -> void:
	print("PASS: " if condition else "FAIL: ", description)
	if not condition:
		failures += 1

func _press(keycode: Key, shift := false, unicode := 0) -> void:
	var key := InputEventKey.new()
	key.keycode = keycode
	key.shift_pressed = shift
	key.unicode = unicode
	key.pressed = true
	Input.parse_input_event(key)
	Input.flush_buffered_events()
	var released := key.duplicate() as InputEventKey
	released.pressed = false
	Input.parse_input_event(released)
	Input.flush_buffered_events()

func _run() -> void:
	var app = APP_SCENE.instantiate()
	root.add_child(app)
	app._toggle_visual_style() # Explicitly open the existing professional inspector.
	for style in ["Professional", "Simple"]:
		app._set_page("create")
		await process_frame
		var editor: TextEdit = app.prompt_edit
		editor.grab_focus()
		_press(KEY_A, false, 97)
		_check(editor.text == "a", style + " ordinary typing")
		_press(KEY_TAB, false, 9)
		_check(app.generate_button.has_focus() and editor.text == "a", style + " Tab moves to Generate without inserting")
		_press(KEY_TAB, true)
		_check(editor.has_focus(), style + " Shift+Tab returns from Generate to editor")
		_press(KEY_TAB, true)
		var focus := root.gui_get_focus_owner() as Button
		_check(focus != null and focus.text == "Import text file" and editor.text == "a",
			style + " Shift+Tab moves from editor to Import without inserting")
		_press(KEY_TAB)
		_check(editor.has_focus() and editor.text == "a", style + " Tab returns from Import to editor")

		app.has_decoded_payload = true
		app.decoded_bytes = "Synthetic recovered content".to_utf8_buffer()
		app._set_page("decode")
		await process_frame
		var preview: TextEdit = app.decoded_preview
		preview.grab_focus()
		_press(KEY_A, false, 97)
		_check(not preview.editable and preview.text == "Synthetic recovered content", style + " preview remains read-only")
		_press(KEY_TAB, true)
		_check(app.save_button.has_focus(), style + " Shift+Tab moves from preview to Save")
		_press(KEY_TAB)
		_check(preview.has_focus(), style + " Tab returns from Save to preview")
		_press(KEY_TAB)
		_check(root.gui_get_focus_owner() != null and not preview.has_focus(), style + " Tab exits read-only preview")
		app._toggle_visual_style()
		app.cached_prompt_text = ""
	if failures == 0:
		print("Focus traversal regression: PASS (18 assertions)")
	else:
		push_error("Focus traversal regression: %d failure(s)" % failures)
	quit(0 if failures == 0 else 1)
