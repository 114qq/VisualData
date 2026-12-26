extends SceneTree

const CardImageInspector = preload("res://scripts/card_image_inspector.gd")
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(condition: bool, description: String) -> void:
	print("PASS: " if condition else "FAIL: ", description)
	if not condition:
		failures += 1

func _run() -> void:
	var inspector := CardImageInspector.new()
	inspector.size = Vector2(530, 410)
	root.add_child(inspector)
	await process_frame

	var image := Image.create(900, 1000, false, Image.FORMAT_RGB8)
	image.fill(Color.WHITE)
	var sample := Vector2i(451, 501)
	image.set_pixelv(sample, Color("#224466"))
	var original := image.get_data()
	inspector.set_image(image)
	await process_frame

	var canvas := inspector.canvas
	var raster := canvas.raster
	_check(canvas.clip_contents and Rect2(Vector2.ZERO, canvas.size).encloses(raster.get_rect()),
		"Fit shows the entire source inside a clipped viewport")
	_check(inspector.metadata.text.contains("900 × 1000"), "Readout reports source dimensions")

	canvas.zoom_at(1.0, canvas.size * 0.5)
	_check(is_equal_approx(canvas.zoom, 1.0) and raster.size.is_equal_approx(Vector2(image.get_size())),
		"Actual pixels maps one image pixel to one canvas unit")
	var point := raster.position + Vector2(sample) + Vector2(0.5, 0.5)
	var move := InputEventMouseMotion.new()
	move.position = point
	canvas._gui_input(move)
	_check(canvas.pixel_at(point) == sample and inspector.pixel_readout.text.contains("#224466"),
		"Pointer shows the exact original pixel coordinate and RGB value")

	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	wheel.position = point
	canvas._gui_input(wheel)
	_check(canvas.zoom > 1.0 and canvas.pixel_at(point) == sample,
		"Wheel zoom keeps the sampled source pixel under the pointer")

	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = point
	canvas._gui_input(press)
	var old_origin := raster.position
	move.button_mask = MOUSE_BUTTON_MASK_LEFT
	move.relative = Vector2(13, -9)
	move.position = point + move.relative
	canvas._gui_input(move)
	_check(raster.position.is_equal_approx(old_origin + move.relative), "Dragging pans the source texture")
	_check(image.get_data() == original, "Inspection transforms preserve the original source pixels")

	canvas.fit_image()
	_check(Rect2(Vector2.ZERO, canvas.size).encloses(raster.get_rect()), "Fit restores the full image after panning")
	print("Card inspector failures: ", failures)
	quit(0 if failures == 0 else 1)
