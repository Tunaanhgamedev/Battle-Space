extends "res://battle/joint_motion.gd"
## Rig 3D LOD cho Bệ Phóng Tên Lửa (missile_pad_lod0..2.glb) + Thực thể Tên Lửa Bay (icbm_missile_lod0..2.glb)
## và hiệu ứng VFX khai hỏa 2 cửa xả, vệt khói ThrustTrail, vụ nổ chiến lược 3 nhịp & rung camera.
const MissilePad = preload("res://battle/missile_pad.gd")
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")
const Geo = preload("res://scripts/geometry.gd")

const PAD_SCENES = [
	preload("res://assets/robots/missile_pad/missile_pad_lod0.glb"),
	preload("res://assets/robots/missile_pad/missile_pad_lod1.glb"),
	preload("res://assets/robots/missile_pad/missile_pad_lod2.glb")
]
const ICBM_SCENES = [
	preload("res://assets/robots/icbm_missile/icbm_missile_lod0.glb"),
	preload("res://assets/robots/icbm_missile/icbm_missile_lod1.glb"),
	preload("res://assets/robots/icbm_missile/icbm_missile_lod2.glb")
]

static var _vent_smoke_mat: ParticleProcessMaterial
static var _vent_spark_mat: ParticleProcessMaterial
static var _trail_smoke_mat: ParticleProcessMaterial
static var _blast_debris_mat: ParticleProcessMaterial
static var _smoke_quad: QuadMesh
static var _trail_quad: QuadMesh
static var _spark_quad: QuadMesh
static var _flash_white_mat: StandardMaterial3D
static var _fire_orange_mat: StandardMaterial3D
static var _fire_amber_mat: StandardMaterial3D
static var _mushroom_smoke_mat: StandardMaterial3D
static var _shock_ring_mat: StandardMaterial3D

var lod: int
var produce_clip: String
var idle_clip: String
var launch_clip: String
var missile_root: Node3D
var launch_origin: Node3D
var launch_clearance: Node3D
var vent_l_smoke: GPUParticles3D
var vent_r_smoke: GPUParticles3D
var vent_l_spark: GPUParticles3D
var vent_r_spark: GPUParticles3D

func _init(level: int, parent: Node3D, paint: Color) -> void:
	super(PAD_SCENES[level], parent, paint)
	lod = level
	produce_clip = "produce_loop" if player.has_animation("produce_loop") else "produce"
	idle_clip = "idle_loop" if player.has_animation("idle_loop") else "idle"
	launch_clip = "launch_seq" if player.has_animation("launch_seq") else "fire_ground"
	missile_root = root.find_child("MissileRoot", true, false) as Node3D
	launch_origin = root.find_child("LaunchOrigin", true, false) as Node3D
	launch_clearance = root.find_child("LaunchClearance", true, false) as Node3D
	for joint: Node3D in root.find_children("*", "Node3D", true, false):
		rest[joint] = joint.transform

