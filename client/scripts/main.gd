extends Node

const DEFAULT_SERVER_URL := "ws://127.0.0.1:8000/ws/world/main"
const DEFAULT_IDENTITY_PATH := "user://identity.cfg"
const AVATAR_SCENE := preload("res://scenes/player_avatar.tscn")
const NPC_SCENE := preload("res://scenes/npc_avatar.tscn")
const SEND_INTERVAL := 0.1

@onready var world: Node2D = $World
@onready var avatars_root: Node2D = $Avatars
@onready var camera: Camera2D = $Camera
@onready var status_label: Label = $Interface/Status
@onready var login_panel: PanelContainer = $Interface/Login
@onready var name_input: LineEdit = $Interface/Login/Margin/Content/Name
@onready var identity_label: Label = $Interface/Login/Margin/Content/Identity
@onready var connect_button: Button = $Interface/Login/Margin/Content/Connect
@onready var new_identity_button: Button = $Interface/Login/Margin/Content/NewIdentity
@onready var chat_log: RichTextLabel = $Interface/Chat/Margin/Content/Log
@onready var chat_input: LineEdit = $Interface/Chat/Margin/Content/Input

var socket := WebSocketPeer.new()
var player_id := ""
var display_name := ""
var profile_name := "default"
var identity_path := DEFAULT_IDENTITY_PATH
var server_url := DEFAULT_SERVER_URL
var avatars: Dictionary = {}
var npc_avatars: Dictionary = {}
var world_entities: Array = []
var active_npc_id := ""
var sequence := 0
var send_accumulator := 0.0
var last_direction := Vector2.ZERO
var was_open := false


func _ready() -> void:
	_configure_profile()
	_load_identity()
	connect_button.pressed.connect(_connect_to_world)
	new_identity_button.pressed.connect(_create_new_identity)
	name_input.text_submitted.connect(func(_text: String) -> void: _connect_to_world())
	chat_input.text_submitted.connect(_send_chat)
	status_label.text = "Backend ready — connect to enter"


func _process(delta: float) -> void:
	socket.poll()
	var state := socket.get_ready_state()
	if state == WebSocketPeer.STATE_OPEN:
		if not was_open:
			was_open = true
			status_label.text = "Connected — waiting for world state"
			chat_input.editable = true
		while socket.get_available_packet_count() > 0:
			_handle_packet(socket.get_packet().get_string_from_utf8())
	elif state == WebSocketPeer.STATE_CLOSED and (was_open or connect_button.disabled):
		was_open = false
		connect_button.disabled = false
		chat_input.editable = false
		login_panel.show()
		var close_reason := socket.get_close_reason()
		if close_reason.is_empty():
			status_label.text = "Disconnected — start the backend and reconnect"
		else:
			status_label.text = "Disconnected: %s" % close_reason

	var local_avatar: Node2D = avatars.get(player_id)
	if is_instance_valid(local_avatar):
		camera.position = local_avatar.position

	send_accumulator += delta
	if state == WebSocketPeer.STATE_OPEN and send_accumulator >= SEND_INTERVAL:
		send_accumulator = 0.0
		_send_movement()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_accept") and chat_input.editable:
		chat_input.grab_focus()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_cancel") and chat_input.has_focus():
		chat_input.release_focus()
		if not active_npc_id.is_empty():
			_leave_npc_conversation()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_cancel") and not active_npc_id.is_empty():
		_leave_npc_conversation()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("interact") and not chat_input.has_focus():
		_interact_nearest()
		get_viewport().set_input_as_handled()


func _connect_to_world() -> void:
	var requested_name := name_input.text.strip_edges()
	if requested_name.is_empty():
		status_label.text = "Choose a display name first"
		name_input.grab_focus()
		return
	display_name = requested_name
	sequence = 0
	last_direction = Vector2.ZERO
	_save_identity()
	_clear_avatars()
	socket = WebSocketPeer.new()
	var url := "%s?player_id=%s&display_name=%s" % [
		server_url,
		player_id,
		display_name.uri_encode(),
	]
	var error := socket.connect_to_url(url)
	if error != OK:
		status_label.text = "Could not begin connection: %s" % error_string(error)
		return
	connect_button.disabled = true
	status_label.text = "Connecting..."


func _send_movement() -> void:
	if chat_input.has_focus():
		return
	var direction := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if direction == Vector2.ZERO:
		direction = Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if direction == last_direction and direction == Vector2.ZERO:
		return
	last_direction = direction
	sequence += 1
	_send_json({
		"type": "move",
		"sequence": sequence,
		"direction": {"x": direction.x, "y": direction.y},
	})


