extends SceneTree

const Codec = preload("res://scripts/m001_codec_native.gd")

func _initialize() -> void:
	var codec_resource: Script = load("res://scripts/m001_codec_native.gd") as Script
	if codec_resource == null or not codec_resource.can_instantiate():
		push_error("Native M001 codec script did not compile; skipping dependent tests.")
		quit(1)
		return
	print("Starting native M001 GDScript test suite")
	var failures := 0
	failures += _check(Codec._gf_mul(0x53, 0xca) == 0x8f, "GF(256) multiplication vector")
	failures += _check(Codec._gf_pow(2, 255) == 1, "GF(256) primitive element order")
	failures += _check(Codec._crc16("123456789".to_utf8_buffer()) == 0x29b1, "CRC-16/CCITT-FALSE check vector")
	failures += _check(Codec._sha256(PackedByteArray()).hex_encode() == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "SHA-256 empty payload vector")
	var generator_bytes := PackedByteArray()
	for coefficient in Codec._rs_generator(32):
		generator_bytes.append(coefficient)
	failures += _check(generator_bytes.hex_encode() == "01744034ae367e10c2a221219db0c5e10c3b37fde4942fb3b9188afd148e37ac58", "RS(255,223) generator vector")

	var source_block := PackedByteArray()
	for index in range(223):
		source_block.append((index * 37 + 11) & 0xff)
	var original_codeword := Codec._rs_encode(source_block, Codec._rs_generator(32))
	var clean_decode := Codec.rs_decode(original_codeword)
	failures += _check(clean_decode.get("ok", false) and clean_decode.get("codeword", PackedByteArray()) == original_codeword, "RS clean codeword decode")

	var error_damaged := original_codeword.duplicate()
	for index in range(16):
		var position := (index * 13 + 7) % 255
		error_damaged[position] = error_damaged[position] ^ (index + 1)
	var error_decode := Codec.rs_decode(error_damaged)
	failures += _check(error_decode.get("ok", false) and error_decode.get("codeword", PackedByteArray()) == original_codeword, "RS correct 16 unknown errors")

	var mixed_damaged := original_codeword.duplicate()
	var erasure_positions: Array[int] = []
	for index in range(16):
		erasure_positions.append(index)
		mixed_damaged[index] = mixed_damaged[index] ^ (0x31 + index)
	for index in range(8):
		var position := 16 + index
		mixed_damaged[position] = mixed_damaged[position] ^ (0x71 + index)
	var mixed_decode := Codec.rs_decode(mixed_damaged, erasure_positions)
	failures += _check(mixed_decode.get("ok", false) and mixed_decode.get("codeword", PackedByteArray()) == original_codeword, "RS correct 8 errors plus 16 erasures")

	var erased_damaged := original_codeword.duplicate()
	var all_erasures: Array[int] = []
	for index in range(32):
		all_erasures.append(index)
		erased_damaged[index] = erased_damaged[index] ^ (index + 1)
	var erasure_decode := Codec.rs_decode(erased_damaged, all_erasures)
	failures += _check(erasure_decode.get("ok", false) and erasure_decode.get("codeword", PackedByteArray()) == original_codeword, "RS correct 32 erasures")

	var duplicate_erasures: Array[int] = [1, 1]
	failures += _check(not Codec.rs_decode(original_codeword, duplicate_erasures).get("ok", false), "RS rejects duplicate erasure positions")
	var out_of_range_erasures: Array[int] = [255]
	failures += _check(not Codec.rs_decode(original_codeword, out_of_range_erasures).get("ok", false), "RS rejects out-of-range erasure positions")

	var empty := Codec.encode(PackedByteArray(), 64, 1)
	failures += _check(empty.get("ok", false), "G64/P1 empty encode")
	if empty.get("ok", false):
		failures += _check(empty["header"].hex_encode() == "564400010040010100000000a97b", "G64/P1 empty header")
		failures += _check(empty["matrix_sha256"] == "4bd40e4571677f702f095e9489ebe24951f655579ed9090117b27f0576248a2c", "G64/P1 empty matrix digest")

	var ascii := "VisualData".to_utf8_buffer()
	var small := Codec.encode(ascii, 64, 1)
	failures += _check(small.get("ok", false), "G64/P1 ASCII encode")
	if small.get("ok", false):
		failures += _check(small["header"].hex_encode() == "56440001004001010000000a0831", "G64/P1 ASCII header")
		failures += _check(small["matrix_sha256"] == "3db619957a030194f00cd8b69dee4150b94e5be0a8f639a1d1426d4bc8efce6a", "G64/P1 ASCII matrix digest")
		var parity: String = small["codewords"][0].slice(223, 255).hex_encode()
		failures += _check(parity == "a14741c3a328b25c7839789c50951a8e62ee9ee279e76919cf76ba02d7eb17c0", "G64/P1 ASCII RS parity")

	var profile_three := Codec.encode(ascii, 96, 3)
	failures += _check(profile_three.get("ok", false), "G96/P3 ASCII encode")
	if profile_three.get("ok", false):
		failures += _check(profile_three["header"].hex_encode() == "56440001006001030000000a2244", "G96/P3 ASCII header")
		failures += _check(profile_three["matrix_sha256"] == "e5420e8823e3b2e49ecca0d25b937ef6e6a4d9478020ed800035ed215a7604a4", "G96/P3 ASCII matrix digest")

	failures += _check(Codec.payload_capacity(64, 3) == 191, "G64/P3 capacity")
	failures += _check(Codec.payload_capacity(96, 3) == 637, "G96/P3 capacity")
	failures += _check(Codec.payload_capacity(128, 3) == 1306, "G128/P3 capacity")
	failures += _check(Codec.payload_capacity(192, 3) == 3313, "G192/P3 capacity")

	for grid in [64, 96, 128, 192]:
		for profile in [1, 3]:
			var case_result := Codec.encode(ascii, grid, profile)
			failures += _check(case_result.get("ok", false), "G%d/P%d encode smoke" % [grid, profile])
			if case_result.get("ok", false):
				failures += _check(case_result["matrix"].size() == grid + 8, "G%d/P%d matrix height" % [grid, profile])
				failures += _check(case_result["header_slots_count"] == 29 * grid - 464, "G%d/P%d header slot count" % [grid, profile])
				failures += _check(case_result["data_cells_count"] == (grid - 16) * (grid - 16), "G%d/P%d data cell count" % [grid, profile])
				var decoded_case := Codec.decode_matrix(_matrix_as_ints(case_result["matrix"]))
				failures += _check(decoded_case.get("ok", false) and decoded_case.get("payload", PackedByteArray()) == ascii, "G%d/P%d matrix decode roundtrip" % [grid, profile])

	var clean_matrix := _matrix_as_ints(profile_three["matrix"])
	var clean_matrix_decode := Codec.decode_matrix(clean_matrix)
	failures += _check(clean_matrix_decode.get("ok", false) and clean_matrix_decode.get("payload", PackedByteArray()) == ascii, "G96/P3 known-grid matrix decode")

	var error_matrix := _matrix_as_ints(profile_three["matrix"])
	for index in range(16):
		_damage_data_byte(error_matrix, 96, 3, 0, index, false)
	var corrected_errors := Codec.decode_matrix(error_matrix)
	failures += _check(corrected_errors.get("ok", false) and corrected_errors.get("payload", PackedByteArray()) == ascii, "matrix decode corrects 16 RS byte errors")

	var mixed_matrix := _matrix_as_ints(profile_three["matrix"])
	for index in range(16):
		_damage_data_byte(mixed_matrix, 96, 3, 0, index, true)
	for index in range(8):
		_damage_data_byte(mixed_matrix, 96, 3, 0, 16 + index, false)
	var corrected_mixed := Codec.decode_matrix(mixed_matrix)
	failures += _check(corrected_mixed.get("ok", false) and corrected_mixed.get("payload", PackedByteArray()) == ascii, "matrix decode corrects 8 errors plus 16 erasures")

	var erased_matrix := _matrix_as_ints(profile_three["matrix"])
	for index in range(32):
		_damage_data_byte(erased_matrix, 96, 3, 0, index, true)
	var corrected_erasures := Codec.decode_matrix(erased_matrix)
	failures += _check(corrected_erasures.get("ok", false) and corrected_erasures.get("payload", PackedByteArray()) == ascii, "matrix decode corrects 32 byte erasures")

	var one_header_copy := _matrix_as_ints(profile_three["matrix"])
	var header_slots: Array = Codec._make_layout(96)["header_slots"]
	var header_position: Vector2i = header_slots[0]
	one_header_copy[header_position.y + 4][header_position.x + 4] = 1 - one_header_copy[header_position.y + 4][header_position.x + 4]
	var majority_result := Codec.decode_matrix(one_header_copy)
	failures += _check(majority_result.get("ok", false) and majority_result.get("payload", PackedByteArray()) == ascii, "matrix header majority tolerates one damaged copy")

	var two_header_copies := _matrix_as_ints(profile_three["matrix"])
	for copy_index in [0, 112]:
		var position: Vector2i = header_slots[copy_index]
		two_header_copies[position.y + 4][position.x + 4] = 1 - two_header_copies[position.y + 4][position.x + 4]
	var bad_header_result := Codec.decode_matrix(two_header_copies)
	failures += _check(not bad_header_result.get("ok", false), "matrix rejects a two-copy header majority corruption")

	var bad_fixed_pattern := _matrix_as_ints(profile_three["matrix"])
	bad_fixed_pattern[0][0] = 0
	failures += _check(not Codec.decode_matrix(bad_fixed_pattern).get("ok", false), "matrix rejects fixed-pattern corruption")

	var automatic := Codec.encode(_filled_bytes(192))
	failures += _check(automatic.get("ok", false) and automatic.get("grid", -1) == 96, "automatic grid selection")
	var maximum := Codec.encode(_filled_bytes(3313))
	failures += _check(maximum.get("ok", false) and maximum.get("grid", -1) == 192, "3313-byte maximum")
	var oversized := Codec.encode(_filled_bytes(3314))
	failures += _check(not oversized.get("ok", false), "3314-byte rejection")

	if failures == 0:
		print("M001 native GDScript encoder vectors: PASS")
		quit(0)
	else:
		push_error("M001 native GDScript encoder vectors: %d failure(s)" % failures)
		quit(1)

