extends Node

# A separate test pack supplies this entry point only. All product resources
# are mounted from the unmodified release PCK after the negative control.
const SCENE := "res://scenes/main_redesign.tscn"
var app
var output: String
var report := {}
var failures := 0

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var product := OS.get_executable_path().get_base_dir().path_join("Product.pck")
	if args.size() != 5 or args[0] not in ["produce", "consume"] \
			or not OS.has_feature("template") or OS.has_feature("editor") \
			or ResourceLoader.exists(SCENE) or not ProjectSettings.load_resource_pack(product):
		printerr("FAIL: expected an isolated release runtime and the original product pack")
		get_tree().quit(2)
		return
	var role := args[0]
	var input := args[1]
	output = args[2]
	app = load(SCENE).instantiate()
	add_child(app)
	var codec: String = app._bundled_codec_executable()
	if not FileAccess.file_exists(codec) or app._bridge_command(PackedStringArray()).get("executable") != codec:
		printerr("FAIL: missing bundled codec")
		get_tree().quit(3)
		return
	report = {"role": role, "os": OS.get_name(), "source_commit": args[3], "package_sha256": args[4],
		"pck_sha256": FileAccess.get_sha256(product), "codec_sha256": FileAccess.get_sha256(codec),
		"engine": Engine.get_version_info()["string"], "rows": []}
	await get_tree().process_frame
	var maximum := PackedByteArray()
	for i in 3313:
		maximum.append(i % 256)
	var fixtures := {
		"empty": PackedByteArray(),
		"binary": PackedByteArray([0, 255, 128, 13, 10, 65, 0]),
		"bom-mixed": PackedByteArray([239, 187, 191]) + "VisualData 中文\r\nsecond line\n".to_utf8_buffer(),
		"maximum": maximum,
		"oversize": maximum + PackedByteArray([0]),
	}
	for id in fixtures:
		var expected: PackedByteArray = fixtures[id]
		var prefix: String = (output if role == "produce" else input).path_join(id)
		var source := prefix + ".bin"
		var card := prefix + ".png"
		var saved := output.path_join(id + ".recovered")
		var row := {"fixture": id, "status": "failed"}
		report.rows.append(row)
		if role == "produce":
			var file := FileAccess.open(source, FileAccess.WRITE)
			if file != null:
				file.store_buffer(expected)
				file.close()
		if not FileAccess.file_exists(source) or FileAccess.get_file_as_bytes(source) != expected:
			row.reason = "missing or incorrect source fixture"
		else:
			row.source_sha256 = FileAccess.get_sha256(source)
			row.source_bytes = expected.size()
			if id == "oversize":
				row.reason = await _reject_oversize(source, card, saved)
			elif role == "produce":
				row.reason = await _create(source, expected, card)
			else:
				row.reason = await _read(card, source, expected, saved)
				if FileAccess.file_exists(saved):
					var actual := FileAccess.get_file_as_bytes(saved)
					row.recovered_bytes = actual.size()
					row.recovered_sha256 = FileAccess.get_sha256(saved)
					row.byte_exact = actual == expected
					if not row.byte_exact or row.recovered_sha256 != row.source_sha256:
						row.reason = "saved payload mismatch"
		if row.reason.is_empty():
			row.status = "rejected" if id == "oversize" else "passed"
		else:
			failures += 1
		print("EXCHANGE ", JSON.stringify(row))
		var record := FileAccess.open(output.path_join("records.json"), FileAccess.WRITE)
		if record == null:
			get_tree().quit(4)
			return
		record.store_string(JSON.stringify(report, "\t"))
		record.close()
	print("Exchange failures: ", failures)
	get_tree().quit(0 if failures == 0 else 1)

func _select(path: String) -> bool:
	var picker := app.get_child(-1) as FileDialog
	if picker == null:
		return false
	picker.hide()
	var before := Time.get_ticks_usec()
	picker.file_selected.emit(path)
	var elapsed := Time.get_ticks_usec() - before
	if path.ends_with(".png") or path.ends_with(".recovered"):
		print("SAVE_MEASURE ", path.get_file(), " handler_usec=", elapsed)
	picker.queue_free()
	return true

