extends RefCounted
const Scene = preload("res://battle/skills/burst.tscn")
const Barrier = preload("res://battle/skills/barrier.gdshader")
const Field = preload("res://battle/skills/field.gdshader")
const SecondaryFX = preload("res://battle/skills/secondary_fx.gd")
const HistoricalOrigins = preload("res://battle/skills/historical_origins.gd")
const HistoricalVFX = preload("res://battle/skills/historical_vfx.gd")
const S = preload("res://scripts/simulation.gd")
var sim
var parent: Node3D
var secondary := SecondaryFX.new()
var lines := ImmediateMesh.new()
var tri_mesh := ArrayMesh.new()
var ink := StandardMaterial3D.new()
var live: Array[Dictionary] = []
var paint := Color.WHITE
var clock := 0.
var models: Dictionary
var anchors := {}
var motions: Array[Tween] = []
var warm: Node3D
var shells := SphereMesh.new()
var trails: Array[Dictionary] = []
var raven_visuals: Dictionary = {}
const TRI_CAP := 32768
var _lines_dirty := false
var _tri_verts := PackedVector3Array()
var _tri_cols := PackedColorArray()
var _tri_n := 0
var _cam_pos := Vector3.ZERO
var _cam_basis := Basis.IDENTITY

func trace(start: Vector3,end: Vector3,tint := Color.TRANSPARENT) -> void:
	if trails.size()<12:
		trails.append({"a":start,"b":end,"at":sim.time,"tint":tint})

func shell(root: Node3D,tint: Color) -> ShaderMaterial:
	var shield := MeshInstance3D.new()
	shield.mesh = shells
	shield.name = "Shield"
	shield.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = Barrier
	mat.set_shader_parameter("tint",tint)
	shield.material_override = mat
	root.add_child(shield)
	return mat

# Một lượt vẽ nhỏ để driver tạo pipeline trước trận.
func warm_up(camera: Camera3D) -> void:
	warm = Scene.instantiate()
	parent.add_child(warm)
	warm.global_transform = camera.global_transform.translated_local(Vector3(0,0,-2))
	warm.scale = Vector3.ONE*.002
	warm.get_node("Disk").material_override = ShaderMaterial.new()
	warm.get_node("Disk").material_override.shader = Field
	shell(warm,Color.CYAN)
	secondary.water(warm)
	warm.get_node("Sparks").emitting = false
	RenderingServer.frame_post_draw.connect(_finish_warm,CONNECT_ONE_SHOT)

func _finish_warm() -> void:
	if is_instance_valid(warm):
		warm.call_deferred("queue_free")


# Tìm khớp theo tên một lần mỗi lần thi triển. Model tùy chỉnh có thể thiếu khớp.
func pose(code: String,p: Vector3) -> void:
	var c = sim.commander(0)
	var model = models.get(c.id)
	if not model or not model.has("node"):
		return
	var root: Node3D = model.node
	var target: Vector3 = sim.terrain.surface(p,1.)
	var local := root.to_local(target)
	var yaw := atan2(local.x,local.z)
	var names := {"ankh":["RadarL","RadarR"],"mist":["WingL","WingR"],"rail":["TurretL","TurretR"],"salvo":["ArmL"],"storm":["ArmR"],"lock":["WingL","WingR"],"surge":["TurbineRotorL","TurbineRotorR"]}
	if names.has(code):
		for part in names[code]:
			var bone := root.find_child(part,true,false) as Node3D
			if not bone:
				continue
			var base := bone.rotation
			var goal := base+Vector3(0,yaw,0)
			if code in ["mist","lock"]:
				goal = base+Vector3(0,0,.52 if part=="WingL" else -.52)
			if code in ["salvo","storm"]:
				goal = base+Vector3(-1.15,0,0)
			if code=="surge":
				goal = base+Vector3(0,0,TAU*10)
			var tw := bone.create_tween().set_trans(Tween.TRANS_SINE)
			if code=="surge":
				tw.tween_property(bone,"rotation",goal,1.2)
				tw.tween_callback(func(): bone.rotation = base)
				motions.append(tw)
				continue
			tw.tween_property(bone,"rotation",goal,.28)
			tw.tween_interval(4.4 if code=="lock" else (2.0 if code=="salvo" else (.04 if code=="storm" else .6)))
			tw.tween_property(bone,"rotation",base,.26)
			motions.append(tw)
	anchors.clear()
	for part in ["CoilL","CoilR","GroundMuzzleL","GroundMuzzleR","Bridge","AirMuzzleL","AirMuzzleR","WingL","WingR","Base","RadarL","RadarR","TurbineRotorL","TurbineRotorR","HopliteShield","ArmL","Mjolnir","Sentinel","PylonL","PylonR"]:
		var bone := root.find_child(part,true,false) as Node3D
		if bone:
			anchors[part] = bone.global_position


func _init(state,root: Node3D,units: Dictionary) -> void:
	sim = state
	models = units
	parent = root
	var mesh := MeshInstance3D.new()
	mesh.mesh = lines
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mesh)
	var tmesh := MeshInstance3D.new()
	tmesh.mesh = tri_mesh
	tmesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(tmesh)
	_tri_verts.resize(TRI_CAP)
	_tri_cols.resize(TRI_CAP)
	ink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ink.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ink.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	ink.cull_mode = BaseMaterial3D.CULL_DISABLED
	ink.vertex_color_use_as_albedo = true
	sim.powers.fx.connect(add)
	sim.historical_effects.burst.connect(_historical_burst)
	sim.historical_effects.arrow_fired.connect(_historical_arrow)
	# A lambda capturing this renderer would keep the entire match alive.
	sim.secondary_fx.connect(_launch_secondary)

func _launch_secondary(event: Dictionary) -> void:
	secondary.launch(self,event)

func _historical_anchor(model: Dictionary,part: String) -> Node3D:
	var root := model.node as Node3D
	if model.get("anchor_owner") != root:
		model.anchor_owner = root
		model.historical_anchors = {}
	var cache: Dictionary = model.historical_anchors
	if not cache.has(part) or (cache[part] != null and not is_instance_valid(cache[part])):
		cache[part] = root.find_child(part,true,false) as Node3D
	return cache[part]

