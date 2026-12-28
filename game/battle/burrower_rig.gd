extends "res://battle/joint_motion.gd"
## Rig 3 LOD cho Subterranean Drill Burrower kèm GPUParticles3D đào khoáng & tia lửa mũi khoan.
const Burrower = preload("res://battle/burrower.gd")
const S = preload("res://scripts/simulation.gd")
const SCENES = [
	preload("res://assets/robots/burrower/burrower_lod0.glb"),
	preload("res://assets/robots/burrower/burrower_lod1.glb"),
	preload("res://assets/robots/burrower/burrower_lod2.glb")
]
const SCALE := 1.08
const STRIDE := 3.6

static var _intake_process: ParticleProcessMaterial
static var _exhaust_process: ParticleProcessMaterial
static var _spark_quad: QuadMesh
static var _dust_quad: QuadMesh

var lod: int
var walk_clip: String
var idle_clip: String
var mine_clip: String
var tip: Node3D
var intake: Node3D
var drill_slide: Node3D
var drill_head: Node3D
var chassis: Node3D
var intake_fx: GPUParticles3D
var chute_l_fx: GPUParticles3D
var chute_r_fx: GPUParticles3D

func _init(level: int, parent: Node3D, paint: Color) -> void:
	super(SCENES[level], parent, paint)
	lod = level
	walk_clip = "move_loop" if player.has_animation("move_loop") else "move"
	idle_clip = "idle_loop" if player.has_animation("idle_loop") else "idle"
	mine_clip = "mine_loop" if player.has_animation("mine_loop") else "mine"
	root.scale = Vector3.ONE * SCALE
	tip = root.find_child("MeleeTip", true, false) as Node3D
	intake = root.find_child("OreIntake", true, false) as Node3D
	drill_slide = root.find_child("DrillSlide", true, false) as Node3D
	drill_head = root.find_child("DrillHead",true,false)
	chassis = root.find_child("Chassis", true, false) as Node3D
	for joint: Node3D in root.find_children("*", "Node3D", true, false):
		rest[joint] = joint.transform

static func _ensure_vfx_resources() -> void:
	if _intake_process != null:
		return
	var spark_mat := StandardMaterial3D.new()
	spark_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	spark_mat.vertex_color_use_as_albedo = true
	spark_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	spark_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	spark_mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	spark_mat.billboard_keep_scale = true
	_spark_quad = QuadMesh.new()
	_spark_quad.size = Vector2(0.11, 0.11)
	_spark_quad.material = spark_mat

	var dust_mat := StandardMaterial3D.new()
	dust_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dust_mat.vertex_color_use_as_albedo = true
	dust_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dust_mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	dust_mat.billboard_keep_scale = true
	_dust_quad = QuadMesh.new()
	_dust_quad.size = Vector2(0.17, 0.17)
	_dust_quad.material = dust_mat

	# Tia lửa plasma cyan + mảnh quặng vàng + bụi đá quanh MeleeTip / OreIntake.
	var intake_mix := Gradient.new()
	intake_mix.colors = PackedColorArray([
		Color(0.28, 0.96, 1.0, 0.95),
		Color(1.0, 0.84, 0.30, 0.95),
		Color(0.76, 0.56, 0.34, 0.90)
	])
	intake_mix.offsets = PackedFloat32Array([0.0, 0.52, 1.0])
	var intake_init := GradientTexture1D.new()
	intake_init.gradient = intake_mix

	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color(1, 1, 1, 0.95), Color(1, 1, 1, 0.65), Color(1, 1, 1, 0.0)])
	fade.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
	var fade_tex := GradientTexture1D.new()
	fade_tex.gradient = fade

	_intake_process = ParticleProcessMaterial.new()
	_intake_process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	_intake_process.emission_sphere_radius = 0.28
	_intake_process.direction = Vector3(0.0, 0.42, -0.88)
	_intake_process.spread = 68.0
	_intake_process.initial_velocity_min = 1.9
	_intake_process.initial_velocity_max = 4.2
	_intake_process.gravity = Vector3(0.0, -5.5, 0.0)
	_intake_process.scale_min = 0.65
	_intake_process.scale_max = 1.45
	_intake_process.color_initial_ramp = intake_init
	_intake_process.color_ramp = fade_tex

	# Bụi đất & vụn quặng vàng bay nhẹ lên từ 2 cửa xả đất sau lưng Chassis.
	var chute_mix := Gradient.new()
	chute_mix.colors = PackedColorArray([
		Color(0.62, 0.46, 0.29, 0.78),
		Color(0.95, 0.76, 0.32, 0.82)
	])
	chute_mix.offsets = PackedFloat32Array([0.0, 1.0])
	var chute_init := GradientTexture1D.new()
	chute_init.gradient = chute_mix

	_exhaust_process = ParticleProcessMaterial.new()
	_exhaust_process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	_exhaust_process.emission_sphere_radius = 0.11
	_exhaust_process.direction = Vector3(0.0, 0.88, -0.48)
	_exhaust_process.spread = 24.0
	_exhaust_process.initial_velocity_min = 1.3
	_exhaust_process.initial_velocity_max = 2.4
	_exhaust_process.gravity = Vector3(0.0, -2.1, 0.0)
	_exhaust_process.damping_min = 0.6
	_exhaust_process.damping_max = 1.2
	_exhaust_process.scale_min = 0.70
	_exhaust_process.scale_max = 1.35
	_exhaust_process.color_initial_ramp = chute_init
	_exhaust_process.color_ramp = fade_tex

