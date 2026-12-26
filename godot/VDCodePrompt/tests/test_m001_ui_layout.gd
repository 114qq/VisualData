extends SceneTree

var failures := 0
const TEST_SIZES := [
	Vector2i(640, 480),
	Vector2i(800, 600),
	Vector2i(1000, 720),
	Vector2i(1280, 720),
	Vector2i(1920, 1080),
]

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	failures += _check(
		bool(ProjectSettings.get_setting("display/window/dpi/allow_hidpi", false)),
		"project explicitly enables HiDPI support"
	)
	var packed := load("res://scenes/main.tscn") as PackedScene
	failures += _check(packed != null, "load main UI scene")
	if packed == null:
		_finish()
		return

	var viewport := SubViewport.new()
	viewport.disable_3d = true
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	viewport.size = TEST_SIZES[0]
	root.add_child(viewport)
	var instance := packed.instantiate() as Control
	viewport.add_child(instance)
	await process_frame
	await process_frame

	var tabs := _find_tabs(instance)
	failures += _check(tabs != null, "main UI contains a TabContainer")
	if tabs == null:
		_finish()
		return
	failures += _check(tabs.get_tab_count() == 2, "main UI exposes Create and Decode tabs")

	for viewport_size in TEST_SIZES:
		viewport.size = viewport_size
		await process_frame
		await process_frame
		var label := "%dx%d" % [viewport_size.x, viewport_size.y]
		var root_rect := instance.get_global_rect()
		failures += _check(
			root_rect.size.x >= float(viewport_size.x - 1)
			and root_rect.size.y >= float(viewport_size.y - 1),
			"root fills viewport at " + label
		)
		for tab_index in range(tabs.get_tab_count()):
			tabs.current_tab = tab_index
			await process_frame
			await process_frame
			var tab_name := "Create" if tab_index == 0 else "Decode"
			_check_layout(instance, viewport_size, label + " / " + tab_name)

	# Node names are not part of the external contract; verify the functional controls
	# through their owning script fields instead of relying on generated child paths.
	var prompt_edit := instance.get("prompt_edit") as TextEdit
	var generate_button := instance.get("generate_button") as Button
	var status_label := instance.get("status_label") as Label
	var decoded_preview := instance.get("decoded_preview") as TextEdit
	var save_button := instance.get("save_button") as Button
	var decode_status := instance.get("decode_status") as Label
	failures += _check(prompt_edit != null, "Create tab owns a prompt TextEdit")
	failures += _check(generate_button != null, "Create tab owns a Generate button")
	failures += _check(status_label != null, "Create tab owns a status Label")
	failures += _check(decoded_preview != null, "Decode tab owns a preview TextEdit")
	failures += _check(save_button != null, "Decode tab owns a Save button")
	failures += _check(decode_status != null, "Decode tab owns a status Label")
	if prompt_edit != null and generate_button != null and status_label != null:
		tabs.current_tab = 0
		await process_frame
		prompt_edit.text = "UI ✓"
		instance.call("_update_count")
		failures += _check(status_label.text.contains("6 UTF-8 bytes"), "prompt edits refresh the UTF-8 byte count")
		failures += _check(not generate_button.disabled, "Generate button remains available for an empty or valid prompt")
		failures += _check(
			generate_button.pressed.is_connected(Callable(instance, "_on_generate_pressed")),
			"Generate button is connected to the production handler"
		)
		failures += _check(
			status_label.autowrap_mode == TextServer.AUTOWRAP_WORD_SMART,
			"Create status label wraps long status text"
		)
	if decoded_preview != null:
		failures += _check(not decoded_preview.editable, "Decode preview is read-only")
	if save_button != null:
		failures += _check(save_button.disabled, "Save button starts disabled until bytes are decoded")
		failures += _check(
			save_button.pressed.is_connected(Callable(instance, "_on_save_exact_pressed")),
			"Save button is connected to the production handler"
		)
	if decode_status != null:
		failures += _check(
			decode_status.autowrap_mode == TextServer.AUTOWRAP_WORD_SMART,
			"Decode status label wraps long status text"
		)

	instance.queue_free()
	viewport.queue_free()
	await process_frame
	_finish()

func _find_tabs(node: Node) -> TabContainer:
	if node is TabContainer:
		return node as TabContainer
	for child in node.get_children():
		var found := _find_tabs(child)
		if found != null:
			return found
	return null

func _check_layout(node: Node, viewport_size: Vector2i, context: String) -> void:
	if node is Control:
		var control := node as Control
		if control.is_visible_in_tree():
			var rect := control.get_global_rect()
			failures += _check(
				rect.size.x > 0.5 and rect.size.y > 0.5,
				context + ": " + str(control.get_path()) + " has non-zero layout size"
			)
			failures += _check(
				rect.position.x >= -1.0 and rect.position.y >= -1.0
				and rect.end.x <= float(viewport_size.x) + 1.0
				and rect.end.y <= float(viewport_size.y) + 1.0,
				context + ": " + str(control.get_path()) + " stays inside viewport; rect=" + str(rect) + " viewport=" + str(viewport_size) + " min=" + str(control.get_combined_minimum_size())
			)
			if control is VBoxContainer or control is HBoxContainer:
				_check_sibling_overlap(control, context)
	for child in node.get_children():
		_check_layout(child, viewport_size, context)

func _check_sibling_overlap(container: Control, context: String) -> void:
	var controls: Array[Control] = []
	for child in container.get_children():
		if child is Control and (child as Control).is_visible_in_tree():
			controls.append(child as Control)
	for left_index in range(controls.size()):
		for right_index in range(left_index + 1, controls.size()):
			var overlap := controls[left_index].get_global_rect().intersection(
				controls[right_index].get_global_rect()
			)
			failures += _check(
				overlap.size.x <= 1.0 or overlap.size.y <= 1.0,
				context + ": sibling controls do not overlap in " + str(container.get_path())
			)

func _check(condition: bool, description: String) -> int:
	if condition:
		return 0
	failures += 0
	push_error("FAIL: " + description)
	return 1

func _finish() -> void:
	if failures == 0:
		print("M001 UI layout regression: PASS (5 viewport sizes x 2 tabs; bounds and sibling overlap)")
	else:
		push_error("M001 UI layout regression: %d failures" % failures)
	quit(1 if failures > 0 else 0)
