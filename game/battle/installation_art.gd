extends RefCounted
const ModelLibrary = preload("res://scripts/model_library.gd")
const I = preload("res://battle/installation.gd")
const R = preload("res://battle/rules.gd")
const Anim = preload("res://scripts/action_anim.gd")
const CYAN := Color("48faff")
const Production = preload("res://battle/production_anim.gd")
var emitters: Array[GPUParticles3D] = []
var detailed := false
var root: Node3D
var parts := {}
var rest := {}
var anim: Anim
var lines := ImmediateMesh.new()
var ink := StandardMaterial3D.new()
var lamp: OmniLight3D
var dome: MeshInstance3D
var gauge := StandardMaterial3D.new()
var last := -1
var last_hit := -100.
var fill := -1.
var rng := RandomNumberGenerator.new()
var bursts := {}

static func available(kind: int) -> bool:
	if not I.TYPES.has(kind):
		return false
	for level in 3:
		if not ResourceLoader.exists(I.path(kind,level)):
			return false
	return true

func _init(parent: Node3D,kind: int,team: int,lod: int,assets: ModelLibrary=ModelLibrary.new()) -> void:
	root = assets.scene(I.path(kind,lod)).instantiate()
	var ap := Anim.prepare(root)
	# Với mẫu không có idle_loop, clip rỗng giữ tư thế gốc.
	if not ap.has_animation("idle_loop"):
		var lib := ap.get_animation_library(&"").duplicate(false) as AnimationLibrary
		ap.remove_animation_library(&"")
		var idle := Animation.new()
		idle.loop_mode = Animation.LOOP_LINEAR
		lib.add_animation("idle_loop",idle)
		ap.add_animation_library(&"",lib)
	for key in ap.get_animation_list():
		if key=="move_loop":
			ap.get_animation(key).loop_mode = Animation.LOOP_NONE
	anim = Anim.new(ap)
	parent.add_child(root)
	gauge.emission_enabled = true
	gauge.albedo_color = CYAN
	gauge.emission = CYAN
	var paint: StandardMaterial3D
	for part: Node3D in root.find_children("*","Node3D",true,false):
		var tag := String(part.name)
		parts[tag] = part
		rest[part] = part.transform
		if tag.begins_with("LevelBar") and part is MeshInstance3D:
			part.material_override = gauge
		if part is MeshInstance3D and team==1:
			for i in part.mesh.get_surface_count():
				var mat: Material = part.mesh.surface_get_material(i)
				if mat and mat.resource_name=="BS_Team":
					if not paint:
						paint = mat.duplicate()
						paint.albedo_color = Color(R.COLORS[1])
					part.set_surface_override_material(i,paint)
		if "Flash" in tag or "Wave" in tag or "ArmBeam" in tag or "Fill" in tag or "Arc" in tag or "Bar" in tag or "CrateTier" in tag or tag in ["OverflowAlert","IntakeOreBlock","SmokeZ","SmokeY"]:
			part.visible = tag.begins_with("PlasmaFlashPoint")
	# Tỉ lệ chung cho cả ba LOD và hình xem trước. Giữ nguyên bán kính xây dựng.
	if kind==R.MINE or kind==R.POWER:
		root.scale = Vector3.ONE*R.RADIUS[kind]/(3.6 if kind==R.MINE else 2.82)
		show_part("BoreSwirl",false)
		show_part("ConveyorOre",false)
		detailed = lod<2
		if detailed and kind==R.MINE:
			emitters.append(Production.emitter(parts.BoreImpactPoint,Color("52faff"),.044))
			emitters.append(Production.emitter(parts.BoreImpactPoint,Color("bd8e58"),.068))
		elif detailed:
			for vent in [parts.ExhaustVent1,parts.ExhaustVent2]:
				emitters.append(Production.emitter(vent,Color("bcffff28"),.11,true))
		for fx in emitters:
			fx.visible = false
	var rays := MeshInstance3D.new()
	rays.mesh = lines
	rays.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(rays)
	ink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ink.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	ink.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ink.albedo_color = CYAN*1.6
	lamp = OmniLight3D.new()
	lamp.visible = false
	lamp.omni_range = 5.
	root.add_child(lamp)
	if kind==R.SHIELD:
		dome = MeshInstance3D.new()
		var sphere := SphereMesh.new()
		sphere.height = 2.*R.SHIELD_RANGE
		sphere.radius = R.SHIELD_RANGE
		dome.mesh = sphere
		dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		dome.visible = false
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://battle/territory.gdshader")
		dome.material_override = mat
		root.add_child(dome)
		dome.position = local("DomeCenter")

func local(tag: String) -> Vector3:
	return root.to_local(parts[tag].global_position) if parts.has(tag) else Vector3.ZERO