static func warm_node() -> Node3D:
	_ensure_vfx_resources()
	var holder := Node3D.new()
	for pair in [[_intake_process, _spark_quad], [_exhaust_process, _dust_quad]]:
		var p := GPUParticles3D.new()
		p.amount = 4
		p.lifetime = 0.25
		p.one_shot = true
		p.emitting = false
		p.process_material = pair[0]
		p.draw_pass_1 = pair[1]
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(p)
	return holder

func _ensure_mining_emitters() -> void:
	if intake_fx != null:
		return
	_ensure_vfx_resources()
	var front_host: Node3D = drill_slide if drill_slide else root
	intake_fx = GPUParticles3D.new()
	intake_fx.amount = 20
	intake_fx.lifetime = 0.42
	intake_fx.explosiveness = 0.12
	intake_fx.local_coords = false
	intake_fx.process_material = _intake_process
	intake_fx.draw_pass_1 = _spark_quad
	intake_fx.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	intake_fx.position = Vector3(0.0, -0.10, 1.06)
	intake_fx.emitting = false
	front_host.add_child(intake_fx)

	var back_host: Node3D = chassis if chassis else root
	for s in [-1.0, 1.0]:
		var chute := GPUParticles3D.new()
		chute.amount = 10
		chute.lifetime = 0.72
		chute.local_coords = false
		chute.process_material = _exhaust_process
		chute.draw_pass_1 = _dust_quad
		chute.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		chute.position = Vector3(0.42 * s, 0.86, -0.68)
		chute.emitting = false
		back_host.add_child(chute)
		if s < 0.0:
			chute_l_fx = chute
		else:
			chute_r_fx = chute

func _set_mining_fx(active: bool) -> void:
	if active and intake_fx == null:
		_ensure_mining_emitters()
	if intake_fx:
		if intake_fx.emitting != active:
			intake_fx.emitting = active
		if chute_l_fx and chute_l_fx.emitting != active:
			chute_l_fx.emitting = active
		if chute_r_fx and chute_r_fx.emitting != active:
			chute_r_fx.emitting = active

func show_pose(b, now: float, fraction: float,speed:=1.) -> void:
	var action: Burrower = b.burrow
	var holder := root.get_parent() as Node3D
	var normal: Vector3 = action.previous.slerp(b.up, fraction) if action.step_length > 0. else b.up
	holder.transform = Transform3D(S.frame(normal, b.forward), normal * (S.R + b.altitude))
	root.visible = true
	root.position = Vector3.ZERO
	var atk_t := now - action.attack_started
	if b.stunned>now or (action.is_mining() and speed<=0.):
		_set_mining_fx(false)
		sample(false,0.,-1.,idle_clip,0.)
	elif action.state == Burrower.DEPLOYING and action.ore_id>=0:
		_set_mining_fx(false)
		var progress := clampf((now - action.state_started) / Burrower.DEPLOY_TIME, 0.0, 1.0)
		sample(false, 0.0, -1.0, "deploy", progress * 1.5)
	elif action.state == Burrower.FOLDING:
		_set_mining_fx(false)
		var progress := clampf((now - action.state_started) / Burrower.FOLD_TIME, 0.0, 1.0)
		sample(false, 0.0, -1.0, "fold", progress * 1.5)
	elif action.is_mining():
		sample(false, 0.0, -1.0, mine_clip, fposmod(now * 1.25 + b.id * 0.19, 1.5))
		_set_mining_fx(true)
		for fx in [intake_fx,chute_l_fx,chute_r_fx]:
			if fx:
				fx.speed_scale = speed
	elif atk_t >= 0.0 and atk_t < Burrower.ATTACK_CLIP:
		_set_mining_fx(false)
		sample(false, 0.0, -1.0, "fire_ground", atk_t)
		var thrust := smoothstep(0.06, 0.20, atk_t) * (1.0 - smoothstep(0.24, 0.48, atk_t))
		root.position.z = action.lunge * thrust
	elif b.walking() and action.step_length > 0.0:
		_set_mining_fx(false)
		var distance := action.stride - action.step_length * (1.0 - fraction)
		sample(false, 0.0, -1.0, walk_clip, fposmod(distance / STRIDE, 1.0))
	else:
		_set_mining_fx(false)
		sample(false, 0.0, -1.0, idle_clip, fposmod(now + b.id * 0.17, 2.0))
	if drill_head and current in [idle_clip,walk_clip]:
		drill_head.transform = rest[drill_head]

func hide() -> void:
	root.visible = false
	_set_mining_fx(false)

func dispose() -> void:
	hide()
	root.queue_free()
