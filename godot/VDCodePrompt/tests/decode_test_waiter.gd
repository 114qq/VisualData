extends RefCounted

static func wait_for_idle(app: Node, timeout_msec: int = 30000) -> bool:
	var deadline := Time.get_ticks_msec() + timeout_msec
	while app.is_processing() and Time.get_ticks_msec() < deadline:
		await app.get_tree().process_frame
	return not app.is_processing()

static func process_has_exited(pid: int) -> bool:
	if pid <= 0:
		return false
	if OS.get_name() == "Linux":
		# Check independently of Godot's waitpid cache. A zombie still has
		# a procfs entry. Fail closed when procfs is unavailable.
		return DirAccess.dir_exists_absolute("/proc/%d" % OS.get_process_id()) \
			and not DirAccess.dir_exists_absolute("/proc/%d" % pid)
	return not OS.is_process_running(pid)
