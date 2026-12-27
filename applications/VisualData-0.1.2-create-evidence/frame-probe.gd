extends SceneTree
class Probe extends "res://scripts/main_redesign.gd":
	func _bundled_codec_executable() -> String:
		return OS.get_environment("VD_PROBE_CODEC")
func _initialize() -> void:
	call_deferred("_run")
func _run() -> void:
	var app := Probe.new()
	root.add_child(app)
	if not FileAccess.file_exists(app._bundled_codec_executable()):
		quit(2)
		return
	for size in [0, 7, 3313, 7, 3313]:
		var data := PackedByteArray()
		for i in size:
			data.append(i % 256)
		app._accept_source(data, "probe.bin", true)
		for i in 5:
			await process_frame
		var start := Time.get_ticks_usec()
		var last := start
		var gap := 0
		app.generate_button.pressed.emit()
		var frames := 0
		while not app._has_open_dialog() and Time.get_ticks_usec() - start < 20000000:
			frames += 1
			await process_frame
			var now := Time.get_ticks_usec()
			gap = maxi(gap, now - last)
			last = now
		var dlg := app.get_child(-1) as AcceptDialog
		if dlg == null or not dlg.visible or dlg.title != app.tr("VDCode card preview"):
			quit(3)
			return
		print("bytes=", size, " peak_gap_us=", gap, " frames=", frames, " elapsed_us=", last - start, " preview=true")
		dlg.hide()
		dlg.queue_free()
	app.free()
	quit(0)
