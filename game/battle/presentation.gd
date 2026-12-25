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

const TitanArt = preload("res://battle/titan_art.gd")
var custom_scenes := {}
const Rig = preload("res://battle/joint_motion.gd")
static var motion_scenes := {}
static var retained := {}
var rig_count := 0
var rig_created := 0
var motion_delta := 0.
var batches := {}
var batch_counts := {}
var group: Array = []

func _batch_mesh(asset: String,team: int,lod: int) -> MultiMesh:
	var key := "%s_%d_%d" % [asset,team,lod]
	if batches.has(key):
		return batches[key]
	var path := "res://assets/expansion/%s_%d.glb" % [asset,lod]
	if asset.begins_with("crowd_"):
		var robot := asset.trim_prefix("crowd_")
		path = "res://assets/robots/%s/%s_lod2.glb" % [robot,robot]
	var scene: PackedScene = load(path)
	var root := scene.instantiate()
	var mesh := ArrayMesh.new()
	var surfaces := {}
	for piece: MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
		var pose := piece.transform
		var parent := piece.get_parent()
		while parent and parent!=root:
			if parent is Node3D:
				pose = parent.transform*pose
			parent = parent.get_parent()
		for i in piece.mesh.get_surface_count():
			var material := piece.mesh.surface_get_material(i)
			if not surfaces.has(material):
				var tool := SurfaceTool.new()
				tool.begin(Mesh.PRIMITIVE_TRIANGLES)
				tool.set_material(material)
				surfaces[material] = tool
			surfaces[material].append_from(piece.mesh,i,pose)
	for tool: SurfaceTool in surfaces.values():
		tool.commit(mesh)
	if team==1:
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i)
			if mat and (mat.resource_name.begins_with("Team") or mat.resource_name=="BS_Team"):
				var red_mat: StandardMaterial3D = mat.duplicate()
				red_mat.albedo_color = Color(R.COLORS[1])
				mesh.surface_set_material(i,red_mat)
	root.free()
	var inst := MultiMeshInstance3D.new()
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = mesh
	batch.instance_count = 8
	batch.visible_instance_count = 0
	inst.multimesh = batch
	world.add_child(inst)
	batches[key] = batch
	return batch

func _rig(model: Dictionary,b: State.Body,asset: String) -> Rig:
	if not model.has("rig"):
		if not motion_scenes.has(asset):
			motion_scenes[asset] = load("res://assets/expansion/motion/%s.glb" % asset)
		model.rig = Rig.new(motion_scenes[asset],model.node,Color(R.COLORS[b.team]))
		rig_created += 1
	return model.rig

func _recoil(id: int) -> void:
	if models.has(id):
		models[id].last_shot = time

