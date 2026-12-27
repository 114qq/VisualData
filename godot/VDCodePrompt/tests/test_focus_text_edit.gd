extends SceneTree

const FocusTextEdit = preload("res://scripts/focus_text_edit.gd")

var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	get_root().size = Vector2i(800, 600)
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	get_root().add_child(root)

	var layout := VBoxContainer.new()
	layout.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(layout)

	var import_button := Button.new()
	import_button.text = "Import"
	layout.add_child(import_button)

	var editor := FocusTextEdit.new()
	editor.text = "original text"
	editor.custom_minimum_size = Vector2(400, 200)
	editor.size_flags_vertical = Control.SIZE_EXPAND_FILL
	layout.add_child(editor)

	var generate_button := Button.new()
	generate_button.text = "Generate"
	layout.add_child(generate_button)

	await process_frame
	editor.grab_focus()
	await process_frame
	failures += _check(editor.has_focus(), "editor can receive keyboard focus")

	_send_tab(false)
	await process_frame
	failures += _check(generate_button.has_focus(), "Tab moves focus from editor to Generate")
	failures += _check(editor.text == "original text", "Tab does not insert indentation")

	editor.grab_focus()
	await process_frame
	_send_tab(true)
	await process_frame
	failures += _check(import_button.has_focus(), "Shift+Tab moves focus from editor to Import")
	failures += _check(editor.text == "original text", "Shift+Tab does not insert indentation")

	root.queue_free()
	await process_frame
	if failures == 0:
		print("FocusTextEdit keyboard traversal: PASS")
		quit(0)
	else:
		push_error("FocusTextEdit keyboard traversal: %d failure(s)" % failures)
		quit(1)

func _send_tab(shift: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = KEY_TAB
	event.physical_keycode = KEY_TAB
	event.pressed = true
	event.shift_pressed = shift
	Input.parse_input_event(event)
	var release := event.duplicate() as InputEventKey
	release.pressed = false
	Input.parse_input_event(release)

func _check(condition: bool, label: String) -> int:
	if condition:
		print("PASS: " + label)
		return 0
	push_error("FAIL: " + label)
	return 1
