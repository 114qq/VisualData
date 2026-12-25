extends RefCounted

# Experimental file-facing API for the native GDScript M001 codec.
# This wrapper is deliberately isolated from the production Create/Read UI.
const Codec = preload("res://scripts/m001_codec_native.gd")
const ImageCodec = preload("res://scripts/m001_image_native.gd")

const MAX_PAYLOAD_BYTES := 3313
const MAX_IMAGE_FILE_BYTES := 16000000

static func encode_bytes(payload: PackedByteArray, grid: int = 0, profile: int = 3, scale: int = 8) -> Dictionary:
	if payload.size() > MAX_PAYLOAD_BYTES:
		return _failure("payload exceeds 3313 bytes")
	if scale < 1 or scale > 64:
		return _failure("image scale out of range")
	var encoded := Codec.encode(payload, grid, profile)
	if not encoded.get("ok", false):
		return _failure(str(encoded.get("error", "native encoder failed")))
	var matrix_rows: Array[String] = encoded["matrix"]
	var image := ImageCodec.render_card(matrix_rows, scale)
	if image.is_empty():
		return _failure("native renderer could not create the PNG image")
	var png_bytes := image.save_png_to_buffer()
	if png_bytes.is_empty() or png_bytes.size() > MAX_IMAGE_FILE_BYTES:
		return _failure("PNG output size limit")
	var verification_image := Image.new()
	if verification_image.load_png_from_buffer(png_bytes) != OK or verification_image.is_empty():
		return _failure("generated PNG could not be reopened")
	var round_trip := ImageCodec.decode_image(verification_image)
	if not round_trip.get("ok", false) or round_trip.get("payload", PackedByteArray()) != payload:
		return _failure("generated PNG failed native byte-exact verification")
	return {
		"status": "verified",
		"png": png_bytes,
		"input_bytes": payload.size(),
		"input_sha256": Codec._sha256(payload).hex_encode(),
		"output_bytes": png_bytes.size(),
		"output_sha256": Codec._sha256(png_bytes).hex_encode(),
		"grid": int(encoded["grid"]),
		"profile": int(encoded["profile"]),
		"image_width": image.get_width(),
		"image_height": image.get_height()
	}

static func decode_image_bytes(image_bytes: PackedByteArray) -> Dictionary:
	var decoded := ImageCodec.decode_image_bytes(image_bytes)
	if not decoded.get("ok", false):
		return _failure(str(decoded.get("error", "image decode failed")))
	var payload: PackedByteArray = decoded["payload"]
	if payload.size() > MAX_PAYLOAD_BYTES:
		return _failure("decoded payload exceeds 3313 bytes")
	return {
		"status": "verified",
		"payload": payload,
		"output_bytes": payload.size(),
		"output_sha256": Codec._sha256(payload).hex_encode(),
		"grid": int(decoded.get("grid", -1)),
		"profile": int(decoded.get("profile", -1))
	}