func _draw_batch(b: State.Body, model: Dictionary, active: bool) -> void:
	var lod := 0 if view.distance<48. else (1 if view.distance<120. else 2)
	if model.has("crowd") or (models.size()>200 and b.kind>=R.TRUCK):
		lod = 2
	var normal := b.up
	var lift := b.altitude
	var scale := b.radius
	if model.has("crowd"):
		scale = .86
		lift += R.spec(b.kind).alt
	elif b.titan or b.illusion:
		scale = 3.95 if b.titan else 1.85
	elif b.layer==R.AIR:
		lift += 5.+sin(time*2.+b.id)*.17
	elif b.kind==R.SUB:
		lift -= .53
	elif b.layer==R.WATER:
		lift += sin(time*2.+b.id)*.08
	var direction := b.forward
	if not b.locks.is_empty() and b.kind in [R.MORTAR,R.ARTILLERY,R.FLAK,R.TANK,R.COMMANDER]:
		var target: State.Body = state.bodies.get(b.locks.values()[0])
		if target:
			direction = Sim.tangent(normal,target.up)
	var frame := Sim.frame(normal,direction)
	var origin := normal*(Sim.R+lift)
	if active:
		model.node.transform = Transform3D(frame,normal*(Sim.R+b.altitude))
	model.marker.visible = active
	var sizes := Vector3(scale,scale*maxf(.07,b.built),scale)
	var jointed := b.titan or b.illusion or b.kind>=R.TRUCK
	var limit := 8 if models.size()>200 else 24
	if jointed and view.distance<=90. and (b.titan or (rig_count<limit and (model.has("rig") or rig_created<2))):
		var rig := _rig(model,b,model.asset)
		rig_count += 1
		model.node.transform = Transform3D(frame,normal*(Sim.R+b.altitude))
		rig.root.visible = true
		rig.root.position.y = lift-b.altitude
		rig.root.scale = sizes
		var age: float = time-model.get("born",-10.)
		var shot_age: float = time-model.get("last_shot",-10.)
		if b.titan and b.transition>0.:
			var t := clampf(1.5-b.transition+state.time,0.,1.5)
			rig.sample(false,0.,-1.,"fold",minf(.75,t))
			rig.root.scale *= lerpf(1.,.42,smoothstep(.35,1.5,t))
			if t>.75 and not custom_scenes.has(Vector2i(state.sides[b.team].variant,0)):
				if not model.has("shell"):
					var slug: String = R.HQ[state.sides[b.team].variant]
					var shell := Visual.new(load("res://assets/robots/%s/%s_lod0.glb" % [slug,slug]))
					model.node.add_child(shell.model)
					if b.team==1:
						shell.set_team_color(Color(R.COLORS[1]))
					shell.motion.play("fold")
					shell.motion.pause()
					model.shell = shell
				model.shell.model.visible = true
				model.shell.motion.seek(2.*(1.5-t),true)
				model.shell.model.position.y = 0.
				model.shell.model.scale = Vector3.ONE*lerpf(.1,1.03,smoothstep(.75,1.47,t))
				rig.root.visible = t<1.27
		elif not b.titan and age<.75 and shot_age>.5:
			rig.sample(false,0.,-1.,"deploy",age)
		else:
			rig.sample(b.moving,motion_delta,shot_age,"",0.)
		return
	if model.has("rig"):
		model.rig.root.visible = false
	if model.has("shell"):
		model.shell.model.visible = false
	var batch := _batch_mesh(model.asset,b.team,lod)
	if not batch_counts.has(batch):
		batch_counts[batch] = []
	batch_counts[batch].append(Transform3D(frame.scaled_local(sizes),origin))

func _flush_batches() -> void:
	for batch: MultiMesh in batches.values():
		var transforms: Array = batch_counts.get(batch,[])
		if transforms.size()>batch.instance_count:
			batch.instance_count = nearest_po2(transforms.size())
		for i in transforms.size():
			batch.set_instance_transform(i,transforms[i])
		batch.visible_instance_count = transforms.size()
	batch_counts.clear()

