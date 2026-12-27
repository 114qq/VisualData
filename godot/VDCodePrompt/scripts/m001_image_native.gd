extends RefCounted

const Codec = preload("res://scripts/m001_codec_native.gd")
const GRID_SIZES := [64, 96, 128, 192]
const MAX_IMAGE_PIXELS := 16000000
const MAX_FILE_BYTES := 16000000

static func render_matrix(matrix_rows: Array[String], scale: int = 8) -> Image:
	if matrix_rows.is_empty() or scale < 1 or scale > 64:
		return Image.new()
	var module_count := matrix_rows[0].length()
	if module_count <= 0:
		return Image.new()
	for row in matrix_rows:
		if row.length() != module_count:
			return Image.new()
		for column_index in range(row.length()):
			var symbol := row.substr(column_index, 1)
			if symbol != "0" and symbol != "1":
				return Image.new()
	var output_width := module_count * scale
	var output_height := matrix_rows.size() * scale
	if output_width <= 0 or output_height <= 0 or output_width > 16384 or output_height > 16384 or output_width * output_height > MAX_IMAGE_PIXELS:
		return Image.new()
	var output := Image.create(output_width, output_height, false, Image.FORMAT_L8)
	output.fill(Color.WHITE)
	for row_index in range(matrix_rows.size()):
		var row := matrix_rows[row_index]
		for column_index in range(module_count):
			if row.substr(column_index, 1) == "1":
				continue
			var origin_x := column_index * scale
			var origin_y := row_index * scale
			for pixel_y in range(scale):
				for pixel_x in range(scale):
					output.set_pixel(origin_x + pixel_x, origin_y + pixel_y, Color.BLACK)
	return output

static func render_card(matrix_rows: Array[String], scale: int = 8) -> Image:
	var symbol := render_matrix(matrix_rows, scale)
	if symbol.is_empty():
		return Image.new()
	var symbol_side := symbol.get_width()
	var card_width := int(symbol_side * 5 / 4)
	var card_height := int(card_width * 5 / 4)
	if card_width <= 0 or card_height <= 0 or card_width > 16384 or card_height > 16384 or card_width * card_height > MAX_IMAGE_PIXELS:
		return Image.new()
	var card := Image.create(card_width, card_height, false, Image.FORMAT_L8)
	card.fill(Color.WHITE)
	card.blit_rect(symbol, Rect2i(0, 0, symbol_side, symbol_side), Vector2i(int(card_width / 10.0), int(card_width / 5.0)))
	return card

static func sample_matrix(image: Image, grid: int) -> Array:
	var result: Array = []
	if image == null or image.is_empty() or not GRID_SIZES.has(grid):
		return result
	var module_count := grid + 8
	var width := image.get_width()
	var height := image.get_height()
	if width < module_count or height < module_count:
		return result
	for row_index in range(module_count):
		var row: Array[int] = []
		for column_index in range(module_count):
			var x0 := int((float(column_index) + 0.25) * float(width) / float(module_count))
			var x1 := maxi(int((float(column_index) + 0.75) * float(width) / float(module_count)), x0 + 1)
			var y0 := int((float(row_index) + 0.25) * float(height) / float(module_count))
			var y1 := maxi(int((float(row_index) + 0.75) * float(height) / float(module_count)), y0 + 1)
			var median := _median_gray(image, x0, y0, x1, y1)
			if median < 96:
				row.append(0)
			elif median > 159:
				row.append(1)
			else:
				row.append(-1)
		result.append(row)
	return result

static func decode_image(image: Image, inspection: Dictionary = {}) -> Dictionary:
	inspection.clear()
	if image == null or image.is_empty():
		return {"ok": false, "error": "invalid image"}
	if image.get_width() * image.get_height() > MAX_IMAGE_PIXELS:
		return {"ok": false, "error": "image pixel limit"}
	inspection["image"] = image
	inspection["trials"] = 0
	var direct := _read_symbol_region(image, Vector2i.ZERO, inspection)
	if direct.get("ok", false):
		return direct

	var width := image.get_width()
	var height := image.get_height()
	var expected_card_height := int(float(width * 5) / 4.0)
	if height == expected_card_height and width % 10 == 0:
		var symbol_side := int(width * 8 / 10)
		var origin := Vector2i(int(width / 10.0), int(width / 5.0))
		var crop := image.get_region(Rect2i(origin, Vector2i(symbol_side, symbol_side)))
		if not crop.is_empty():
			var cropped_result := _read_symbol_region(crop, origin, inspection)
			if cropped_result.get("ok", false):
				return cropped_result
	return direct

