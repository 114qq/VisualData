extends SceneTree

const Backend = preload("res://scripts/m001_native_backend.gd")

func _initialize() -> void:
	var result := _dispatch(OS.get_cmdline_user_args())
	print(JSON.stringify(result))
	quit(0 if result.get("status", "") == "verified" else 1)

func _dispatch(args: PackedStringArray) -> Dictionary:
	if args.size() != 5:
		return _failure("usage: encode --input PATH --output PATH | decode --image PATH --output PATH")
	var operation := args[0]
	if operation == "encode":
		if args[1] != "--input" or args[3] != "--output":
			return _failure("usage: encode --input PATH --output PATH")
		return Backend.encode_file(args[2], args[4])
	if operation == "decode":
		if args[1] != "--image" or args[3] != "--output":
			return _failure("usage: decode --image PATH --output PATH")
		return Backend.decode_file(args[2], args[4])
	return _failure("unsupported native operation")

func _failure(reason: String) -> Dictionary:
	return {"status": "failure", "reason": reason}