func _init(match_state: State,root_node: Node3D,fx: Node3D,sound: Sound,orbit: Orbit) -> void:
	audio = sound
	world = root_node
	effects = fx
	state = match_state
	view = orbit
	# Keep references across matches so camera and transformation changes do not
	# reopen the same imported resources during combat.
	custom_scenes.clear()
	for side in state.sides:
		var paths := []
		var fallback := mini(side.variant,R.CLASSIC)
		for titan in [false,true]:
			var path := TitanArt.scene_path(side.variant,titan)
			if not path.is_empty():
				var scene := load(path) as PackedScene
				if scene:
					custom_scenes[Vector2i(side.variant,int(titan))] = scene
					continue
			if titan and fallback < 7:
				var asset: String = R.ASSETS[20+fallback]
				if not motion_scenes.has(asset):
					motion_scenes[asset] = load("res://assets/expansion/motion/%s.glb" % asset)
				for lod in 3:
					paths.append("res://assets/expansion/%s_%d.glb" % [asset,lod])
			else:
				var slug: String = ("zeus" if fallback == 7 else "titan") if titan else R.HQ[fallback]
				paths.append("res://assets/robots/%s/%s_lod0.glb" % [slug,slug])
		for path in paths:
			if not retained.has(path):
				retained[path] = load(path)
	if state.bodies.size()>400:
		var seen := {}
		for b: State.Body in state.bodies.values():
			if b.kind<R.TRUCK or seen.has(b.kind):
				continue
			seen[b.kind] = true
			var asset: String = R.ASSETS[b.kind-15]
			if not motion_scenes.has(asset):
				motion_scenes[asset] = load("res://assets/expansion/motion/%s.glb" % asset)
			for team in 2:
				_batch_mesh(asset,team,2)
		for team in 2:
			for kind in 5:
				_batch_mesh("crowd_"+R.spec(kind).id,team,2)
	for id in state.bodies:
		create(id,2 if state.bodies.size()>200 else 1)
	state.created.connect(create)
	state.removed.connect(remove)
	state.changed.connect(_swap)
	state.fired.connect(_shot)
	state.launched.connect(_recoil)
	state.hit.connect(_hit)
	state.strike.connect(_strike)
	state.skill_used.connect(_skill_used)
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
	var variant := state.sides[b.team].variant
	var use_titan := b.titan or b.illusion
	var key := Vector2i(variant,int(use_titan))
	if (command or b.illusion) and custom_scenes.has(key):
		var base := art.root(world)
		var custom := TitanArt.new()
		var holder := art.root(base)
		if custom.attach(holder,custom_scenes[key],variant,use_titan,b.team):
			model = {"node":base,"custom":custom,"marker":Geo.ring(base,ring,Vector3.UP*.16,b.radius+.35,.058)}
			if b.illusion:
				holder.scale = Vector3.ONE*(1.85/3.95)
			elif variant == R.CLASSIC and not b.titan:
				model.holder = holder
				model.pad = art.root(base)
				art.foundation(model.pad,b.team,3.62)
				Geo.ring(model.pad,art.lights[b.team],Vector3.UP*.69,2.78,.046)
		else:
			base.queue_free()
	if not model.is_empty():
		_register_model(model,b,id)
		return
	if b.kind<5 and not b.illusion and state.bodies.size()>200:
		var base := art.root(world)
		model = {"node":base,"crowd":true,"asset":"crowd_"+R.spec(b.kind).id,"marker":Geo.ring(base,ring,Vector3.UP*.16,b.radius+.35,.058)}
	elif b.kind>=R.SILO or (b.titan and variant<7) or b.illusion:
		var base := art.root(world)
		var index := 20+state.sides[b.team].variant if b.titan or b.illusion else b.kind-15
		model = {"node":base,"asset":R.ASSETS[index],"born":time,"marker":Geo.ring(base,ring,Vector3.UP*.16,b.radius+.35,.058)}
	elif b.kind==R.DRONE or R.building(b.kind):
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
		var fallback := mini(variant,R.CLASSIC)
		var slug: String = ("titan" if fallback==R.CLASSIC else "zeus") if b.titan else R.HQ[fallback]
		var spec: Dictionary = {"id":slug,"width":b.radius,"alt":0.,"weapons":b.guns} if command else R.spec(b.kind)
		model = make_robot(world,spec,0 if command else lod,(2.86 if b.titan else 2.06) if command and fallback==R.CLASSIC else ((1.85 if b.titan else 1.03) if command else (.86 if b.kind<5 else 1.)))
		model.lod = lod
		if b.team==1:
			model.visual.set_team_color(Color(R.COLORS[1]))
		if command and not b.titan and fallback!=R.CLASSIC:
			model.swivels = model.visual.model.find_children("Turret*","Node3D",true,false)
		if command and not b.titan and fallback==R.CLASSIC:
			model.pad = art.root(model.node)
			art.foundation(model.pad,b.team,3.62)
			Geo.ring(model.pad,art.lights[b.team],Vector3.UP*.69,2.78,.046)
			model.visual.model.position.y = .64
		if b.layer==R.WATER:
			model.wake = art.root(model.node)
			for s in [-1,1]:
				var streak := Geo.box(model.wake,foam,Vector3(s*1.66,.084,-2.64),Vector3(.095,.042,4.25))
				streak.rotation.y = -.29*s
	_register_model(model,b,id)

