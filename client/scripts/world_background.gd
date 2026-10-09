extends Node2D

var world_size := Vector2(1920, 1080)
var entities: Array = []


func set_world_size(value: Vector2) -> void:
	world_size = value
	queue_redraw()


func set_entities(value: Array) -> void:
	entities = value
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, world_size), Color("182a26"))
	for x in range(0, int(world_size.x) + 1, 64):
		draw_line(Vector2(x, 0), Vector2(x, world_size.y), Color(1, 1, 1, 0.025), 1)
	for y in range(0, int(world_size.y) + 1, 64):
		draw_line(Vector2(0, y), Vector2(world_size.x, y), Color(1, 1, 1, 0.025), 1)

	draw_circle(Vector2(640, 360), 250, Color("294a3c"))
	draw_colored_polygon(PackedVector2Array([
		Vector2(0, 820), Vector2(1920, 740), Vector2(1920, 900), Vector2(0, 980),
	]), Color("1f6f8b"))

	for entity in entities:
		if typeof(entity) != TYPE_DICTIONARY:
			continue
		var entity_position := Vector2(float(entity.get("x", 0)), float(entity.get("y", 0)))
		if entity.get("kind") == "sign":
			draw_rect(Rect2(entity_position - Vector2(70, 28), Vector2(140, 56)), Color("5c3b24"))
			draw_string(
				ThemeDB.fallback_font,
				entity_position + Vector2(-62, 5),
				str(entity.get("properties", {}).get("text", "Sign")),
				HORIZONTAL_ALIGNMENT_CENTER,
				124,
				12,
				Color("f0d9b5"),
			)