static func _make_unshaded(color: Color, additive := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if additive:
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.albedo_color = color
	return m

static func _ensure_vfx_resources() -> void:
	if _vent_smoke_mat != null:
		return

	var smoke_draw := StandardMaterial3D.new()
	smoke_draw.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	smoke_draw.vertex_color_use_as_albedo = true
	smoke_draw.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	smoke_draw.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	smoke_draw.billboard_keep_scale = true

	_smoke_quad = QuadMesh.new()
	_smoke_quad.size = Vector2(0.75, 0.75)
	_smoke_quad.material = smoke_draw

	_trail_quad = QuadMesh.new()
	_trail_quad.size = Vector2(0.95, 0.95)
	_trail_quad.material = smoke_draw

	var spark_draw := StandardMaterial3D.new()
	spark_draw.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	spark_draw.vertex_color_use_as_albedo = true
	spark_draw.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	spark_draw.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	spark_draw.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	spark_draw.billboard_keep_scale = true

	_spark_quad = QuadMesh.new()
	_spark_quad.size = Vector2(0.22, 0.22)
	_spark_quad.material = spark_draw

	var white_fade := Gradient.new()
	white_fade.colors = PackedColorArray([
		Color(1.0, 0.96, 0.90, 0.88),
		Color(0.92, 0.94, 0.97, 0.58),
		Color(0.78, 0.82, 0.88, 0.0)
	])
	white_fade.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	var white_ramp := GradientTexture1D.new()
	white_ramp.gradient = white_fade

	var grow_curve := Curve.new()
	grow_curve.add_point(Vector2(0.0, 0.45))
	grow_curve.add_point(Vector2(0.4, 1.15))
	grow_curve.add_point(Vector2(1.0, 2.15))
	var grow_tex := CurveTexture.new()
	grow_tex.curve = grow_curve

	# Khói trắng dày phun ngang ra 2 cửa xả của bệ phóng.
	_vent_smoke_mat = ParticleProcessMaterial.new()
	_vent_smoke_mat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	_vent_smoke_mat.emission_sphere_radius = 0.35
	_vent_smoke_mat.direction = Vector3(0.0, 0.16, 1.0)
	_vent_smoke_mat.spread = 26.0
	_vent_smoke_mat.initial_velocity_min = 5.5
	_vent_smoke_mat.initial_velocity_max = 9.5
	_vent_smoke_mat.gravity = Vector3(0.0, 2.2, 0.0)
	_vent_smoke_mat.damping_min = 2.8
	_vent_smoke_mat.damping_max = 4.6
	_vent_smoke_mat.scale_min = 0.85
	_vent_smoke_mat.scale_max = 1.65
	_vent_smoke_mat.scale_curve = grow_tex
	_vent_smoke_mat.color_ramp = white_ramp

	# Tia lửa cam rực phun ngang kèm khói từ 2 cửa xả hố phóng.
	var orange_fade := Gradient.new()
	orange_fade.colors = PackedColorArray([
		Color(1.0, 0.92, 0.58, 1.0),
		Color(1.0, 0.48, 0.10, 0.85),
		Color(0.95, 0.22, 0.04, 0.0)
	])
	orange_fade.offsets = PackedFloat32Array([0.0, 0.42, 1.0])
	var orange_ramp := GradientTexture1D.new()
	orange_ramp.gradient = orange_fade

	_vent_spark_mat = ParticleProcessMaterial.new()
	_vent_spark_mat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	_vent_spark_mat.emission_sphere_radius = 0.26
	_vent_spark_mat.direction = Vector3(0.0, 0.22, 1.0)
	_vent_spark_mat.spread = 32.0
	_vent_spark_mat.initial_velocity_min = 8.0
	_vent_spark_mat.initial_velocity_max = 14.5
	_vent_spark_mat.gravity = Vector3(0.0, -6.5, 0.0)
	_vent_spark_mat.scale_min = 0.7
	_vent_spark_mat.scale_max = 1.5
	_vent_spark_mat.color_ramp = orange_ramp

	# Vệt khói trắng dài bám theo node ThrustTrail của icbm_missile.
	var trail_fade := Gradient.new()
	trail_fade.colors = PackedColorArray([
		Color(1.0, 0.86, 0.56, 0.92),
		Color(0.96, 0.97, 1.0, 0.68),
		Color(0.84, 0.88, 0.94, 0.28),
		Color(0.76, 0.80, 0.88, 0.0)
	])
	trail_fade.offsets = PackedFloat32Array([0.0, 0.12, 0.58, 1.0])
	var trail_ramp := GradientTexture1D.new()
	trail_ramp.gradient = trail_fade

	_trail_smoke_mat = ParticleProcessMaterial.new()
	_trail_smoke_mat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	_trail_smoke_mat.emission_sphere_radius = 0.22
	_trail_smoke_mat.direction = Vector3(0.0, 0.0, -1.0)
	_trail_smoke_mat.spread = 14.0
	_trail_smoke_mat.initial_velocity_min = 1.2
	_trail_smoke_mat.initial_velocity_max = 3.2
	_trail_smoke_mat.damping_min = 1.2
	_trail_smoke_mat.damping_max = 2.4
	_trail_smoke_mat.scale_min = 0.75
	_trail_smoke_mat.scale_max = 1.45
	_trail_smoke_mat.scale_curve = grow_tex
	_trail_smoke_mat.color_ramp = trail_ramp

	# Tàn lửa văng rộng khi đầu đạn chiến lược kích nổ.
	_blast_debris_mat = ParticleProcessMaterial.new()
	_blast_debris_mat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	_blast_debris_mat.emission_sphere_radius = 2.2
	_blast_debris_mat.direction = Vector3(0.0, 1.0, 0.0)
	_blast_debris_mat.spread = 78.0
	_blast_debris_mat.initial_velocity_min = 14.0
	_blast_debris_mat.initial_velocity_max = 34.0
	_blast_debris_mat.gravity = Vector3(0.0, -16.0, 0.0)
	_blast_debris_mat.scale_min = 1.6
	_blast_debris_mat.scale_max = 3.6
	_blast_debris_mat.color_ramp = orange_ramp

	_flash_white_mat = _make_unshaded(Color(1.0, 0.97, 0.88, 0.96), true)
	_fire_orange_mat = _make_unshaded(Color(1.0, 0.46, 0.10, 0.88), true)
	_fire_amber_mat = _make_unshaded(Color(1.0, 0.72, 0.24, 0.80), true)
	_mushroom_smoke_mat = _make_unshaded(Color(0.24, 0.22, 0.25, 0.74), false)
	_shock_ring_mat = _make_unshaded(Color(1.0, 0.68, 0.26, 0.90), true)

static func warm_node() -> Node3D:
	_ensure_vfx_resources()
	var holder := Node3D.new()
	for pair in [[_vent_smoke_mat, _smoke_quad], [_vent_spark_mat, _spark_quad], [_trail_smoke_mat, _trail_quad], [_blast_debris_mat, _spark_quad]]:
		var p := GPUParticles3D.new()
		p.amount = 4
		p.lifetime = 0.2
		p.one_shot = true
		p.emitting = true
		p.process_material = pair[0]
		p.draw_pass_1 = pair[1]
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(p)
	return holder

func _ensure_vent_emitters() -> void:
	if vent_l_smoke != null:
		return
	_ensure_vfx_resources()
	for side_x in [-1.0, 1.0]:
		var mount := Node3D.new()
		mount.position = Vector3(2.25 * side_x, 0.42, 2.25)
		mount.rotation.y = side_x * PI * 0.25 # Phun ngang theo đúng góc 2 cửa xả chéo của bệ phóng
		root.add_child(mount)

		var sm := GPUParticles3D.new()
		sm.amount = 24
		sm.lifetime = 0.95
		sm.local_coords = false
		sm.process_material = _vent_smoke_mat
		sm.draw_pass_1 = _smoke_quad
		sm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sm.emitting = false
		mount.add_child(sm)

		var sp := GPUParticles3D.new()
		sp.amount = 18
		sp.lifetime = 0.52
		sp.local_coords = false
		sp.process_material = _vent_spark_mat
		sp.draw_pass_1 = _spark_quad
		sp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sp.emitting = false
		mount.add_child(sp)

		if side_x < 0.0:
			vent_l_smoke = sm
			vent_l_spark = sp
		else:
			vent_r_smoke = sm
			vent_r_spark = sp

func _set_vent_fx(active: bool) -> void:
	if active and vent_l_smoke == null:
		_ensure_vent_emitters()
	if vent_l_smoke:
		if vent_l_smoke.emitting != active:
			vent_l_smoke.emitting = active
			vent_r_smoke.emitting = active
			vent_l_spark.emitting = active
			vent_r_spark.emitting = active

func show_pose(b, now: float) -> void:
	var pad: MissilePad = b.pad
	root.visible = true
	if not b.complete():
		root.scale = Vector3(MissilePad.PAD_SCALE, MissilePad.PAD_SCALE * maxf(0.09, b.built), MissilePad.PAD_SCALE)
		if missile_root:
			missile_root.visible = false
		_set_vent_fx(false)
		sample(false, 0.0, -1.0, "fold", 1.5)
		return

	root.scale = Vector3.ONE * MissilePad.PAD_SCALE
	match pad.state:
		MissilePad.PRODUCING:
			_set_vent_fx(false)
			if missile_root:
				missile_root.visible = true
			sample(false, 0.0, -1.0, produce_clip, fposmod(maxf(0.0, now - pad.state_started), 2.0))
		MissilePad.READY:
			_set_vent_fx(false)
			if missile_root:
				missile_root.visible = true
			var openness := pad.aim_open_at(now)
			if pad.aiming:
				sample(false, 0.0, -1.0, "deploy", openness * 1.5)
			elif openness > 0.002:
				sample(false, 0.0, -1.0, "fold", (1.0 - openness) * 1.5)
			else:
				sample(false, 0.0, -1.0, idle_clip, fposmod(now + b.id * 0.21, 2.0))
		MissilePad.LAUNCHING:
			var age := clampf(now - pad.state_started, 0.0, MissilePad.LAUNCH_SECONDS)
			var ratio := age / MissilePad.LAUNCH_SECONDS
			if launch_clip == "launch_seq":
				var seek_t := age
				if pad.pre_open > 0.001 and age < 0.66:
					seek_t = lerpf(0.66 * pad.pre_open, 0.66, age / 0.66)
				sample(false, 0.0, -1.0, launch_clip, seek_t)
			else:
				sample(false, 0.0, -1.0, launch_clip, ratio * 0.5)
			var cleared := pad.handoff_done
			if not cleared and missile_root and launch_clearance:
				if missile_root.position.y + 5.38 >= launch_clearance.position.y:
					cleared = true
			if missile_root:
				missile_root.visible = not cleared
			_set_vent_fx(age >= 0.68 and age <= 2.45)
		MissilePad.RELOADING:
			_set_vent_fx(false)
			if missile_root:
				missile_root.visible = false
			var fold_t := clampf((now - pad.state_started) / MissilePad.FOLD_SECONDS, 0.0, 1.0) * 1.5
			sample(false, 0.0, -1.0, "fold", fold_t)
		_:
			_set_vent_fx(false)
			if missile_root:
				missile_root.visible = false
			sample(false, 0.0, -1.0, "fold", 1.5)

func hide() -> void:
	root.visible = false
	_set_vent_fx(false)

func dispose() -> void:
	hide()
	root.queue_free()

# ---------------------------------------------------------------------------
# Thực thể Tên Lửa Chiến Lược Bay (icbm_missile) & Vụ Nổ Chiến Lược 3 Nhịp
# ---------------------------------------------------------------------------

static func orient_icbm_safe(icbm: Node3D, current_pos: Vector3, next_pos: Vector3, fallback_axis: Vector3) -> void:
	var delta := next_pos - current_pos
	if delta.length_squared() < 1e-8:
		if icbm.is_inside_tree():
			icbm.global_position = current_pos
		else:
			icbm.position = current_pos
		return
	var dir := delta.normalized()
	var safe_up := Vector3.UP
	if absf(dir.dot(safe_up)) > 0.96:
		safe_up = fallback_axis if not fallback_axis.is_zero_approx() and absf(dir.dot(fallback_axis)) < 0.96 else Vector3.RIGHT
		if absf(dir.dot(safe_up)) > 0.96:
			safe_up = Vector3.BACK
	if icbm.is_inside_tree():
		icbm.global_position = current_pos
		icbm.look_at(next_pos, safe_up)
	else:
		icbm.look_at_from_position(current_pos, next_pos, safe_up)

static func spawn_icbm_entity(effects: Node3D, flight: Dictionary, lod_level := 0) -> Dictionary:
	_ensure_vfx_resources()
	var wrapper := Node3D.new()
	wrapper.name = "ICBM_%d" % int(flight.id)
	effects.add_child(wrapper)

	var scene: PackedScene = ICBM_SCENES[clampi(lod_level, 0, ICBM_SCENES.size() - 1)]
	var model_root := scene.instantiate() as Node3D
	wrapper.add_child(model_root)

	# Tô màu phe cho lớp sơn BS_Team của tên lửa.
	var team_id: int = int(flight.team)
	if team_id == 1:
		var paint := Color(R.COLORS[1])
		var red_override: StandardMaterial3D
		for part: MeshInstance3D in model_root.find_children("*", "MeshInstance3D", true, false):
			for s_i in part.mesh.get_surface_count():
				var mat := part.mesh.surface_get_material(s_i)
				if mat and (mat.resource_name.begins_with("Team") or mat.resource_name == "BS_Team"):
					if not red_override:
						red_override = mat.duplicate()
						red_override.albedo_color = paint
					part.set_surface_override_material(s_i, red_override)

	var warhead := model_root.find_child("WarheadTip", true, false) as Node3D
	var thrust := model_root.find_child("ThrustTrail", true, false) as Node3D
	# Trong GLB xuất từ Blender (-Y forward -> glTF +Z), nếu WarheadTip nằm ở +Z cục bộ thì xoay 180° quanh Y
	# để mũi tên lửa khớp chuẩn trục -Z cục bộ của wrapper khi gọi wrapper.look_at(next_position, safe_up).
	if warhead and warhead.position.z > 0.0:
		model_root.rotation.y = PI

	var ap := model_root.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var move_clip := "move"
	if ap:
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		move_clip = "move_loop" if ap.has_animation("move_loop") else "move"
		ap.play(move_clip)
		ap.seek(0.0, true)

	var trail_host: Node3D = thrust if thrust else wrapper
	var smoke := GPUParticles3D.new()
	smoke.amount = 48
	smoke.lifetime = 1.45
	smoke.local_coords = false
	smoke.process_material = _trail_smoke_mat
	smoke.draw_pass_1 = _trail_quad
	smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	smoke.emitting = true
	trail_host.add_child(smoke)

	var glow_ball := Geo.ball(trail_host, _fire_orange_mat, Vector3.ZERO, 0.36)
	glow_ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var engine_light := OmniLight3D.new()
	engine_light.light_color = Color(1.0, 0.54, 0.16)
	engine_light.light_energy = 2.4
	engine_light.omni_range = 10.5
	engine_light.shadow_enabled = false
	trail_host.add_child(engine_light)

	var p0: Vector3 = flight.p0
	var pad_up: Vector3 = flight.pad_up
	var pad_fwd: Vector3 = flight.pad_forward
	orient_icbm_safe(wrapper, p0, p0 + pad_up * 4.0, pad_fwd)

	return {
		"id": int(flight.id),
		"node": wrapper,
		"model": model_root,
		"player": ap,
		"clip": move_clip,
		"warhead": warhead,
		"thrust": thrust,
		"smoke": smoke,
		"glow": glow_ball
	}

static func update_icbm_entity(vis: Dictionary, flight: Dictionary) -> void:
	var wrapper: Node3D = vis.get("node")
	if not is_instance_valid(wrapper):
		return
	var span: float = maxf(0.1, float(flight.span))
	var elapsed: float = float(flight.elapsed)
	var raw_t := clampf(elapsed / span, 0.0, 1.0)
	var curr := MissilePad.flight_point(flight, raw_t)
	var next_t := minf(1.0, raw_t + 0.014)
	var next_pos := MissilePad.flight_point(flight, next_t)
	if next_t <= raw_t + 0.0005 or (next_pos - curr).length_squared() < 1e-6:
		next_pos = curr + MissilePad.flight_tangent(flight, raw_t) * 2.5
	var pad_fwd: Vector3 = flight.pad_forward
	orient_icbm_safe(wrapper, curr, next_pos, pad_fwd)
	var ap: AnimationPlayer = vis.get("player")
	if ap:
		var clip_name: String = vis.get("clip", "move")
		if ap.current_animation != clip_name:
			ap.play(clip_name)
		ap.seek(fposmod(elapsed * 1.4, 1.0), true)
	var glow: Node3D = vis.get("glow")
	if is_instance_valid(glow):
		glow.scale = Vector3.ONE * (0.92 + 0.16 * sin(elapsed * 34.0))

static func release_icbm_entity(effects: Node3D, vis: Dictionary) -> Array[Dictionary]:
	var lingering: Array[Dictionary] = []
	if vis.is_empty():
		return lingering
	var smoke: GPUParticles3D = vis.get("smoke")
	if is_instance_valid(smoke) and is_instance_valid(effects):
		var smoke_pos := smoke.global_position if smoke.is_inside_tree() else smoke.position
		smoke.get_parent().remove_child(smoke)
		effects.add_child(smoke)
		if smoke.is_inside_tree():
			smoke.global_position = smoke_pos
		else:
			smoke.position = smoke_pos
		smoke.emitting = false
		lingering.append({"node": smoke, "left": 1.6})
	var wrapper: Node3D = vis.get("node")
	if is_instance_valid(wrapper):
		wrapper.queue_free()
	return lingering

# Hiệu ứng vụ nổ chiến lược 3 nhịp:
#   1) Chớp sáng lõi trắng-cam + OmniLight3D cực mạnh
#   2) Cầu lửa & cột nấm khói bốc cao theo pháp tuyến hành tinh
#   3) Vòng sóng xung kích lan rộng 56m trên mặt đất + mảnh lửa văng
static func spawn_strategic_explosion(effects: Node3D, flight: Dictionary) -> Dictionary:
	_ensure_vfx_resources()
	var up: Vector3 = flight.target_up
	var ground: Vector3 = flight.ground_pt
	var root_fx := Node3D.new()
	root_fx.name = "StrategicBlast_%d" % int(flight.id)
	effects.add_child(root_fx)
	if root_fx.is_inside_tree():
		root_fx.global_transform = Transform3D(S.frame(up, Vector3.BACK), ground)
	else:
		root_fx.transform = Transform3D(S.frame(up, Vector3.BACK), ground)

	var core_flash := Geo.ball(root_fx, _flash_white_mat, Vector3.UP * 1.2, 1.0)
	core_flash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var fireball := Geo.ball(root_fx, _fire_orange_mat, Vector3.UP * 2.0, 1.0)
	fireball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var stem := Geo.cylinder(root_fx, _fire_amber_mat, Vector3.UP * 2.5, 1.8, 5.0, 14, 0.68)
	stem.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var cap_fire := Geo.ball(root_fx, _fire_orange_mat, Vector3.UP * 4.5, 1.0)
	cap_fire.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var cap_smoke := Geo.ball(root_fx, _mushroom_smoke_mat, Vector3.UP * 5.2, 1.0)
	cap_smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	var shock_inner := Geo.ring(root_fx, _flash_white_mat, Vector3.UP * 0.45, 1.0, 0.045)
	shock_inner.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var shock_outer := Geo.ring(root_fx, _shock_ring_mat, Vector3.UP * 0.35, 1.0, 0.032)
	shock_outer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	var blast_light := OmniLight3D.new()
	blast_light.position = Vector3.UP * 8.0
	blast_light.light_color = Color(1.0, 0.66, 0.24)
	blast_light.light_energy = 7.5
	blast_light.omni_range = 75.0
	blast_light.shadow_enabled = false
	root_fx.add_child(blast_light)

	var debris := GPUParticles3D.new()
	debris.position = Vector3.UP * 1.4
	debris.amount = 36
	debris.lifetime = 1.25
	debris.one_shot = true
	debris.explosiveness = 0.92
	debris.process_material = _blast_debris_mat
	debris.draw_pass_1 = _spark_quad
	debris.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	debris.emitting = true
	root_fx.add_child(debris)

	return {
		"root": root_fx,
		"core": core_flash,
		"fireball": fireball,
		"stem": stem,
		"cap_fire": cap_fire,
		"cap_smoke": cap_smoke,
		"shock_in": shock_inner,
		"shock_out": shock_outer,
		"light": blast_light,
		"age": 0.0,
		"span": 2.6
	}

static func update_strategic_explosion(blast: Dictionary, dt: float) -> bool:
	var root_fx: Node3D = blast.get("root")
	if not is_instance_valid(root_fx):
		return true
	var age: float = float(blast.age) + dt
	blast.age = age
	var span: float = float(blast.span)
	if age >= span:
		root_fx.queue_free()
		return true

	# Nhịp 1: Chớp sáng lõi trắng-cam (0.0 -> 0.42s)
	var core: Node3D = blast.core
	if age < 0.42:
		var p1 := age / 0.42
		core.visible = true
		var r1 := lerpf(3.5, 19.0, 1.0 - pow(1.0 - p1, 3.0)) * (1.0 - smoothstep(0.55, 1.0, p1) * 0.65)
		core.scale = Vector3.ONE * maxf(0.1, r1)
	else:
		core.visible = false

	var light_node: OmniLight3D = blast.light
	light_node.light_energy = 7.5 * pow(maxf(0.0, 1.0 - age / 0.85), 2.0)

	# Nhịp 2: Cầu lửa & nấm khói bốc cao (0.05 -> 2.6s)
	var p2 := clampf(age / span, 0.0, 1.0)
	var rise := smoothstep(0.0, 0.82, p2)
	var fade_fire := 1.0 - smoothstep(0.42, 0.92, p2)
	var fireball: Node3D = blast.fireball
	fireball.visible = fade_fire > 0.02
	fireball.scale = Vector3(1.0, 0.72, 1.0) * lerpf(4.0, 16.5, smoothstep(0.0, 0.35, p2)) * maxf(0.05, fade_fire)

	var stem: Node3D = blast.stem
	var stem_fade := 1.0 - smoothstep(0.52, 0.98, p2)
	stem.visible = stem_fade > 0.02
	stem.position.y = lerpf(2.0, 10.5, rise)
	stem.scale = Vector3(maxf(0.1, stem_fade * 1.35), lerpf(0.5, 3.6, rise), maxf(0.1, stem_fade * 1.35))

	var cap_h := lerpf(3.5, 23.0, rise)
	var cap_w := lerpf(3.2, 14.8, smoothstep(0.06, 0.75, p2))
	var cap_fire: Node3D = blast.cap_fire
	cap_fire.visible = fade_fire > 0.02
	cap_fire.position.y = cap_h
	cap_fire.scale = Vector3(cap_w, cap_w * 0.52, cap_w) * maxf(0.08, fade_fire)

	var smoke_fade := 1.0 - smoothstep(0.65, 1.0, p2)
	var cap_smoke: Node3D = blast.cap_smoke
	cap_smoke.visible = smoke_fade > 0.02
	cap_smoke.position.y = cap_h + 1.6
	var sw := cap_w * 1.18 * maxf(0.1, smoke_fade)
	cap_smoke.scale = Vector3(sw, sw * 0.56, sw)

	# Nhịp 3: Vòng sóng xung kích lan rộng trên mặt đất tới bán kính ICBM_RADIUS (56m)
	var shock_in: Node3D = blast.shock_in
	var shock_out: Node3D = blast.shock_out
	if age < 1.15:
		var ps := age / 1.15
		var ease_out := 1.0 - pow(1.0 - ps, 2.6)
		shock_out.visible = true
		shock_out.scale = Vector3.ONE * lerpf(3.0, MissilePad.ICBM_RADIUS, ease_out)
		if age < 0.72:
			shock_in.visible = true
			shock_in.scale = Vector3.ONE * lerpf(2.0, MissilePad.ICBM_RADIUS * 0.72, age / 0.72)
		else:
			shock_in.visible = false
	else:
		shock_in.visible = false
		shock_out.visible = false

	return false
