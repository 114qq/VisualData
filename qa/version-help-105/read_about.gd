extends Node

# Only the test launcher has this script. Load the application's actual PCK.
func _ready() -> void:
	var pack := OS.get_executable_path().get_base_dir().path_join("VDCodePrompt.pck")
	if OS.has_feature("editor") or not ProjectSettings.load_resource_pack(pack, false):
		print("FAIL expected the Windows release runtime and its exported pack")
		get_tree().quit(1)
		return
	call_deferred("_run")

func _run() -> void:
	var expected := OS.get_environment("QA_EXPECTED_COMMIT")
	var app = load("res://scenes/main_redesign.tscn").instantiate()
	app.interface_languages.preferences_path = OS.get_environment("QA_NEW_PREFS")
	var tree := get_tree()
	tree.root.add_child(app)
	for frame in 5:
		await tree.process_frame
	var button := app.find_child("ProductHelp", true, false) as Button
	if button == null:
		print("FAIL missing help button")
		tree.quit(1)
		return
	button.pressed.emit()
	for frame in 5:
		await tree.process_frame
	var label := app.find_child("SourceCommit", true, false) as Label
	var want := "VisualData   ·   " + ("Build unavailable" if expected.is_empty() else "Source commit " + expected)
	if label == null or label.text != want or not label.is_visible_in_tree():
		print("FAIL help label missing, hidden or unexpected")
		tree.quit(1)
		return
	print("PASS exported About label = ", label.text)
	tree.quit(0)