func _historical_burst(code: String,origin: Vector3,p: Vector3,r: float,life: float,tint: Color,id: int,caster: int) -> void:
	var count := live.size()
	add(code,origin,p,r,life,tint,id)
	var model: Dictionary = models.get(caster,{})
	var unit = sim.bodies.get(caster)
	if live.size()>count:
		var effect: Dictionary = live.back()
		effect.historical = true
		effect.caster = caster
		effect.follow_caster = origin.is_equal_approx(p) and id < 0 and code not in ["aegis_divine_explosion","lightning_impact"]
		var aim_dir := S.tangent(origin,p)
		if aim_dir.is_zero_approx():
			aim_dir = unit.forward if unit else S.tangent(p,Vector3.FORWARD)
		effect.aim_dir = aim_dir
		# Keep point effects visible above the chassis without changing hit tests.
		var kind: int = HistoricalVFX.preset_kind(code)
		if kind in [HistoricalVFX.SHIELD,HistoricalVFX.SIGIL,HistoricalVFX.CUT,HistoricalVFX.DASH] or code=="broken_chain_burst":
			effect.r = maxf(r,6.0)
		if code in ["feathered_cyclone_wave","rotary_plasma_stream","lunar_rail_arrow","sarissa_shock_lance","cobra_plasma_beam","piercing_cyan_arrow","plasma_ball_orb","homing_lance","cyan_energy_chains","triple_plasma_arrows","iaijutsu_void_dash","spiked_shield_dash","red_hare_cavalry_dash","excalibur_ground_wave"]:
			if code=="feathered_cyclone_wave":
				var wave: Dictionary = sim.Rules.historical.titans.quetzalcoatl.titan_skill_2
				effect.r = float(wave.width)*0.5
			effect.root.get_node("Disk").hide()
		if sim.Rules.historical.sectors.has(code):
			var sector: Vector2 = sim.Rules.historical.sectors[code]
			effect.half_angle = sector.y
			effect.axis = aim_dir
			effect.p = origin
			effect.r = sector.x
			effect.root.get_node("Disk").hide()
	if model.is_empty():
		return
	var target = sim.bodies.get(id)
	var end: Vector3 = target.center() if target else sim.terrain.surface(p,1.0)
	for name: String in HistoricalOrigins.BY_PRESET.get(code,[]):
		var anchor := _historical_anchor(model,name)
		if anchor and anchor.global_position.distance_squared_to(end)>4.0:
			trace(anchor.global_position,end,tint)

func _historical_arrow(caster: int,point: Vector3,tint: Color) -> void:
	var model: Dictionary = models.get(caster,{})
	if model.is_empty():
		return
	var muzzle := _historical_anchor(model,"CrossbowMuzzle")
	if muzzle:
		trace(muzzle.global_position,sim.terrain.surface(point,1.0),tint)

func _historical_geometry(e: Dictionary,p: Vector3,axis: Vector3,r: float,t: float,fade: float) -> void:
	if not HistoricalVFX.has_preset(e.code):
		return
	var fwd: Vector3 = e.get("axis",e.get("aim_dir",axis))
	fwd = S.tangent(p,fwd)
	if fwd.is_zero_approx():
		fwd = axis
	var source: Vector3 = sim.terrain.surface(e.origin,4.0)
	var muzzles: Array = []
	var caster_id := int(e.get("caster",-1))
	var model: Dictionary = models.get(caster_id,{})
	if not model.is_empty() and is_instance_valid(model.get("node")):
		for name: String in HistoricalOrigins.BY_PRESET.get(e.code,[]):
			var anchor := _historical_anchor(model,name)
			if anchor:
				muzzles.append(anchor.global_position)
		if not muzzles.is_empty():
			source = muzzles[0]
	HistoricalVFX.draw_preset(self,e,p,fwd,r,t,fade,source,muzzles)

func _update_ravens() -> void:
	var active: Dictionary = sim.historical_effects.ravens
	for id in raven_visuals.keys():
		if not active.has(id):
			for raven: Node3D in raven_visuals[id]:
				raven.queue_free()
			raven_visuals.erase(id)
	for id in active:
		var model: Dictionary = models.get(id,{})
		var unit = sim.bodies.get(id)
		if model.is_empty() or not unit:
			continue
		var swarm: Dictionary = active[id]
		if not raven_visuals.has(id):
			var left := _historical_anchor(model,"RavenL")
			var right := _historical_anchor(model,"RavenR")
			if not left or not right:
				continue
			var birds: Array[Node3D] = []
			for i in swarm.targets.size():
				var source := left if i%2==0 else right
				var bird := source.duplicate(0) as Node3D
				parent.add_child(bird)
				bird.scale = source.global_basis.get_scale()
				birds.append(bird)
			raven_visuals[id] = birds
		var birds: Array = raven_visuals[id]
		for i in birds.size():
			var bird: Node3D = birds[i]
			var target = sim.bodies.get(swarm.targets[i])
			var focus: Vector3 = target.up if target else unit.up
			var axis: Vector3 = S.tangent(focus,unit.forward).rotated(focus,clock*3.0+i*TAU/birds.size())
			var normal := S.point_on_sphere(focus,axis*(4.0 if target else 7.0))
			bird.global_position = sim.terrain.surface(normal,7.0+sin(clock*7.0+i))
			if not bird.global_position.is_equal_approx(sim.terrain.surface(focus,4.0)):
				bird.look_at(sim.terrain.surface(focus,4.0),normal)
			bird.visible = (model.node as Node3D).visible

