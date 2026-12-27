extends "res://scripts/desktop_codec_job.gd"

const MAX_CLIPBOARD_PNG_BYTES := 16000000

var _path: String
var _image: Image

func _init(request_generation: int, path: String, image: Image) -> void:
	generation = request_generation
	_path = path
	_image = image

func _prepare() -> Dictionary:
	if _image == null:
		return _launch()
	_preparation = Thread.new()
	var error := _preparation.start(_stage_image.bind(_image, workspace.path_join("clipboard.png")))
	_image = null
	if error != OK:
		_preparation = null
		return _finish(_failure("Could not prepare the screenshot. Crop around the complete card and try again."))
	_path = workspace.path_join("clipboard.png")
	return {}

func _arguments() -> PackedStringArray:
	return PackedStringArray(["decode", "--image", _path, "--output", workspace.path_join("decoded.bin"),
		"--inspect-raster", workspace.path_join("sampler.l8")])

func _handle_reply(result: Dictionary, exit_code: int) -> Dictionary:
	var reply_result: Dictionary
	if exit_code != 0 or result.get("status") != "verified":
		reply_result = {"status": "failure", "reason": str(result.get("reason", ""))}
	else:
		reply_result = _read_payload(result)
	if result.has("inspection") and not reply_result.has("message"):
		_attach_inspection(result["inspection"], reply_result)
	return _finish(reply_result)

func _attach_inspection(details: Dictionary, result: Dictionary) -> void:
	# These bytes come from the same grayscale array the codec sampled. Never
	# reopen the selected path, which may have changed while the job ran.
	var width := int(details.get("width", 0))
	var height := int(details.get("height", 0))
	if width < 1 or height < 1 or width > 16384 or height > 16384 or width * height > 16000000:
		return
	var file := FileAccess.open(workspace.path_join("sampler.l8"), FileAccess.READ)
	if file == null or file.get_length() != width * height:
		return
	var pixels := file.get_buffer(width * height)
	file.close()
	if pixels.size() != width * height:
		return
	result["image"] = Image.create_from_data(width, height, false, Image.FORMAT_L8, pixels)
	result["inspection"] = details if result["status"] == "verified" else {"trials": details.get("trials", 0)}

func _read_payload(result: Dictionary) -> Dictionary:
	var file := FileAccess.open(workspace.path_join("decoded.bin"), FileAccess.READ)
	if file == null or file.get_length() > CardProfile.CAPACITY_BYTES or file.get_length() != int(result.get("output_bytes", -1)):
		return _failure("Could not read bridge output.")
	var bytes := file.get_buffer(file.get_length())
	file.close()
	var hash := HashingContext.new()
	hash.start(HashingContext.HASH_SHA256)
	if not bytes.is_empty():
		hash.update(bytes)
	if bytes.size() != int(result["output_bytes"]) or hash.finish().hex_encode() != result.get("output_sha256", ""):
		return _failure("Could not read bridge output.")
	return {"status": "verified", "bytes": bytes, "sha256": result["output_sha256"]}

static func _stage_image(image: Image, path: String) -> String:
	# This thread works on its own clipboard image and files. It never touches UI nodes.
	var png := image.save_png_to_buffer()
	if png.is_empty() or png.size() > MAX_CLIPBOARD_PNG_BYTES:
		return "Could not prepare the screenshot. Crop around the complete card and try again."
	var output := FileAccess.open(path, FileAccess.WRITE)
	if output == null:
		return "Could not create a temporary file for the screenshot."
	var written := output.store_buffer(png)
	output.close()
	return "" if written else "Could not write a temporary file for the screenshot."
