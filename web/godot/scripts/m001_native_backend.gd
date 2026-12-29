extends RefCounted

# Experimental native M001 byte, image and filesystem backend.
# Browser builds use the in-memory APIs; desktop file writes use atomic no-replace commit.
const Codec = preload("res://scripts/m001_codec_native.gd")
const ImageCodec = preload("res://scripts/m001_image_native.gd")

const MAX_PAYLOAD_BYTES := 3313
const MAX_IMAGE_FILE_BYTES := 16000000
const MAX_IMAGE_PIXELS := 16000000

static func encode_bytes(payload: PackedByteArray, grid: int = 0, profile: int = 3, scale: int = 8) -> Dictionary:
	if payload.size() > MAX_PAYLOAD_BYTES:
		return _failure("payload exceeds 3313 bytes", "encode")
	if scale < 1 or scale > 64:
		return _failure("image scale out of range", "encode")
	var encoded := Codec.encode(payload, grid, profile)
	if not encoded.get("ok", false):
		return _failure(str(encoded.get("error", "native encoder failed")), "encode")
	var matrix_rows: Array[String] = encoded["matrix"]
	var image := ImageCodec.render_card(matrix_rows, scale)
	if image.is_empty():
		return _failure("native renderer rejected image dimensions or could not create the PNG image", "encode")
	if image.get_width() * image.get_height() > MAX_IMAGE_PIXELS:
		return _failure("rendered image pixel limit", "encode")
	var png_bytes := image.save_png_to_buffer()
	if png_bytes.is_empty() or png_bytes.size() > MAX_IMAGE_FILE_BYTES:
		return _failure("PNG output size limit", "encode")
	var verification_image := Image.new()
	if verification_image.load_png_from_buffer(png_bytes) != OK or verification_image.is_empty():
		return _failure("generated PNG could not be reopened", "encode")
	var round_trip := ImageCodec.decode_image(verification_image)
	if not round_trip.get("ok", false) or round_trip.get("payload", PackedByteArray()) != payload:
		return _failure("generated PNG failed native byte-exact verification", "encode")
	return {
		"status": "verified",
		"operation": "encode",
		"png": png_bytes,
		"input_bytes": payload.size(),
		"input_sha256": Codec._sha256(payload).hex_encode(),
		"verified_sha256": Codec._sha256(round_trip["payload"]).hex_encode(),
		"output_bytes": png_bytes.size(),
		"output_sha256": Codec._sha256(png_bytes).hex_encode(),
		"grid": int(encoded["grid"]),
		"profile": int(encoded["profile"]),
		"image_width": image.get_width(),
		"image_height": image.get_height()
	}

static func decode_image_bytes(image_bytes: PackedByteArray, inspection: Dictionary = {}) -> Dictionary:
	inspection.clear()
	if image_bytes.is_empty() or image_bytes.size() > MAX_IMAGE_FILE_BYTES:
		return _failure("image file size limit", "decode")
	var decoded := ImageCodec.decode_image_bytes(image_bytes, inspection)
	if not decoded.get("ok", false):
		return _failure(str(decoded.get("error", "image decode failed")), "decode")
	var payload: PackedByteArray = decoded["payload"]
	if payload.size() > MAX_PAYLOAD_BYTES:
		return _failure("decoded payload exceeds 3313 bytes", "decode")
	return {
		"status": "verified",
		"operation": "decode",
		"payload": payload,
		"output_bytes": payload.size(),
		"output_sha256": Codec._sha256(payload).hex_encode(),
		"utf8": _is_valid_utf8(payload),
		"grid": int(decoded.get("grid", -1)),
		"profile": int(decoded.get("profile", -1))
	}

static func encode_file(input_path: String, output_path: String, grid: int = 0, profile: int = 3, scale: int = 8) -> Dictionary:
	if input_path.is_empty() or output_path.is_empty():
		return _failure("input and output paths are required", "encode")
	if _same_path(input_path, output_path):
		return _failure("input and output paths must differ", "encode")
	var input := _read_limited_file(input_path, MAX_PAYLOAD_BYTES, true)
	if not input.get("ok", false):
		return _failure(str(input.get("error", "input file could not be read")), "encode")
	var encoded := encode_bytes(input["bytes"], grid, profile, scale)
	if encoded.get("status", "") != "verified":
		return _failure(str(encoded.get("reason", "native encoder failed")), "encode")
	var committed := _write_new_file_exclusive(output_path, encoded["png"])
	if not committed.get("ok", false):
		return _failure(str(committed.get("error", "output file could not be committed")), "encode")
	return {
		"status": "verified",
		"operation": "encode",
		"input_bytes": int(encoded["input_bytes"]),
		"input_sha256": str(encoded["input_sha256"]),
		"output_bytes": int(encoded["output_bytes"]),
		"output_sha256": str(encoded["output_sha256"]),
		"output_path": str(committed["path"]),
		"grid": int(encoded["grid"]),
		"profile": int(encoded["profile"]),
		"image_width": int(encoded["image_width"]),
		"image_height": int(encoded["image_height"])
	}

