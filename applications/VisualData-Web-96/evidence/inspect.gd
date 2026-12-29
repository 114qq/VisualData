extends SceneTree

func _initialize() -> void:
	var pack := OS.get_cmdline_user_args()[0]
	if not ProjectSettings.load_resource_pack(pack):
		quit(1)
		return
	list_files("res://")
	quit()

func list_files(folder: String) -> void:
	for file in DirAccess.get_files_at(folder):
		var path := folder.path_join(file)
		if file != "inspect.gd":
			print(path, " ", FileAccess.get_sha256(path))
	for dir in DirAccess.get_directories_at(folder):
		list_files(folder.path_join(dir))
