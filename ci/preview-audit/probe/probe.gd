extends Node

# Reconstruct the exact byte stream produced by #106 ci/desktop-interop/notices.gd.
# The header must match the packaged build-tool inventory, even on a runtime.
func _ready() -> void:
	var info := Engine.get_version_info()
	var credits := Engine.get_copyright_info()
	var licenses := Engine.get_license_info()
	var authors := Engine.get_author_info()
	var lines := PackedStringArray([
		"Godot Engine · " + info.string + " · " + info.hash,
		"Build-tool inventory. Individual export templates can use a subset.\n",
		Engine.get_license_text(),
		"\nEngine authors and teams\n",
		JSON.stringify(authors, "  "),
		"\nThird-party attributions from the engine\n",
		JSON.stringify(credits, "  ")
	])
	for name in licenses:
		lines.append("\n---- " + str(name) + " ----\n")
		lines.append(licenses[name])
	var notices := "\n".join(lines) + "\n"
	print("VDCODE_NOTICE ", JSON.stringify({
		"os": OS.get_name(), "release": OS.has_feature("release"),
		"template": OS.has_feature("template"), "engine": info.string, "revision": info.hash,
		"attributions": credits.size(), "licenses": licenses.size(), "author_groups": authors.size(),
		"notice_bytes": notices.to_utf8_buffer().size(), "sha256": notices.sha256_text()
	}))
	# Give the Web audio worklets time to initialize before shutting down the engine.
	if OS.has_feature("web"):
		await get_tree().create_timer(1.0).timeout
	get_tree().quit()
