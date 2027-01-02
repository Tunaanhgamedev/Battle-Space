extends RefCounted
## Optional per-form artwork. Game logic and collision stay on the parent node.
const R = preload("res://battle/rules.gd")
var player: AnimationPlayer
var clips := {}
const Anim = preload("res://scripts/action_anim.gd")
const Models = preload("res://scripts/model_library.gd")
var controller: Anim
var historical_slug := ""
static var _portrait_paths: Dictionary[String,String] = {}

static func folder(index: int) -> String:
	if R.historical_slugs.has(index):
		return R.TITAN_ROOT + R.historical_slugs[index] + "/"
	return R.titan_folders.get(R.TITANS[index],"")

static func _role(titan: bool, form: String) -> String:
	if not titan:
		return "commander"
	return form if form in ["mounted","flight","scarab_drone"] else "titan"

static func historical_model(index: int, titan: bool, form := "") -> String:
	var slug: String = R.historical_slugs.get(index,"")
	if slug.is_empty():
		return ""
	if not titan:
		return "hq_" + slug
	if form == "scarab_drone":
		return form
	return slug + ("_" + form if form in ["mounted","flight"] else "")

static func default_scale(index: int, titan: bool) -> float:
	if index == R.CLASSIC:
		return 2.86 if titan else 2.06
	return 1.85 if titan else 1.03

static func scene_path(index: int, titan: bool, form := "", lod := 0) -> String:
	var slug := historical_model(index,titan,form)
	if not slug.is_empty():
		var local := folder(index) + _role(titan,form)
		if lod > 0:
			var detail := "%s_lod%d.glb" % [local,lod]
			if ResourceLoader.exists(detail,"PackedScene"):
				return detail
		if ResourceLoader.exists(local+".glb","PackedScene"):
			return local+".glb"
		var legacy := Models.robot_path(slug,lod)
		return legacy if ResourceLoader.exists(legacy,"PackedScene") else ""
	var stem := folder(index) + ("titan" if titan else "commander")
	for ext in [".tscn",".glb"]:
		if ResourceLoader.exists(stem+ext,"PackedScene"):
			return stem+ext
	return ""

static func portrait(index: int, form: String, fallback: Texture2D) -> Texture2D:
	var local := folder(index)+form+".png"
	if not _portrait_paths.has(local):
		var path := local
		if not ResourceLoader.exists(path,"Texture2D"):
			var slug := historical_model(index,form != "commander",form)
			path = ""
			if not slug.is_empty() and form!="pair":
				var legacy := "res://assets/portraits/%s.png" % slug
				if ResourceLoader.exists(legacy,"Texture2D"):
					path = legacy
		_portrait_paths[local] = path
	var path := _portrait_paths[local]
	if not path.is_empty():
		var image := load(path) as Texture2D
		if image:
			return image
	return fallback

func attach(parent: Node3D, scene: PackedScene, index: int, titan: bool, team: int, form := "") -> bool:
	var root := scene.instantiate()
	if not root is Node3D:
		if root:
			root.free()
		push_warning("Cần Node3D ở gốc " + scene.resource_path)
		return false
	player = Anim.prepare(root)
	if R.historical_slugs.has(index):
		historical_slug = R.historical_slugs[index]
		for light: Light3D in root.find_children("*","Light3D",true,false):
			light.hide()
	parent.add_child(root)
	if not root.find_child("ModelScale",false,false) and root.scale.is_equal_approx(Vector3.ONE):
		root.scale = Vector3.ONE*default_scale(index,titan)
	if team == 1:
		var team_materials: Array[Material] = []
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
					if not historical_slug.is_empty():
						team_materials.append(paint)
		# Giữ vật liệu đến khi Godot tháo xong các mesh con khi đổi LOD.
		if not team_materials.is_empty():
			parent.set_meta(&"titan_team_materials",team_materials)
	var path := folder(index)+_role(titan,form)+"_animations.tres"
	if ResourceLoader.exists(path,"AnimationLibrary"):
		var library := load(path) as AnimationLibrary
		if library:
			if not player:
				player = AnimationPlayer.new()
				root.add_child(player)
			player.add_animation_library("override_clips",library)
	controller = Anim.new(player,false)
	if player:
		for key in player.get_animation_list():
			var clip := key.get_file().to_lower().trim_suffix("_loop")
			if not clips.has(clip) or key.begins_with("override_clips/"):
				clips[clip] = key
		if historical_slug == "miyamoto_musashi" and titan:
			trigger("unsheathe" if clips.has("unsheathe") else "deploy")
	return true

func sync(cmd, now: float, speed: float, pace := 1.0) -> void:
	if not player:
		return
	if cmd.transition>0:
		var action := "fold" if cmd.titan else "deploy"
		var key: String = clips.get(action+"_"+historical_slug,clips.get(action,clips.get("transform","")))
		if key!="":
			controller.transition(key,(1.-(cmd.transition-now)/1.5)*player.get_animation(key).length)
			return
	var moving: bool = cmd.walking()
	var next: String = clips.get("move" if moving else "idle",clips.get("idle",""))
	controller.run(next,speed*(pace if moving else 1.))
	if controller.pending:
		player.speed_scale = speed

func trigger(action: String, channel := "") -> void:
	if action == "fire" and clips.has("fire_"+channel):
		action = "fire_"+channel
	if player and clips.has(action):
		controller.trigger(clips[action])

func trigger_any(candidates: Array) -> void:
	if not player:
		return
	for item in candidates:
		var key := String(item)
		if not key.is_empty() and clips.has(key):
			controller.trigger(clips[key])
			return

func command_fire(hero: String) -> void:
	var slug := historical_slug if not historical_slug.is_empty() else hero
	var list := ["fire_"+slug,"fire_"+hero]
	if slug == "odin":
		list.push_front("odin_gungnir_wrath")
	list.append_array(["fire_ground","fire_air","skill","deploy_"+slug,"deploy"])
	trigger_any(list)
