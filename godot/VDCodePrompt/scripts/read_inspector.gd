extends "res://scripts/card_image_inspector.gd"

## Only a uniquely verified candidate can supply geometry. The preview always
## shows the sampler input in its original orientation, including on rejection.
var grid_toggle: Button
var summary: Label
var region := Rect2i()
var grid := 0
var rotation_ccw := 0
var _overlay: Control
var _hover := Vector2i(-1, -1)

func _ready() -> void:
	super._ready()
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	canvas.custom_minimum_size = Vector2(210, 94)
	metadata.add_theme_font_size_override("font_size", 13)
	pixel_readout.add_theme_font_size_override("font_size", 13)
	pixel_readout.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	var row := HBoxContainer.new()
	add_child(row)
	move_child(row, 0)
	summary = Label.new()
	summary.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	summary.add_theme_font_size_override("font_size", 13)
	summary.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	row.add_child(summary)
	grid_toggle = _tool(row, tr("Grid"), tr("Show the sampled region. Zoom in to see individual cells."))
	grid_toggle.toggle_mode = true
	_overlay = Control.new()
	_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	canvas.add_child(_overlay)
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay.draw.connect(_draw_sampling)
	grid_toggle.toggled.connect(_overlay.set_visible)
	canvas.zoom_changed.connect(func(_scale): _overlay.queue_redraw())
	canvas.pointer_sample.connect(_track_pixel)
	hide()

func clear_result() -> void:
	hide()
	canvas.image = null
	canvas.raster.texture = null
	region = Rect2i()
	grid = 0
	rotation_ccw = 0
	_hover = Vector2i(-1, -1)
	grid_toggle.button_pressed = false
	grid_toggle.hide()
	_overlay.hide()
	summary.text = ""
	metadata.text = ""
	_show_pixel(_hover, Color.TRANSPARENT)

func show_result(image: Image, details: Dictionary) -> void:
	clear_result()
	if image == null or image.is_empty() or maxi(image.get_width(), image.get_height()) > 16384:
		return
	var trials := int(details.get("trials", 0))
	var bounds: Array = details.get("region", [])
	var candidate := int(details.get("grid", 0))
	var angle := int(details.get("rotation_ccw", -1))
	if bounds.size() == 4 and candidate in [64, 96, 128, 192] and angle in [0, 90, 180, 270]:
		var rect := Rect2i(int(bounds[0]), int(bounds[1]), int(bounds[2]), int(bounds[3]))
		if Rect2i(Vector2i.ZERO, image.get_size()).encloses(rect) and mini(rect.size.x, rect.size.y) >= candidate + 8:
			region = rect
			grid = candidate
			rotation_ccw = angle
	if grid > 0:
		summary.text = tr("%d × %d · %d° CCW · %d trials") % [grid, grid, rotation_ccw, trials]
		grid_toggle.show()
		grid_toggle.button_pressed = true
	elif trials == 0:
		summary.text = tr("Too small to sample. Use a larger image.")
	else:
		summary.text = tr("No unique grid after %d trials. Check the crop and margins.") % trials
	show()
	set_image(image)
	_show_pixel(_hover, Color.TRANSPARENT)

func _show_pixel(pixel: Vector2i, color: Color) -> void:
	if canvas.image != null and canvas.image.get_format() == Image.FORMAT_L8:
		if pixel.x < 0:
			pixel_readout.text = tr("Grayscale input · Scroll to zoom · Drag to pan")
		else:
			pixel_readout.text = tr("Pixel (%d, %d) · Gray %d/255") % [pixel.x, pixel.y, color.r8]
	else:
		super._show_pixel(pixel, color)

func _track_pixel(pixel: Vector2i, _color: Color) -> void:
	_hover = pixel
	if _overlay.visible:
		_overlay.queue_redraw()

func _draw_sampling() -> void:
	if grid == 0:
		return
	var scale_factor := canvas.zoom
	var origin := canvas.raster.position + Vector2(region.position) * scale_factor
	var bounds := Rect2(origin, Vector2(region.size) * scale_factor)
	var outline := Color("#1FE3CD")
	_overlay.draw_rect(bounds, Color("#062E38"), false, 4.0)
	_overlay.draw_rect(bounds, outline, false, 2.0)
	# The M001 symbol includes a four-module border on each edge.
	var count := grid + 8
	var step := bounds.size / float(count)
	if minf(step.x, step.y) < 6.0:
		return
	var line := Color(0.05, 0.67, 0.68, 0.55)
	for index in range(1, count):
		var x := origin.x + step.x * index
		var y := origin.y + step.y * index
		_overlay.draw_line(Vector2(x, origin.y), Vector2(x, bounds.end.y), line)
		_overlay.draw_line(Vector2(origin.x, y), Vector2(bounds.end.x, y), line)
	if region.has_point(_hover):
		var patch := sample_patch(_hover)
		var start := canvas.raster.position + Vector2(patch.position) * scale_factor
		_overlay.draw_rect(Rect2(start, Vector2(patch.size) * scale_factor), Color("#FF9634"), false, 2.0)

func sample_patch(pixel: Vector2i) -> Rect2i:
	if grid == 0 or not region.has_point(pixel):
		return Rect2i()
	var count := float(grid + 8)
	var cell := (Vector2(pixel - region.position) * count / Vector2(region.size)).floor()
	var first := Vector2i((cell + Vector2(0.25, 0.25)) * Vector2(region.size) / count)
	var last := Vector2i((cell + Vector2(0.75, 0.75)) * Vector2(region.size) / count)
	return Rect2i(region.position + first, (last - first).max(Vector2i.ONE))
