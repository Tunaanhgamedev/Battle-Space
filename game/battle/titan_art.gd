extends RefCounted
## Optional per-form artwork. Game logic and collision stay on the parent node.
const R = preload("res://battle/rules.gd")
var player: AnimationPlayer
var clips := {}
var firing := false

static func folder(index: int) -> String:
	return R.titan_folders[R.TITANS[index]]

static func default_scale(index: int, titan: bool) -> float:
	if index == R.CLASSIC:
		return 2.86 if titan else 2.06
	return 1.85 if titan else 1.03

static func scene_path(index: int, titan: bool) -> String:
	var stem := folder(index) + ("titan" if titan else "commander")
	for ext in [".tscn",".glb"]:
		if ResourceLoader.exists(stem+ext,"PackedScene"):
			return stem+ext
	return ""

static func portrait(index: int, form: String, fallback: Texture2D) -> Texture2D:
	var path := folder(index)+form+".png"
	if ResourceLoader.exists(path,"Texture2D"):
		var image := load(path) as Texture2D
		if image:
			return image
	return fallback

func attach(parent: Node3D, scene: PackedScene, index: int, titan: bool, team: int) -> bool:
	var root := scene.instantiate()
	if not root is Node3D:
		if root:
			root.free()
		push_warning("Cần Node3D ở gốc " + scene.resource_path)
		return false
	parent.add_child(root)
	if not root.find_child("ModelScale",false,false) and root.scale.is_equal_approx(Vector3.ONE):
		root.scale = Vector3.ONE*default_scale(index,titan)
	if team == 1:
		var parts := root.find_children("*","MeshInstance3D",true,false)
		if root is MeshInstance3D:
			parts.append(root)
		for part in parts:
			if not part.mesh:
				continue
			for i in part.mesh.get_surface_count():
				var mat: Material = part.get_active_material(i)
				if mat is StandardMaterial3D and mat.resource_name == "BS_Team":
					var paint := mat.duplicate() as StandardMaterial3D
					paint.albedo_color = Color(R.COLORS[team])
					part.set_surface_override_material(i,paint)
	var players := root.find_children("*","AnimationPlayer",true,false)
	if not players.is_empty():
		player = players[0]
	var path := folder(index)+("titan" if titan else "commander")+"_animations.tres"
	if ResourceLoader.exists(path,"AnimationLibrary"):
		var library := load(path) as AnimationLibrary
		if library:
			if not player:
				player = AnimationPlayer.new()
				root.add_child(player)
			player.add_animation_library("override_clips",library)
	if player:
		for key in player.get_animation_list():
			var clip := key.get_file().to_lower().trim_suffix("_loop")
			if not clips.has(clip) or key.begins_with("override_clips/"):
				clips[clip] = key
	return true

func play(cmd, now: float, speed: float, pace := 1.0) -> void:
	if not player:
		return
	if cmd.transition > 0:
		player.speed_scale = speed
		var key: String = clips.get("fold" if cmd.titan else "deploy",clips.get("transform",""))
		if key != "":
			if player.assigned_animation != key:
				player.play(key)
			player.pause()
			player.seek(clampf(1.0-(cmd.transition-now)/1.5,0.0,1.0)*player.current_animation_length,true)
			return
	if firing and player.is_playing():
		player.speed_scale = speed
		return
	firing = false
	var moving: bool = cmd.moving
	player.speed_scale = speed * (pace if cmd.titan and moving else 1.0)
	var next: String = clips.get("move" if moving else "idle",clips.get("idle",""))
	if next != "" and (player.current_animation != next or not player.is_playing()):
		player.play(next)
	elif next == "" and player.is_playing():
		player.stop()

func trigger(action: String, channel := "") -> void:
	if action == "fire" and clips.has("fire_"+channel):
		action = "fire_"+channel
	if player and clips.has(action):
		player.stop()
		player.play(clips[action])
		firing = true

func command_fire(hero: String) -> void:
	for action in ["fire_"+hero,"fire_ground","fire_air","skill"]:
		if clips.has(action):
			trigger(action)
			return
