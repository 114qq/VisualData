extends SceneTree

# Extract the exact build tool's license database on the packaging host.
# The editor can include libraries absent from individual export templates.
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var info := Engine.get_version_info()
	if args.size() != 1 or info.major != 4 or info.minor != 6 or info.patch != 3:
		push_error("Expected Godot 4.6.3 and one notice destination")
		quit(1)
		return
	var licenses := Engine.get_license_info()
	var credits := Engine.get_copyright_info()
	var text := Engine.get_license_text()
	if licenses.is_empty() or credits.is_empty() or text.is_empty():
		push_error("Incomplete engine license export")
		quit(1)
		return
	var file := FileAccess.open(args[0], FileAccess.WRITE)
	if file == null:
		push_error("Cannot open notice destination")
		quit(1)
		return
	file.store_line("Godot Engine · " + info.string + " · " + info.hash)
	file.store_line("Build-tool inventory. Individual export templates can use a subset.\n")
	file.store_line(text)
	file.store_line("\nEngine authors and teams\n")
	file.store_line(JSON.stringify(Engine.get_author_info(), "  "))
	file.store_line("\nThird-party attributions from the engine\n")
	file.store_line(JSON.stringify(credits, "  "))
	for name in licenses:
		file.store_line("\n---- " + str(name) + " ----\n")
		file.store_line(licenses[name])
	file.close()
	print("Engine notices: ", credits.size(), " attribution entries, ", licenses.size(), " license texts")
	quit(0)