func add(code: String,origin: Vector3,p: Vector3,r: float,life: float,tint: Color,id: int) -> void:
	if live.size()>=80:
		return
	if HistoricalVFX.has_preset(code):
		anchors.clear()
	elif code not in ["chain","bolt","soul","dust","emp","rocket","exec"]:
		pose(code,p)
	var root := Scene.instantiate() as Node3D
	parent.add_child(root)
	var mat := ShaderMaterial.new()
	mat.shader = Field
	mat.set_shader_parameter("tint",tint)
	mat.set_shader_parameter("emission_scale",1.0)
	var style := 0
	if code in ["tide","surge"]:
		style = 1
	elif code in ["mist","siphon"]:
		style = 2
	elif code in ["ankh","rally","drop","mark"]:
		style = 3
	elif code in ["olympus","tempest","storm","emp"]:
		style = 4
	elif code == "repair":
		style = 5
	elif HistoricalVFX.has_preset(code):
		style = HistoricalVFX.shader_style(code)
		mat.set_shader_parameter("emission_scale",1.15)
	elif code.contains("lightning") or code.contains("thunder") or code.contains("emp_"):
		style = 4
	elif code.contains("shield") or code.contains("aegis") or code.contains("banner") or code.contains("rune"):
		style = 3
	elif code.contains("smoke") or code.contains("venom") or code.contains("cloak"):
		style = 2
	elif code.contains("gale") or code.contains("cyclone") or code.contains("whirlwind") or code.contains("stake"):
		style = 1
	mat.set_shader_parameter("style",style)
	root.get_node("Disk").material_override = mat
	root.get_node("Disk").visible = code not in ["chain","soul","rocket"]
	var delay := minf(.24,life*.2)
	match code:
		"repair":
			delay = .2
			life += delay
		"olympus":
			delay = .5
			life += delay
		"storm":
			delay = .35
			life += delay
		"rail": delay = 1.2
		"tide": delay = .8
		"soul","rocket": delay = life
		"chain","emp","exec": delay = 0.
	var sparks := root.get_node("Sparks") as GPUParticles3D
	var pmat := sparks.process_material.duplicate() as ParticleProcessMaterial
	pmat.color = tint
	if code == "emp":
		sparks.amount = 64
		sparks.lifetime = 0.55
		sparks.explosiveness = 0.92
		sparks.visibility_aabb = AABB(Vector3(-40,-8,-40),Vector3(80,28,80))
		pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pmat.emission_ring_axis = Vector3.UP
		pmat.emission_ring_radius = 6.0
		pmat.emission_ring_inner_radius = 1.5
		pmat.initial_velocity_min = 8.0
		pmat.initial_velocity_max = 26.0
		pmat.gravity = Vector3(0.,-3.,0.)
		pmat.color = Color("b6fcff")
		_spawn_reflect_popup(p,sim.powers.last_reflect_damage)
	elif code == "olympus":
		sparks.amount = 56
		sparks.lifetime = 0.7
		sparks.explosiveness = 0.95
		sparks.visibility_aabb = AABB(Vector3(-40,-8,-40),Vector3(80,32,80))
		pmat.initial_velocity_min = 6.0
		pmat.initial_velocity_max = 22.0
		pmat.color = Color("9af8ff")
	elif code == "repair":
		sparks.one_shot = false
		sparks.amount = 56
		sparks.lifetime = 1.6
		sparks.explosiveness = .06
		sparks.visibility_aabb = AABB(Vector3(-36,-6,-36),Vector3(72,24,72))
		pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pmat.emission_ring_axis = Vector3.UP
		pmat.emission_ring_height = .6
		pmat.emission_ring_radius = r
		pmat.emission_ring_inner_radius = 1.2
		pmat.direction = Vector3.UP
		pmat.spread = 18.
		pmat.initial_velocity_min = 1.1
		pmat.initial_velocity_max = 2.6
		pmat.gravity = Vector3(0.,.85,0.)
		pmat.scale_min = .45
		pmat.scale_max = .9
		pmat.color = Color(tint,.82)
	elif HistoricalVFX.has_preset(code):
		var cue_kind: int = HistoricalVFX.preset_kind(code)
		var span_r := clampf(r,4.0,52.0)
		sparks.amount = 52 if cue_kind in [HistoricalVFX.PILLAR,HistoricalVFX.WAVE,HistoricalVFX.VOLLEY] else 40
		sparks.lifetime = 0.78 if cue_kind in [HistoricalVFX.PILLAR,HistoricalVFX.SHIELD,HistoricalVFX.SIGIL] else 0.58
		sparks.explosiveness = 0.88 if cue_kind in [HistoricalVFX.CUT,HistoricalVFX.WAVE,HistoricalVFX.ORB,HistoricalVFX.DASH] else 0.55
		sparks.visibility_aabb = AABB(Vector3(-span_r-12.,-10.,-span_r-12.),Vector3((span_r+12.)*2.,44.,(span_r+12.)*2.))
		pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pmat.emission_ring_axis = Vector3.UP
		pmat.emission_ring_radius = maxf(2.2,span_r*0.72)
		pmat.emission_ring_inner_radius = maxf(0.5,span_r*0.18)
		pmat.emission_ring_height = 1.4
		pmat.initial_velocity_min = 4.5
		pmat.initial_velocity_max = 18.0
		pmat.gravity = Vector3(0.,2.2 if cue_kind in [HistoricalVFX.SHIELD,HistoricalVFX.SIGIL,HistoricalVFX.PILLAR] else -5.5,0.)
		pmat.scale_min = 0.55
		pmat.scale_max = 1.25
		pmat.color = Color.WHITE.lerp(tint,0.65)
	sparks.process_material = pmat
	var barrier: ShaderMaterial
	if code in ["salvo","aegis"]:
		barrier = shell(root,tint)
	live.append({"barrier":barrier,"anchors":anchors.duplicate(),"code":code,"origin":origin,"p":p,"id":id,"root":root,"start":sim.time,"r":maxf(r,2.),"life":life,"delay":delay,"burst":false,"tint":tint,"mat":mat,"fading":false,"fade_at":0.,"line_fade":1.,"strength_now":1.})

func _spawn_reflect_popup(up: Vector3,dmg: float) -> void:
	if dmg <= 0.0:
		return
	var lbl := Label3D.new()
	lbl.text = "⚡ %d" % roundi(dmg)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.fixed_size = true
	lbl.pixel_size = 0.0014
	lbl.font_size = 44
	lbl.outline_size = 12
	lbl.modulate = Color("8ef8ff")
	lbl.outline_modulate = Color("042438")
	parent.add_child(lbl)
	var p0: Vector3 = sim.terrain.surface(up,11.0)
	var p1: Vector3 = sim.terrain.surface(up,18.0)
	lbl.global_position = p0
	var tw := lbl.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_property(lbl,"global_position",p1,0.9)
	tw.parallel().tween_property(lbl,"modulate:a",0.0,0.5).set_delay(0.4)
	tw.tween_callback(func():
		if is_instance_valid(lbl):
			lbl.queue_free())
	motions.append(tw)

