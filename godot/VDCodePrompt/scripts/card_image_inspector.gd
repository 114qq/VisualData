extends VBoxContainer

## A source-pixel viewport for inspecting a card without modifying its image.
class ImageCanvas extends Control:
	signal zoom_changed(scale: float)
	signal pointer_sample(pixel: Vector2i, color: Color)

	const MIN_ZOOM := 0.01
	const MAX_ZOOM := 24.0
	const ZOOM_STEP := 1.25

	var image: Image
	var zoom := 1.0
	var raster: TextureRect
	var _fitting := true
	var _dragging := false

	func _ready() -> void:
		clip_contents = true
		tooltip_text = tr("Scroll to zoom · Drag to pan")
		mouse_default_cursor_shape = Control.CURSOR_DRAG
		raster = TextureRect.new()
		raster.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		raster.mouse_filter = Control.MOUSE_FILTER_IGNORE
		raster.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		add_child(raster)
		resized.connect(_layout_image)
		mouse_exited.connect(func(): pointer_sample.emit(Vector2i(-1, -1), Color.TRANSPARENT))

	func set_image(source: Image) -> void:
		image = source
		raster.texture = ImageTexture.create_from_image(image)
		fit_image()

	func fit_image() -> void:
		_fitting = true
		_layout_image()

	func zoom_by(factor: float, pivot: Vector2) -> void:
		zoom_at(zoom * factor, pivot)

	func zoom_at(value: float, pivot: Vector2) -> void:
		if image == null:
			return
		_fitting = false
		var next_zoom := clampf(value, MIN_ZOOM, MAX_ZOOM)
		var source_point := (pivot - raster.position) / zoom
		zoom = next_zoom
		raster.position = pivot - source_point * zoom
		_layout_image()

	func _layout_image() -> void:
		if image == null:
			return
		var dimensions := Vector2(image.get_size())
		if _fitting:
			var available := (size - Vector2(12, 12)).max(Vector2.ONE)
			zoom = clampf(minf(available.x / dimensions.x, available.y / dimensions.y), MIN_ZOOM, MAX_ZOOM)
		raster.size = dimensions * zoom
		raster.position = Vector2(
			_bounded_position(raster.position.x, size.x, raster.size.x),
			_bounded_position(raster.position.y, size.y, raster.size.y)
		)
		zoom_changed.emit(zoom)

	func _bounded_position(offset: float, visible_size: float, image_size: float) -> float:
		if image_size <= visible_size:
			return (visible_size - image_size) * 0.5
		return clampf(offset, visible_size - image_size, 0.0)

	func pixel_at(local_position: Vector2) -> Vector2i:
		if image == null or not Rect2(Vector2.ZERO, size).has_point(local_position) or not raster.get_rect().has_point(local_position):
			return Vector2i(-1, -1)
		return Vector2i(((local_position - raster.position) / zoom).floor())

	func _sample(local_position: Vector2) -> void:
		var pixel := pixel_at(local_position)
		var color := Color.TRANSPARENT
		if pixel.x >= 0 and pixel.y >= 0:
			color = image.get_pixelv(pixel)
		pointer_sample.emit(pixel, color)

	func _gui_input(event: InputEvent) -> void:
		if image == null:
			return
		if event is InputEventMouseButton:
			if event.button_index == MOUSE_BUTTON_LEFT:
				_dragging = event.pressed
				accept_event()
			elif event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
				var factor := ZOOM_STEP if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / ZOOM_STEP
				zoom_by(factor, event.position)
				_sample(event.position)
				accept_event()
		elif event is InputEventMouseMotion:
			if _dragging and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
				raster.position += event.relative
				_layout_image()
			else:
				_dragging = false
			_sample(event.position)
		elif event is InputEventScreenDrag:
			raster.position += event.relative
			_layout_image()
			_sample(event.position)
			accept_event()

var canvas: ImageCanvas
var toolbar: HFlowContainer
var frame: PanelContainer
var metadata: Label
var pixel_readout: Label

func _ready() -> void:
	add_theme_constant_override("separation", 6)
	toolbar = HFlowContainer.new()
	toolbar.add_theme_constant_override("h_separation", 6)
	toolbar.add_theme_constant_override("v_separation", 6)
	add_child(toolbar)

	var fit_button := _tool(toolbar, tr("Fit image"), tr("Fit the whole image"))
	fit_button.pressed.connect(func(): canvas.fit_image())
	var actual_button := _tool(toolbar, "1:1", tr("Actual pixels"))
	actual_button.pressed.connect(func(): canvas.zoom_at(1.0, canvas.size * 0.5))
	var zoom_out := _tool(toolbar, "−", tr("Zoom out"))
	zoom_out.pressed.connect(func(): canvas.zoom_by(1.0 / ImageCanvas.ZOOM_STEP, canvas.size * 0.5))
	var zoom_in := _tool(toolbar, "+", tr("Zoom in"))
	zoom_in.pressed.connect(func(): canvas.zoom_by(ImageCanvas.ZOOM_STEP, canvas.size * 0.5))

	metadata = Label.new()
	metadata.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	metadata.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	toolbar.add_child(metadata)

	frame = PanelContainer.new()
	frame.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(frame)
	canvas = ImageCanvas.new()
	canvas.custom_minimum_size = Vector2(260, 255)
	frame.add_child(canvas)
	canvas.zoom_changed.connect(_show_dimensions)
	canvas.pointer_sample.connect(_show_pixel)

	pixel_readout = Label.new()
	add_child(pixel_readout)
	_show_pixel(Vector2i(-1, -1), Color.TRANSPARENT)

func set_image(image: Image) -> void:
	canvas.set_image(image)

func _tool(toolbar: Container, caption: String, hint: String) -> Button:
	var button := Button.new()
	button.text = caption
	button.tooltip_text = hint
	button.accessibility_name = hint
	button.custom_minimum_size = Vector2(40, 36)
	toolbar.add_child(button)
	return button

func _show_dimensions(scale: float) -> void:
	var dimensions := canvas.image.get_size()
	metadata.text = tr("%d × %d px · %d%%") % [dimensions.x, dimensions.y, roundi(scale * 100.0)]

func _show_pixel(pixel: Vector2i, color: Color) -> void:
	if pixel.x < 0:
		pixel_readout.text = tr("Scroll to zoom · Drag to pan")
	else:
		pixel_readout.text = tr("Pixel (%d, %d) · #%s") % [pixel.x, pixel.y, color.to_html(false).to_upper()]