static func decode_file(image_path: String, output_path: String) -> Dictionary:
	if image_path.is_empty() or output_path.is_empty():
		return _failure("image and output paths are required", "decode")
	if _same_path(image_path, output_path):
		return _failure("image and output paths must differ", "decode")
	var image_file := _read_limited_file(image_path, MAX_IMAGE_FILE_BYTES, false)
	if not image_file.get("ok", false):
		return _failure(str(image_file.get("error", "image file could not be read")), "decode")
	var decoded := decode_image_bytes(image_file["bytes"])
	if decoded.get("status", "") != "verified":
		return _failure(str(decoded.get("reason", "image decode failed")), "decode")
	var payload: PackedByteArray = decoded["payload"]
	var committed := _write_new_file_exclusive(output_path, payload)
	if not committed.get("ok", false):
		return _failure(str(committed.get("error", "output file could not be committed")), "decode")
	return {
		"status": "verified",
		"operation": "decode",
		"output_bytes": payload.size(),
		"output_sha256": str(decoded["output_sha256"]),
		"output_path": str(committed["path"]),
		"utf8": bool(decoded["utf8"]),
		"grid": int(decoded.get("grid", -1)),
		"profile": int(decoded.get("profile", -1))
	}

static func _read_limited_file(path: String, max_bytes: int, allow_empty: bool) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {"ok": false, "error": "input file not found"}
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return {"ok": false, "error": "input file could not be opened"}
	var file_size := file.get_length()
	if file_size < 0:
		file.close()
		return {"ok": false, "error": "input file size is invalid"}
	if file_size > max_bytes:
		file.close()
		return {"ok": false, "error": "input file exceeds %d bytes" % max_bytes}
	if file_size == 0 and not allow_empty:
		file.close()
		return {"ok": false, "error": "input file is empty"}
	var bytes := file.get_buffer(file_size)
	var read_error := file.get_error()
	file.close()
	if read_error != OK or bytes.size() != file_size:
		return {"ok": false, "error": "input file could not be read completely"}
	return {"ok": true, "bytes": bytes}

static func _write_new_file_exclusive(output_path: String, bytes: PackedByteArray) -> Dictionary:
	if output_path.is_empty() or bytes.size() > MAX_IMAGE_FILE_BYTES:
		return {"ok": false, "error": "output path or size is invalid"}
	var destination := ProjectSettings.globalize_path(output_path).simplify_path()
	var parent := destination.get_base_dir()
	if not DirAccess.dir_exists_absolute(parent):
		return {"ok": false, "error": "output directory does not exist"}
	if FileAccess.file_exists(destination) or DirAccess.dir_exists_absolute(destination):
		return {"ok": false, "error": "output file already exists"}

	# Stage and verify bytes first. Final creation uses a platform atomic no-replace
	# primitive: POSIX link(2), or Windows File.Move within the destination directory.
	var staging := FileAccess.create_temp(FileAccess.WRITE, "vdcode-stage", ".tmp", true)
	if staging == null:
		return {"ok": false, "error": "temporary staging file could not be created"}
	var staging_path := staging.get_path_absolute()
	staging.store_buffer(bytes)
	staging.flush()
	var staging_error := staging.get_error()
	var staging_length := staging.get_length()
	staging.close()
	if staging_error != OK or staging_length != bytes.size():
		DirAccess.remove_absolute(staging_path)
		return {"ok": false, "error": "temporary staging write was incomplete"}
	var staged_check := FileAccess.open(staging_path, FileAccess.READ)
	if staged_check == null:
		DirAccess.remove_absolute(staging_path)
		return {"ok": false, "error": "temporary staging file could not be reopened"}
	var staged_bytes := staged_check.get_buffer(staged_check.get_length())
	var staged_error := staged_check.get_error()
	staged_check.close()
	if staged_error != OK or staged_bytes != bytes:
		DirAccess.remove_absolute(staging_path)
		return {"ok": false, "error": "temporary staging file failed byte verification"}

	var commit_error := _atomic_commit_no_replace(staging_path, destination)
	DirAccess.remove_absolute(staging_path)
	if commit_error != OK:
		return {"ok": false, "error": "atomic no-overwrite output commit failed"}
	return {"ok": true, "path": destination}

