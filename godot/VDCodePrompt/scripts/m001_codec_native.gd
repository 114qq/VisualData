extends RefCounted
class_name VDCodeM001Native

# Pure GDScript M001 revision-0 encoder prototype.
# The implementation deliberately follows research/A0/verify.py byte-for-byte.
# Deterministic matrix encoding, known-grid matrix decoding and RS correction are native GDScript.

const GRID_SIZES := [64, 96, 128, 192]
const RS_DATA_BYTES := 223
const RS_PARITY_BYTES := 32
const RS_CODEWORD_BYTES := 255
const HASH_BYTES := 32

static func payload_capacity(grid: int, profile: int = 3) -> int:
	var params := _params(grid, profile)
	if not params.get("ok", false):
		return -1
	return RS_DATA_BYTES * int(params["blocks"]) - HASH_BYTES

static func encode(payload: PackedByteArray, grid: int = 0, profile: int = 3) -> Dictionary:
	if profile != 1 and profile != 3:
		return {"ok": false, "error": "unsupported profile"}
	var selected_grid := grid
	if selected_grid == 0:
		selected_grid = -1
		for candidate in GRID_SIZES:
			if payload.size() <= payload_capacity(candidate, profile):
				selected_grid = candidate
				break
		if selected_grid < 0:
			return {"ok": false, "error": "payload exceeds 3313 bytes"}
	if not GRID_SIZES.has(selected_grid):
		return {"ok": false, "error": "unsupported grid"}
	var params := _params(selected_grid, profile)
	var blocks := int(params["blocks"])
	var stream_size := int(params["stream_size"])
	var multiplier := int(params["multiplier"])
	var capacity := RS_DATA_BYTES * blocks - HASH_BYTES
	if payload.size() > capacity:
		return {"ok": false, "error": "payload exceeds selected grid capacity"}

	var header := _make_header(selected_grid, profile, payload.size())
	var frame := payload.duplicate()
	frame.append_array(_sha256(payload))
	frame.resize(blocks * RS_DATA_BYTES)

	var generator := _rs_generator(RS_PARITY_BYTES)
	var codewords: Array = []
	for block_index in range(blocks):
		var start := block_index * RS_DATA_BYTES
		var data_block := frame.slice(start, start + RS_DATA_BYTES)
		codewords.append(_rs_encode(data_block, generator))

	var interleaved := PackedByteArray()
	interleaved.resize(stream_size)
	var cursor := 0
	for byte_index in range(RS_CODEWORD_BYTES):
		for block_index in range(blocks):
			interleaved[cursor] = codewords[block_index][byte_index]
			cursor += 1

	var placed := PackedByteArray()
	placed.resize(stream_size)
	for index in range(stream_size):
		placed[(multiplier * index) % stream_size] = interleaved[index]

	var layout := _make_layout(selected_grid)
	var base: Array = layout["base"]
	var header_slots: Array = layout["header_slots"]
	var data_cells: Array = layout["data_cells"]
	if header_slots.size() < 336 or data_cells.size() < stream_size * 8:
		return {"ok": false, "error": "layout capacity invariant failed"}

	var header_bits := _bits(header)
	for copy_index in range(3):
		for bit_index in range(112):
			var position: Vector2i = header_slots[copy_index * 112 + bit_index]
			base[position.y][position.x] = header_bits[bit_index]

	var data_bits := _bits(placed)
	for bit_index in range(data_bits.size()):
		var position: Vector2i = data_cells[bit_index]
		base[position.y][position.x] = data_bits[bit_index]

	var matrix_rows: Array[String] = []
	var full_width := selected_grid + 8
	var quiet_row := _repeat("1", full_width)
	for index in range(4):
		matrix_rows.append(quiet_row)
	for row_index in range(selected_grid):
		var row := "1111"
		for column_index in range(selected_grid):
			row += str(int(base[row_index][column_index]))
		row += "1111"
		matrix_rows.append(row)
	for index in range(4):
		matrix_rows.append(quiet_row)

	return {
		"ok": true,
		"grid": selected_grid,
		"profile": profile,
		"payload": payload.duplicate(),
		"header": header,
		"frame": frame,
		"codewords": codewords,
		"interleaved": interleaved,
		"placed": placed,
		"matrix": matrix_rows,
		"matrix_sha256": _matrix_sha256(matrix_rows),
		"payload_capacity": capacity,
		"blocks": blocks,
		"permutation_multiplier": multiplier,
		"header_slots_count": header_slots.size(),
		"data_cells_count": data_cells.size()
	}

