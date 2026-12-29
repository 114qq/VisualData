extends SceneTree

const Codec = preload("res://scripts/m001_codec_native.gd")
const ImageCodec = preload("res://scripts/m001_image_native.gd")
const GRIDS := [64, 96, 128, 192]
const PROFILES := [1, 3]

func _initialize() -> void:
	var codec_resource: Script = load("res://scripts/m001_codec_native.gd") as Script
	var image_resource: Script = load("res://scripts/m001_image_native.gd") as Script
	if codec_resource == null or not codec_resource.can_instantiate() or image_resource == null or not image_resource.can_instantiate():
		push_error("Native M001 parity test dependencies did not compile.")
		quit(1)
		return

	var failures := 0
	var python_manifest_path := OS.get_environment("NATIVE_M001_PYTHON_MANIFEST")
	var native_manifest_path := OS.get_environment("NATIVE_M001_NATIVE_MANIFEST")
	var native_dir := OS.get_environment("NATIVE_M001_NATIVE_DIR")
	if python_manifest_path.is_empty() or native_manifest_path.is_empty() or native_dir.is_empty():
		push_error("Parity test manifest/output environment variables are required.")
		quit(1)
		return

	var python_manifest_file := FileAccess.open(python_manifest_path, FileAccess.READ)
	if python_manifest_file == null:
		push_error("Cannot open Python parity manifest: " + python_manifest_path)
		quit(1)
		return
	var python_cases: Variant = JSON.parse_string(python_manifest_file.get_as_text())
	python_manifest_file.close()
	if not (python_cases is Array) or python_cases.is_empty():
		push_error("Python parity manifest is empty or invalid.")
		quit(1)
		return

	for case_variant in python_cases:
		var item: Dictionary = case_variant
		var image_path := str(item.get("path", ""))
		var expected_hex := str(item.get("payload_hex", ""))
		var label := "Python -> GDScript G%d/P%d %s (%d bytes)" % [
			int(item.get("grid", 0)),
			int(item.get("profile", 0)),
			str(item.get("case", "fixture")),
			int(item.get("length", -1))
		]
		var decoded := ImageCodec.load_and_decode(image_path)
		var actual: PackedByteArray = decoded.get("payload", PackedByteArray())
		failures += _check(decoded.get("ok", false) and actual.hex_encode() == expected_hex, label)

	var mkdir_error := DirAccess.make_dir_recursive_absolute(native_dir)
	if mkdir_error != OK and mkdir_error != ERR_ALREADY_EXISTS:
		push_error("Cannot create native parity output directory: %s" % error_string(mkdir_error))
		quit(1)
		return

	var native_cases: Array[Dictionary] = []
	for grid in GRIDS:
		for profile in PROFILES:
			var capacity := Codec.payload_capacity(grid, profile)
			var payload := _make_payload(capacity, grid * 10 + profile)
			var encoded := Codec.encode(payload, grid, profile)
			if not encoded.get("ok", false):
				failures += _check(false, "GDScript encode G%d/P%d at capacity" % [grid, profile])
				continue
			var matrix_rows: Array[String] = encoded["matrix"]
			var image := ImageCodec.render_matrix(matrix_rows, 2)
			var image_path := native_dir.path_join("native-g%d-p%d.png" % [grid, profile])
			var save_result := ImageCodec.save_png(image, image_path)
			failures += _check(save_result == OK, "GDScript save G%d/P%d capacity PNG" % [grid, profile])
			if save_result == OK:
				native_cases.append({
					"path": image_path,
					"payload_hex": payload.hex_encode(),
					"grid": grid,
					"profile": profile,
					"length": payload.size()
				})

	var native_manifest_file := FileAccess.open(native_manifest_path, FileAccess.WRITE)
	if native_manifest_file == null:
		push_error("Cannot write native parity manifest: " + native_manifest_path)
		quit(1)
		return
	native_manifest_file.store_string(JSON.stringify(native_cases))
	native_manifest_file.close()

	if failures == 0:
		print("M001 Python/GDScript image parity: PASS (%d Python fixtures, %d native PNGs)" % [python_cases.size(), native_cases.size()])
		quit(0)
	else:
		push_error("M001 Python/GDScript image parity: %d failure(s)" % failures)
		quit(1)

func _make_payload(length: int, seed: int) -> PackedByteArray:
	var payload := PackedByteArray()
	for index in range(length):
		payload.append((index * 73 + seed * 29 + int(index / 8.0)) & 0xff)
	return payload

func _check(condition: bool, label: String) -> int:
	if condition:
		print("PASS: " + label)
		return 0
	push_error("FAIL: " + label)
	return 1
