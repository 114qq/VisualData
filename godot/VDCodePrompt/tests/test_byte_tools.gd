extends SceneTree

const Waiter := preload("res://tests/decode_test_waiter.gd")
const Profile := preload("res://scripts/desktop_card_profile.gd")

# Never touch the desktop clipboard in an automated run.
class FixtureApp extends "res://scripts/main_redesign.gd":
	var copied := ""
	var available := true

	func _write_digest(digest: String) -> bool:
		copied = digest
		return available

# A semaphore holds the real Thread across exit, with no timing assumptions.
class HeldCompare extends "res://scripts/desktop_compare_job.gd":
	var gate := Semaphore.new()
	var released_on_close := false
	var result_status := ""

	func _compare(path: String, expected: PackedByteArray) -> Dictionary:
		gate.wait()
		var result := super._compare(path, expected)
		result_status = result.status
		return result

	func close() -> void:
		released_on_close = _worker.is_alive()
		gate.post()
		super.close()

var app: FixtureApp
var folder: String
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func check(ok: bool, description: String) -> void:
	print("PASS: " if ok else "FAIL: ", description)
	if not ok:
		failures += 1

func _file(name: String, data: PackedByteArray) -> String:
	var path := folder.path_join(name)
	var f := FileAccess.open(path, FileAccess.WRITE)
	if not data.is_empty():
		f.store_buffer(data)
	f.close()
	return path

func _select(path: String) -> void:
	app.compare_button.pressed.emit()
	var dialog := app.get_child(-1) as FileDialog
	if dialog == null or dialog.file_mode != FileDialog.FILE_MODE_OPEN_FILE:
		check(false, "read-only comparison picker available")
		return
	dialog.file_selected.emit(path)

func _compare(path: String, expected: String) -> void:
	_select(path)
	check(app.compare_button.disabled and app._compare_job != null, "one background read")
	check(await Waiter.wait_for_idle(app) and app._comparison.get("status") == expected
		and not app.compare_button.disabled and app.compare_note.visible, "comparison " + expected)

func _fixture(raw: PackedByteArray) -> void:
	app._clear_decoded_result()
	app.has_decoded_payload = true
	app.decoded_bytes = raw
	app._refresh_decoded_controls()
	app._set_decode_status("Verified · %d bytes · SHA-256 %s", [raw.size(), Profile._digest(raw)])

func _layout(locale: String, dimensions: Vector2i, name: String) -> void:
	root.size = dimensions
	TranslationServer.set_locale(locale)
	app._build_ui()
	for i in 5:
		await process_frame
	var bounds := Rect2(Vector2.ZERO, Vector2(root.size))
	var valid := true
	for control in [app.read_inspector.canvas, app.decoded_preview, app.save_button, app.compare_button,
			app.copy_digest_button, app.compare_note, app.decode_status,
			app.read_inspector.get_parent().get_parent().get_child(-1)]:
		if not bounds.encloses(control.get_global_rect()):
			print("Outside ", name, " ", control.get_class(), " ", control.get_global_rect(), " / ", bounds)
			valid = false
	check(valid and not app.save_button.get_global_rect().intersects(app.compare_button.get_global_rect())
		and not app.compare_button.get_global_rect().intersects(app.copy_digest_button.get_global_rect()),
		"layout " + name)
	var directory := OS.get_environment("VDCODE_WORKFLOW_SCREENSHOTS")
	if not directory.is_empty() and DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		check(root.get_texture().get_image().save_png(directory.path_join(name + ".png")) == OK, "rendered " + name)

