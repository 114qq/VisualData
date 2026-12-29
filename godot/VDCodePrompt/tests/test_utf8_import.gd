extends SceneTree

var failures := 0
var app
var directory: String
var files: Array[String] = []

func _initialize() -> void:
	call_deferred("_run")

func check(condition: bool, label: String) -> void:
	if condition:
		print("PASS: ", label)
	else:
		failures += 1
		printerr("FAIL: ", label)

func dismiss_messages() -> void:
	for child in app.get_children():
		if child is AcceptDialog and not child is FileDialog:
			child.hide()
			child.queue_free()

func write_fixture(name: String, payload: PackedByteArray) -> String:
	var path := directory.path_join(name)
	files.append(path)
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_buffer(payload)
	file.close()
	return path

func select_import(path: String) -> void:
	app._on_import_pressed()
	var dialog = app.get_child(app.get_child_count() - 1)
	dialog.hide()
	dialog.file_selected.emit(path)
	dialog.queue_free()
	dismiss_messages()
	await process_frame

func generate(name: String, expected: PackedByteArray) -> bool:
	var path := directory.path_join(name + ".png")
	var recovered := directory.path_join(name + ".bin")
	files.append_array([path, recovered])
	app._on_generate_pressed()
	var dialog = app.get_child(app.get_child_count() - 1)
	if not dialog is FileDialog:
		dismiss_messages()
		return false
	dialog.hide()
	dialog.file_selected.emit(path)
	dialog.queue_free()
	dismiss_messages()
	if not FileAccess.file_exists(path):
		return false
	var result: Dictionary = app._run_bridge(PackedStringArray(["decode", "--image", path, "--output", recovered]))
	return result.get("status") == "verified" and FileAccess.file_exists(recovered) and FileAccess.get_file_as_bytes(recovered) == expected

func _run() -> void:
	app = load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	await process_frame
	directory = app.temp_dir.path_join("utf8-import-test-" + str(Time.get_ticks_usec()))
	DirAccess.make_dir_recursive_absolute(directory)
	var bom := PackedByteArray([239,187,191])
	var original := bom + "第一行\r\nsecond e\u0301\r\n".to_utf8_buffer()
	var samples := {
		"bom-only": bom,
		"original-26-byte": original,
		"crlf": "first\r\nsecond\r\n".to_utf8_buffer(),
		"lf": "first\nsecond\n".to_utf8_buffer(),
		"mixed": "first\r\nsecond\nlast\r".to_utf8_buffer(),
		"empty": PackedByteArray(),
		"unicode": "中文 emoji 🚀 e\u0301 �".to_utf8_buffer(),
		"embedded-nul": PackedByteArray([65,0,66]),
	}
	for key in samples:
		var payload: PackedByteArray = samples[key]
		await select_import(write_fixture(key + ".txt", payload))
		check(generate(key, payload), key + " source import -> Generate -> actual codec decode exact bytes")
	await select_import(write_fixture("edit.txt", original))
	app.prompt_edit.insert_text_at_caret("edited")
	await process_frame
	check(generate("edited", app.prompt_edit.text.to_utf8_buffer()), "editing uses visible UTF-8 bytes without restoring original BOM/line endings")
	await select_import(write_fixture("cancel-source.txt", original))
	app._on_import_pressed()
	var canceled = app.get_child(app.get_child_count() - 1)
	canceled.hide()
	canceled.canceled.emit()
	canceled.queue_free()
	check(generate("cancel", original), "cancel preserves original imported bytes")
	var malformed := {"overlong": PackedByteArray([192,175]), "surrogate": PackedByteArray([237,160,128]), "truncated": PackedByteArray([226,130]), "too-high": PackedByteArray([244,144,128,128]), "stray": PackedByteArray([128])}
	for key in malformed:
		await select_import(write_fixture("valid-before-" + key + ".txt", original))
		await select_import(write_fixture("invalid-" + key + ".txt", malformed[key]))
		app._on_generate_pressed()
		var result_dialog = app.get_child(app.get_child_count() - 1)
		check(not result_dialog is FileDialog, key + " malformed import cannot generate stale prompt")
		result_dialog.hide()
		result_dialog.queue_free()
		dismiss_messages()
	app.prompt_edit.insert_text_at_caret("new")
	await process_frame
	check(generate("after-failure", "new".to_utf8_buffer()), "new edit recovers from blocked import")
	for path in files:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(path)
	DirAccess.remove_absolute(directory)
	print("UTF-8 import failures: ", failures)
	quit(0 if failures == 0 else 1)
