extends RefCounted

static func wait_for_idle(app: Node, timeout_msec: int = 30000) -> bool:
	var deadline := Time.get_ticks_msec() + timeout_msec
	while app.is_processing() and Time.get_ticks_msec() < deadline:
		await app.get_tree().process_frame
	return not app.is_processing()