func _fade_out(e: Dictionary,t: float,span := 0.5) -> void:
	if e.fading:
		return
	e.fading = true
	e.fade_at = t
	if not is_instance_valid(e.root):
		live.erase(e)
		return
	var root := e.root as Node3D
	var sparks := root.get_node_or_null("Sparks") as GPUParticles3D
	if sparks:
		sparks.emitting = false
	var mat := e.mat as ShaderMaterial
	var s0 := float(e.get("strength_now",1.))
	var tw := root.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_property(mat,"shader_parameter/strength",0.0,span).from(s0)
	tw.parallel().tween_property(mat,"shader_parameter/emission_scale",0.0,span).from(1.0)
	if e.barrier:
		tw.parallel().tween_property(e.barrier,"shader_parameter/strength",0.0,span)
	tw.parallel().tween_method(func(v: float): e.line_fade = v,1.0,0.0,span)
	tw.tween_callback(func():
		if is_instance_valid(root):
			root.queue_free()
		live.erase(e))
	motions.append(tw)

func tri(a: Vector3,b: Vector3,c: Vector3,ca: Color,cb: Color,cc: Color) -> void:
	var i := _tri_n
	if i + 3 > TRI_CAP:
		return
	_tri_verts[i] = a
	_tri_verts[i + 1] = b
	_tri_verts[i + 2] = c
	_tri_cols[i] = ca
	_tri_cols[i + 1] = cb
	_tri_cols[i + 2] = cc
	_tri_n = i + 3

func quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3,ca: Color,cb: Color,cc: Color,cd: Color) -> void:
	var i := _tri_n
	if i + 6 > TRI_CAP:
		return
	_tri_verts[i] = a
	_tri_verts[i + 1] = b
	_tri_verts[i + 2] = c
	_tri_verts[i + 3] = a
	_tri_verts[i + 4] = c
	_tri_verts[i + 5] = d
	_tri_cols[i] = ca
	_tri_cols[i + 1] = cb
	_tri_cols[i + 2] = cc
	_tri_cols[i + 3] = ca
	_tri_cols[i + 4] = cc
	_tri_cols[i + 5] = cd
	_tri_n = i + 6

func beam(a: Vector3,b: Vector3,width: float,core_col: Color,glow_col: Color) -> void:
	var seg := b - a
	var len_sq := seg.length_squared()
	if len_sq < 0.001 or width <= 0.005:
		return
	var dir := seg / sqrt(len_sq)
	var mid := (a + b) * 0.5
	var side := dir.cross(_cam_pos - mid).normalized()
	if side.is_zero_approx():
		side = dir.cross(Vector3.UP).normalized()
		if side.is_zero_approx():
			side = Vector3.RIGHT
	var outer_w := width * 1.95
	var c_edge := Color(glow_col.r,glow_col.g,glow_col.b,0.0)
	if width < 0.55:
		var c_spine := Color(core_col.lerp(glow_col,0.35),core_col.a * 0.78)
		quad(a - side * outer_w,a,b,b - side * outer_w,c_edge,c_spine,c_spine,c_edge)
		quad(a,a + side * outer_w,b + side * outer_w,b,c_spine,c_edge,c_edge,c_spine)
		return
	var core_w := width * 0.44
	var c_mid := Color(glow_col.r,glow_col.g,glow_col.b,glow_col.a * 0.42)
	var c_core := Color(core_col.r,core_col.g,core_col.b,core_col.a * 0.82)
	quad(a - side * outer_w,a,b,b - side * outer_w,c_edge,c_mid,c_mid,c_edge)
	quad(a,a + side * outer_w,b + side * outer_w,b,c_mid,c_edge,c_edge,c_mid)
	quad(a - side * core_w,a + side * core_w,b + side * core_w,b - side * core_w,c_core,c_core,c_core,c_core)

func flare(pos: Vector3,radius: float,core_col: Color,glow_col: Color,rays := 4,spin := 0.0) -> void:
	if radius <= 0.02:
		return
	var rx := _cam_basis.x.rotated(_cam_basis.z,spin)
	var ry := _cam_basis.y.rotated(_cam_basis.z,spin)
	var zero := Color(glow_col.r,glow_col.g,glow_col.b,0.0)
	var halo_c := Color(glow_col.r,glow_col.g,glow_col.b,glow_col.a * 0.38)
	var spike_c := Color(core_col.r,core_col.g,core_col.b,core_col.a * 0.78)
	var hr := radius * 0.54
	var segs := 6 if radius < 2.3 else 8
	var prev := pos + rx * hr
	for i in range(1,segs + 1):
		var ang := i * TAU / float(segs)
		var cur := pos + (rx * cos(ang) + ry * sin(ang)) * hr
		tri(pos,prev,cur,halo_c,zero,zero)
		prev = cur
	var ray_cnt := mini(rays,4) if radius < 2.0 else rays
	for i in ray_cnt:
		var ang := i * PI / float(ray_cnt)
		var ax := rx * cos(ang) + ry * sin(ang)
		var perp := (-rx * sin(ang) + ry * cos(ang)) * (radius * 0.12)
		var spike := ax * (radius * (1.22 if i % 2 == 0 else 0.82))
		quad(pos - perp,pos + spike,pos + perp,pos - spike,spike_c,zero,spike_c,zero)

func line(a: Vector3,b: Vector3) -> void:
	lines.surface_set_color(paint)
	lines.surface_add_vertex(a)
	lines.surface_set_color(paint)
	lines.surface_add_vertex(b)

func arc(a: Vector3,b: Vector3,w: float) -> void:
	var last := a
	for i in range(1,11):
		var q := a.lerp(b,i*.1)
		if i<10:
			q += Vector3(sin(i*8.+clock*48.),cos(i*11.+clock*43.),sin(i+clock*61.))*w
		line(last,q)
		last = q

func _chest_core(c,o: Vector3,p: Vector3,fallback: Dictionary) -> Vector3:
	if c and models.has(c.id):
		var m = models[c.id]
		if m.has("node") and is_instance_valid(m.node):
			var core := (m.node as Node3D).find_child("Sentinel",true,false) as Node3D
			if core:
				return core.global_position
	return fallback.get("Sentinel",o+p*6.2+(c.forward*.55 if c else Vector3.ZERO))

func _fade_repair(e: Dictionary,t: float) -> void:
	if e.fading:
		return
	e.fading = true
	e.fade_at = t
	if not is_instance_valid(e.root):
		live.erase(e)
		return
	var root := e.root as Node3D
	var sparks := root.get_node_or_null("Sparks") as GPUParticles3D
	if sparks:
		sparks.emitting = false
	var mat := e.mat as ShaderMaterial
	var s0 := float(e.get("strength_now",1.))
	var tw := root.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_property(mat,"shader_parameter/strength",0.0,.5).from(s0)
	tw.parallel().tween_property(mat,"shader_parameter/emission_scale",0.0,.5).from(1.0)
	tw.parallel().tween_method(func(v: float): e.line_fade = v,1.0,0.0,.5)
	tw.tween_callback(func():
		if is_instance_valid(root):
			root.queue_free()
		live.erase(e))
	motions.append(tw)