func _idle() -> bool:
	var deadline := Time.get_ticks_msec() + 30000
	while app.is_processing() and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	return not app.is_processing()

func _import_file(source: String) -> bool:
	app._set_page("create")
	app._on_file_import_pressed()
	if not _select(source):
		return false
	await get_tree().process_frame
	return true

func _create(source: String, expected: PackedByteArray, card: String) -> String:
	if not await _import_file(source) or app.import_failed or app._prompt_bytes() != expected:
		return "file import mismatch"
	app.generate_button.pressed.emit()
	if not await _idle():
		return "Create timeout"
	var preview := app.get_child(-1) as AcceptDialog
	if preview == null or not preview.visible or preview.title != app.tr("VDCode card preview"):
		return "no verified preview"
	for button in preview.get_ok_button().get_parent().get_children():
		if button is Button and button.text == app.tr("Save PNG…"):
			button.pressed.emit()
			await get_tree().process_frame
			if not _select(card):
				return "missing PNG picker"
			if app._active_save == null or not await _idle() or app._preview_feedback.text != app.tr("VDCode PNG saved."):
				return "PNG save not confirmed"
			preview.hide()
			preview.confirmed.emit()
			await get_tree().process_frame
			return "" if FileAccess.file_exists(card) else "PNG was not saved"
	return "missing preview Save action"

func _read(card: String, source: String, expected: PackedByteArray, saved: String) -> String:
	if not FileAccess.file_exists(card):
		return "missing producer card"
	app._set_page("decode")
	app._decode_image_path(card)
	if not app.save_button.disabled or app.has_decoded_payload:
		return "stale result during decode"
	if not await _idle() or not app.has_decoded_payload or app.save_button.disabled or app.decoded_bytes != expected:
		return "Read did not recover the expected bytes"
	app.save_button.pressed.emit()
	if not _select(saved) or app._active_save == null or not await _idle() \
			or not FileAccess.file_exists(saved) or app._has_open_dialog() or app.save_button.disabled:
		return "could not save recovered bytes"
	app._toggle_visual_style()
	if app.compare_button == null or app.compare_button.disabled or app.copy_digest_button.disabled:
		return "professional tools unavailable after save"
	app.compare_button.pressed.emit()
	if not _select(source) or not await _idle() or app._comparison.get("status") != "match" \
			or not app.compare_note.visible or FileAccess.get_file_as_bytes(source) != expected:
		return "professional comparison failed or changed the original"
	print("FILE_COMPARE ", source.get_file(), " match")
	app._toggle_visual_style()
	return ""

func _reject_oversize(source: String, card: String, saved: String) -> String:
	# Both roles just processed a maximum-size card. Establish a real, saveable
	# result on the producer too. Do not let rejection pass on a blank app.
	if report.role == "produce":
		app._set_page("decode")
		app._decode_image_path(output.path_join("maximum.png"))
		if not await _idle():
			return "maximum read timeout"
	if not app.has_decoded_payload or app.decoded_bytes.size() != 3313 or app.save_button.disabled:
		return "missing previous verified maximum"
	if not await _import_file(source) or not app.import_failed or not app.generate_button.disabled \
			or not app._prompt_bytes().is_empty() or app.has_decoded_payload:
		return "oversize did not invalidate the last result"
	var notice := app.get_child(-1) as AcceptDialog
	if notice == null or notice.title != app.tr("Import failed"):
		return "expected import rejection"
	notice.hide()
	notice.confirmed.emit()
	await get_tree().process_frame
	var token: int = app._create_generation
	app._on_generate_pressed()
	await get_tree().process_frame
	if app._active_create != null or token != app._create_generation:
		return "oversize started a generation"
	for child in app.get_children():
		if child is FileDialog or (child is AcceptDialog and child.title == app.tr("VDCode card preview")):
			return "stale preview or save dialog"
	app._set_page("decode")
	if not app.save_button.disabled or not app.decoded_bytes.is_empty() or not app.decoded_preview.text.is_empty():
		return "oversize retained Read data"
	app._on_save_exact_pressed()
	if app.get_child(-1) is FileDialog or FileAccess.file_exists(card) or FileAccess.file_exists(saved):
		return "oversize allowed publication"
	return ""
