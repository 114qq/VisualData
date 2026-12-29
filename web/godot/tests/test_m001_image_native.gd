extends SceneTree

const Codec = preload("res://scripts/m001_codec_native.gd")
const ImageCodec = preload("res://scripts/m001_image_native.gd")

func _initialize() -> void:
	var codec_resource: Script = load("res://scripts/m001_codec_native.gd") as Script
	var image_resource: Script = load("res://scripts/m001_image_native.gd") as Script
	if codec_resource == null or not codec_resource.can_instantiate() or image_resource == null or not image_resource.can_instantiate():
		push_error("Native M001 image or matrix codec did not compile.")
		quit(1)
		return

	var payload := "VisualData image adapter".to_utf8_buffer()
	var encoded := Codec.encode(payload, 96, 3)
	var failures := 0
	# Same central two pixels as the reference sampler's 95.5 / 159.5 check.
	var stripes := Image.create(288, 72, false, Image.FORMAT_L8)
	for x in range(288):
		var value: int = [0, 95, 96, 0, 0, 159, 160, 0][x % 8]
		stripes.fill_rect(Rect2i(x, 0, 1, 72), Color8(value, value, value))
	var threshold_row: Array = ImageCodec.sample_matrix(stripes, 64)[0]
	print("Reference medians 95.5 and 159.5, native decisions ", threshold_row.slice(0, 2))
	failures += _check(threshold_row[0] == 0 and threshold_row[1] == 1,
		"even-size medians keep the half step at the Python reference thresholds")
	var inspection := {}
	failures += _check(encoded.get("ok", false), "G96/P3 image fixture encode")
	if not encoded.get("ok", false):
		push_error("Cannot run image tests without the encoded fixture.")
		quit(1)
		return

	var matrix_rows: Array[String] = encoded["matrix"]
	var symbol_image := ImageCodec.render_matrix(matrix_rows, 8)
	failures += _check(not symbol_image.is_empty(), "render square grayscale symbol image")
	if not symbol_image.is_empty():
		failures += _check(symbol_image.get_width() == 832 and symbol_image.get_height() == 832, "symbol image dimensions")
		var sampled := ImageCodec.sample_matrix(symbol_image, 96)
		var sampled_decode := Codec.decode_matrix(sampled)
		failures += _check(sampled_decode.get("ok", false) and sampled_decode.get("payload", PackedByteArray()) == payload, "sample rendered image back to exact payload")
		var image_decode := ImageCodec.decode_image(symbol_image)
		failures += _check(image_decode.get("ok", false) and image_decode.get("payload", PackedByteArray()) == payload, "decode rendered symbol image")
		var one_pixel_modules := ImageCodec.render_matrix(matrix_rows, 1)
		var one_pixel_decode := ImageCodec.decode_image(one_pixel_modules)
		failures += _check(one_pixel_decode.get("ok", false) and one_pixel_decode.get("payload", PackedByteArray()) == payload, "decode minimum-size one-pixel modules")

		var rotated := symbol_image.duplicate()
		for rotation_index in range(3):
			rotated.rotate_90(CLOCKWISE)
			var rotated_decode := ImageCodec.decode_image(rotated, inspection)
			failures += _check(rotated_decode.get("ok", false) and rotated_decode.get("payload", PackedByteArray()) == payload, "decode rotated image %d" % (rotation_index + 1))
			failures += _check(inspection.get("rotation_ccw") == (rotation_index + 1) * 90
				and inspection.get("region") == [0, 0, 832, 832] and inspection.get("trials") == 16,
				"report actual region and corrective rotation %d" % (rotation_index + 1))

		var erased_image := symbol_image.duplicate()
		var params: Dictionary = Codec._params(96, 3)
		var data_cells: Array = Codec._make_layout(96)["data_cells"]
		for byte_index in range(32):
			var stream_index := byte_index * int(params["blocks"])
			var placed_index := (int(params["multiplier"]) * stream_index) % int(params["stream_size"])
			var cell: Vector2i = data_cells[placed_index * 8]
			_paint_module_patch(erased_image, cell, 8, Color(0.5, 0.5, 0.5, 1.0))
		var erased_decode := ImageCodec.decode_image(erased_image)
		failures += _check(erased_decode.get("ok", false) and erased_decode.get("payload", PackedByteArray()) == payload, "image sampling marks 32 uncertain bytes as erasures")

		var card_image := ImageCodec.render_card(matrix_rows, 8)
		failures += _check(not card_image.is_empty() and card_image.get_height() == int(float(card_image.get_width() * 5) / 4.0), "render self-describing portrait card")
		var card_decode := ImageCodec.decode_image(card_image, inspection)
		failures += _check(card_decode.get("ok", false) and card_decode.get("payload", PackedByteArray()) == payload, "decode card via reference crop geometry")
		failures += _check(inspection.get("region") == [104, 208, 832, 832] and inspection.get("grid") == 96
			and inspection.get("trials") == 32 and inspection.get("image") == card_image,
			"portrait geometry uses source coordinates and counts direct and crop trials")
		var cropped := symbol_image.get_region(Rect2i(0, 0, 590, 832))
		var rejected := ImageCodec.decode_image(cropped, inspection)
		failures += _check(not rejected.get("ok", false) and inspection.get("image") == cropped
			and inspection.get("trials") == 16 and not inspection.has("region") and not inspection.has("grid"),
			"rejected crop retains only current pixels and trials")
		ImageCodec.decode_image_bytes(PackedByteArray([1, 2]), inspection)
		failures += _check(inspection.is_empty(), "invalid file clears previous inspection")

		var test_path := OS.get_environment("NATIVE_M001_IMAGE_OUT")
		var card_path := OS.get_environment("NATIVE_M001_CARD_OUT")
		if test_path.is_empty():
			test_path = "user://m001-native-image-test.png"
		if card_path.is_empty():
			card_path = "user://m001-native-card-test.png"
		var save_result := ImageCodec.save_png(symbol_image, test_path)
		failures += _check(save_result == OK, "save native PNG")
		if save_result == OK:
			var file_decode := ImageCodec.load_and_decode(test_path)
			failures += _check(file_decode.get("ok", false) and file_decode.get("payload", PackedByteArray()) == payload, "load PNG and decode exact payload")
		var card_save_result := ImageCodec.save_png(card_image, card_path)
		failures += _check(card_save_result == OK, "save native portrait card PNG")
		if card_save_result == OK and card_path.begins_with("user://"):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(card_path))
		if save_result == OK and test_path.begins_with("user://"):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(test_path))

		var python_card_path := OS.get_environment("NATIVE_M001_PYTHON_CARD")
		if not python_card_path.is_empty():
			var python_card_decode := ImageCodec.load_and_decode(python_card_path)
			failures += _check(python_card_decode.get("ok", false) and python_card_decode.get("payload", PackedByteArray()) == payload, "decode Python reference card in GDScript")

	var tiny_image := Image.create(16, 16, false, Image.FORMAT_L8)
	failures += _check(not ImageCodec.decode_image(tiny_image).get("ok", false), "reject image too small for a matrix")

	if failures == 0:
		print("M001 native GDScript image adapter: PASS")
		quit(0)
	else:
		push_error("M001 native GDScript image adapter: %d failure(s)" % failures)
		quit(1)

func _paint_module_patch(image: Image, cell: Vector2i, scale: int, color: Color) -> void:
	var origin_x := (cell.x + 4) * scale
	var origin_y := (cell.y + 4) * scale
	for pixel_y in range(int(scale / 4.0), int(scale * 3 / 4.0)):
		for pixel_x in range(int(scale / 4.0), int(scale * 3 / 4.0)):
			image.set_pixel(origin_x + pixel_x, origin_y + pixel_y, color)

func _check(condition: bool, label: String) -> int:
	if condition:
		print("PASS: " + label)
		return 0
	push_error("FAIL: " + label)
	return 1
