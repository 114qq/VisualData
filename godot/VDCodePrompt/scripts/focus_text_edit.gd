extends TextEdit

# Intercept plain Tab / Shift+Tab before the TextEdit GUI handler so the key
# traverses focus instead of inserting indentation. Other keys and modified
# Tab shortcuts continue through the native TextEdit input path.
func _input(event: InputEvent) -> void:
	if not has_focus() or not (event is InputEventKey):
		return
	var key_event := event as InputEventKey
	if not key_event.pressed or key_event.echo or key_event.keycode != KEY_TAB:
		return
	if key_event.ctrl_pressed or key_event.alt_pressed or key_event.meta_pressed:
		return

	var viewport := get_viewport()
	if viewport != null:
		viewport.set_input_as_handled()

	var next_control: Control
	if key_event.shift_pressed:
		next_control = find_prev_valid_focus()
	else:
		next_control = find_next_valid_focus()
	if next_control != null:
		next_control.grab_focus()