func _register_model(model: Dictionary,b: State.Body,id: int) -> void:
	var node: Node3D = model.node
	node.name = "%s_%d" % [R.NAMES[b.kind],id]
	node.transform = Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))
	models[id] = model

func remove(id: int) -> void:
	if models[id].has("beam"):
		models[id].beam.queue_free()
	if models[id].has("dish"):
		models[id].dish.queue_free()
	models[id].node.queue_free()
	models.erase(id)

func _shot(id: int,channel: String,target: int,seconds: float) -> void:
	var b: State.Body = state.bodies[id]
	var victim: State.Body = state.bodies[target]
	if b.titan or b.kind>=R.TRUCK or b.illusion:
		_recoil(id)
	if not models.has(id) or not models[id].node.visible or view.distance>260. or traces.size()>(32 if models.size()>200 else 90) or not view.visible(b.center()):
		return
	if models[id].has("custom"):
		models[id].custom.trigger("fire",channel)
	if models[id].has("asset") or models[id].has("custom"):
		var point := b.center()
		var shot := Geo.ball(effects,hot if b.team else amber,point,.21)
		traces.append({"node":shot,"start":point,"end":victim.center(),"arc":10. if b.kind==R.MORTAR else .7,"time":0.,"span":seconds,"follow":victim})
		audio.cue("artillery" if b.kind==R.MORTAR else channel)
		return
	fire_visual(models[id],2 if b.kind==R.LEVIATHAN else b.kind,channel,victim.center(),seconds,b.team==1,victim)

func _skill_used(id: int) -> void:
	if models.has(id) and models[id].has("custom"):
		models[id].custom.trigger("skill")

func _strike(start: Vector3,point: Vector3,team: int) -> void:
	var node := Geo.ball(effects,hot if team else amber,start,1.74)
	Geo.ball(node,light,Vector3.BACK*.52,1.25)
	traces.append({"node":node,"start":start,"end":point,"arc":175.,"time":0.,"span":6.,"follow":null,"strike":true})
	audio.cue("artillery")

func _hit(point: Vector3,dead: bool) -> void:
	if sparks.size()<(24 if models.size()>200 else 100) and view.distance<(72. if models.size()>200 else 300.) and view.camera.is_position_in_frustum(point) and view.visible(point):
		_impact(point,dead)

func preview(kind: int,info: Dictionary) -> void:
	ghost.visible = kind>=0 and not info.is_empty() and not info.point.is_zero_approx()
	if ghost.visible:
		var p: Vector3 = info.point
		var radius: float = R.RADIUS[kind]
		ghost.transform = Transform3D(Sim.frame(p,Vector3.BACK),state.terrain.surface(p))
		footprint.scale = Vector3(radius,1.,radius)
		footprint.material_override = ring if info.error=="" else hot

# One transparent mesh for all visible repair stations. Coordinates are world-space.
var radar: MeshInstance3D
var scan_mesh := ImmediateMesh.new()
var scan_mat := Geo.paint(Color.WHITE,true)

func _dish() -> Node3D:
	var mount := art.root(world)
	var metal := Geo.paint(Color("536783"))
	var rim := Geo.paint(Color("ebf5ff"))
	var neon := Geo.paint(Color("47fffb"),true)
	Geo.cylinder(mount,metal,Vector3.ZERO,.7,.31,20,1.45)
	Geo.cylinder(mount,rim,Vector3.UP*.17,1.03,.13,20)
	Geo.cylinder(mount,metal,Vector3.UP*.24,.88,.035,20)
	Geo.cylinder(mount,neon,Vector3.UP*.61,.048,.82,8)
	Geo.ball(mount,neon,Vector3.UP*1.04,.14)
	for j in 3:
		Geo.ring(mount,neon,Vector3.UP*(.32+j*.26),.58-j*.11,.029)
	return mount

