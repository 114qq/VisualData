extends RefCounted

const Codec = preload("res://scripts/m001_codec_native.gd")
const GRID_SIZES := [64, 96, 128, 192]
const MAX_IMAGE_PIXELS := 16000000
const MAX_FILE_BYTES := 16 * 1024 * 1024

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
	var output := Image.create(module_count * scale, matrix_rows.size() * scale, false, Image.FORMAT_L8)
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
			var x1 := int((float(column_index) + 0.75) * float(width) / float(module_count))
			var y0 := int((float(row_index) + 0.25) * float(height) / float(module_count))
			var y1 := int((float(row_index) + 0.75) * float(height) / float(module_count))
			if x1 <= x0 or y1 <= y0:
				row.append(-1)
				continue
			var median := _median_gray(image, x0, y0, x1, y1)
			if median < 96:
				row.append(0)
			elif median > 159:
				row.append(1)
			else:
				row.append(-1)
		result.append(row)
	return result

static func decode_image(image: Image) -> Dictionary:
	if image == null or image.is_empty():
		return {"ok": false, "error": "invalid image"}
	if image.get_width() * image.get_height() > MAX_IMAGE_PIXELS:
		return {"ok": false, "error": "image pixel limit"}
	var direct := _read_symbol_region(image)
	if direct.get("ok", false):
		return direct

	var width := image.get_width()
	var height := image.get_height()
	var expected_card_height := int(float(width * 5) / 4.0)
	if height == expected_card_height and width % 10 == 0:
		var symbol_side := int(width * 8 / 10)
		var crop := image.get_region(Rect2i(int(width / 10.0), int(width / 5.0), symbol_side, symbol_side))
		if not crop.is_empty():
			var cropped_result := _read_symbol_region(crop)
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
	file.close()
	if file_size > MAX_FILE_BYTES:
		return {"ok": false, "error": "file size limit"}
	var image := Image.load_from_file(path)
	if image == null or image.is_empty():
		return {"ok": false, "error": "invalid image"}
	return decode_image(image)

static func save_png(image: Image, path: String) -> int:
	if image == null or image.is_empty():
		return ERR_INVALID_PARAMETER
	return image.save_png(path)

static func _read_symbol_region(image: Image) -> Dictionary:
	var found: Dictionary = {}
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
			var decoded := Codec.decode_matrix(rotated)
			if decoded.get("ok", false):
				var payload: PackedByteArray = decoded["payload"]
				found[payload.hex_encode()] = decoded
			rotated = _rotate_matrix_ccw(rotated)
	if found.size() != 1:
		return {"ok": false, "error": "no unique valid VDCode matrix"}
	var keys := found.keys()
	return found[keys[0]]

static func _rotate_matrix_ccw(matrix: Array) -> Array:
	var side := matrix.size()
	var rotated: Array = []
	for row_index in range(side):
		var row: Array[int] = []
		for column_index in range(side):
			row.append(int(matrix[column_index][side - 1 - row_index]))
		rotated.append(row)
	return rotated

static func _median_gray(image: Image, x0: int, y0: int, x1: int, y1: int) -> int:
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
		return int((values[middle - 1] + values[middle]) / 2.0)
	return values[middle]
