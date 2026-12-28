extends RefCounted

## Only the current desktop carrier is available. Keep its limits and
## verification contract independent of the Create / Read presentation.
const CARRIER := "M001"
const CAPACITY_BYTES := 3313
const PROTECTION := "Plain data · No encryption · Processed on this device"
const RECOVERY := "Maximum recovery · Corrects supported errors, then verifies the recovered bytes."

static func _digest(data: PackedByteArray) -> String:
	var context := HashingContext.new()
	context.start(HashingContext.HASH_SHA256)
	if not data.is_empty():
		context.update(data)
	return context.finish().hex_encode()

static func verified_preview(raw: PackedByteArray, png: PackedByteArray, result: Dictionary) -> bool:
	if result.get("status") != "verified" or png.is_empty() or raw.size() > CAPACITY_BYTES:
		return false
	var expected := _digest(raw)
	return result.get("input_sha256") == expected and result.get("verified_sha256") == expected \
		and result.get("output_sha256") == _digest(png)
