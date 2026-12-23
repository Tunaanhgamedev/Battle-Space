extends "res://scripts/unit_art.gd"
const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
const Structures = preload("res://battle/structures.gd")
const Orbit = preload("res://scripts/orbit.gd")
var state: State
var world: Node3D
var view: Orbit
var models := {}
var art := Structures.new()
var deposits := {}
var ghost: Node3D
var footprint: MeshInstance3D
var exhaust := Geo.paint(Color("d0e1ed87"),true)
var foam := Geo.paint(Color("baffffee"),true)

func _init(match_state: State,root_node: Node3D,fx: Node3D,sound: Sound,orbit: Orbit) -> void:
	audio = sound
	world = root_node
	effects = fx
	state = match_state
	view = orbit
	for id in state.bodies:
		create(id,2 if state.bodies.size()>200 else 1)
	state.created.connect(create)
	state.removed.connect(remove)
	state.changed.connect(_swap)
	state.fired.connect(_shot)
	state.hit.connect(_hit)
	state.strike.connect(_strike)
	ghost = art.root(world)
	footprint = Geo.ring(ghost,ring,Vector3.UP*.23,1.,.026)
	ghost.visible = false

func _swap(id: int) -> void:
	remove(id)
	create(id)

func create(id: int,lod:=1) -> void:
	var b: State.Body = state.bodies[id]
	var model := {}
	var command := b.kind==R.COMMANDER
	if b.kind==R.DRONE or R.building(b.kind):
		var base := art.root(world)
		var marker := Geo.ring(base,ring,Vector3.UP*.14,b.radius+.35,.058)
		if b.kind==R.DRONE:
			var worker := art.fabber(base,b.team)
			var beam := Geo.cylinder(world,art.lights[b.team],Vector3.ZERO,.086,1.,6,.43)
			beam.visible = false
			model = {"node":base,"marker":marker,"worker":worker,"beam":beam}
		else:
			var pivot := art.root(base)
			var rotor := art.building(pivot,b.team,b.kind)
			if b.layer==R.WATER:
				art.offshore(pivot,b.team)
			model = {"node":base,"pivot":pivot,"rotor":rotor,"marker":marker}
	else:
		var spec: Dictionary = {"id":"titan" if b.titan else "commander","width":b.radius,"alt":0.,"weapons":b.guns} if command else R.spec(b.kind)
		model = make_robot(world,spec,0 if command else lod,(2.86 if b.titan else 2.06) if command else (.86 if b.kind<5 else 1.))
		model.lod = lod
		if b.team==1:
			model.visual.set_team_color(Color(R.COLORS[1]))
		if command and not b.titan:
			model.pad = art.root(model.node)
			art.foundation(model.pad,b.team,3.62)
			Geo.ring(model.pad,art.lights[b.team],Vector3.UP*.69,2.78,.046)
			model.visual.model.position.y = .64
		if b.layer==R.WATER:
			model.wake = art.root(model.node)
			for s in [-1,1]:
				var streak := Geo.box(model.wake,foam,Vector3(s*1.66,.084,-2.64),Vector3(.095,.042,4.25))
				streak.rotation.y = -.29*s
	var node: Node3D = model.node
	node.name = "%s_%d" % [R.NAMES[b.kind],id]
	node.transform = Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))
	models[id] = model

func remove(id: int) -> void:
	if models[id].has("beam"):
		models[id].beam.queue_free()
	models[id].node.queue_free()
	models.erase(id)

func _shot(id: int,channel: String,target: int,seconds: float) -> void:
	var b: State.Body = state.bodies[id]
	var victim: State.Body = state.bodies[target]
	if not models.has(id) or not models[id].node.visible or view.distance>260. or traces.size()>90 or not view.visible(b.center()):
		return
	fire_visual(models[id],2 if b.kind==R.LEVIATHAN else b.kind,channel,victim.center(),seconds,b.team==1,victim)

func _strike(start: Vector3,point: Vector3,team: int) -> void:
	var node := Geo.ball(effects,hot if team else amber,start,1.74)
	Geo.ball(node,light,Vector3.BACK*.52,1.25)
	traces.append({"node":node,"start":start,"end":point,"arc":175.,"time":0.,"span":6.,"follow":null,"strike":true})
	audio.cue("artillery")

func _hit(point: Vector3,dead: bool) -> void:
	if sparks.size()<100 and view.distance<300. and view.camera.is_position_in_frustum(point) and view.visible(point):
		_impact(point,dead)

func preview(kind: int,info: Dictionary) -> void:
	ghost.visible = kind>=0 and not info.is_empty() and not info.point.is_zero_approx()
	if ghost.visible:
		var p: Vector3 = info.point
		var radius: float = R.RADIUS[kind]
		ghost.transform = Transform3D(Sim.frame(p,Vector3.BACK),state.terrain.surface(p))
		footprint.scale = Vector3(radius,1.,radius)
		footprint.material_override = ring if info.error=="" else hot