func _send_chat(text: String) -> void:
	var clean_text := text.strip_edges()
	if clean_text.is_empty():
		return
	if active_npc_id.is_empty():
		_send_json({"type": "chat", "text": clean_text})
	else:
		chat_log.append_text("\n[b]You → Mira:[/b] %s" % _escape_bbcode(clean_text))
		_send_json({"type": "npc_talk", "npc_id": active_npc_id, "text": clean_text})
	chat_input.clear()
	chat_input.release_focus()


func _send_json(payload: Dictionary) -> void:
	if socket.get_ready_state() == WebSocketPeer.STATE_OPEN:
		socket.send_text(JSON.stringify(payload))


func _handle_packet(raw: String) -> void:
	var message = JSON.parse_string(raw)
	if typeof(message) != TYPE_DICTIONARY:
		return
	match message.get("type", ""):
		"welcome":
			_handle_welcome(message)
		"state":
			_apply_player_list(message.get("players", []))
		"presence":
			_handle_presence(message)
		"chat":
			chat_log.append_text("\n[b]%s:[/b] %s" % [
				_escape_bbcode(str(message.get("display_name", "Unknown"))),
				_escape_bbcode(str(message.get("text", ""))),
			])
		"interaction":
			chat_log.append_text("\n[color=#f0d9b5]%s[/color]" % _escape_bbcode(
				str(message.get("text", "Nothing happens."))
			))
		"npc_message":
			_handle_npc_message(message)
		"npc_thinking":
			chat_log.append_text("\n[color=#8b949e]%s is thinking…[/color]" % _escape_bbcode(
				str(message.get("npc_name", "NPC"))
			))
		"error":
			chat_log.append_text("\n[color=#ff7b72]%s[/color]" % message.get("message", "Error"))


func _handle_welcome(message: Dictionary) -> void:
	player_id = str(message.get("player_id", player_id))
	var world_info: Dictionary = message.get("world", {})
	world.set_world_size(Vector2(
		float(world_info.get("width", 1920.0)),
		float(world_info.get("height", 1080.0)),
	))
	world_entities = message.get("entities", [])
	world.set_entities(world_entities)
	_update_npcs(message.get("npcs", []))
	_apply_player_list(message.get("players", []))
	for event in message.get("history", []):
		if typeof(event) == TYPE_DICTIONARY:
			var summary := str(event.get("payload", {}).get("summary", ""))
			if not summary.is_empty():
				chat_log.append_text("\n[color=#8b949e]History: %s[/color]" % _escape_bbcode(summary))
	login_panel.hide()
	connect_button.disabled = false
	status_label.text = "%s — %d player(s) online" % [
		world_info.get("name", "First Light"), avatars.size(),
	]
	chat_log.append_text("\n[color=#7ee787]Entered %s.[/color]" % world_info.get("name", "world"))


func _apply_player_list(players: Array) -> void:
	var seen := {}
	for player_data in players:
		if typeof(player_data) != TYPE_DICTIONARY:
			continue
		var id := str(player_data.get("id", ""))
		if id.is_empty():
			continue
		seen[id] = true
		_update_avatar(id, player_data)
	for id in avatars.keys():
		if not seen.has(id):
			_remove_avatar(id)


func _handle_presence(message: Dictionary) -> void:
	if message.get("event") == "joined":
		var player_data: Dictionary = message.get("player", {})
		var id := str(player_data.get("id", ""))
		if not id.is_empty():
			_update_avatar(id, player_data)
			chat_log.append_text("\n[color=#8b949e]%s joined.[/color]" % _escape_bbcode(
				str(player_data.get("display_name", "Someone"))
			))
	elif message.get("event") == "left":
		_remove_avatar(str(message.get("player_id", "")))
	status_label.text = "First Light — %d player(s) online" % avatars.size()


func _update_avatar(id: String, data: Dictionary) -> void:
	var avatar: Node2D = avatars.get(id)
	if not is_instance_valid(avatar):
		avatar = AVATAR_SCENE.instantiate()
		avatars_root.add_child(avatar)
		avatars[id] = avatar
		avatar.setup(str(data.get("display_name", "Traveler")), id == player_id)
	avatar.set_authoritative_position(Vector2(
		float(data.get("x", 640.0)), float(data.get("y", 360.0)),
	))


func _remove_avatar(id: String) -> void:
	var avatar: Node2D = avatars.get(id)
	if is_instance_valid(avatar):
		avatar.queue_free()
	avatars.erase(id)


func _clear_avatars() -> void:
	for avatar in avatars.values():
		if is_instance_valid(avatar):
			avatar.queue_free()
	avatars.clear()
	for avatar in npc_avatars.values():
		if is_instance_valid(avatar):
			avatar.queue_free()
	npc_avatars.clear()
	active_npc_id = ""


