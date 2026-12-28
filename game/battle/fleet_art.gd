extends RefCounted
## Hoạt ảnh được lấy mẫu theo đồng hồ trận đấu. Chuyển LOD không khởi động
## lại quá trình lặn, phóng tên lửa hay mở cửa đổ bộ.
const R = preload("res://battle/rules.gd")
const Ops = preload("res://battle/fleet_ops.gd")
const Platform = preload("res://battle/platform.gd")
const S = preload("res://scripts/simulation.gd")
const Geo = preload("res://scripts/geometry.gd")

var root: Node3D
var scenes: Dictionary
var model: Node3D
var player: AnimationPlayer
var nodes := {}
var particles := {}
var cargo := {}
var rest := {}
var lod := -1
const Anim = preload("res://scripts/action_anim.gd")
const Production = preload("res://battle/production_anim.gd")
var motion: Anim
var production: Production
var defaults := {}
var stopped := {}
var thrust: Array[Node3D] = []
var roll := 0.
var gear := 0.
var landing_height := 0.
var next_check := 0.
var at_base := false
var last_forward := Vector3.ZERO
var submerged := false
var hulls: Array[MeshInstance3D] = []
var crash_start := Vector3.ZERO

func _instance(kind: int,level: int,team: int) -> Node3D:
	var slug: String = R.spec(kind).id
	var key := Vector2i(kind,level)
	if not scenes.has(key):
		scenes[key] = load("res://assets/robots/%s/%s_lod%d.glb" % [slug,slug,level])
	var scene: PackedScene = scenes[key]
	var unit: Node3D = scene.instantiate()
	if team:
		var paint: StandardMaterial3D
		for mesh: MeshInstance3D in unit.find_children("*","MeshInstance3D",true,false):
			for i in mesh.mesh.get_surface_count():
				var material := mesh.mesh.surface_get_material(i)
				if material and material.resource_name=="BS_Team":
					if not paint:
						paint = material.duplicate()
						paint.albedo_color = Color(R.COLORS[team])
					mesh.set_surface_override_material(i,paint)
	return unit

func _load(b,level: int) -> void:
	if model:
		quiet()
		model.visible = false
		model.queue_free()
	nodes.clear()
	cargo.clear()
	rest.clear()
	hulls.clear()
	particles.clear()
	defaults.clear()
	stopped.clear()
	thrust.clear()
	submerged = false
	lod = level
	model = _instance(b.kind,lod,b.team)
	player = Anim.prepare(model)
	motion = Anim.new(player)
	if b.kind==R.CARRIER:
		production = Production.new(model,motion)
	root.add_child(model)
	for part: Node3D in model.find_children("*","Node3D",true,false):
		nodes[String(part.name)] = part
		var tag := String(part.name)
		if "Flash" in tag:
			part.visible = false
		if ("Plume" in tag and not tag.begins_with("Fwd") and tag!="LaunchPlume") or tag.begins_with("HydroWake"):
			thrust.append(part)
		if tag.begins_with("PropSpin") or tag.begins_with("CargoCrane") or tag.begins_with("LoaderArm"):
			stopped[part] = part.transform
		if tag.begins_with("Fwd") or tag.begins_with("HangarDoor") or tag=="BowRamp":
			defaults[part] = part.transform
		if b.kind==R.SUB and part is MeshInstance3D:
			hulls.append(part)
		if String(part.name).begins_with("AftMissile"):
			rest[String(part.name)] = part.position.y
	if nodes.has("WaterlineMark"):
		model.position.y -= _local("WaterlineMark").y
	if lod<2:
		for tag: String in nodes:
			if not tag.begins_with("Exhaust"):
				continue
			var sea: bool = b.layer==R.WATER
			var jet := 13. if b.kind==R.SUPERSONIC else 6.
			var axis := Vector3.DOWN if b.kind==R.GUNSHIP_DRONE else Vector3.FORWARD
			_emit(tag,Color("b2faff95") if sea else Color("53edffbc"),axis,jet,.25 if sea or b.kind==R.HEAVY_FIGHTER else .105)
		if b.kind==R.CARRIER:
			production.attach_welder(model,Color("ffcf60"))
		elif b.kind==R.SUB:
			_emit("RadarSignature",Color("b6ffffad"),Vector3.UP,4.,.12)

