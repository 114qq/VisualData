extends "res://scripts/desktop_codec_job.gd"

## This helper publishes one bitmap. Closing the preview can stop a pending
## helper, but cannot undo an image already handed to the system clipboard.
const MAX_PNG_BYTES := 16000000
const TIMEOUT_MS := 30000
const UNCONFIRMED := "Could not confirm clipboard copy."

var _png: PackedByteArray
var _deadline: int

func _init(revision: int, png: PackedByteArray) -> void:
	generation = revision
	_png = png.duplicate()

func _prepare() -> Dictionary:
	if _png.is_empty() or _png.size() > MAX_PNG_BYTES:
		return _finish(_failure(UNCONFIRMED))
	_deadline = Time.get_ticks_msec() + TIMEOUT_MS
	_preparation = Thread.new()
	if _preparation.start(_stage.bind(workspace.path_join("card.png"))) != OK:
		_preparation = null
		return _finish(_failure(UNCONFIRMED))
	return {}

func _stage(path: String) -> String:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return UNCONFIRMED
	var complete := file.store_buffer(_png) and file.get_position() == _png.size()
	file.close()
	return "" if complete else UNCONFIRMED

func poll() -> Dictionary:
	if not _cancelled and Time.get_ticks_msec() >= _deadline:
		cancel()
	return super.poll()

func _arguments() -> PackedStringArray:
	# Pass only the private snapshot path to a fixed script. No user text
	# or file contents are interpolated into the command.
	var path_data := Marshalls.raw_to_base64(workspace.path_join("card.png").to_utf8_buffer())
	var command := """
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$path = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('%s'))
$image = [System.Drawing.Image]::FromFile($path)
try { [System.Windows.Forms.Clipboard]::SetImage($image) } finally { $image.Dispose() }
if (![System.Windows.Forms.Clipboard]::ContainsImage()) { exit 1 }
[Console]::Out.Write('{"status":"copied"}')
""" % path_data
	var encoded := Marshalls.raw_to_base64(command.to_utf16_buffer())
	return PackedStringArray(["-NoLogo", "-NoProfile", "-NonInteractive", "-STA", "-EncodedCommand", encoded])

func _handle_reply(reply: Dictionary, exit_code: int) -> Dictionary:
	if exit_code != 0 or reply != {"status": "copied"}:
		return _finish(_failure(UNCONFIRMED))
	return _finish({"status": "copied"})
