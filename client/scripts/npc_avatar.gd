extends Node2D

var npc_name := "Mira"
var role := "NPC"
var pulse_time := 0.0


func setup(data: Dictionary) -> void:
	npc_name = str(data.get("name", "NPC"))
	role = str(data.get("role", "NPC"))
	position = Vector2(float(data.get("x", 0)), float(data.get("y", 0)))
	queue_redraw()


func _process(delta: float) -> void:
	pulse_time += delta
	queue_redraw()


func _draw() -> void:
	var pulse := 2.0 + sin(pulse_time * 2.2) * 1.5
	draw_circle(Vector2.ZERO, 21.0 + pulse, Color(0.49, 0.91, 0.53, 0.12))
	draw_circle(Vector2.ZERO, 18.0, Color("0d3325"))
	draw_circle(Vector2.ZERO, 15.0, Color("56d364"))
	draw_colored_polygon(PackedVector2Array([
		Vector2(-3, -15), Vector2(8, -27), Vector2(13, -14), Vector2(3, -8),
	]), Color("7ee787"))
	draw_string(
		ThemeDB.fallback_font,
		Vector2(-70, -34),
		"%s · %s" % [npc_name, role],
		HORIZONTAL_ALIGNMENT_CENTER,
		140,
		14,
		Color("b7f7c2"),
	)