func _scan_beams() -> void:
	if not radar:
		scan_mat.vertex_color_use_as_albedo = true
		scan_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		scan_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		scan_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		radar = Geo.place(effects,scan_mesh,scan_mat,Vector3.ZERO)
		radar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scan_mesh.clear_surfaces()
	if view.distance>210.:
		return
	var started := false
	for team in 2:
		for id in state.building_ids(team,R.REPAIR):
			var tower: State.Body = state.bodies[id]
			if tower.demolishing or not view.visible(tower.center()):
				continue
			var model: Dictionary = models[id]
			if not model.has("dish"):
				model.dish = _dish()
			var dish: Node3D = model.dish
			var turn := tower.forward.rotated(tower.up,time*.8)
			var focus: State.Body = state.bodies.get(tower.service_target)
			if focus and focus!=tower:
				turn = Sim.tangent(tower.up,focus.up)
			var axis := (tower.up*.69+turn*.72).normalized()
			dish.transform = Transform3D(Sim.frame(axis,tower.up),tower.up*(Sim.R+tower.altitude+4.14))
			dish.visible = true
			var src := dish.position+axis*1.04
			var target := focus
			if not tower.service_active or not target or target.riding>=0 or target.demolishing or R.dist(target.up,tower.up)>R.SERVICE_RANGE:
				continue
			if target.complete() and not target.upgrading and target.hp>=target.maximum:
				continue
			var uid := target.id
			if not started:
				scan_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
				started = true
			var pulse := .5+.5*sin(time*4.8+uid*.73)
			var h: float = 6.1 if target.titan else R.HEIGHT[target.kind]
			var center := target.center()-target.up*h*(1.-target.built)
			var dest := center+target.up*((pulse-.5)*minf(h*1.45,target.radius*1.65)*target.built)
			var side := target.up.cross(dest-src).normalized()*target.radius*.91
			if side.is_zero_approx():
				side = view.axes.x*target.radius*.75
			var tint := Color("ffbd42") if target.upgrading else (Color("32ffd1") if target.complete() else Color("48cfff"))
			var a := dest-side
			var b := dest+side
			var thickness := target.up*.09+view.axes.z*.06
			for pt in [src,a,b]:
				scan_mesh.surface_set_color(Color(tint,.27 if pt==src else .12))
				scan_mesh.surface_add_vertex(pt)
			for pt in [a,b,b+thickness,a,b+thickness,a+thickness,src-side*.045,src+side*.045,dest]:
				scan_mesh.surface_set_color(Color(tint,.92))
				scan_mesh.surface_add_vertex(pt)
	if started:
		scan_mesh.surface_end()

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
	motion_delta = dt
	rig_count = 0
	rig_created = 0
	_ores()
	var swaps := 0
	var crowded := models.size()>200
	var viewport := view.camera.get_viewport().get_visible_rect().grow(90.)
	for id in models.keys():
		var b: State.Body = state.bodies[id]
		var model: Dictionary = models[id]
		if model.has("dish"):
			model.dish.visible = false
		var small := crowded and b.kind!=R.COMMANDER and b.mobile()
		if small and view.distance>72. and model.has("asset") and not model.node.visible:
			continue
		var visible := b.riding<0 and view.distance<=(72. if small else 420.) and view.visible(b.center()+b.up*2.)
		if visible and small:
			visible = viewport.has_point(view.screen(b.center()))
		if visible and swaps<5 and b.kind<5 and not b.illusion and model.has("crowd")!=crowded:
			remove(id)
			create(id)
			model = models[id]
			swaps += 1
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
		if model.has("custom"):
			node.transform = Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))
			model.marker.visible = id==inspected or selected.has(id) or group.has(id)
			if model.has("pad"):
				var amount := smoothstep(0.,1.5,b.transition-state.time) if b.transition>0. else 1.0
				model.pad.scale = Vector3.ONE*maxf(.01,amount)
				model.holder.position.y = amount*.64
			model.custom.play(b,state.time,speed)
		elif model.has("asset"):
			_draw_batch(b,model,id==inspected or selected.has(id) or group.has(id))
		elif model.has("visual"):
			var visual: Visual = model.visual
			visual.motion.speed_scale = speed if visible else 0.
			for gun in visual.weapons.values():
				gun.speed_scale = speed
			if visible:
				var switching := ""
				if b.transition>0.:
					var classic := state.sides[b.team].variant>=R.CLASSIC
					switching = "deploy" if classic and not b.titan else "fold"
					var alpha := smoothstep(0.,1.5,1.5-b.transition+state.time)
					if b.titan:
						alpha = 1.-alpha
					if classic:
						visual.model.scale = Vector3.ONE*lerpf(2.06,2.86,alpha)
						visual.model.position.y = (1.-alpha)*.64
					if model.has("pad"):
						model.pad.scale = Vector3.ONE*maxf(.01,1.-alpha)
				pose(model,b,state.bodies,b.kind,selected.has(id) or id==inspected,dt,b.altitude,switching)
				if not switching.is_empty():
					var progress := clampf(1.5-b.transition+state.time,0.,1.5)
					var variant := state.sides[b.team].variant
					visual.motion.seek(progress if variant>=R.CLASSIC else minf(1.5,progress*2.),true)
					if variant==7 and progress>.55 and not custom_scenes.has(Vector2i(variant,int(not b.titan))):
						if not model.has("partner"):
							var slug: String = "commander" if b.titan else "zeus"
							var partner := Visual.new(load("res://assets/robots/%s/%s_lod0.glb" % [slug,slug]))
							model.node.add_child(partner.model)
							if b.team==1:
								partner.set_team_color(Color(R.COLORS[1]))
							partner.motion.play("deploy")
							partner.motion.pause()
							model.partner = partner
						model.partner.motion.seek(clampf(2.*(progress-.75),0.,1.5),true)
						model.partner.model.scale = Vector3.ONE*(1.03 if b.titan else 1.85)*smoothstep(.55,1.05,progress)
						visual.model.visible = progress<.93
					elif variant<7 and progress>=.55 and view.distance<=90. and not custom_scenes.has(Vector2i(variant,1)):
						var rig := _rig(model,b,R.ASSETS[20+state.sides[b.team].variant])
						rig.root.visible = true
						rig.root.scale = Vector3.ONE*3.95*smoothstep(.55,1.03,progress)
						rig.sample(false,0.,-1.,"deploy",maxf(0.,progress-.75))
						visual.model.visible = progress<.94
					else:
						visual.model.visible = true
						if model.has("rig"):
							model.rig.root.visible = false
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
			model.marker.visible = id==inspected or group.has(id)
			model.pivot.scale.y = maxf(.09,b.built)
			if b.kind==R.MINE:
				model.rotor.rotation.y = time*.72
			elif b.kind==R.FACTORY:
				model.rotor.position.y = 2.28+(.37*absf(sin(time*3)) if not b.upgrading and not b.jobs.is_empty() else 0.)
			elif b.kind==R.DOCK and not b.upgrading and not b.jobs.is_empty():
				model.rotor.position.x = sin(time*2.)*2.
	_flush_batches()
	_scan_beams()
	for f in traces:
		if f.has("strike") and dt>0:
			_flash(f.node.position,amber,1.55,.28)
			_flash(f.node.position,exhaust,2.4,1.1,f.node.position.normalized()*1.8)
			if f.time+dt>=6.:
				_flash(f.end,light,13.,.20)
				_flash(f.end,hot,16.,.65)
				audio.cue("burst")
	_animate(dt)