func _ores() -> void:
	var camera := view.camera
	for i in state.deposits.size():
		var up := state.deposits[i]
		var show_it := view.distance<210. and not state.owners.has(i) and up.dot(view.axes.y)>.84
		if show_it:
			show_it = camera.is_position_in_frustum(state.terrain.surface(up,1.))
		if show_it and not deposits.has(i):
			var node := art.ore(world)
			node.transform = Transform3D(Sim.frame(up,Vector3.BACK),state.terrain.surface(up))
			deposits[i] = node
		elif not show_it and deposits.has(i):
			deposits[i].queue_free()
			deposits.erase(i)

func update(dt: float,selected: Array,inspected: int,speed: float) -> void:
	time += dt
	_ores()
	var swaps := 0
	var crowded := models.size()>200
	var viewport := view.camera.get_viewport().get_visible_rect().grow(90.)
	for id in models.keys():
		var b: State.Body = state.bodies[id]
		var model: Dictionary = models[id]
		var visible := view.distance<420. and view.visible(b.center()+b.up*2.)
		if crowded and b.kind!=R.COMMANDER and b.mobile():
			visible = visible and view.distance<=72. and viewport.has_point(view.screen(b.center()))
		if visible and not crowded and b.kind!=R.COMMANDER and model.has("lod") and swaps<3:
			var wanted: int = 2 if view.distance>145. else (1 if view.distance<105. else model.lod)
			if wanted!=model.lod:
				remove(id)
				create(id,wanted)
				model = models[id]
				swaps += 1
		var node: Node3D = model.node
		if node.visible!=visible:
			node.visible = visible
			node.process_mode = Node.PROCESS_MODE_INHERIT if visible else Node.PROCESS_MODE_DISABLED
		if not visible and not model.has("worker"):
			continue
		if model.has("visual"):
			var visual: Visual = model.visual
			visual.motion.speed_scale = speed if visible else 0.
			for gun in visual.weapons.values():
				gun.speed_scale = speed
			if visible:
				var switching := ""
				if b.transition>0.:
					switching = "fold" if b.titan else "deploy"
					var alpha := smoothstep(0.,1.5,1.5-b.transition+state.time)
					if b.titan:
						alpha = 1.-alpha
					visual.model.scale = Vector3.ONE*lerpf(2.06,2.86,alpha)
					visual.model.position.y = (1.-alpha)*.64
					if model.has("pad"):
						model.pad.scale = Vector3.ONE*maxf(.01,1.-alpha)
				pose(model,b,state.bodies,b.kind,selected.has(id) or id==inspected,dt,b.altitude,switching)
				if not switching.is_empty():
					visual.motion.seek(clampf(1.5-b.transition+state.time,0.,1.5),true)
				if model.has("wake"):
					model.wake.visible = b.moving
					model.wake.scale.z = 1.+sin(time*11.)*.12
		elif model.has("worker"):
			var beam: Node3D = model.beam
			beam.visible = false
			if not visible:
				continue
			node.transform = Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))
			model.worker.position.y = 5.2+sin(time*3.+id)*.18
			model.worker.rotation.y = time*.66
			model.marker.visible = selected.has(id)
			if b.site>=0:
				var target: State.Body = state.bodies[b.site]
				if R.dist(b.up,target.up)<target.radius+1.4:
					var src: Vector3 = model.worker.global_position
					var dest := state.terrain.surface(target.up,target.built*R.HEIGHT[target.kind]+.24)
					var axis := (src-dest).normalized()
					beam.visible = true
					beam.transform = Transform3D(Sim.frame(axis,Vector3.RIGHT).scaled_local(Vector3(1,src.distance_to(dest),1)),(src+dest)*.5)
		elif visible:
			model.marker.visible = id==inspected
			model.pivot.scale.y = maxf(.09,b.built)
			if b.kind==R.MINE:
				model.rotor.rotation.y = time*.72
			elif b.kind==R.FACTORY:
				model.rotor.position.y = 2.28+(.37*absf(sin(time*3)) if not b.upgrading and not b.jobs.is_empty() else 0.)
			elif b.kind==R.DOCK and not b.upgrading and not b.jobs.is_empty():
				model.rotor.position.x = sin(time*2.)*2.
	for f in traces:
		if f.has("strike") and dt>0:
			_flash(f.node.position,amber,1.55,.28)
			_flash(f.node.position,exhaust,2.4,1.1,f.node.position.normalized()*1.8)
			if f.time+dt>=6.:
				_flash(f.end,light,13.,.20)
				_flash(f.end,hot,16.,.65)
				audio.cue("burst")
	_animate(dt)
