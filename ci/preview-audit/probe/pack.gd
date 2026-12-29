extends SceneTree

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var pack := PCKPacker.new()
	if args.size() != 1 or pack.pck_start(args[0]) != OK:
		quit(1)
		return
	for file: String in ["project.godot", "probe.tscn", "probe.gd"]:
		var path := "res://" + file
		if pack.add_file(path, ProjectSettings.globalize_path(path)) != OK:
			quit(2)
			return
	if pack.add_file("res://.godot/global_script_class_cache.cfg",
			ProjectSettings.globalize_path("res://classes.cfg")) != OK:
		quit(3)
		return
	quit(pack.flush())
