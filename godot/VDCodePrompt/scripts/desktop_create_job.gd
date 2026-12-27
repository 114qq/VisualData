extends "res://scripts/desktop_codec_job.gd"

const MAX_PNG_BYTES := 16000000
const MAX_PIXELS := 16000000
const PREPARE_ERROR := "Could not prepare the source file."
const VERIFY_ERROR := "Could not verify the generated PNG."

var source: PackedByteArray

func _init(request_generation: int, raw: PackedByteArray) -> void:
	generation = request_generation
	source = raw.duplicate()

func _prepare() -> Dictionary:
	if source.size() > CardProfile.CAPACITY_BYTES:
		return _finish(_failure(PREPARE_ERROR))
	_preparation = Thread.new()
	if _preparation.start(_stage_source.bind(source, workspace.path_join("source.bin"))) != OK:
		_preparation = null
		return _finish(_failure(PREPARE_ERROR))
	return {}

func _stage_source(raw: PackedByteArray, path: String) -> String:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return PREPARE_ERROR
	var complete := file.store_buffer(raw) and file.get_position() == raw.size()
	file.close()
	return "" if complete else PREPARE_ERROR

func _arguments() -> PackedStringArray:
	return PackedStringArray(["encode", "--input", workspace.path_join("source.bin"),
		"--output", workspace.path_join("card.png")])

func _handle_reply(result: Dictionary, exit_code: int) -> Dictionary:
	if exit_code != 0 or str(result.get("status")) != "verified" or str(result.get("operation")) != "encode":
		return _finish(_failure(VERIFY_ERROR))
	# JSON numbers may be floats. Reject strings, containers and missing fields
	# before GDScript attempts a comparison between incompatible types.
	for key in ["input_bytes", "output_bytes"]:
		if typeof(result.get(key)) not in [TYPE_INT, TYPE_FLOAT]:
			return _finish(_failure(VERIFY_ERROR))
	for key in ["input_sha256", "verified_sha256", "output_sha256"]:
		if not result.get(key) is String:
			return _finish(_failure(VERIFY_ERROR))
	stage = Stage.VERIFYING
	_verification = Thread.new()
	if _verification.start(_verify.bind(source, workspace.path_join("card.png"), result)) != OK:
		_verification = null
		return _finish(_failure(VERIFY_ERROR))
	return {}

# The production bridge decodes the staged PNG and compares the actual bytes.
# Check the two payload digests and bind the preview to that exact PNG buffer.
func _verify(raw: PackedByteArray, path: String, result: Dictionary) -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return _failure(VERIFY_ERROR)
	var length := file.get_length()
	if length < 33 or length > MAX_PNG_BYTES or result.get("output_bytes") != length \
			or result.get("input_bytes") != raw.size():
		return _failure(VERIFY_ERROR)
	var png := file.get_buffer(length)
	file.close()
	if png.size() != length or not CardProfile.verified_preview(raw, png, result):
		return _failure(VERIFY_ERROR)
	# Bound the IHDR dimensions before any raster allocation.
	if png.slice(0, 16).hex_encode() != "89504e470d0a1a0a0000000d49484452":
		return _failure(VERIFY_ERROR)
	var header := StreamPeerBuffer.new()
	header.big_endian = true
	header.data_array = png.slice(16, 24)
	var width := header.get_u32()
	var height := header.get_u32()
	if width < 1 or height < 1 or width > 16384 or height > 16384 or width * height > MAX_PIXELS:
		return _failure(VERIFY_ERROR)
	var image := Image.new()
	if image.load_png_from_buffer(png) != OK or image.get_size() != Vector2i(width, height):
		return _failure(VERIFY_ERROR)
	return {"status": "verified", "png": png, "image": image}
