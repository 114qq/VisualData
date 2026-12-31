extends SceneTree

const Waiter := preload("res://tests/decode_test_waiter.gd")
const MESSAGE := "VDCode could not load its image libraries. Extract the full package again or reinstall VDCode."

class FixtureApp extends "res://scripts/main_redesign.gd":
	func _bridge_command(arguments: PackedStringArray) -> Dictionary:
		return {"executable": OS.get_environment("QA_CODEC"), "arguments": arguments}

var failed := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(ok: bool, label: String) -> void:
	if not ok:
		failed += 1
	print("PASS " if ok else "FAIL ", label)

func _check_dialog(app: FixtureApp, locale: String, action: String, workspace: String) -> void:
	var idle := await Waiter.wait_for_idle(app, 15000)
	var dialog := app.get_child(-1) as AcceptDialog
	var text := app.tr(MESSAGE)
	var ok := idle and dialog != null and dialog.visible and dialog.dialog_text == text
	ok = ok and (locale == "en" or text != MESSAGE) and not DirAccess.dir_exists_absolute(workspace)
	_check(ok, locale + " " + action + " localized dialog and workspace cleanup")
	if dialog != null:
		dialog.hide()
		dialog.queue_free()
	await process_frame

func _run() -> void:
	if not FileAccess.file_exists(OS.get_environment("QA_CODEC")):
		quit(1)
		return
	for locale in ["en", "zh_CN", "ja"]:
		var app := FixtureApp.new()
		app.interface_languages.preferences_path = "user://qa-import-%s.cfg" % locale
		app.interface_languages.save_locale(locale)
		root.add_child(app)
		await process_frame
		app._accept_source(PackedByteArray([0, 255, 3]), "sample.bin", true)
		app.generate_button.pressed.emit()
		if app._active_create == null:
			quit(1)
			return
		await _check_dialog(app, locale, "create", app._active_create.workspace)
		_check(not app.generate_button.disabled, locale + " retry available")
		app._set_page("decode")
		app._decode_image_path(ProjectSettings.globalize_path("res://../../packaging/samples/binary.bin.png"))
		if app._active_decode == null:
			quit(1)
			return
		await _check_dialog(app, locale, "read", app._active_decode.workspace)
		_check(app.save_button.disabled and app.decoded_bytes.is_empty(), locale + " no stale save")
		app.queue_free()
		await process_frame
	print("Dialog failures = ", failed)
	quit(0 if failed == 0 else 1)
