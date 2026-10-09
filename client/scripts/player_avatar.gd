extends Node2D

var display_name := "Traveler"
var is_local := false
var target_position := Vector2.ZERO
var initialized := false


func setup(new_display_name: String, local: bool) -> void:
	display_name = new_display_name
	is_local = local
	queue_redraw()


func set_authoritative_position(value: Vector2) -> void:
	target_position = value
	if not initialized:
		position = value
		initialized = true


func _process(delta: float) -> void:
	position = position.lerp(target_position, 1.0 - exp(-14.0 * delta))


func _draw() -> void:
	var body_color := Color("58a6ff") if is_local else Color("d2a8ff")
	draw_circle(Vector2.ZERO, 18.0, Color(0.02, 0.03, 0.05, 0.7))
	draw_circle(Vector2.ZERO, 15.0, body_color)
	if is_local:
		draw_arc(Vector2.ZERO, 22.0, 0, TAU, 32, Color("7ee787"), 3.0)
	draw_string(
		ThemeDB.fallback_font,
		Vector2(-60, -28),
		display_name,
		HORIZONTAL_ALIGNMENT_CENTER,
		120,
		14,
		Color.WHITE,
	)

