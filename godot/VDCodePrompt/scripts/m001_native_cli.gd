extends SceneTree

const Backend = preload("res://scripts/m001_native_backend.gd")

func _initialize() -> void:
	var result := _dispatch(OS.get_cmdline_user_args())
	var json_line := JSON.stringify(result)
	if result.get("status", "") == "verified":
		print(json_line)
		quit(0)
	else:
		printerr(json_line)
		quit(1)

func _dispatch(args: PackedStringArray) -> Dictionary:
	if args.is_empty():
		return _failure("usage: encode --input PATH --output PATH | decode --image PATH --output PATH")
	var operation := str(args[0])
	var options: Dictionary = {}
	var index := 1
	while index < args.size():
		var option := str(args[index])
		if not option.begins_with("--") or index + 1 >= args.size():
			return _failure("options must be --name PATH pairs", operation)
		if options.has(option):
			return _failure("duplicate option: " + option, operation)
		options[option] = _resolve_cli_path(str(args[index + 1]))
		index += 2
	if operation == "encode":
		if options.size() != 2 or not options.has("--input") or not options.has("--output"):
			return _failure("usage: encode --input PATH --output PATH", operation)
		return Backend.encode_file(str(options["--input"]), str(options["--output"]))
	if operation == "decode":
		if options.size() != 2 or not options.has("--image") or not options.has("--output"):
			return _failure("usage: decode --image PATH --output PATH", operation)
		return Backend.decode_file(str(options["--image"]), str(options["--output"]))
	return _failure("unsupported native operation", operation)

func _resolve_cli_path(path: String) -> String:
	if path.begins_with("res://") or path.begins_with("user://") or path.is_absolute_path():
		return path.simplify_path()
	# Match the Python bridge: relative paths are resolved from the caller's CWD,
	# not from the Godot project resource root.
	# Godot changes its process directory to --path; retain the caller's directory
	# through an explicit launcher environment value when bridge-compatible relative
	# paths are required. Fall back to the active Godot directory for direct use.
	var caller_directory := OS.get_environment("VDCODE_CALLER_CWD")
	if caller_directory.is_empty():
		var current_directory := DirAccess.open(".")
		if current_directory == null:
			return path
		caller_directory = current_directory.get_current_dir()
	return caller_directory.path_join(path).simplify_path()

func _failure(reason: String, operation: String = "") -> Dictionary:
	var result := {"status": "failure", "reason": reason}
	if not operation.is_empty():
		result["operation"] = operation
	return result