static func _params(grid: int, profile: int) -> Dictionary:
	if not GRID_SIZES.has(grid) or (profile != 1 and profile != 3):
		return {"ok": false}
	var block_count := int((grid - 16) * (grid - 16) / 2040)
	var stream_size := RS_CODEWORD_BYTES * block_count
	var multiplier := 1
	if profile == 3:
		multiplier = int(ceil(sqrt(float(stream_size))))
		while _gcd(multiplier, stream_size) != 1:
			multiplier += 1
	return {
		"ok": true,
		"blocks": block_count,
		"stream_size": stream_size,
		"multiplier": multiplier
	}

static func _gcd(a: int, b: int) -> int:
	var left := a
	var right := b
	while right != 0:
		var remainder := left % right
		left = right
		right = remainder
	return left

static func _gf_mul(a: int, b: int) -> int:
	var left := a
	var right := b
	var result := 0
	while right > 0:
		if (right & 1) != 0:
			result = result ^ left
		left = left << 1
		if (left & 0x100) != 0:
			left = left ^ 0x11d
		right = right >> 1
	return result

static func _gf_pow(value: int, exponent: int) -> int:
	var result := 1
	for index in range(exponent):
		result = _gf_mul(result, value)
	return result

static func _poly_mul(left: PackedInt32Array, right: PackedInt32Array) -> PackedInt32Array:
	var product := PackedInt32Array()
	product.resize(left.size() + right.size() - 1)
	for left_index in range(left.size()):
		for right_index in range(right.size()):
			product[left_index + right_index] = product[left_index + right_index] ^ _gf_mul(left[left_index], right[right_index])
	return product

static func _rs_generator(parity_bytes: int) -> PackedInt32Array:
	var generator := PackedInt32Array([1])
	for root_index in range(parity_bytes):
		generator = _poly_mul(generator, PackedInt32Array([1, _gf_pow(2, root_index)]))
	return generator

static func _rs_encode(data: PackedByteArray, generator: PackedInt32Array) -> PackedByteArray:
	var work := PackedInt32Array()
	work.resize(data.size() + RS_PARITY_BYTES)
	for index in range(data.size()):
		work[index] = data[index]
	for index in range(data.size()):
		var factor := work[index]
		if factor == 0:
			continue
		for generator_index in range(generator.size()):
			work[index + generator_index] = work[index + generator_index] ^ _gf_mul(factor, generator[generator_index])
	var codeword := data.duplicate()
	for index in range(RS_PARITY_BYTES):
		codeword.append(work[data.size() + index])
	return codeword

