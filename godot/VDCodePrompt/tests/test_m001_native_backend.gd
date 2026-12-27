extends SceneTree

const Backend = preload("res://scripts/m001_native_backend.gd")
const Codec = preload("res://scripts/m001_codec_native.gd")
const MAX_PAYLOAD_BYTES := 3313

var failures := 0
var root_dir := ""

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	root_dir = OS.get_user_data_dir().path_join("m001-native-backend-test")
	var mkdir_error := DirAccess.make_dir_recursive_absolute(root_dir)
	failures += _check(mkdir_error == OK or mkdir_error == ERR_ALREADY_EXISTS, "create isolated backend test directory")
	if failures > 0:
		_finish()
		return

	var empty_input := root_dir.path_join("empty.bin")
	var empty_png := root_dir.path_join("empty.png")
	var empty_output := root_dir.path_join("empty-recovered.bin")
	failures += _write_bytes(empty_input, PackedByteArray(), "write empty payload fixture")
	var empty_encoded := Backend.encode_file(empty_input, empty_png)
	failures += _check(empty_encoded.get("status") == "verified" and int(empty_encoded.get("input_bytes", -1)) == 0, "native file backend encodes empty payload")
	var empty_decoded := Backend.decode_file(empty_png, empty_output)
	failures += _check(empty_decoded.get("status") == "verified" and _read_bytes(empty_output) == PackedByteArray(), "native file backend recovers exact empty payload")

	var text_payload := PackedByteArray([0xef, 0xbb, 0xbf])
	text_payload.append_array("first line\r\n第二行 ✓\n".to_utf8_buffer())
	var text_input := root_dir.path_join("utf8-bom-crlf.bin")
	var text_png := root_dir.path_join("utf8-bom-crlf.png")
	var text_output := root_dir.path_join("utf8-bom-crlf-recovered.bin")
	failures += _write_bytes(text_input, text_payload, "write BOM/CRLF/UTF-8 fixture")
	var text_encoded := Backend.encode_file(text_input, text_png)
	failures += _check(text_encoded.get("status") == "verified" and text_encoded.get("input_sha256") == Codec._sha256(text_payload).hex_encode(), "native file backend preserves BOM/CRLF/UTF-8 source digest")
	var text_decoded := Backend.decode_file(text_png, text_output)
	failures += _check(text_decoded.get("status") == "verified" and _read_bytes(text_output) == text_payload, "native file backend round-trips exact UTF-8 bytes")
	failures += _check(bool(text_decoded.get("utf8", false)), "native file backend reports BOM-prefixed UTF-8 payload metadata")
	var binary_payload := _make_payload(97)
	var binary_encoded := Backend.encode_bytes(binary_payload)
	var binary_decoded := Backend.decode_image_bytes(binary_encoded.get("png", PackedByteArray()))
	failures += _check(binary_decoded.get("status") == "verified" and not bool(binary_decoded.get("utf8", true)), "native backend reports arbitrary binary payload as non-UTF-8")
	var malformed_utf8_sequences := [
		PackedByteArray([0xc0, 0x80]), # overlong encoding
		PackedByteArray([0xed, 0xa0, 0x80]), # UTF-16 surrogate
		PackedByteArray([0xf4, 0x90, 0x80, 0x80]), # above U+10FFFF
		PackedByteArray([0xe2, 0x82]), # truncated three-byte sequence
	]
	var rejects_malformed_utf8 := true
	for sequence in malformed_utf8_sequences:
		rejects_malformed_utf8 = rejects_malformed_utf8 and not Backend._is_valid_utf8(sequence)
	failures += _check(rejects_malformed_utf8, "strict UTF-8 validator rejects overlong, surrogate, out-of-range and truncated sequences")

	var memory_encoded := Backend.encode_bytes(text_payload)
	var memory_png: PackedByteArray = memory_encoded.get("png", PackedByteArray())
	failures += _check(memory_encoded.get("status") == "verified" and not memory_png.is_empty(), "native byte API encodes PNG entirely in memory")
	var memory_decoded := Backend.decode_image_bytes(memory_png)
	failures += _check(memory_decoded.get("status") == "verified" and memory_decoded.get("payload", PackedByteArray()) == text_payload, "native byte API recovers exact in-memory PNG payload")
	var jpeg_image := Image.new()
	var jpeg_load_error := jpeg_image.load_png_from_buffer(memory_png)
	var jpeg_bytes := jpeg_image.save_jpg_to_buffer(0.9) if jpeg_load_error == OK else PackedByteArray()
	var jpeg_decoded := Backend.decode_image_bytes(jpeg_bytes)
	failures += _check(jpeg_decoded.get("status") == "verified" and jpeg_decoded.get("payload", PackedByteArray()) == text_payload, "native byte API preflights and decodes JPEG buffers")
	var malformed_buffer := Backend.decode_image_bytes(PackedByteArray([1, 2, 3, 4]))
	failures += _check(malformed_buffer.get("status") == "failure", "native byte API rejects unknown image buffers")
	var oversized_header := PackedByteArray([
		0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
		0, 0, 0, 13, 0x49, 0x48, 0x44, 0x52,
		0, 0, 0x40, 0, 0, 0, 0x40, 0
	])
	var oversized_dimensions := Backend.decode_image_bytes(oversized_header)
	failures += _check(oversized_dimensions.get("status") == "failure" and str(oversized_dimensions.get("reason", "")).contains("pixel limit"), "native byte API rejects oversized PNG dimensions before raster decode")
	var oversized_memory_encode := Backend.encode_bytes(_make_payload(MAX_PAYLOAD_BYTES + 1))
	failures += _check(oversized_memory_encode.get("status") == "failure" and not oversized_memory_encode.has("png"), "native byte API rejects payloads above 3313 bytes")
	var oversized_render := Backend.encode_bytes(text_payload, 0, 3, 64)
	failures += _check(oversized_render.get("status") == "failure", "native renderer rejects oversized output before raster allocation")

	var maximum := _make_payload(MAX_PAYLOAD_BYTES)
	var maximum_input := root_dir.path_join("maximum.bin")
	var maximum_png := root_dir.path_join("maximum.png")
	var maximum_output := root_dir.path_join("maximum-recovered.bin")
	failures += _write_bytes(maximum_input, maximum, "write 3313-byte fixture")
	var maximum_encoded := Backend.encode_file(maximum_input, maximum_png)
	failures += _check(maximum_encoded.get("status") == "verified" and int(maximum_encoded.get("input_bytes", -1)) == MAX_PAYLOAD_BYTES, "native file backend encodes 3313-byte maximum")
	var maximum_decoded := Backend.decode_file(maximum_png, maximum_output)
	failures += _check(maximum_decoded.get("status") == "verified" and _read_bytes(maximum_output) == maximum, "native file backend recovers 3313 exact bytes")

	var oversized_input := root_dir.path_join("oversized.bin")
	var oversized_output := root_dir.path_join("oversized.png")
	failures += _write_bytes(oversized_input, _make_payload(MAX_PAYLOAD_BYTES + 1), "write 3314-byte fixture")
	var oversized := Backend.encode_file(oversized_input, oversized_output)
	failures += _check(oversized.get("status") == "failure" and str(oversized.get("reason", "")).contains("3313") and not FileAccess.file_exists(oversized_output), "native backend rejects 3314 bytes without output")

	var overwrite := Backend.encode_file(text_input, text_png)
	failures += _check(overwrite.get("status") == "failure" and str(overwrite.get("reason", "")).contains("already exists"), "native backend refuses to overwrite existing PNG")
	var decode_overwrite := Backend.decode_file(text_png, text_output)
	failures += _check(decode_overwrite.get("status") == "failure" and str(decode_overwrite.get("reason", "")).contains("already exists") and _read_bytes(text_output) == text_payload, "native backend refuses to overwrite recovered bytes")
	var same_path := Backend.encode_file(text_input, text_input)
	failures += _check(same_path.get("status") == "failure" and str(same_path.get("reason", "")).contains("differ"), "native backend refuses identical input/output paths")
	var directory_output := Backend.encode_file(text_input, root_dir)
	failures += _check(directory_output.get("status") == "failure", "native backend refuses an existing directory as output")
	var race_payload_a := _make_payload(257)
	var race_payload_b := _make_payload(509)
	var race_input_a := root_dir.path_join("race-a.bin")
	var race_input_b := root_dir.path_join("race-b.bin")
	var race_output := root_dir.path_join("race-output.png")
	var race_recovered := root_dir.path_join("race-recovered.bin")
	failures += _write_bytes(race_input_a, race_payload_a, "write atomic race fixture A")
	failures += _write_bytes(race_input_b, race_payload_b, "write atomic race fixture B")
	var race_gate := Semaphore.new()
	var race_thread_a := Thread.new()
	var race_thread_b := Thread.new()
	var race_start_a := race_thread_a.start(Callable(self, "_encode_race_thread").bind(race_input_a, race_output, race_gate))
	var race_start_b := race_thread_b.start(Callable(self, "_encode_race_thread").bind(race_input_b, race_output, race_gate))
	failures += _check(race_start_a == OK and race_start_b == OK, "start concurrent no-overwrite writers")
	if race_start_a == OK:
		race_gate.post()
	if race_start_b == OK:
		race_gate.post()
	var race_result_a: Dictionary = race_thread_a.wait_to_finish() if race_start_a == OK else {}
	var race_result_b: Dictionary = race_thread_b.wait_to_finish() if race_start_b == OK else {}
	if race_start_a == OK and race_start_b == OK:
		var race_winners := int(race_result_a.get("status") == "verified") + int(race_result_b.get("status") == "verified")
		failures += _check(race_winners == 1 and FileAccess.file_exists(race_output), "concurrent atomic writers commit exactly one output without overwrite")
		var race_decoded := Backend.decode_file(race_output, race_recovered)
		var race_bytes := _read_bytes(race_recovered)
		failures += _check(race_decoded.get("status") == "verified" and (race_bytes == race_payload_a or race_bytes == race_payload_b), "concurrent winner output remains byte-exact and decodable")
	if OS.get_name() == "Windows":
		var case_alias := Backend.encode_file(text_input.to_lower(), text_input)
		failures += _check(case_alias.get("status") == "failure" and str(case_alias.get("reason", "")).contains("differ"), "native backend rejects case-only Windows path aliases")
	else:
		failures += _check(true, "case-only path alias check is Windows-specific")

	var invalid_image := root_dir.path_join("not-vdcode.png")
	var invalid_output := root_dir.path_join("invalid-recovered.bin")
	var tiny_image := Image.create(16, 16, false, Image.FORMAT_L8)
	tiny_image.fill(Color.WHITE)
	var tiny_save := tiny_image.save_png(invalid_image)
	failures += _check(tiny_save == OK, "write valid non-VDCode PNG fixture")
	var invalid := Backend.decode_file(invalid_image, invalid_output)
	failures += _check(invalid.get("status") == "failure" and not FileAccess.file_exists(invalid_output), "native backend rejects non-VDCode PNG without stale output")

	_cleanup()
	_finish()