func _surface_ring(center_up: Vector3,radius: float,lift: float,segments := 64) -> void:
	if radius <= .05:
		return
	var tangent := S.tangent(center_up,Vector3.RIGHT)
	var first: Vector3 = sim.terrain.surface(S.point_on_sphere(center_up,tangent*radius),lift)
	var last := first
	for i in range(1,segments+1):
		var pt: Vector3 = first if i==segments else sim.terrain.surface(S.point_on_sphere(center_up,tangent.rotated(center_up,i*TAU/segments)*radius),lift)
		line(last,pt)
		last = pt

func ring(o: Vector3,x: Vector3,y: Vector3) -> void:
	var last := o+x
	for i in range(1,49):
		var v := o+x*cos(i*TAU/48)+y*sin(i*TAU/48)
		line(last,v)
		last = v

func update(speed: float,view,phase: float) -> void:
	for tween in motions.duplicate():
		if tween.is_valid():
			tween.set_speed_scale(speed)
		else:
			motions.erase(tween)
	clock = maxf(clock,sim.time+phase)
	_update_ravens()
	if live.is_empty() and trails.is_empty() and secondary.active.is_empty() and sim.powers.emp_expiry + 0.15 <= clock and sim.debuff_until + 0.15 <= clock:
		if _lines_dirty:
			lines.clear_surfaces()
			tri_mesh.clear_surfaces()
			_tri_n = 0
			_lines_dirty = false
		return
	_lines_dirty = true
	_cam_pos = view.camera.global_position
	_cam_basis = view.camera.global_basis
	_tri_n = 0
	lines.clear_surfaces()
	tri_mesh.clear_surfaces()
	# Dải đạn luôn hướng về camera, đầu nhỏ dần và nhạt màu theo tuổi.
	for trail in trails.duplicate():
		var alpha := (clock-float(trail.at))/.22
		if alpha>=1.:
			trails.erase(trail)
			continue
		var a: Vector3 = trail.a
		var b: Vector3 = trail.b
		var edge := (b-a).cross(_cam_pos-a).normalized()*.2*(1.-alpha)
		var tint: Color = trail.tint
		var ca := Color(tint,1.0-alpha) if tint.a>0.0 else Color(1.,.52,.1,.8-alpha*.8)
		var cb := Color(tint,1.0-alpha) if tint.a>0.0 else Color(.3,1.,1.,1.-alpha)
		tri(a-edge,a+edge,b,ca,ca,cb)
	lines.surface_begin(Mesh.PRIMITIVE_LINES,ink)
	var c = sim.commander(0)
	for e in live.duplicate():
		if not is_instance_valid(e.root):
			live.erase(e)
			continue
		var t: float = clock-e.start
		var code: String = e.code
		var target = sim.bodies.get(e.id)
		if code == "repair":
			var aborted: bool = not c or c.hp<=0 or not c.titan or c.transition>0
			if aborted or t>=e.life:
				_fade_repair(e,t)
			if e.fading and t>float(e.fade_at)+.62:
				if is_instance_valid(e.root):
					e.root.queue_free()
				live.erase(e)
				continue
			if c and c.hp>0 and c.titan and c.transition<=0:
				e.p = c.up
		elif code in ["aegis","emp"]:
			var aborted_aegis: bool = code=="aegis" and (not c or c.hp<=0 or not c.titan or c.transition>0 or not sim.powers.aegis_active)
			if aborted_aegis or t>=e.life:
				_fade_out(e,t,0.5)
			if e.fading and t>float(e.fade_at)+.62:
				if is_instance_valid(e.root):
					e.root.queue_free()
				live.erase(e)
				continue
			if code=="aegis" and c and c.hp>0 and c.titan and c.transition<=0:
				e.p = c.up
		else:
			if (e.id>=0 and not target) or not c or c.hp<=0 or (not c.titan and code in ["salvo","siphon","lock"]):
				e.life = minf(e.life,t)
			if t>e.life+.48:
				e.root.queue_free()
				live.erase(e)
				continue
			if target:
				e.p = target.up
			elif e.get("follow_caster",false):
				var caster_unit = sim.bodies.get(int(e.get("caster",-1)))
				if caster_unit and caster_unit.hp > 0:
					e.p = caster_unit.up
					e.aim_dir = caster_unit.forward
			elif c.titan and code in ["siphon","salvo","lock"]:
				e.p = c.up
		var p: Vector3 = e.p
		var o: Vector3 = sim.terrain.surface(p,.65)
		var f := S.frame(p,Vector3.BACK).rotated(p,t*.65)
		var x := f.x
		var y := f.z
		var start: Vector3 = sim.terrain.surface(e.origin,4.)
		var root: Node3D = e.root
		root.transform = Transform3D(f,o)
		var rise := smoothstep(0.,maxf(.04,e.delay),t)
		var fade := float(e.line_fade) if code in ["repair","aegis","emp"] else 1.-smoothstep(e.life,e.life+.46,t)
		var r: float = e.r*(.18+.82*rise) if code=="repair" else e.r*(.25+.75*rise)
		if code in ["storm","olympus"]:
			r = e.r
		if code == "emp":
			r = e.r*smoothstep(0.,0.42,t)
		if code in ["aegis","salvo"]:
			var shell_node := root.get_node("Shield") as Node3D
			var shield_center := o+p*4.
			var frame := S.frame(p,c.forward)
			if code=="salvo":
				shield_center += frame.z*2.5-frame.x*2.
				shell_node.global_transform = Transform3D(frame.scaled_local(Vector3(6,6,1)*maxf(.01,rise)),shield_center)
				e.barrier.set_shader_parameter("strength",fade*rise)
				e.barrier.set_shader_parameter("age",t)
			else:
				var charge := clampf(sim.powers.absorbed_damage/maxf(1.0,sim.powers.shield_max),0.0,1.0)
				# Định vị màn khiên theo tay trái (ArmL / BS_Shield) của Zeus nếu có.
				var left_arm: Node3D = null
				if c and models.has(c.id) and models[c.id].has("node") and is_instance_valid(models[c.id].node):
					left_arm = (models[c.id].node as Node3D).find_child("ArmL",true,false) as Node3D
				if left_arm:
					shield_center = left_arm.global_position + frame.z*1.4
				else:
					shield_center = o+p*4.4+frame.z*1.6+frame.x*1.5
				var shield_scale := Vector3(10.5,10.5,10.5)*(1.0+charge*0.14)*maxf(.01,rise)
				shell_node.global_transform = Transform3D(frame.scaled_local(shield_scale),shield_center)
				if not e.fading:
					e.barrier.set_shader_parameter("strength",fade*rise*(0.75+charge*0.55))
				e.barrier.set_shader_parameter("charge",charge)
				e.barrier.set_shader_parameter("age",t)
			r = 5.5*rise
		if code=="rail":
			r = e.r*lerpf(1.,.12,rise) if t<1.2 else e.r*smoothstep(1.2,1.45,t)
		var disk_r := r/.96 if code=="repair" else r
		root.get_node("Disk").scale = Vector3(disk_r,1,disk_r)
		e.mat.set_shader_parameter("age",t)
		if code not in ["repair","aegis","emp"] or not e.fading:
			var s_val := (.32+.68*rise)*fade if code=="repair" else (.28+.72*rise)*fade
			if e.get("historical",false):
				s_val *= 0.60
			e.strength_now = s_val
			e.mat.set_shader_parameter("strength",s_val)
		var sparks := root.get_node("Sparks") as GPUParticles3D
		sparks.speed_scale = speed
		if not e.burst and t>=e.delay and code!="chain":
			e.burst = true
			if code=="repair":
				sparks.emitting = not e.fading
			else:
				sparks.restart()
		paint = e.tint
		paint.a = fade
		if e.get("historical",false):
			_historical_geometry(e,p,x,r,t,fade)
		if code in ["repair","emp"]:
			_surface_ring(p,r,.45)
		elif not e.get("historical",false) and code not in ["chain","rocket","soul"]:
			ring(o,x*r,y*r)
		if (t<.52 or (code=="rail" and t<1.2)) and code in ["ankh","tempest","olympus","rally","mist","drop","rail"]:
			var side := S.tangent(e.origin,p)
			for sign_x in [-1.,1.]:
				var tag: String = {"rail":"GroundMuzzle","mist":"Wing","ankh":"Radar","drop":"Base"}.get(code,"Coil")
				var key := tag+("L" if sign_x<0 else "R") if tag!="Base" else tag
				var port: Vector3 = e.anchors.get(key,start+side.cross(e.origin)*sign_x*2.)
				var tip: Vector3 = start+e.origin*12.*rise
				if code=="rail":
					line(port,tip)
					line(e.anchors.get("Bridge",start),tip)
				elif code in ["mist","lock"]:
					arc(port,port+e.origin*6.+side*sign_x*6.,1.4)
				else:
					arc(port,tip,.45)
			ring(start,side*rise*5.,side.cross(e.origin)*rise*5.)
		match code:
			"repair":
				# 1) Tụ lực (0.0 -> 0.2s): xung ánh sáng xanh ngọc–cyan bung từ lõi ngực xuống mặt đất.
				if t<.32:
					var charge_u := clampf(t/.2,0.,1.)
					var core_fade := (1.-smoothstep(.18,.32,t))*fade
					var chest := _chest_core(c,o,p,e.anchors)
					var ground: Vector3 = sim.terrain.surface(p,.22)
					var impact := chest.lerp(ground,smoothstep(0.,1.,charge_u))
					var core_cyan := Color("84ffff")
					paint = Color(core_cyan,core_fade)
					for k in 6:
						var ang := k*TAU/6.+t*9.
						var radial := (x*cos(ang)+y*sin(ang))*(1.45*(1.-charge_u*.65))
						line(chest+radial,impact)
					line(chest,impact)
					ring(chest,x*(1.8-1.1*charge_u),y*(1.8-1.1*charge_u))
					paint = Color(e.tint,core_fade*.9)
					_surface_ring(p,e.r*smoothstep(0.,1.,charge_u),.35,48)
				# 2) Duy trì (5.0s): sóng nhịp hồi máu mỗi 0.25s + hạt nano xanh ngọc quanh Classic & đồng minh.
				if t>=.2:
					var pulse_u := fposmod((t-.2)*4.,1.)
					paint = Color("7affea",fade*(1.-pulse_u)*.82)
					_surface_ring(p,r*pulse_u,.38,48)
				for i in 24:
					var u := fposmod(t*.55+i*.381966,1.)
					var q := o+x.rotated(p,i*2.39996)*r*sqrt((i+1.)/25.)+p*(u*7.2)
					paint = Color(e.tint,fade*sin(u*PI)*.88)
					line(q-x*.48,q+x*.48)
					line(q-y*.48,q+y*.48)
					line(q-p*.35,q+p*.65)
				if c and view.distance<=165.:
					var chord_sq := (r+.05)*(r+.05)
					var shown := 0
					for ally in sim.bodies.values():
						if shown>=28:
							break
						if ally.team!=c.team or ally.hp<=0 or ally.riding>=0 or not ally.complete() or ally.demolishing:
							continue
						if ally.up.distance_squared_to(p)*S.R*S.R>chord_sq or sim.Rules.dist(ally.up,p)>r+.001:
							continue
						var ac: Vector3 = ally.center()
						if not view.camera.is_position_in_frustum(ac):
							continue
						shown += 1
						var au: Vector3 = ally.up
						var ax := S.tangent(au,Vector3.RIGHT)
						var ay: Vector3 = au.cross(ax)
						var base_pt: Vector3 = sim.terrain.surface(au,.35)
						var h_span := 7.2 if ally.titan else maxf(2.2,ally.radius*1.45)
						for m in (5 if ally.titan else 3):
							var mu := fposmod(t*.75+ally.id*.17+m*.333,1.)
							var ang: float = ally.id*1.3+m*TAU/3.+t*1.4
							var rad_m: float = (ally.radius*.78+.35)
							var mote: Vector3 = base_pt+(ax*cos(ang)+ay*sin(ang))*rad_m+au*(mu*h_span)
							paint = Color("66ffda",fade*sin(mu*PI)*.92)
							line(mote-ax*.34,mote+ax*.34)
							line(mote-au*.28,mote+au*.52)
			"mark":
				# Các nét khắc xoay theo mặt phẳng tiếp tuyến dưới mục tiêu.
				for j in 12:
					var spoke := x.rotated(p,j*TAU/12.)
					var crossbar := spoke.cross(p)
					var foot := o+spoke*r*.82
					paint = Color(Color("315ae4") if j%2 else Color.CYAN,fade*rise)
					line(foot-spoke*.45,foot+spoke*.45)
					line(foot-crossbar*.28,foot+crossbar*.28)
					if j%2:
						line(foot+spoke*.45,foot+crossbar*.28)
				paint = Color(Color.CYAN,fade*rise)
				var q: Vector3 = o+p*(target.radius*2.+4. if target else 6.)
				var axis: Basis = view.camera.global_basis
				ring(q+axis.y*.7,axis.x*.7,axis.y*.7)
				line(q,q-axis.y*2.)
				line(q-axis.x,q+axis.x)
			"storm":
				if t<.35:
					var back := S.frame(c.up,c.forward)
					for side in [-1.,1.]:
						var coil: Vector3 = c.center()-back.z*1.5+back.x*side*1.65
						for j in 4:
							ring(coil+c.up*j*.42,back.x*.52,back.z*.52)
						arc(coil,coil+c.up*4.,.28)
					ring(o,x*r*(1.-rise),y*r*(1.-rise))
				elif t<1.02:
					var wave := r*smoothstep(.35,.93,t)
					ring(o,x*wave,y*wave)
					paint.a *= 1.-smoothstep(.48,1.02,t)
					for j in 14:
						var branch := x.rotated(p,j*TAU/14.)
						paint = Color(Color("247afe") if j%2 else Color("92ffff"),paint.a)
						arc(o,o+branch*wave,1.5)
						arc(o+branch*1.25,o+p*86.,2.)
						line(o+branch*.36,o+branch*.36+p*84.)
			"vault":
				if t<.95:
					paint.a *= 1.-smoothstep(.32,.95,t)
					for j in 7:
						paint = Color(Color.GOLD if j%2 else Color.CYAN,paint.a)
						var side := p.cross(e.origin).normalized()*(j-3)*.28
						line(start+side,start.lerp(o+p*3.,smoothstep(0.,.32,t))+side)
			"lock":
				for id in c.locks.values():
					var victim = sim.bodies.get(id)
					if victim:
						var aim: Vector3 = victim.center()
						var axis: Basis = view.camera.global_basis
						ring(aim,axis.x*3.,axis.y*3.)
						paint = Color(Color.CYAN,fade)
						line(aim-axis.x*4.,aim+axis.x*4.)
						line(aim-axis.y*4.,aim+axis.y*4.)
			"ankh":
				ring(o+y*r*.24,x*r*.18,y*r*.24)
				line(o,o-y*r*.56)
				line(o-x*r*.34,o+x*r*.34)
				if t<.7:
					for j in 6:
						line(o+x*(j-3)*.22,o+p*60.)
			"olympus":
				# Nhịp 1 (0.0 -> 0.5s): vòng cảnh báo điện từ thu tụ tại điểm giáng sét.
				if t < .5:
					var u := clampf(t/.5,0.,1.)
					paint = Color("86faff",fade*(.45+.55*u))
					_surface_ring(p,e.r*(1.-u*.82),.52,48)
					ring(o+p*(1.2+16.*(1.-u)),x*3.5*(1.-u*.5),y*3.5*(1.-u*.5))
				# Nhịp 2 (0.5 -> 1.25s): cột sét plasma lõi trắng - viền cyan + sóng xung kích EMP.
				elif t < 1.25:
					var imp := clampf((t-.5)/.75,0.,1.)
					var bolt_alpha := (1.-smoothstep(.58,1.2,t))*fade
					var wave: float = e.r*smoothstep(.5,1.08,t)
					paint = Color("52faff",bolt_alpha)
					_surface_ring(p,wave,.55,56)
					paint = Color(1.,1.,1.,bolt_alpha)
					for j in 6:
						var off := x.rotated(p,j*TAU/6.)*.45
						line(o+off,o+off+p*96.)
					paint = Color("46eeff",bolt_alpha*.95)
					for j in 10:
						var branch := x.rotated(p,j*TAU/10.)
						arc(o+branch*1.4,o+branch*2.2+p*92.,1.9)
						arc(o,o+branch*wave*.85,1.2)
				# Nhịp 3 (1.25 -> 4.5s): sóng nhiễu EMP mờ dần quanh vùng mục tiêu.
				else:
					var pulse_u := fposmod(t*1.6,1.)
					paint = Color("52faff",fade*(1.-pulse_u)*.38)
					_surface_ring(p,e.r*pulse_u,.42,40)
			"chain":
				var a_pt: Vector3 = sim.terrain.surface(e.origin,3.2)
				var b_pt: Vector3 = sim.terrain.surface(p,2.6)
				paint = Color(1.,1.,1.,fade)
				arc(a_pt,b_pt,.55)
				paint = Color(e.tint,fade*.9)
				arc(a_pt,b_pt,1.35)
			"exec":
				# Chớp sáng kết liễu x2 dưới 30% HP của Song Kích Hades.
				var ex_u := clampf(t/maxf(.1,e.life),0.,1.)
				var ex_c: Vector3 = o+p*2.6
				var ex_r: float = e.r*(.55+.65*ex_u)
				paint = Color(1.,1.,1.,fade)
				line(ex_c-x*ex_r-p*1.6,ex_c+x*ex_r+p*2.2)
				line(ex_c-y*ex_r-p*1.6,ex_c+y*ex_r+p*2.2)
				line(o,o+p*(9.5*(1.-ex_u*.35)))
				paint = Color("7ef9ff",fade*.95)
				_surface_ring(p,ex_r,.55,36)
				paint = Color("9b6bff",fade*.85)
				ring(ex_c,x*(ex_r*.72),p*(ex_r*.72))
			"rail":
				if t<1.2:
					line(o-x*12,o+x*12)
					line(o-y*12,o+y*12)
				else:
					for j in 16:
						line(o+x*(j-8)*.15,o+p*95.)
			"bolt","drop":
				if t<.48:
					for j in 6:
						arc(o+x*(j-3),o+p*62.,.25 if code=="drop" else 2.)
			"aegis":
				var charge := clampf(sim.powers.absorbed_damage/maxf(1.0,sim.powers.shield_max),0.0,1.0)
				var back := S.frame(p,c.forward) if c else f
				var bolt_w := 0.25 + charge*0.85
				var strands := 2 + int(charge*4.0)
				paint = Color(Color("69eeff").lerp(Color.WHITE,charge*.55),fade*(0.65+charge*0.35))
				ring(o+p*4.0,x*(5.0+charge*1.4),p*(5.0+charge*1.4))
				ring(o+p*4.0,y*(5.0+charge*1.4),p*(5.0+charge*1.4))
				# 2 cuộn Tesla sau lưng Zeus tóe tia sét tăng dần theo lượng sát thương hấp thụ.
				for side in [-1.,1.]:
					var coil: Vector3 = o+p*5.6-back.z*1.15+back.x*side*1.35
					ring(coil,back.x*(.55+charge*.4),back.z*(.55+charge*.4))
					for k in strands:
						var ang := k*TAU/strands + clock*(5.+charge*8.)
						var tip := coil + p*(1.6+charge*2.8) + (back.x*cos(ang)+back.z*sin(ang))*(1.2+charge*2.0)
						arc(coil,tip,bolt_w)
			"emp":
				var wave: float = e.r*smoothstep(0.,.45,t)
				var pulse_alpha := fade*(1.-smoothstep(.35,.9,t))
				paint = Color(1.,1.,1.,pulse_alpha)
				_surface_ring(p,wave,.65,64)
				paint = Color("69eeff",pulse_alpha*.85)
				_surface_ring(p,wave*.78,.52,48)
				for j in 12:
					var spoke := x.rotated(p,j*TAU/12.)
					arc(o+p*4.,o+spoke*wave*.92+p*1.2,1.1)
			"salvo":
				ring(o+p*3,x*5,p*5)
				ring(o+p*3,y*5,p*5)
			"rocket","soul","tide":
				if t<=e.delay:
					for j in (6 if code=="tide" else 1):
						var a := clampf(t/e.delay-j*.025,0.,1.)
						var source: Vector3 = start
						if code=="tide" or code=="rocket":
							source = e.anchors.get("AirMuzzleL" if (j+int(e.r))%2 else "AirMuzzleR",start)
						var q := source
						for h in 9:
							var u := maxf(0.,a-(8-h)*.02)
							var n: Vector3 = source.normalized().slerp(p,u)
							var v := n*(lerpf(source.length(),o.length(),u)+sin(u*PI)*(6.+start.distance_to(o)*.18))
							if code=="tide":
								v += x*(j-2.5)*1.5*u
							if code=="soul":
								v += x*sin(u*TAU)*2.
							if h>0:
								line(q,v)
								if code=="rocket":
									paint = Color(1.,.55,.2,h/9.*fade)
									line(q+x*.12,v+x*.12)
							q = v
			"surge","mist","siphon":
				if code=="surge" and t<1.2:
					for key in ["TurbineRotorL","TurbineRotorR"]:
						var port: Vector3 = e.anchors.get(key,start)
						ring(port,x*1.2,p*1.2)
						arc(port,port+y*2.,.25)
				for j in 4:
					var s := f.rotated(p,j*PI*.5)
					var q := o
					for h in range(1,25):
						var v := o+(s.x*cos(h*.25)+s.z*sin(h*.25))*r*h/24.+p*(1.+sin(h*.3+t*3))
						line(q,v)
						q = v
	secondary.draw(self,c,speed)
	if view.distance<=130.:
		var budget := 40
		for b in sim.bodies.values():
			if b.stunned>clock or b.rally>clock or b.emp_until>clock or b.rooted>clock or b.shredded>clock or b.pierced>clock or b.wounded_until>clock or b.missile_wound_until>clock:
				if not view.camera.is_position_in_frustum(b.center()):
					continue
				if budget<=0:
					break
				budget -= 1
				var bc: Vector3 = b.center()
				var bu: Vector3 = b.up
				var bx := S.tangent(bu,Vector3.RIGHT)
				var by := bu.cross(bx)
				if b.emp_until>clock:
					var rem := clampf(b.emp_until-clock,0.,1.)
					var flicker := 0.55 + 0.45*sin(clock*32. + b.id*1.7)
					paint = Color("76f7ff",rem*flicker)
					arc(bc-bu*.6,bc+bu*(2.8 if b.structure else 2.0),.52)
				if b.stunned>clock or b.rally>clock:
					paint = Color.CYAN if b.stunned>clock else Color.GOLD
					arc(bc,bc+bu*3.,.46)
				if b.rooted>clock:
					var rr: float = b.radius+.55
					var r_rem := clampf(b.rooted-clock,0.,1.)
					paint = Color("32cfff",.78*r_rem)
					var foot_o: Vector3 = sim.terrain.surface(bu,.45)
					ring(foot_o,bx*rr,by*rr)
				if b.pierced>clock or b.shredded>clock:
					var ar_rem := clampf(maxf(b.pierced,b.shredded)-clock,0.,1.)
					var ar_col := Color("ffbc44",.68*ar_rem) if b.pierced>clock else Color("58efff",.62*ar_rem)
					paint = ar_col
					var ar_r: float = b.radius+.45
					var ar_o: Vector3 = sim.terrain.surface(bu,1.1)
					for seg in 4:
						var a0 := seg*PI*.5+clock*2.2
						var a1 := a0+.92
						line(ar_o+(bx*cos(a0)+by*sin(a0))*ar_r,ar_o+(bx*cos(a1)+by*sin(a1))*ar_r)
				var wound_until := maxf(b.wounded_until,b.missile_wound_until)
				if wound_until>clock:
					var w_rem := clampf(wound_until-clock,0.,1.)
					paint = Color("b19aff",.68*w_rem)
					line(bc+bu*1.8-bx*.7,bc+bu*2.6+bx*.7)
					line(bc+bu*1.8+bx*.7,bc+bu*2.6-bx*.7)
	# Một đoạn suy biến giữ mesh hợp lệ ở khung cuối.
	line(Vector3.ZERO,Vector3.ZERO)
	lines.surface_end()
	if _tri_n >= 3:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = _tri_verts.slice(0,_tri_n)
		arrays[Mesh.ARRAY_COLOR] = _tri_cols.slice(0,_tri_n)
		tri_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		tri_mesh.surface_set_material(0,ink)