static func decode_matrix(matrix: Array) -> Dictionary:
	var grid := matrix.size() - 8
	if not GRID_SIZES.has(grid) or matrix.size() != grid + 8:
		return {"ok": false, "error": "matrix dimensions"}
	for row_index in range(matrix.size()):
		if not (matrix[row_index] is Array) or matrix[row_index].size() != grid + 8:
			return {"ok": false, "error": "matrix dimensions"}
		for value in matrix[row_index]:
			if int(value) != -1 and int(value) != 0 and int(value) != 1:
				return {"ok": false, "error": "matrix alphabet"}

	var layout := _make_layout(grid)
	var base: Array = layout["base"]
	var header_slots: Array = layout["header_slots"]
	var data_cells: Array = layout["data_cells"]
	var variable_cells: Dictionary = {}
	for position in header_slots:
		variable_cells[Vector2i(position.x + 4, position.y + 4)] = true
	for position in data_cells:
		variable_cells[Vector2i(position.x + 4, position.y + 4)] = true

	for row_index in range(grid + 8):
		for column_index in range(grid + 8):
			var position := Vector2i(column_index, row_index)
			if variable_cells.has(position):
				continue
			var expected := 1
			if row_index >= 4 and row_index < grid + 4 and column_index >= 4 and column_index < grid + 4:
				expected = int(base[row_index - 4][column_index - 4])
			if int(matrix[row_index][column_index]) != expected:
				return {"ok": false, "error": "fixed pattern"}

	if header_slots.size() < 336:
		return {"ok": false, "error": "header slots"}
	var raw_header: Array[int] = []
	for index in range(336):
		var position: Vector2i = header_slots[index]
		raw_header.append(int(matrix[position.y + 4][position.x + 4]))
	var header_bits: Array[int] = []
	for index in range(112):
		var first_vote := raw_header[index]
		var second_vote := raw_header[index + 112]
		var third_vote := raw_header[index + 224]
		var zero_votes := int(first_vote == 0) + int(second_vote == 0) + int(third_vote == 0)
		var one_votes := int(first_vote == 1) + int(second_vote == 1) + int(third_vote == 1)
		if zero_votes >= 2:
			header_bits.append(0)
		elif one_votes >= 2:
			header_bits.append(1)
		else:
			return {"ok": false, "error": "header vote"}
	var header := _unbits(header_bits)
	if header.size() != 14:
		return {"ok": false, "error": "header length"}
	var magic := (int(header[0]) << 8) | int(header[1])
	var revision := int(header[2])
	var method := int(header[3])
	var declared_grid := (int(header[4]) << 8) | int(header[5])
	var bits_per_module := int(header[6])
	var profile := int(header[7])
	var payload_length := (int(header[8]) << 24) | (int(header[9]) << 16) | (int(header[10]) << 8) | int(header[11])
	var declared_crc := (int(header[12]) << 8) | int(header[13])
	if magic != 0x5644 or revision != 0 or method != 1 or declared_grid != grid or bits_per_module != 1:
		return {"ok": false, "error": "header fields"}
	if _crc16(header.slice(0, 12)) != declared_crc:
		return {"ok": false, "error": "header crc"}

	var params := _params(grid, profile)
	if not params.get("ok", false):
		return {"ok": false, "error": "unsupported profile"}
	var blocks := int(params["blocks"])
	var stream_size := int(params["stream_size"])
	var multiplier := int(params["multiplier"])
	if payload_length > RS_DATA_BYTES * blocks - HASH_BYTES:
		return {"ok": false, "error": "payload length"}

	var placed_bits: Array[int] = []
	var placed_erasures: Array[bool] = []
	for byte_index in range(stream_size):
		var erased := false
		for bit_index in range(8):
			var cell_position: Vector2i = data_cells[byte_index * 8 + bit_index]
			var value := int(matrix[cell_position.y + 4][cell_position.x + 4])
			if value == -1:
				erased = true
				value = 0
			placed_bits.append(value)
		placed_erasures.append(erased)
	var placed := _unbits(placed_bits)
	var stream := PackedByteArray()
	stream.resize(stream_size)
	var stream_erasures: Array[bool] = []
	stream_erasures.resize(stream_size)
	stream_erasures.fill(false)
	for index in range(stream_size):
		var placed_index := (multiplier * index) % stream_size
		stream[index] = placed[placed_index]
		stream_erasures[index] = placed_erasures[placed_index]

	var frame := PackedByteArray()
	for block_index in range(blocks):
		var block := PackedByteArray()
		var block_erasures: Array[int] = []
		for byte_index in range(RS_CODEWORD_BYTES):
			var stream_index := byte_index * blocks + block_index
			block.append(stream[stream_index])
			if stream_erasures[stream_index]:
				block_erasures.append(byte_index)
		var decoded_block := rs_decode(block, block_erasures, RS_PARITY_BYTES)
		if not decoded_block.get("ok", false):
			return {"ok": false, "error": "RS block %d: %s" % [block_index, str(decoded_block.get("error", "decode failed"))]}
		var recovered_codeword: PackedByteArray = decoded_block["codeword"]
		frame.append_array(recovered_codeword.slice(0, RS_DATA_BYTES))

	if frame.size() != blocks * RS_DATA_BYTES:
		return {"ok": false, "error": "frame length"}
	var payload := frame.slice(0, payload_length)
	var digest := frame.slice(payload_length, payload_length + HASH_BYTES)
	if digest != _sha256(payload):
		return {"ok": false, "error": "payload digest"}
	for index in range(payload_length + HASH_BYTES, frame.size()):
		if frame[index] != 0:
			return {"ok": false, "error": "nonzero padding"}
	return {
		"ok": true,
		"payload": payload,
		"grid": grid,
		"profile": profile,
		"corrected_frame": frame
	}