func show_part(tag: String,on: bool) -> void:
	if parts.has(tag):
		parts[tag].visible = on

func light(tag: String,color: Color,power: float) -> void:
	lamp.visible = power>0.
	lamp.position = local(tag)
	lamp.light_color = color
	lamp.light_energy = power

func spark(tag: String,smoke:=false) -> void:
	if not parts.has(tag):
		return
	if not bursts.has(tag):
		var fx := GPUParticles3D.new()
		fx.emitting = false
		fx.amount = 24
		fx.lifetime = .65 if smoke else .18
		fx.one_shot = true
		fx.explosiveness = .91
		var p := ParticleProcessMaterial.new()
		p.direction = Vector3(0,1,1).normalized()
		p.spread = 27. if smoke else 65.
		p.initial_velocity_min = 1.
		p.initial_velocity_max = 4.
		p.gravity = Vector3(0,1,0)
		p.scale_min = .35
		p.scale_max = 1.4
		fx.process_material = p
		var mesh := SphereMesh.new()
		mesh.radius = .22 if smoke else .045
		mesh.height = mesh.radius*2.
		mesh.radial_segments = 6
		mesh.rings = 3
		var mat := ink.duplicate() as StandardMaterial3D
		if smoke:
			mat.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
			mat.albedo_color = Color(.6,.64,.69,.42)
		mesh.material = mat
		fx.draw_pass_1 = mesh
		parts[tag].add_child(fx)
		bursts[tag] = fx
	bursts[tag].restart()

func shot(b,owner,victim,seconds: float) -> void:
	# Đặt hướng nòng trước khi lấy vị trí phát đạn đầu tiên.
	aim(victim.center(),b.kind,1.)
	var ports: Array = b.installation.ports
	if b.kind==R.MORTAR:
		ports = ["GroundMuzzle"]
		spark("MuzzleSmokePoint",true)
	elif b.kind==R.ARTILLERY:
		ports = ["GroundMuzzleL","GroundMuzzleR"]
		spark("PlasmaFlashPointL")
		spark("PlasmaFlashPointR")
	for tag in ports:
		var start: Vector3 = parts[tag].global_position if parts.has(tag) else b.center()
		var rocket: bool = tag.begins_with("Missile")
		var mortar: bool = b.kind==R.MORTAR
		owner._tracer(start,victim,owner.amber if mortar or rocket else owner.rifle_cyan,.23 if mortar else .12,13. if mortar else (1.8 if rocket else .04),seconds)
		owner._flash(start,owner.rifle_gold if mortar else owner.rifle_cyan,.29,.08)
	owner.audio.cue("artillery" if b.kind==R.MORTAR else ("air" if b.kind==R.FLAK else "ground"))

func aim(target: Vector3,kind: int,dt: float) -> void:
	var prefix := "MainRadar" if kind==R.REPAIR else "Ground"
	if not parts.has(prefix+"Yaw"):
		return
	var yaw: Node3D = parts[prefix+"Yaw"]
	var pitch: Node3D = parts[prefix+"Pitch"]
	var dir: Vector3 = yaw.get_parent().to_local(target)-yaw.position
	var weight := 1.-exp(-dt*14.)
	yaw.rotation.y = lerp_angle(yaw.rotation.y,atan2(dir.x,dir.z),weight)
	dir = pitch.get_parent().to_local(target)-pitch.position
	var angle := -atan2(dir.y,Vector2(dir.x,dir.z).length())
	if kind==R.MORTAR:
		angle = deg_to_rad(45.-lerpf(79.,46.,clampf(dir.length()/66.,0.,1.)))
	elif kind==R.FLAK:
		angle = -clampf(-angle-deg_to_rad(22.),deg_to_rad(-8.),deg_to_rad(50.))
	elif kind==R.REPAIR:
		angle += deg_to_rad(34.)
	pitch.rotation.x = lerp_angle(pitch.rotation.x,angle,weight)

func bolt(a: Vector3,z: Vector3,amount: float) -> void:
	var prev := a
	for i in range(1,7):
		var p := a.lerp(z,i/6.)
		if i<6:
			p += Vector3(rng.randf_range(-amount,amount),0,rng.randf_range(-amount,amount))
		lines.surface_add_vertex(prev)
		lines.surface_add_vertex(p)
		prev = p