func _local(tag: String) -> Vector3:
	return root.to_local(nodes[tag].global_position) if nodes.has(tag) else Vector3.ZERO

func point(tag: String,fallback: Vector3) -> Vector3:
	return nodes[tag].global_position if nodes.has(tag) else fallback

func _emit(tag: String,color: Color,axis: Vector3,velocity: float,size: float) -> void:
	if not nodes.has(tag):
		return
	var fx := CPUParticles3D.new()
	fx.emitting = false
	fx.amount = 12
	fx.lifetime = .45
	fx.direction = axis
	fx.spread = 7. if axis==Vector3.FORWARD else 23.
	fx.gravity = Vector3.ZERO
	fx.initial_velocity_min = velocity*.65
	fx.initial_velocity_max = velocity
	fx.scale_amount_min = .5
	fx.scale_amount_max = 1.2
	var mesh := SphereMesh.new()
	mesh.radial_segments = 5
	mesh.rings = 3
	mesh.radius = size
	mesh.height = size*2.
	mesh.material = Geo.paint(color,true)
	fx.mesh = mesh
	fx.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	nodes[tag].add_child(fx)
	particles[tag] = fx

func quiet() -> void:
	if production:
		production.quiet()
	for fx in particles.values():
		fx.emitting = false

# Tách các GLB gộp nhiều nòng vào cùng một clip, bỏ các track thân/động cơ.
func _weapon_track(tag: String,bank: String) -> bool:
	if bank=="radar":
		return tag.begins_with("Radar") or tag=="TopRadar"
	if bank.begins_with("GunMuzzle"):
		return tag=="GunSlide"+bank.trim_prefix("GunMuzzle").left(-1)
	if bank.begins_with("AAMuzzle"):
		return tag.begins_with("AAMissile") if bank.ends_with("Mid") else tag in ["AAGunSlide"+bank.right(1),"AAPitch"+bank.right(1)]
	if bank.begins_with("Dorsal"):
		return tag=="DorsalGunSlide"+bank.right(1)
	if bank.begins_with("Multi"):
		return tag.begins_with("VLS")
	if bank.begins_with("Sea"):
		return tag.begins_with("TorpedoSlide")
	if bank.begins_with("HeavyBomb"):
		return tag.begins_with("InnerBomb")
	if bank.begins_with("MidPod") or bank.begins_with("OuterPod"):
		return tag.begins_with("Mid" if bank.begins_with("MidPod") else "OuterPod")
	if bank.begins_with("MidMissile") or bank.begins_with("TipMissile"):
		return "Missile" in tag
	return tag!="Airframe" and tag!="AfterburnerPlumes" and tag!="VectorPlumes" and not tag.begins_with("Tilt") and not tag.begins_with("Rotor") and not tag.begins_with("VTOL") and not tag.begins_with("Canard")

func _landing(sim,b,p: Platform,now: float,dt: float) -> bool:
	if b.kind not in [R.FIGHTER,R.HEAVY_FIGHTER,R.MISSILE_JET,R.SUPERSONIC]:
		return false
	var idle: bool = p.landing_order and not b.walking() and b.locks.is_empty() and now-p.shot_time>1.
	if idle and now>=next_check:
		next_check = now+.5
		at_base = false
		for id in sim.sides[b.team].buildings:
			var base = sim.bodies[id]
			if base.kind==R.AIRBASE and base.complete() and not base.demolishing and R.dist(base.up,b.up)<=9.:
				at_base = true
				break
	elif not idle:
		at_base = false
		next_check = 0.
	var parked: bool = idle and (p.deck_until>=now or at_base)
	if parked:
		landing_height = p.deck_height if p.deck_until>=now else 1.1
	gear = move_toward(gear,1. if parked else 0.,dt/1.5)
	if gear<=0.:
		return false
	model.position.y = (landing_height-R.HEIGHT[b.kind])*smoothstep(0.,1.,gear)
	motion.sample("deploy" if parked else "fold",gear if parked else 1.-gear,true)
	return true

