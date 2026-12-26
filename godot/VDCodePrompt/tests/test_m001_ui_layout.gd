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
		if viewport_size == TEST_SIZES[0]:
			_dump_metrics(instance)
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
	failures += _check(instance.get("prompt_edit") is TextEdit, "Create tab owns a prompt TextEdit")
	failures += _check(instance.get("generate_button") is Button, "Create tab owns a Generate button")
	failures += _check(instance.get("decoded_preview") is TextEdit, "Decode tab owns a preview TextEdit")
	failures += _check(instance.get("save_button") is Button, "Decode tab owns a Save button")

	instance.queue_free()
	viewport.queue_free()
	await process_frame
	_finish()

func _dump_metrics(node: Node) -> void:
	if node is Control:
		var control := node as Control
		print("UI METRIC: ", control.get_path(), " rect=", control.get_global_rect(), " min=", control.get_combined_minimum_size())
	for child in node.get_children():
		_dump_metrics(child)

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