func energy(r: float,t: float,dt: float) -> void:
	var on := r>.005
	fill = r if fill<0. or not on else lerpf(fill,r,1.-exp(-12.*dt))
	for key in ["MainFillCore","AuxFillF","AuxFillL","AuxFillR"]:
		show_part(key,on)
		if parts.has(key):
			parts[key].scale.y = maxf(.001,fill)
	for i in 5:
		show_part("RearChargeBar%d"%(i+1),r>=(i+.5)*.2)
	for i in 4:
		show_part("MainArc%d"%(i+1),on and r>i*.25)
	for i in 3:
		show_part("AuxArc"+["F","L","R"][i],on and r>i*.3)
	if not on:
		lines.clear_surfaces()
		last = -1
		return
	light("MainArcCenter",CYAN,r*(1.1+.4*sin(t*110.)))
	var tick := int(t*(5.+18.*r))
	if last==tick:
		return
	last = tick
	lines.clear_surfaces()
	lines.surface_begin(Mesh.PRIMITIVE_LINES,ink)
	var bottom := local("MainArcBottom")
	var top := bottom.lerp(local("MainArcTop"),r)
	var mid := bottom.lerp(local("MainArcCenter"),r)
	for i in 1+int(4.*r):
		bolt(bottom,mid,.24*r)
		bolt(mid,top,.28*r)
		if i>0:
			bolt(mid,mid+Vector3(.38*cos(i*2.),.26,.38*sin(i*2.)),.12)
	for tag in ["F","L","R"]:
		var p := local("AuxArcOrigin"+tag)
		bolt(p-Vector3.UP*.4*r,p+Vector3.UP*.4*r,.11*r)
	lines.surface_end()
	if r>=.95 and tick%5==0:
		spark("OverchargeCorona")

func quiet() -> void:
	lamp.visible = false
	for fx in emitters:
		fx.emitting = false
		fx.visible = false
	if last>=0:
		lines.clear_surfaces()
		last = -1

func _producer(kind: int,s: I,age: float,speed: float) -> void:
	var key := "idle_loop"
	if s.phase!=I.DOWN and speed>0.:
		var transition := "deploy" if s.powered else "fold"
		var duration := anim.player.get_animation(transition).length
		if age<duration:
			key = transition
		elif s.powered:
			key = "mine_loop" if kind==R.MINE else "power_loop"
			age -= duration
	if key!=anim.clip:
		for part: Node3D in rest:
			part.transform = rest[part]
		if kind==R.MINE:
			show_part("ConveyorOre",key=="mine_loop")
			show_part("BoreSwirl",key=="mine_loop" or key=="deploy")
		else:
			for i in range(1,5):
				show_part("CoreArc%d"%i,key=="power_loop" or key=="deploy")
	anim.sample(key,age)
	if not detailed:
		return
	var impact := kind==R.MINE and key=="deploy" and age>=anim.player.get_animation("deploy").length*.8
	if not impact and key!="mine_loop" and key!="power_loop":
		quiet()
		return
	for fx in emitters:
		fx.visible = true
		fx.speed_scale = speed
		fx.emitting = true
	light("BoreImpactPoint" if kind==R.MINE else "CoreArcCenter",CYAN,.82+.2*sin(67.*age))
	var tick := int(age*16.)
	if kind==R.MINE or tick==last:
		return
	last = tick
	lines.clear_surfaces()
	lines.surface_begin(Mesh.PRIMITIVE_LINES,ink)
	var middle := local("CoreArcCenter")
	bolt(local("CoreArcBottom"),middle,.14)
	bolt(middle,local("CoreArcTop"),.14)
	if tick%21<2:
		bolt(local("TeslaCoil1Top"),local("TeslaCoil2Top"),.19)
	lines.surface_end()

