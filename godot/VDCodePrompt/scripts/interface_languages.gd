extends RefCounted

const DEFAULT_LOCALE := "en"
const CATALOG := "res://i18n/interface.json"
const PREFERENCES := "user://interface.cfg"

var names := {DEFAULT_LOCALE: "English"}
var translations: Array[Translation] = []
var preferences_path := PREFERENCES

func load_catalog() -> void:
	var catalog = JSON.parse_string(FileAccess.get_file_as_string(CATALOG))
	if not catalog is Dictionary:
		push_warning("Could not load the VDCode interface translations.")
		return
	var messages: Dictionary = catalog["messages"]
	for locale in catalog["languages"]:
		names[locale] = catalog["languages"][locale]
		if locale == DEFAULT_LOCALE:
			continue
		var translation := Translation.new()
		translation.locale = locale
		for source in messages:
			var text: String = messages[source].get(locale, "")
			if not text.is_empty():
				translation.add_message(source, text)
		TranslationServer.add_translation(translation)
		translations.append(translation)

func unload_catalog() -> void:
	for translation in translations:
		TranslationServer.remove_translation(translation)

func saved_locale() -> String:
	var config := ConfigFile.new()
	if config.load(preferences_path) == OK:
		var locale = config.get_value("interface", "language", DEFAULT_LOCALE)
		if names.has(locale):
			return locale
	return DEFAULT_LOCALE

# Remember only whether the non-modal tip has been shown. Never replace an
# unreadable settings file or add a record of user input.
func first_preview_launch() -> bool:
	var config := ConfigFile.new()
	var status := config.load(preferences_path)
	if status != OK and status != ERR_FILE_NOT_FOUND:
		return false
	if config.get_value("interface", "welcome_seen", false):
		return false
	config.set_value("interface", "welcome_seen", true)
	if config.save(preferences_path) != OK:
		push_warning("Could not save the welcome preference.")
	return true

func save_locale(locale: String) -> Error:
	var config := ConfigFile.new()
	config.load(preferences_path)
	config.set_value("interface", "language", locale)
	return config.save(preferences_path)