func _pose(b,p: Platform,now: float,dt: float,speed: float) -> void:
	var since := now-p.toggle_time
	for part: Node3D in defaults:
		part.transform = defaults[part]
	if b.kind==R.CARRIER:
		production.sync(b,now,true,dt,speed)
	elif p.slot>=0:
		motion.sample("launch_%d" % (p.slot+1),now-p.launch_time,false,p.launch_time)
	elif p.ramp in [Ops.OPENING,Ops.CLOSING]:
		motion.sample("deploy" if p.ramp==Ops.OPENING else "fold",1.+(now-p.ramp_time)/Ops.RAMP_TIME,true)
	elif p.ramp==Ops.TRANSFER:
		if p.passenger_id>=0 and player.has_animation("load_loop"):
			motion.sample("load_loop",p.crossing,true)
		else:
			motion.sample("deploy",1.,true)
	elif b.kind==R.SUB and since<1.5:
		motion.sample("deploy" if p.dive else "fold",since/1.5,true,p.toggle_time)
	elif p.dive:
		motion.cycle("submerged_loop",dt,b.pace())
	elif p.fabricating and speed>0.:
		motion.sample("produce_loop",p.production)
	else:
		motion.cycle("move_loop" if b.walking() else "idle_loop",dt,b.pace())
	if b.kind==R.CRUISER:
		# Radar và kho đạn độc lập. Không đánh mất tiến độ mở nắp khi bật radar.
		if since<1.5 or p.radar:
			var action := ("deploy" if p.radar else "fold") if since<1.5 else "radar_loop"
			motion.overlay(action,"radar",since if since<1.5 else since-1.5,_weapon_track)
		if nodes.has("RadarPulseRing"):
			nodes.RadarPulseRing.visible = p.radar
	for part: Node3D in stopped:
		var name := String(part.name)
		if (name.begins_with("PropSpin") and not b.walking()) or (name.begins_with("Cargo") and p.ramp not in [Ops.OPENING,Ops.CLOSING] and p.passenger_id<0) or (name.begins_with("Loader") and not p.fabricating and p.slot<0):
			part.transform = stopped[part]

func _guns(sim,p: Platform,dt: float) -> void:
	for bank in p.banks:
		if bank.pivot.is_empty() or not nodes.has(bank.pivot):
			continue
		var target = sim.bodies.get(bank.aim)
		if not target or target.hidden:
			continue
		var joint: Node3D = nodes[bank.pivot]
		var dir: Vector3 = joint.get_parent().to_local(target.center())-joint.position
		joint.rotation.y = lerp_angle(joint.rotation.y,atan2(dir.x,dir.z),minf(dt*14.,1.))
		if bank.pivot.begins_with("Turret"):
			var elevation: Node3D = nodes.get("GunPitch"+bank.pivot.trim_prefix("Turret"))
			if elevation:
				elevation.rotation.x = deg_to_rad(-48.) if target.layer==R.AIR else 0.

func _magazine(p: Platform,now: float,running:=true) -> void:
	if p.reload_slot>=0:
		motion.state = Anim.RELOADING
	for i in 4:
		var aft := "AftMissile%d" % (i+1)
		if nodes.has(aft):
			nodes[aft].visible = p.reserve>i
			# produce_loop điều khiển tay máy nhưng có cả track hạ bốn quả đã cất.
			# Chỉ cho phép hạ quả cuối khi thực sự chuyển đạn sang ống phóng.
			if p.reload_slot>=0 and i==p.reserve-1:
				var t := smoothstep(0.,Platform.RELOAD_TIME,now-p.reload_time)
				nodes[aft].position.y = rest[aft]-1.82*t
			else:
				nodes[aft].position.y = rest[aft]
		var front := "FwdMissile%d" % (i+1)
		var firing := p.slot==i and not p.launched
		if nodes.has(front):
			nodes[front].visible = firing or p.slots[i]
		var ignition := firing and running and now-p.launch_time>=.5
		var plume := "FwdPlume%d" % (i+1)
		if nodes.has(plume):
			nodes[plume].visible = ignition
		var tag := "FwdLaunchOrigin%d" % (i+1)
		if ignition and not particles.has(tag):
			_emit(tag,Color("efefefac"),Vector3.UP,5.,.28)
		if particles.has(tag):
			particles[tag].emitting = ignition