static func load_and_decode(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {"ok": false, "error": "file not found"}
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return {"ok": false, "error": "file open failed"}
	var file_size := file.get_length()
	if file_size <= 0 or file_size > MAX_FILE_BYTES:
		file.close()
		return {"ok": false, "error": "file size limit"}
	var image_bytes := file.get_buffer(file_size)
	var read_error := file.get_error()
	file.close()
	if read_error != OK or image_bytes.size() != file_size:
		return {"ok": false, "error": "file read failed"}
	return decode_image_bytes(image_bytes)

static func decode_image_bytes(image_bytes: PackedByteArray, inspection: Dictionary = {}) -> Dictionary:
	inspection.clear()
	if image_bytes.is_empty() or image_bytes.size() > MAX_FILE_BYTES:
		return {"ok": false, "error": "image file size limit"}
	var preflight := _preflight_image_dimensions(image_bytes)
	if not preflight.get("ok", false):
		return {"ok": false, "error": str(preflight.get("error", "invalid image header"))}
	var image := Image.new()
	var load_error := ERR_FILE_UNRECOGNIZED
	match str(preflight["format"]):
		"png":
			load_error = image.load_png_from_buffer(image_bytes)
		"jpeg":
			load_error = image.load_jpg_from_buffer(image_bytes)
		"bmp":
			load_error = image.load_bmp_from_buffer(image_bytes)
	if load_error != OK or image.is_empty():
		return {"ok": false, "error": "invalid image"}
	if image.get_width() != int(preflight["width"]) or image.get_height() != int(preflight["height"]):
		return {"ok": false, "error": "image dimensions do not match header"}
	if image.get_width() * image.get_height() > MAX_IMAGE_PIXELS:
		return {"ok": false, "error": "image pixel limit"}
	return decode_image(image, inspection)

static func _preflight_image_dimensions(image_bytes: PackedByteArray) -> Dictionary:
	# Reject oversized raster dimensions before asking the decoder to allocate pixels.
	if image_bytes.size() >= 24 and image_bytes[0] == 0x89 and image_bytes[1] == 0x50 and image_bytes[2] == 0x4e and image_bytes[3] == 0x47 and image_bytes[4] == 0x0d and image_bytes[5] == 0x0a and image_bytes[6] == 0x1a and image_bytes[7] == 0x0a:
		if image_bytes[12] != 0x49 or image_bytes[13] != 0x48 or image_bytes[14] != 0x44 or image_bytes[15] != 0x52:
			return {"ok": false, "error": "invalid PNG header"}
		return _checked_dimensions("png", _read_u32_be(image_bytes, 16), _read_u32_be(image_bytes, 20))
	if image_bytes.size() >= 26 and image_bytes[0] == 0x42 and image_bytes[1] == 0x4d:
		var dib_size := _read_u32_le(image_bytes, 14)
		if dib_size < 40 or image_bytes.size() < 54:
			return {"ok": false, "error": "unsupported BMP header"}
		var bmp_width := _read_u32_le(image_bytes, 18)
		var raw_height := _read_u32_le(image_bytes, 22)
		var bmp_height := raw_height if raw_height < 0x80000000 else 0x100000000 - raw_height
		return _checked_dimensions("bmp", bmp_width, bmp_height)
	if image_bytes.size() >= 4 and image_bytes[0] == 0xff and image_bytes[1] == 0xd8:
		var cursor := 2
		while cursor + 3 < image_bytes.size():
			if image_bytes[cursor] != 0xff:
				cursor += 1
				continue
			while cursor < image_bytes.size() and image_bytes[cursor] == 0xff:
				cursor += 1
			if cursor >= image_bytes.size():
				break
			var marker := int(image_bytes[cursor])
			cursor += 1
			if marker == 0xd9 or marker == 0xda:
				break
			if marker == 0x01 or (marker >= 0xd0 and marker <= 0xd8):
				continue
			if cursor + 1 >= image_bytes.size():
				break
			var segment_length := (int(image_bytes[cursor]) << 8) | int(image_bytes[cursor + 1])
			if segment_length < 2 or cursor + segment_length > image_bytes.size():
				return {"ok": false, "error": "invalid JPEG segment"}
			if _is_jpeg_sof(marker):
				if segment_length < 7:
					return {"ok": false, "error": "invalid JPEG frame header"}
				var jpeg_height := (int(image_bytes[cursor + 3]) << 8) | int(image_bytes[cursor + 4])
				var jpeg_width := (int(image_bytes[cursor + 5]) << 8) | int(image_bytes[cursor + 6])
				return _checked_dimensions("jpeg", jpeg_width, jpeg_height)
			cursor += segment_length
		return {"ok": false, "error": "JPEG frame dimensions not found"}
	return {"ok": false, "error": "unsupported image format"}

static func _checked_dimensions(format_name: String, width: int, height: int) -> Dictionary:
	if width <= 0 or height <= 0 or width > 16384 or height > 16384:
		return {"ok": false, "error": "image dimensions out of range"}
	if width * height > MAX_IMAGE_PIXELS:
		return {"ok": false, "error": "image pixel limit"}
	return {"ok": true, "format": format_name, "width": width, "height": height}

static func _is_jpeg_sof(marker: int) -> bool:
	return [0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7, 0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf].has(marker)

static func _read_u32_be(data: PackedByteArray, offset: int) -> int:
	return (int(data[offset]) << 24) | (int(data[offset + 1]) << 16) | (int(data[offset + 2]) << 8) | int(data[offset + 3])

static func _read_u32_le(data: PackedByteArray, offset: int) -> int:
	return int(data[offset]) | (int(data[offset + 1]) << 8) | (int(data[offset + 2]) << 16) | (int(data[offset + 3]) << 24)

static func save_png(image: Image, path: String) -> int:
	if image == null or image.is_empty():
		return ERR_INVALID_PARAMETER
	return image.save_png(path)

static func _read_symbol_region(image: Image, origin: Vector2i, inspection: Dictionary) -> Dictionary:
	var found: Array[Dictionary] = []
	var correction := 0
	var width := image.get_width()
	var height := image.get_height()
	for grid in GRID_SIZES:
		if mini(width, height) < grid + 8:
			continue
		var sampled := sample_matrix(image, grid)
		if sampled.is_empty():
			continue
		var rotated := sampled
		for rotation_index in range(4):
			inspection["trials"] += 1
			var decoded := Codec.decode_matrix(rotated)
			if decoded.get("ok", false):
				found.append(decoded)
				correction = rotation_index * 90
			if rotation_index < 3:
				rotated = _rotate_matrix_ccw(rotated)
	if found.size() != 1:
		return {"ok": false, "error": "no unique valid VDCode matrix"}
	inspection["grid"] = found[0]["grid"]
	inspection["region"] = [origin.x, origin.y, width, height]
	inspection["rotation_ccw"] = correction
	return found[0]

static func _rotate_matrix_ccw(matrix: Array) -> Array:
	var side := matrix.size()
	var rotated: Array = []
	for row_index in range(side):
		var row: Array[int] = []
		for column_index in range(side):
			row.append(int(matrix[column_index][side - 1 - row_index]))
		rotated.append(row)
	return rotated

static func _median_gray(image: Image, x0: int, y0: int, x1: int, y1: int) -> float:
	var values: Array[int] = []
	for pixel_y in range(y0, y1):
		for pixel_x in range(x0, x1):
			var color := image.get_pixel(pixel_x, pixel_y)
			var luminance := color.r * 0.299 + color.g * 0.587 + color.b * 0.114
			values.append(int(round(luminance * 255.0)))
	values.sort()
	if values.is_empty():
		return 128
	var middle: int = int(values.size() / 2.0)
	if values.size() % 2 == 0:
		return (values[middle - 1] + values[middle]) / 2.0
	return values[middle]
