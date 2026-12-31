extends SceneTree

const Preferences := preload("res://scripts/interface_languages.gd")

func _initialize() -> void:
	var pref := Preferences.new()
	var folder := OS.get_environment("QA_FRESH_PREFS")
	if folder.is_empty() or not DirAccess.dir_exists_absolute(folder):
		quit(1)
		return
	pref.preferences_path = folder.path_join("broken.cfg")
	if FileAccess.file_exists(pref.preferences_path):
		quit(1)
		return
	var file := FileAccess.open(pref.preferences_path, FileAccess.WRITE)
	file.store_line("[broken")
	file.close()
	var raw := FileAccess.get_file_as_bytes(pref.preferences_path)
	print("BEGIN expected ConfigFile parse diagnostic")
	var shown := pref.first_preview_launch()
	print("END expected ConfigFile parse diagnostic")
	if shown or raw.is_empty() or FileAccess.get_file_as_bytes(pref.preferences_path) != raw:
		print("FAIL replaced unreadable preferences")
		quit(1)
		return
	print("PASS corrupt preferences preserved and tip suppressed")
	pref.preferences_path = folder.path_join("nonexistent/first.cfg")
	print("BEGIN expected save warning")
	var first := pref.first_preview_launch()
	var second := pref.first_preview_launch()
	print("END expected save warning")
	if not first or not second or FileAccess.file_exists(pref.preferences_path):
		print("FAIL save failure incorrectly persisted")
		quit(1)
		return
	print("PASS unsaved tip may recur without creating preference files")
	quit(0)