static func _unbits(bits: Array[int]) -> PackedByteArray:
	var result := PackedByteArray()
	if bits.size() % 8 != 0:
		return result
	for offset in range(0, bits.size(), 8):
		var value := 0
		for bit_index in range(8):
			value = (value << 1) | bits[offset + bit_index]
		result.append(value)
	return result

static func rs_decode(codeword: PackedByteArray, erasures: Array = [], parity_bytes: int = RS_PARITY_BYTES) -> Dictionary:
	if codeword.size() != RS_CODEWORD_BYTES:
		return {"ok": false, "error": "codeword length"}
	if parity_bytes <= 0 or parity_bytes >= RS_CODEWORD_BYTES:
		return {"ok": false, "error": "parity length"}
	if erasures.size() > parity_bytes:
		return {"ok": false, "error": "erasures"}
	var seen: Dictionary = {}
	for position in erasures:
		if int(position) < 0 or int(position) >= codeword.size() or seen.has(int(position)):
			return {"ok": false, "error": "erasures"}
		seen[int(position)] = true

	var tables := _gf_tables()
	var exp: Array[int] = tables["exp"]
	var log: Array[int] = tables["log"]
	var syndromes := _rs_syndromes(codeword, parity_bytes, exp, log)
	var modified_syndromes: Array[int] = syndromes.duplicate()
	var erasure_locator: Array[int] = [1]
	for position in erasures:
		var location := exp[codeword.size() - 1 - int(position)]
		var erasure_factor: Array[int] = [1, location]
		erasure_locator = _poly_mul_array(erasure_locator, erasure_factor, exp, log)
		var next_syndromes: Array[int] = []
		for index in range(modified_syndromes.size() - 1):
			next_syndromes.append(modified_syndromes[index + 1] ^ _gf_mul_fast(location, modified_syndromes[index], exp, log))
		modified_syndromes = next_syndromes

	var unknown_locator := _berlekamp_massey(modified_syndromes, exp, log)
	var unknown_errors := unknown_locator.size() - 1
	if 2 * unknown_errors + erasures.size() > parity_bytes:
		return {"ok": false, "error": "correction radius"}

	var locator := _poly_mul_array(erasure_locator, unknown_locator, exp, log)
	var positions: Array[int] = []
	for index in range(codeword.size()):
		var location := exp[codeword.size() - 1 - index]
		if _poly_eval(locator, _gf_inv_fast(location, exp, log), exp, log) == 0:
			positions.append(index)
	if positions.size() != locator.size() - 1:
		return {"ok": false, "error": "error locator roots"}

	var count := positions.size()
	var equations: Array = []
	for syndrome_index in range(count):
		var equation: Array[int] = []
		for position in positions:
			equation.append(exp[((codeword.size() - 1 - position) * syndrome_index) % 255])
		equation.append(syndromes[syndrome_index])
		equations.append(equation)

	for column in range(count):
		var pivot := -1
		for row_index in range(column, count):
			if equations[row_index][column] != 0:
				pivot = row_index
				break
		if pivot < 0:
			return {"ok": false, "error": "singular magnitude system"}
		if pivot != column:
			var temporary: Array[int] = equations[column]
			equations[column] = equations[pivot]
			equations[pivot] = temporary
		var scale: int = _gf_inv_fast(int(equations[column][column]), exp, log)
		for cell in range(count + 1):
			equations[column][cell] = _gf_mul_fast(equations[column][cell], scale, exp, log)
		for row_index in range(count):
			if row_index == column:
				continue
			var factor: int = int(equations[row_index][column])
			if factor == 0:
				continue
			for cell in range(count + 1):
				equations[row_index][cell] = equations[row_index][cell] ^ _gf_mul_fast(factor, equations[column][cell], exp, log)

	var corrected := codeword.duplicate()
	for index in range(count):
		var position := positions[index]
		corrected[position] = corrected[position] ^ equations[index][count]
	var final_syndromes := _rs_syndromes(corrected, parity_bytes, exp, log)
	for syndrome in final_syndromes:
		if syndrome != 0:
			return {"ok": false, "error": "syndrome verification"}
	return {
		"ok": true,
		"codeword": corrected,
		"corrected_positions": positions,
		"corrected_count": count
	}

