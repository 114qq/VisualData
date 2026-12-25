extends TextEdit

# Treat Tab / Shift+Tab as focus traversal instead of inserting indentation.
# This keeps keyboard-only Create and Read workflows reachable.
func _gui_input(event: InputEvent) -> void:
	if event is InputEventKey:
		var key_event := event as InputEventKey
		if key_event.pressed and not key_event.echo and key_event.keycode == KEY_TAB:
			if key_event.ctrl_pressed or key_event.alt_pressed or key_event.meta_pressed:
				super._gui_input(event)
				return
			accept_event()
			var next_control: Control
			if key_event.shift_pressed:
				next_control = find_prev_valid_focus()
			else:
				next_control = find_next_valid_focus()
			if next_control != null:
				next_control.grab_focus()
			return
	super._gui_input(event)
