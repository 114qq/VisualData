extends TextEdit

# Handle unmodified Tab traversal before TextEdit's native indentation.
# Leaving other events unhandled preserves native editing.
func _gui_input(event: InputEvent) -> void:
	if not event is InputEventKey:
		return
	var key_event := event as InputEventKey
	if not key_event.pressed or key_event.keycode != KEY_TAB:
		return
	if key_event.ctrl_pressed or key_event.alt_pressed or key_event.meta_pressed:
		return

	accept_event()
	if key_event.echo:
		return

	var next_control := find_prev_valid_focus() if key_event.shift_pressed else find_next_valid_focus()
	if next_control != null:
		next_control.grab_focus()