func _encode_race_thread(input_path: String, output_path: String, gate: Semaphore) -> Dictionary:
	gate.wait()
	return Backend.encode_file(input_path, output_path)

func _write_bytes(path: String, bytes: PackedByteArray, label: String) -> int:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return _check(false, label)
	file.store_buffer(bytes)
	var error := file.get_error()
	file.close()
	return _check(error == OK, label)

func _read_bytes(path: String) -> PackedByteArray:
	if not FileAccess.file_exists(path):
		return PackedByteArray()
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return PackedByteArray()
	var bytes := file.get_buffer(file.get_length())
	file.close()
	return bytes

func _make_payload(length: int) -> PackedByteArray:
	var result := PackedByteArray()
	for index in range(length):
		result.append((index * 73 + int(index / 8.0) * 29 + 17) & 0xff)
	return result

func _cleanup() -> void:
	for name in [
		"empty.bin", "empty.png", "empty-recovered.bin",
		"utf8-bom-crlf.bin", "utf8-bom-crlf.png", "utf8-bom-crlf-recovered.bin",
		"maximum.bin", "maximum.png", "maximum-recovered.bin",
		"oversized.bin", "oversized.png", "not-vdcode.png", "invalid-recovered.bin",
		"race-a.bin", "race-b.bin", "race-output.png", "race-recovered.bin"
	]:
		var path := root_dir.path_join(name)
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(path)

func _finish() -> void:
	if failures == 0:
		print("M001 native file backend: PASS (32 assertions)")
		quit(0)
	else:
		push_error("M001 native file backend: %d failure(s)" % failures)
		quit(1)

func _check(condition: bool, label: String) -> int:
	if condition:
		print("PASS: " + label)
		return 0
	push_error("FAIL: " + label)
	return 1