func _deck(sim,b,p: Platform) -> void:
	var visible_ids: Array = b.cargo.slice(0,8)
	if p.passenger_id>=0 and not visible_ids.has(p.passenger_id):
		visible_ids.append(p.passenger_id)
	for uid in cargo.keys():
		if uid not in visible_ids:
			cargo[uid].queue_free()
			cargo.erase(uid)
	for i in visible_ids.size():
		var uid: int = visible_ids[i]
		var unit = sim.bodies.get(uid)
		if not unit:
			continue
		if not cargo.has(uid):
			var proxy := _instance(unit.kind,2,unit.team)
			proxy.scale = Vector3.ONE*minf(.95,1.2/unit.radius)
			Anim.prepare(proxy)
			model.add_child(proxy)
			cargo[uid] = proxy
		var passenger: Node3D = cargo[uid]
		if uid==p.passenger_id:
			var t := p.crossing if p.unloading else 1.-p.crossing
			var a := _local("LoadBay")
			var m := _local("RampExit")
			var z := _local("BeachRally")
			var stage := a.lerp(m,t*1.5) if t<2./3. else m.lerp(z,t*3.-2.)
			passenger.position = model.to_local(root.to_global(stage))
			passenger.rotation.y = 0. if p.unloading else PI
		else:
			passenger.position = model.to_local(point("CargoSlot%d" % (i+1),root.global_position))
			passenger.rotation.y = 0.

func update(sim,b,level: int,dt: float,now: float,speed: float) -> void:
	if level!=lod:
		_load(b,level)
	var p: Platform = b.platform
	motion.clear_layers()
	if b.layer==R.AIR and last_forward!=Vector3.ZERO:
		var delta := last_forward.signed_angle_to(b.forward,b.up)
		roll = lerpf(roll,clampf(-delta/maxf(.001,dt)*.13,-.59,.59),minf(1.,dt*5.))
		model.rotation.z = roll
	last_forward = b.forward
	if not _landing(sim,b,p,now,dt):
		if b.layer==R.AIR:
			model.position.y = 0.
		_pose(b,p,now,dt,speed)
	if b.kind==R.FIGHTER:
		var dive := now-p.bomb_time<.48
		model.rotation.x = lerpf(model.rotation.x,.30 if dive else 0.,minf(1.,dt*6.))
	_guns(sim,p,dt)
	for w in p.banks:
		if not w.fired_clip.is_empty() and now-w.fired_at<2.:
			motion.overlay(w.fired_clip,w.ports[0],now-w.fired_at,_weapon_track)
	for plume in thrust:
		plume.visible = b.walking() and gear==0.
	for tag: String in particles:
		particles[tag].speed_scale = speed
		if tag.begins_with("Exhaust"):
			particles[tag].emitting = speed>0. and b.walking() and not p.dive and gear==0.
		elif tag=="RadarSignature":
			particles[tag].emitting = speed>0. and now-p.toggle_time<1.5
	if b.kind==R.CRUISER:
		_magazine(p,now,speed>0.)
	elif b.kind==R.FERRY:
		_deck(sim,b,p)
	elif b.kind==R.SUB and submerged!=p.dive:
		submerged = p.dive
		var tint := Geo.paint(Color("39dbff63") if not b.team else Color("ff745893"),true)
		tint.no_depth_test = true
		for mesh in hulls:
			mesh.material_override = tint if submerged else null

func fall(age: float,impact: Vector3) -> void:
	if not model:
		return
	if crash_start.is_zero_approx():
		crash_start = root.global_position
		quiet()
		motion.clear_layers()
		for plume in thrust:
			plume.visible = false
	motion.sample("death_crash",age/Platform.CRASH_TIME,true)
	var center := point("CoreBlastOrigin",root.global_position)-root.global_position
	root.global_position = crash_start.lerp(impact-center,pow(clampf(age/Platform.CRASH_TIME,0.,1.),2.))
	if not particles.has("CoreBlastOrigin"):
		_emit("CoreBlastOrigin",Color("4e586db0"),Vector3.UP,4.,.48)
		if particles.has("CoreBlastOrigin"):
			particles.CoreBlastOrigin.emitting = true