static func _gf_tables() -> Dictionary:
	var exp: Array[int] = [1]
	var log: Array[int] = []
	log.resize(256)
	log.fill(0)
	for index in range(254):
		var value := exp[exp.size() - 1] * 2
		if value >= 256:
			value = value ^ 0x11d
		exp.append(value)
	for index in range(255):
		log[exp[index]] = index
	for index in range(255):
		exp.append(exp[index])
	return {"exp": exp, "log": log}

static func _gf_mul_fast(a: int, b: int, exp: Array[int], log: Array[int]) -> int:
	if a == 0 or b == 0:
		return 0
	return exp[log[a] + log[b]]

static func _gf_inv_fast(value: int, exp: Array[int], log: Array[int]) -> int:
	if value == 0:
		return 0
	return exp[255 - log[value]]

static func _poly_mul_array(left: Array[int], right: Array[int], exp: Array[int], log: Array[int]) -> Array[int]:
	var product: Array[int] = []
	product.resize(left.size() + right.size() - 1)
	product.fill(0)
	for left_index in range(left.size()):
		for right_index in range(right.size()):
			product[left_index + right_index] = product[left_index + right_index] ^ _gf_mul_fast(left[left_index], right[right_index], exp, log)
	return product

static func _poly_eval(polynomial: Array[int], value: int, exp: Array[int], log: Array[int]) -> int:
	var result := 0
	for index in range(polynomial.size() - 1, -1, -1):
		result = _gf_mul_fast(result, value, exp, log) ^ polynomial[index]
	return result

static func _rs_syndromes(codeword: PackedByteArray, parity_bytes: int, exp: Array[int], log: Array[int]) -> Array[int]:
	var syndromes: Array[int] = []
	for root_index in range(parity_bytes):
		var root := exp[root_index]
		var value := 0
		for symbol in codeword:
			value = _gf_mul_fast(value, root, exp, log) ^ int(symbol)
		syndromes.append(value)
	return syndromes

static func _berlekamp_massey(syndromes: Array[int], exp: Array[int], log: Array[int]) -> Array[int]:
	var current: Array[int] = [1]
	var previous: Array[int] = [1]
	var degree := 0
	var shift := 1
	var last_discrepancy := 1
	for index in range(syndromes.size()):
		var discrepancy := syndromes[index]
		for coefficient in range(1, degree + 1):
			discrepancy = discrepancy ^ _gf_mul_fast(current[coefficient], syndromes[index - coefficient], exp, log)
		if discrepancy == 0:
			shift += 1
			continue
		var snapshot: Array[int] = current.duplicate()
		var factor := _gf_mul_fast(discrepancy, _gf_inv_fast(last_discrepancy, exp, log), exp, log)
		var required_size := previous.size() + shift
		while current.size() < required_size:
			current.append(0)
		for coefficient in range(previous.size()):
			current[coefficient + shift] = current[coefficient + shift] ^ _gf_mul_fast(factor, previous[coefficient], exp, log)
		if 2 * degree <= index:
			degree = index + 1 - degree
			previous = snapshot
			last_discrepancy = discrepancy
			shift = 1
		else:
			shift += 1
	return current.slice(0, degree + 1)

