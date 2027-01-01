extends RefCounted
const ModelLibrary = preload("res://scripts/model_library.gd")
const Anim = preload("res://scripts/action_anim.gd")
var controller: Anim
## Rigid joints baked by art/blender/sources/motion.py.
## Sample against simulation time, including pause and fast forward.
var root: Node3D
var player: AnimationPlayer
var current := ""
var rest := {}
var recoil := []
var last_pose := {}
var phase := 0.

func _init(scene: PackedScene,parent: Node3D,paint: Color) -> void:
	root = scene.instantiate()
	player = Anim.prepare(root)
	controller = Anim.new(player)
	parent.add_child(root)
	var team_material: StandardMaterial3D
	for part: MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
		rest[part] = part.transform
		for i in part.mesh.get_surface_count():
			var mat := part.mesh.surface_get_material(i)
			if mat and (mat.resource_name.begins_with("Team") or mat.resource_name=="BS_Team"):
				if not team_material:
					team_material = mat.duplicate()
					team_material.albedo_color = paint
				part.set_surface_override_material(i,team_material)
	if player.has_animation("fire_ground"):
		var shot := player.get_animation("fire_ground")
		for i in shot.get_track_count():
			if shot.track_get_key_count(i)<2:
				continue
			var part := player.get_node(player.root_node).get_node(shot.track_get_path(i)) as Node3D
			if part and rest.has(part):
				recoil.append([part,shot,i])

func sample(moving: bool,dt: float,shot_age: float,clip: String,at: float) -> void:
	for part: Node3D in last_pose:
		part.transform = last_pose[part]
	last_pose.clear()
	if clip.is_empty():
		clip = "move_loop" if moving else "idle_loop"
		if not player.has_animation(clip):
			clip = clip.trim_suffix("_loop")
		if clip!=current:
			phase = 0.
		phase += dt
		at = phase
	if current!=clip:
		for part: Node3D in rest:
			part.transform = rest[part]
		current = clip
	controller.sample(clip,at)
	if shot_age>=0. and shot_age<.5 and clip not in ["deploy","fold"]:
		controller.state = Anim.FIRING
		for track in recoil:
			var part: Node3D = track[0]
			var a: Animation = track[1]
			var i: int = track[2]
			if not last_pose.has(part):
				last_pose[part] = part.transform
			var base: Transform3D = rest[part]
			match a.track_get_type(i):
				Animation.TYPE_POSITION_3D:
					part.position += a.position_track_interpolate(i,shot_age)-base.origin
				Animation.TYPE_ROTATION_3D:
					part.quaternion = part.quaternion*base.basis.get_rotation_quaternion().inverse()*a.rotation_track_interpolate(i,shot_age)