func _check(condition: bool, label: String) -> int:
	if condition:
		print("PASS: " + label)
		return 0
	push_error("FAIL: " + label)
	return 1

func _filled_bytes(length: int) -> PackedByteArray:
	var result := PackedByteArray()
	result.resize(length)
	result.fill(0)
	return result

func _matrix_as_ints(rows: Array[String]) -> Array:
	var result: Array = []
	for row in rows:
		var cells: Array[int] = []
		for column_index in range(row.length()):
			cells.append(int(row.substr(column_index, 1)))
		result.append(cells)
	return result

func _damage_data_byte(matrix: Array, grid: int, profile: int, block_index: int, byte_index: int, mark_erasure: bool) -> void:
	var params: Dictionary = Codec._params(grid, profile)
	var stream_index := byte_index * int(params["blocks"]) + block_index
	var placed_index := (int(params["multiplier"]) * stream_index) % int(params["stream_size"])
	var data_cells: Array = Codec._make_layout(grid)["data_cells"]
	var position: Vector2i = data_cells[placed_index * 8]
	var matrix_x := position.x + 4
	var matrix_y := position.y + 4
	if mark_erasure:
		matrix[matrix_y][matrix_x] = -1
	else:
		matrix[matrix_y][matrix_x] = 1 - matrix[matrix_y][matrix_x]