func _interact_nearest() -> void:
	var local_avatar: Node2D = avatars.get(player_id)
	if not is_instance_valid(local_avatar):
		return
	var nearest: Dictionary = {}
	var nearest_distance := 140.0
	for entity in world_entities:
		if typeof(entity) != TYPE_DICTIONARY:
			continue
		var entity_position := Vector2(float(entity.get("x", 0)), float(entity.get("y", 0)))
		var distance := local_avatar.position.distance_to(entity_position)
		if distance < nearest_distance:
			nearest = entity
			nearest_distance = distance
	for id in npc_avatars:
		var npc_avatar: Node2D = npc_avatars[id]
		var distance := local_avatar.position.distance_to(npc_avatar.position)
		if distance < 140.0 and distance < nearest_distance:
			nearest = {"id": id}
			nearest_distance = distance
	if nearest.is_empty():
		chat_log.append_text("\n[color=#8b949e]Nothing nearby to interact with.[/color]")
		return
	_send_json({"type": "interact", "entity_id": str(nearest.get("id", ""))})


func _update_npcs(npcs: Array) -> void:
	for npc_data in npcs:
		if typeof(npc_data) != TYPE_DICTIONARY:
			continue
		var id := str(npc_data.get("id", ""))
		if id.is_empty():
			continue
		var avatar: Node2D = npc_avatars.get(id)
		if not is_instance_valid(avatar):
			avatar = NPC_SCENE.instantiate()
			avatars_root.add_child(avatar)
			npc_avatars[id] = avatar
		avatar.setup(npc_data)


func _handle_npc_message(message: Dictionary) -> void:
	active_npc_id = str(message.get("npc_id", ""))
	var npc_name := str(message.get("npc_name", "Mira"))
	var prefix := "%s → you" % npc_name if message.get("initiated_by_npc", false) else npc_name
	chat_log.append_text("\n[color=#7ee787][b]%s:[/b][/color] %s" % [
		_escape_bbcode(prefix),
		_escape_bbcode(str(message.get("text", ""))),
	])
	chat_input.placeholder_text = "Reply to %s… (Esc to leave)" % npc_name
	var relationship: Dictionary = message.get("relationship", {})
	status_label.text = "Talking to %s · trust %.2f · familiarity %.2f" % [
		npc_name,
		float(relationship.get("trust", 0)),
		float(relationship.get("familiarity", 0)),
	]


func _leave_npc_conversation() -> void:
	active_npc_id = ""
	chat_input.placeholder_text = "Press Enter to chat nearby..."
	status_label.text = "First Light — %d player(s) online" % avatars.size()
	chat_log.append_text("\n[color=#8b949e]You step away from the conversation.[/color]")


func _load_identity() -> void:
	var config := ConfigFile.new()
	if config.load(identity_path) == OK:
		player_id = str(config.get_value("player", "id", ""))
		display_name = str(config.get_value("player", "display_name", ""))
	if player_id.is_empty():
		player_id = _generate_uuid()
	if display_name.is_empty():
		display_name = "Traveler-%s" % player_id.substr(0, 4)
	name_input.text = display_name
	_save_identity()
	_refresh_identity_label()


func _create_new_identity() -> void:
	player_id = _generate_uuid()
	display_name = "Traveler-%s" % player_id.substr(0, 4)
	name_input.text = display_name
	_save_identity()
	_refresh_identity_label()
	status_label.text = "Created a new local identity"


func _save_identity() -> void:
	var config := ConfigFile.new()
	config.set_value("player", "id", player_id)
	config.set_value("player", "display_name", display_name)
	config.save(identity_path)


func _configure_profile() -> void:
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--profile="):
			profile_name = _sanitize_profile(argument.trim_prefix("--profile="))
		elif argument.begins_with("--server-url="):
			var candidate_url := argument.trim_prefix("--server-url=").strip_edges()
			if candidate_url.begins_with("ws://") or candidate_url.begins_with("wss://"):
				server_url = candidate_url
	if profile_name != "default":
		identity_path = "user://identity_%s.cfg" % profile_name


func _sanitize_profile(value: String) -> String:
	var sanitized := ""
	var allowed := "abcdefghijklmnopqrstuvwxyz0123456789-_"
	for character in value.to_lower():
		if allowed.contains(character):
			sanitized += character
	return sanitized if not sanitized.is_empty() else "default"


func _refresh_identity_label() -> void:
	identity_label.text = "Player ID: %s… · profile: %s" % [
		player_id.substr(0, 8), profile_name,
	]


func _generate_uuid() -> String:
	var value := Crypto.new().generate_random_bytes(16).hex_encode()
	return "%s-%s-%s-%s-%s" % [
		value.substr(0, 8), value.substr(8, 4), value.substr(12, 4),
		value.substr(16, 4), value.substr(20, 12),
	]


func _escape_bbcode(value: String) -> String:
	return value.replace("[", "[​")