static func _atomic_commit_no_replace(source_path: String, destination_path: String) -> int:
	if OS.get_name() == "Windows":
		var source_b64 := Marshalls.raw_to_base64(source_path.to_utf8_buffer())
		var destination_b64 := Marshalls.raw_to_base64(destination_path.to_utf8_buffer())
		var script := """
$ErrorActionPreference = 'Stop'
$src = [System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('__SOURCE_B64__'))
$dst = [System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('__DEST_B64__'))
$dir = [System.IO.Path]::GetDirectoryName($dst)
$tmp = [System.IO.Path]::Combine($dir, '.vdcode.' + [Guid]::NewGuid().ToString('N') + '.tmp')
$created = $false
try {
    $source = [System.IO.File]::Open($src, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::Read)
    try {
        $target = [System.IO.File]::Open($tmp, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
        $created = $true
        try {
            $source.CopyTo($target)
            $target.Flush($true)
        } finally {
            $target.Dispose()
        }
    } finally {
        $source.Dispose()
    }
    [System.IO.File]::Move($tmp, $dst)
} catch {
    if ($created -and [System.IO.File]::Exists($tmp)) { [System.IO.File]::Delete($tmp) }
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}
"""
		script = script.replace("__SOURCE_B64__", source_b64).replace("__DEST_B64__", destination_b64)
		var windows_output: Array = []
		var windows_exit := OS.execute("powershell.exe", PackedStringArray([
			"-NoLogo", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script
		]), windows_output, true)
		return OK if windows_exit == 0 else ERR_CANT_CREATE
	if OS.get_name() == "Linux" or OS.get_name() == "macOS" or OS.get_name() == "FreeBSD":
		# Execute a temporary script file rather than passing shell source through
		# OS.execute()'s captured-output wrapper. That wrapper adds a shell layer;
		# inline $dir/$tmp expressions were expanded by the outer shell on Linux.
		var script := "set -eu\nsource_path=" + _shell_quote(source_path) + "\ndestination_path=" + _shell_quote(destination_path) + "\ndir=$(dirname \"$destination_path\")\ntmp=$(mktemp \"$dir/.vdcode.XXXXXX\")\ntrap 'rm -f \"$tmp\"' EXIT HUP INT TERM\ncat \"$source_path\" > \"$tmp\"\nlink \"$tmp\" \"$destination_path\"\n"
		var helper := FileAccess.create_temp(FileAccess.WRITE, "vdcode-commit", ".sh", true)
		if helper == null:
			return ERR_CANT_CREATE
		var helper_path := helper.get_path_absolute()
		helper.store_string(script)
		helper.flush()
		var helper_error := helper.get_error()
		helper.close()
		if helper_error != OK:
			DirAccess.remove_absolute(helper_path)
			return ERR_CANT_CREATE
		var posix_output: Array = []
		var posix_exit := OS.execute("/bin/sh", PackedStringArray([helper_path]), posix_output, true)
		DirAccess.remove_absolute(helper_path)
		return OK if posix_exit == 0 else ERR_CANT_CREATE
	return ERR_UNAVAILABLE

static func _shell_quote(value: String) -> String:
	return "'" + value.replace("'", "'\\''") + "'"

static func _same_path(left: String, right: String) -> bool:
	var normalized_left := ProjectSettings.globalize_path(left).simplify_path()
	var normalized_right := ProjectSettings.globalize_path(right).simplify_path()
	if OS.get_name() == "Windows":
		normalized_left = normalized_left.to_lower()
		normalized_right = normalized_right.to_lower()
	return normalized_left == normalized_right

# Validate Unicode scalar values directly. String conversion may strip a leading
# UTF-8 BOM or replace malformed bytes, so conversion equality is not validation.
static func _is_valid_utf8(raw: PackedByteArray) -> bool:
	var index := 0
	while index < raw.size():
		var first := raw[index]
		var length := 1
		var lower := 0x80
		var upper := 0xbf
		if first < 0x80:
			index += 1
			continue
		elif first >= 0xc2 and first <= 0xdf:
			length = 2
		elif first >= 0xe0 and first <= 0xef:
			length = 3
			if first == 0xe0:
				lower = 0xa0
			elif first == 0xed:
				upper = 0x9f
		elif first >= 0xf0 and first <= 0xf4:
			length = 4
			if first == 0xf0:
				lower = 0x90
			elif first == 0xf4:
				upper = 0x8f
		else:
			return false
		if index + length > raw.size():
			return false
		if raw[index + 1] < lower or raw[index + 1] > upper:
			return false
		for continuation in range(index + 2, index + length):
			if raw[continuation] < 0x80 or raw[continuation] > 0xbf:
				return false
		index += length
	return true

static func _failure(reason: String, operation: String = "") -> Dictionary:
	var result := {"status": "failure", "reason": reason}
	if not operation.is_empty():
		result["operation"] = operation
	return result
