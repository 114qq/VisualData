extends AcceptDialog

const EDITION := "VDCode  0.1 Preview"
const TOPICS := {
	"How to use": "Import a file to preserve its exact bytes, or enter text. Each card holds up to 3,313 bytes. After verification, save the PNG and send it as an original file attachment. To recover the file, choose Read, open the original PNG and save the bytes with the original extension.",
	"Troubleshooting": "Can't read a card? Ask for the original PNG. Cropping, resizing and recompression can damage it. If saving fails, check free space and choose a new file name. Keep the original until you have compared the recovered file.",
	"Privacy": "Files are processed on this device. Anyone with a compatible reader can read a card. Never put secrets in it. Language and welcome preferences are stored locally. The app opens the clipboard only when you request a copy or paste.",
	"Get help": "For feedback, see 114qq/VisualData on GitHub. Include the version, Windows version, steps and exact error. Use a public example. Do not post private files, cards, screenshots or credentials.",
}

static func read_commit(path: String) -> String:
	if not FileAccess.file_exists(path):
		return ""
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null or file.get_length() > 64:
		return ""
	var value := file.get_as_text().strip_edges().to_lower()
	if value.length() != 40:
		return ""
	for character in value:
		if not "0123456789abcdef".contains(character):
			return ""
	return value

func _ready() -> void:
	title = tr("About and help")
	ok_button_text = tr("Close")
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 10)
	add_child(box)
	var heading := Label.new()
	heading.text = EDITION + "   ·   Windows x64"
	heading.add_theme_font_size_override("font_size", 18)
	box.add_child(heading)
	var build := Label.new()
	build.name = "SourceCommit"
	var commit := ""
	if not OS.has_feature("editor"):
		commit = read_commit(OS.get_executable_path().get_base_dir().path_join("SOURCE_COMMIT.txt"))
	var source := tr("Build unavailable") if commit.is_empty() else tr("Source commit") + " " + commit
	build.text = "VisualData   ·   " + source
	# Give wrapping a width before the popup computes its first minimum height.
	build.custom_minimum_size.x = 320
	build.size.x = 440
	build.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	build.add_theme_font_size_override("font_size", 13)
	box.add_child(build)

	# All guidance is local. Changing the selected topic never opens a browser.
	var menu := OptionButton.new()
	menu.name = "HelpTopics"
	menu.accessibility_name = tr("About and help")
	menu.custom_minimum_size.y = 40
	for topic in TOPICS:
		menu.add_item(tr(topic))
	box.add_child(menu)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.focus_mode = Control.FOCUS_ALL
	box.add_child(scroll)
	var copy := Label.new()
	copy.name = "HelpAnswer"
	copy.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	copy.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	copy.text = tr(TOPICS.values()[0])
	scroll.add_child(copy)
	menu.item_selected.connect(func(index: int):
		copy.text = tr(TOPICS.values()[index])
		scroll.scroll_vertical = 0
	)
	menu.grab_focus.call_deferred()