func sync(sim,b,dt: float,speed:=1.) -> void:
	var s: I = b.installation
	if b.kind==R.MINE or b.kind==R.POWER:
		_producer(b.kind,s,sim.time-s.since,speed)
		return
	var base = sim.sides[b.team]
	var now: float = sim.time
	var age := now-s.since
	var elapsed := now-s.event
	var online: bool = b.complete() and not b.demolishing and b.stunned<=now
	var r := clampf(base.power/maxf(1.,base.power_cap),0.,1.) if online else 0.
	var key := "idle_loop"
	var at := now
	var target = sim.bodies.get(b.service_target if b.kind==R.REPAIR else b.locks.get("air" if b.kind==R.FLAK else "ground",s.focus))
	if online and target and (b.kind!=R.REPAIR or s.phase in [I.OPENING,I.UP]):
		aim(target.center(),b.kind,dt)
	if online:
		if b.kind==R.BATTERY and r>.005:
			key = "full_charge_loop" if r>=.85 else "charge_loop"
		if b.kind==R.DEPOT:
			key = "overflow_loop" if s.overflow else ("fill_loop" if s.receiving and base.metal>base.metal_cap*.005 else "idle_loop")
		if b.kind==R.SHIELD:
			match s.phase:
				I.CHARGE: key = "recharge_loop" if s.powered else "idle_loop"
				I.WARN: key = "warn_blink"
				I.ACTIVE: key = "shield_active_loop"
				I.OFF: key = "fold"
			at = age
		if b.kind in [R.REPAIR,R.FLAK]:
			at = age
			match s.phase:
				I.OPENING: key = "deploy"
				I.CLOSING: key = "fold"
				I.UP: key = "assist_loop" if b.kind==R.REPAIR else "combat_idle_loop"
		if not s.action.is_empty() and anim.player.has_animation(s.action) and elapsed<anim.player.get_animation(s.action).length and (b.kind!=R.FLAK or s.phase==I.UP):
			key = s.action
			at = elapsed
	if key!=anim.clip:
		for part: Node3D in rest:
			if not (String(part.name).ends_with("Yaw") or String(part.name).ends_with("Pitch")):
				part.transform = rest[part]
	anim.sample(key,at,false,s.event if key==s.action else -1.)
	lamp.visible = false
	match b.kind:
		R.BATTERY:
			energy(r,now,dt)
		R.DEPOT:
			r = clampf(base.metal/maxf(1.,base.metal_cap),0.,1.) if online else 0.
			var pulse := .5+.5*sin(now*TAU*2.5)
			var full := key=="overflow_loop"
			gauge.emission = Color("ff8a00").lerp(Color("ff2900"),pulse) if full else CYAN
			gauge.albedo_color = gauge.emission
			for i in 6:
				show_part("LevelBar%d"%(i+1),r>=(i+.15)/6.)
			for i in 4:
				show_part("CrateTier%d"%(i+1),r>.02 if i==0 else r>=i*.25)
			show_part("IntakeOreBlock",key=="fill_loop")
			show_part("OverflowAlert",full)
			if full:
				light("OverflowBeaconOrigin",Color.ORANGE,.4+pulse)
		R.REPAIR:
			lines.clear_surfaces()
			var assisting: bool = online and b.service_active and s.phase in [I.OPENING,I.UP] and sim._can_service(b,target)
			if assisting:
				lines.surface_begin(Mesh.PRIMITIVE_LINES,ink)
				bolt(local("AssistBeamOrigin"),root.to_local(target.center()),0.)
				lines.surface_end()
			for tag: String in parts:
				if "RadarWave" in tag or "ArmBeam" in tag:
					show_part(tag,assisting)
		R.SHIELD:
			shield(s,age,now,online)
		_:
			var firing := key.begins_with("fire_")
			for tag: String in parts:
				if ("Flash" in tag and not tag.begins_with("PlasmaFlashPoint")) or tag.begins_with("Smoke"):
					show_part(tag,firing and (b.kind!=R.FLAK or ("PlasmaMuzzle"+tag.right(2)) in s.ports))
			if firing and elapsed<.1:
				light("GroundMuzzleL" if b.kind==R.ARTILLERY else ("GroundMuzzle" if b.kind!=R.FLAK else s.ports[0]),CYAN,2.)

func shield(s: I,age: float,now: float,online: bool) -> void:
	var ratio := s.charge if online else 0.
	show_part("CoreFill",ratio>0.)
	parts.CoreFill.scale.y = maxf(.001,ratio)
	for i in 6:
		show_part("ChargeBar%d"%(i+1),ratio>i/6.)
	for i in 2:
		show_part("CoreArc%d"%(i+1),online and ((s.phase==I.CHARGE and s.powered) or s.phase==I.ACTIVE))
	lines.clear_surfaces()
	var warning := online and s.phase==I.WARN and fmod(age*6.,1.)<.55
	if warning:
		lines.surface_begin(Mesh.PRIMITIVE_LINES,ink)
	for i in range(1,5):
		show_part("EmitterFlashZ%d"%i,warning)
		show_part("EmitterFlashH%d"%i,warning)
		if warning:
			bolt(local("EmitterTipOrigin%d"%i),local("DomeApex"),0.)
	if warning:
		lines.surface_end()
		light("DomeApex",CYAN,3.)
	dome.visible = online and (s.phase==I.ACTIVE or (s.phase==I.OFF and age<.35))
	if dome.visible:
		var shader := dome.material_override as ShaderMaterial
		shader.set_shader_parameter("strength",1.-age/.35 if s.phase==I.OFF else 1.)
		shader.set_shader_parameter("age",now-s.impact)
		if s.impact!=last_hit and now-s.impact<.4:
			last_hit = s.impact
			var hit := dome.to_local(s.contact)
			shader.set_shader_parameter("strike",hit)
			if not parts.has("Impact"):
				parts.Impact = Node3D.new()
				dome.add_child(parts.Impact)
			parts.Impact.position = hit
			spark("Impact")