func _run() -> void:
	root.size = Vector2i(1000, 720)
	app = FixtureApp.new()
	app.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(app)
	folder = app.temp_dir.path_join("byte-tools-%d" % Time.get_ticks_usec())
	DirAccess.make_dir_recursive_absolute(folder)
	TranslationServer.set_locale("en")
	app._set_page("decode")
	check(app.compare_button == null and app.copy_digest_button == null, "Simple stays unchanged")
	app._toggle_visual_style()
	check(app.copy_digest_button.disabled and app.compare_button.disabled, "no actions before verification")
	var payload := "VisualData · 確認\r\n".to_utf8_buffer()
	payload = PackedByteArray([239, 187, 191]) + payload
	var target := _file("原文件.bin", payload)
	var card := folder.path_join("card.png")
	if app._encode_card(payload, card).get("status") != "verified":
		printerr("FAIL: create fixture")
		quit(2)
		return
	app._decode_image_path(card)
	check(await Waiter.wait_for_idle(app) and app.has_decoded_payload and not app.copy_digest_button.disabled
		and app.decoded_bytes == payload, "real codec verified the BOM and CRLF")
	await _compare(target, "match")
	check(app.compare_note.text.contains("Identical") and app.compare_note.text.contains("原文件.bin"),
		"match identifies selected file")
	await _layout("zh_CN", Vector2i(1000, 720), "zh-match")
	check(app.compare_button.text == "比对原文件…" and app.compare_note.text.contains("完全一致"),
		"Chinese comparison survives rebuild")
	var other := payload.duplicate()
	other[-1] = 13
	await _compare(_file("different.bin", other), "difference")
	check(app._comparison.get("byte") == payload.size(), "last byte uses one-based position")
	await _layout("ja", Vector2i(800, 600), "ja-difference")
	check(app.copy_digest_button.text.contains("コピー") and app.compare_note.text.contains("バイト目"),
		"Japanese controls and difference")
	await _layout("ja", Vector2i(640, 480), "ja-small")
	await _layout("zh_CN", Vector2i(640, 480), "zh-small")
	await _layout("en", Vector2i(640, 480), "en-small")
	await _layout("en", Vector2i(1000, 720), "en-difference")
	app.copy_digest_button.pressed.emit()
	check(app.copied == FileAccess.get_sha256(target) and app.copy_digest_button.text == "Copied",
		"clipboard receives exactly the file digest, including BOM and CRLF")
	app.available = false
	app.copy_digest_button.pressed.emit()
	var failure := app.get_child(-1) as AcceptDialog
	check(failure != null and app.copy_digest_button.text == "Copy SHA-256"
		and failure.dialog_text.contains("Could not confirm"), "copy failure visible")
	if failure != null:
		failure.hide()
		failure.queue_free()
	app.available = true
	await process_frame
	app.compare_button.pressed.emit()
	var picker := app.get_child(-1) as FileDialog
	picker.hide()
	picker.canceled.emit()
	check(app._comparison.is_empty() and not app.compare_note.visible and app._compare_job == null,
		"canceled picker cannot leave a match")
	app.compare_button.pressed.emit()
	picker = app.get_child(-1) as FileDialog
	_fixture(PackedByteArray([0, 1]))
	picker.file_selected.emit(target)
	check(app._compare_job == null and app._comparison.is_empty(), "obsolete picker ignored")
	_select(target)
	var worker := app._compare_job
	app._choose_reference_file()
	check(worker != null and worker == app._compare_job, "duplicate selection suppressed")
	_fixture(PackedByteArray([0, 2]))
	check(await Waiter.wait_for_idle(app) and not app.compare_note.visible and app._comparison.is_empty(),
		"previous worker cannot publish on next card")
	var binary := PackedByteArray([0, 255, 128, 13, 10, 65, 0])
	_fixture(binary)
	var bin_file := _file("binary.dat", binary)
	_select(bin_file)
	app._toggle_visual_style()
	check(await Waiter.wait_for_idle(app) and app.compare_note == null, "finish while Simple is open")
	app._toggle_visual_style()
	check(app.compare_note.visible and app._comparison.get("status") == "match", "same verified data keeps result")
	app._set_decode_status("Saved %d bytes to %s", [binary.size(), "example.dat"])
	app.copy_digest_button.pressed.emit()
	check(app.copied == "ba09cf45aa551fad969c68a21ca6586ced61e2e35bfa1d06970b83ae9e6a6c2e"
		and app.decode_status.text.contains("example.dat"), "digest ignores save status and binary placeholder")
	await _compare(_file("first.bin", PackedByteArray([1, 255, 128, 13, 10, 65, 0])), "difference")
	check(app._comparison.get("byte") == 1, "first byte is number 1")
	var large := PackedByteArray()
	large.resize(1024 * 1024)
	await _compare(_file("large.bin", large), "length")
	check(app._comparison.get("length") == large.size(), "oversize file reports its size")
	await _compare(folder.path_join("missing.dat"), "error")
	check(not FileAccess.file_exists(folder.path_join("missing.dat")) and app.decoded_bytes == binary
		and FileAccess.get_file_as_bytes(bin_file) == binary and not app.save_button.disabled,
		"failure creates nothing and preserves both inputs and Save")
	_fixture(PackedByteArray())
	await _compare(_file("empty.bin", PackedByteArray()), "match")
	app.copy_digest_button.pressed.emit()
	check(app.copied == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "empty SHA-256")
	await _compare(bin_file, "length")
	large.resize(Profile.CAPACITY_BYTES)
	_fixture(large)
	await _compare(_file("maximum.bin", large), "match")
	app.copied = ""
	app._decode_image_path(folder.path_join("missing.png"))
	app._copy_digest()
	check(await Waiter.wait_for_idle(app) and app.copy_digest_button.disabled and app.compare_button.disabled
		and app.copied.is_empty() and app.compare_note.text.is_empty(), "failed decode invalidates both actions")
	var held := HeldCompare.new()
	app._compare_job = held
	check(held.start(bin_file, binary, 1) == OK and held._worker.is_alive(), "active Compare at exit")
	app.free()
	check(held.released_on_close and not held._worker.is_started() and held.result_status == "match",
		"window exit joins live Compare after reading its snapshot")
	if held._worker.is_started():
		held.close()
	for name in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(folder.path_join(name))
	DirAccess.remove_absolute(folder)
	print("Byte tools failures: ", failures)
	quit(0 if failures == 0 else 1)