static func encode_file(input_path: String, output_path: String, grid: int = 0, profile: int = 3, scale: int = 8) -> Dictionary:
	if input_path.is_empty() or output_path.is_empty():
		return _failure("input and output paths are required")
	if _same_path(input_path, output_path):
		return _failure("input and output paths must differ")
	if not FileAccess.file_exists(input_path):
		return _failure("input file not found")
	if FileAccess.file_exists(output_path):
		return _failure("output file already exists")

	var input := FileAccess.open(input_path, FileAccess.READ)
	if input == null:
		return _failure("input file could not be opened")
	var input_size := input.get_length()
	if input_size > MAX_PAYLOAD_BYTES:
		input.close()
		return _failure("payload exceeds 3313 bytes")
	var payload := input.get_buffer(input_size)
	var read_error := input.get_error()
	input.close()
	if payload.size() != input_size or read_error != OK:
		return _failure("input file could not be read completely")

	var encoded := Codec.encode(payload, grid, profile)
	if not encoded.get("ok", false):
		return _failure(str(encoded.get("error", "native encoder failed")))
	var matrix_rows: Array[String] = encoded["matrix"]
	var image := ImageCodec.render_card(matrix_rows, scale)
	if image.is_empty():
		return _failure("native renderer could not create the PNG image")

	# Recheck immediately before creating the output; the early check is only a fast failure.
	if FileAccess.file_exists(output_path):
		return _failure("output file already exists")
	var save_error := ImageCodec.save_png(image, output_path)
	if save_error != OK:
		if FileAccess.file_exists(output_path):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(output_path))
		return _failure("PNG output could not be saved")

	var round_trip := ImageCodec.load_and_decode(output_path)
	if not round_trip.get("ok", false) or round_trip.get("payload", PackedByteArray()) != payload:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(output_path))
		return _failure("saved PNG failed native byte-exact verification")

	var output := FileAccess.open(output_path, FileAccess.READ)
	if output == null:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(output_path))
		return _failure("saved PNG could not be reopened")
	var image_bytes := output.get_buffer(output.get_length())
	var output_error := output.get_error()
	output.close()
	if output_error != OK or image_bytes.is_empty() or image_bytes.size() > MAX_IMAGE_FILE_BYTES:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(output_path))
		return _failure("saved PNG failed output size or read validation")

	return {
		"status": "verified",
		"input_bytes": payload.size(),
		"input_sha256": Codec._sha256(payload).hex_encode(),
		"output_bytes": image_bytes.size(),
		"output_sha256": Codec._sha256(image_bytes).hex_encode(),
		"grid": int(encoded["grid"]),
		"profile": int(encoded["profile"]),
		"image_width": image.get_width(),
		"image_height": image.get_height()
	}

static func decode_file(image_path: String, output_path: String) -> Dictionary:
	if image_path.is_empty() or output_path.is_empty():
		return _failure("image and output paths are required")
	if _same_path(image_path, output_path):
		return _failure("image and output paths must differ")
	if not FileAccess.file_exists(image_path):
		return _failure("image file not found")
	if FileAccess.file_exists(output_path):
		return _failure("output file already exists")

	var image_file := FileAccess.open(image_path, FileAccess.READ)
	if image_file == null:
		return _failure("image file could not be opened")
	var image_size := image_file.get_length()
	image_file.close()
	if image_size <= 0 or image_size > MAX_IMAGE_FILE_BYTES:
		return _failure("image file size limit")

	var decoded := ImageCodec.load_and_decode(image_path)
	if not decoded.get("ok", false):
		return _failure(str(decoded.get("error", "image decode failed")))
	var payload: PackedByteArray = decoded["payload"]

	# Recheck after decode work so an output created while decoding is not truncated.
	if FileAccess.file_exists(output_path):
		return _failure("output file already exists")
	var output := FileAccess.open(output_path, FileAccess.WRITE)
	if output == null:
		return _failure("output file could not be created")
	output.store_buffer(payload)
	output.flush()
	var write_error := output.get_error()
	output.close()
	if write_error != OK:
		if FileAccess.file_exists(output_path):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(output_path))
		return _failure("recovered bytes could not be written")

	var verify := FileAccess.open(output_path, FileAccess.READ)
	if verify == null:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(output_path))
		return _failure("recovered output could not be reopened")
	var recovered := verify.get_buffer(verify.get_length())
	var verify_error := verify.get_error()
	verify.close()
	if verify_error != OK or recovered != payload:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(output_path))
		return _failure("recovered output failed byte-exact verification")

	return {
		"status": "verified",
		"output_bytes": recovered.size(),
		"output_sha256": Codec._sha256(recovered).hex_encode(),
		"grid": int(decoded.get("grid", -1)),
		"profile": int(decoded.get("profile", -1))
	}

static func _same_path(left: String, right: String) -> bool:
	var normalized_left := ProjectSettings.globalize_path(left).simplify_path()
	var normalized_right := ProjectSettings.globalize_path(right).simplify_path()
	# Windows paths are case-insensitive; reject aliases that differ only by case.
	if OS.get_name() == "Windows":
		normalized_left = normalized_left.to_lower()
		normalized_right = normalized_right.to_lower()
	return normalized_left == normalized_right

static func _failure(reason: String) -> Dictionary:
	return {"status": "failure", "reason": reason}