static func _crc16(data: PackedByteArray) -> int:
	var checksum := 0xffff
	for value in data:
		checksum = checksum ^ (int(value) << 8)
		for bit_index in range(8):
			if (checksum & 0x8000) != 0:
				checksum = ((checksum << 1) ^ 0x1021) & 0xffff
			else:
				checksum = (checksum << 1) & 0xffff
	return checksum

static func _append_u16(target: PackedByteArray, value: int) -> void:
	target.append((value >> 8) & 0xff)
	target.append(value & 0xff)

static func _append_u32(target: PackedByteArray, value: int) -> void:
	target.append((value >> 24) & 0xff)
	target.append((value >> 16) & 0xff)
	target.append((value >> 8) & 0xff)
	target.append(value & 0xff)

static func _make_header(grid: int, profile: int, payload_length: int) -> PackedByteArray:
	var header := PackedByteArray()
	_append_u16(header, 0x5644)
	header.append(0) # revision
	header.append(1) # method
	_append_u16(header, grid)
	header.append(1) # one bit per module
	header.append(profile)
	_append_u32(header, payload_length)
	_append_u16(header, _crc16(header))
	return header

static func _sha256(data: PackedByteArray) -> PackedByteArray:
	var context := HashingContext.new()
	context.start(HashingContext.HASH_SHA256)
	if data.size() > 0:
		context.update(data)
	return context.finish()

static func _bits(data: PackedByteArray) -> Array[int]:
	var result: Array[int] = []
	for value in data:
		for shift in range(7, -1, -1):
			result.append((int(value) >> shift) & 1)
	return result

static func _make_layout(grid: int) -> Dictionary:
	var base: Array = []
	for row_index in range(grid):
		var row: Array[int] = []
		row.resize(grid)
		row.fill(1)
		base.append(row)

	var reserved: Dictionary = {}
	var marker_origins := [
		Vector2i(0, 0),
		Vector2i(grid - 7, 0),
		Vector2i(0, grid - 7),
		Vector2i(grid - 7, grid - 7)
	]
	for origin in marker_origins:
		for row_index in range(maxi(0, origin.y - 1), mini(grid, origin.y + 8)):
			for column_index in range(maxi(0, origin.x - 1), mini(grid, origin.x + 8)):
				reserved[Vector2i(column_index, row_index)] = true
		for marker_y in range(7):
			for marker_x in range(7):
				var dark := marker_y == 0 or marker_y == 6 or marker_x == 0 or marker_x == 6
				dark = dark or (marker_y >= 2 and marker_y <= 4 and marker_x >= 2 and marker_x <= 4)
				base[origin.y + marker_y][origin.x + marker_x] = 0 if dark else 1
	if grid >= 7:
		base[grid - 4][grid - 4] = 1

	for index in range(8, grid - 8):
		var timing_bit := (index - 8) % 2
		base[7][index] = timing_bit
		base[index][7] = timing_bit
		base[grid - 8][index] = timing_bit
		reserved[Vector2i(index, 7)] = true
		reserved[Vector2i(7, index)] = true
		reserved[Vector2i(index, grid - 8)] = true

	var header_slots: Array[Vector2i] = []
	for row_index in range(grid):
		for column_index in range(grid):
			var in_ring := row_index < 8 or row_index >= grid - 8 or column_index < 8 or column_index >= grid - 8
			var position := Vector2i(column_index, row_index)
			if in_ring and not reserved.has(position):
				header_slots.append(position)

	var data_cells: Array[Vector2i] = []
	for row_index in range(8, grid - 8):
		for column_index in range(8, grid - 8):
			data_cells.append(Vector2i(column_index, row_index))

	return {
		"base": base,
		"header_slots": header_slots,
		"data_cells": data_cells
	}

static func _repeat(value: String, count: int) -> String:
	var result := ""
	for index in range(count):
		result += value
	return result

static func _matrix_sha256(rows: Array[String]) -> String:
	var canonical := PackedByteArray()
	for row in rows:
		canonical.append_array(row.to_utf8_buffer())
		canonical.append(10)
	return _sha256(canonical).hex_encode()
