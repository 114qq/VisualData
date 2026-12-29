extends SceneTree

# This test harness has no product scripts or UI scenes. Load the application
# exclusively from the release archive during the actual exercise.
func _initialize() -> void:
	var packer := PCKPacker.new()
	var args := OS.get_cmdline_user_args()
	if args.size() != 1 or packer.pck_start(args[0]) != OK:
		quit(1)
		return
	for entry in ["project.godot", "exchange.tscn", "exchange.gd"]:
		if packer.add_file("res://" + entry, ProjectSettings.globalize_path("res://" + entry)) != OK:
			quit(2)
			return
	if packer.add_file("res://.godot/global_script_class_cache.cfg",
			ProjectSettings.globalize_path("res://classes.cfg")) != OK:
		quit(3)
		return
	quit(packer.flush())
