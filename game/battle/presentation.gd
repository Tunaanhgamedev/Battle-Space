extends "res://scripts/unit_art.gd"
const Anim = preload("res://scripts/action_anim.gd")
const StationArt = preload("res://battle/installation_art.gd")
const Bay = preload("res://battle/factory_bay.gd")
const Production = preload("res://battle/production_anim.gd")
const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
const Structures = preload("res://battle/structures.gd")
const Orbit = preload("res://scripts/orbit.gd")
const SkillVisuals = preload("res://battle/skills/visuals.gd")
var skill_visuals: SkillVisuals
const CombatFX = preload("res://battle/combat_fx.gd")
var combat_fx: CombatFX
var state: State
var world: Node3D
var view: Orbit
var models := {}
var art := Structures.new()
var deposits := {}
# Mỗi vỉa có 12 mesh. Tái dùng khi lia qua bờ hoặc đổi ngưỡng zoom.
var spare_ores: Array[Node3D] = []
var ghost: Node3D
var footprint: MeshInstance3D
var dock_ghost: Node3D
var robot_factory_ghost: Node3D
var facility_ghosts := {}
const FACILITIES := {R.MISSILE_PAD:"missile_pad",R.MISSILEWORKS:"missile_factory",R.AIRBASE:"air_factory"}
var dock_tint := Geo.paint(Color("44ffa6b0"))
var lane_tint := Geo.paint(Color("60ffb3"),true)
var exhaust := Geo.paint(Color("d0e1ed87"),true)
var foam := Geo.paint(Color("baffffee"),true)
var rifle_cyan := Geo.paint(Color("5ef7ff"),true)
var rifle_gold := Geo.paint(Color("ffe675"),true)

const TitanArt = preload("res://battle/titan_art.gd")
const RobotFactoryRig = preload("res://battle/robot_factory_rig.gd")
var custom_scenes := {}
const MechaRig = preload("res://battle/mecha_rig.gd")
var mecha_count := 0
const VanguardRig = preload("res://battle/vanguard_rig.gd")
const BurrowerRig = preload("res://battle/burrower_rig.gd")
const MissilePadRig = preload("res://battle/missile_pad_rig.gd")
const FleetArt = preload("res://battle/fleet_art.gd")
var aircraft_rigs := 0
static var aircraft_ports := {}
var falling := {}
var shockwaves: Array[Dictionary] = []
var swords := 0
var drills := 0
var icbm_entities := {}
var strategic_blasts: Array[Dictionary] = []
var lingering_fx: Array[Dictionary] = []
const TankRig = preload("res://battle/tank_rig.gd")
var tank_template: TankRig
var recon_template: TankRig
var tank_phase := 0.
var tank_batches := [[],[]]
var recon_batches := [[],[]]
const Rig = preload("res://battle/joint_motion.gd")
var rig_count := 0
var recycled := {}
var rig_created := 0
var motion_delta := 0.
var animation_speed := 1.
var batches := {}
var distant_models := {}
var distant_view := false
var batch_counts := {}
var group: Array = []
var fleet_rings: Dictionary[float, Mesh] = {}

# Each unit keeps its own transform and visibility. The torus is immutable.
func _fleet_marker(parent: Node3D,radius: float) -> MeshInstance3D:
	var pos := Vector3.UP*.16
	if not fleet_rings.has(radius):
		var first := Geo.ring(parent,ring,pos,radius,.07)
		fleet_rings[radius] = first.mesh
		return first
	var marker := Geo.place(parent,fleet_rings[radius],ring,pos)
	marker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return marker

func _batch_mesh(asset: String,team: int,lod: int) -> MultiMesh:
	var key := "%s_%d_%d" % [asset,team,lod]
	if batches.has(key):
		return batches[key]
	var mesh := _build_mesh(asset,team,lod)
	var inst := MultiMeshInstance3D.new()
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = mesh
	batch.instance_count = 8
	batch.visible_instance_count = 0
	inst.multimesh = batch
	world.add_child(inst)
	batches[key] = batch
	batch_counts[batch] = []
	return batch

func _build_mesh(asset: String,team: int,lod: int) -> ArrayMesh:
	var path := "res://assets/expansion/%s_%d.glb" % [asset,lod]
	if asset=="truck":
		path = "res://assets/robots/transport/transport_lod%d.glb" % lod
	var plane := asset.begins_with("plane:") or asset.begins_with("thrust:")
	var plume := asset.begins_with("thrust:")
	var slug := asset.get_slice(":",1) if plane else ""
	if plane:
		path = "res://assets/robots/%s/%s_lod2.glb" % [slug,slug]
	if asset.begins_with("crowd_"):
		var robot := asset.trim_prefix("crowd_")
		path = "res://assets/robots/%s/%s_lod2.glb" % [robot,robot]
	var tank_part := asset.trim_prefix("tank/") if asset.begins_with("tank/") else ""
	var recon_part := asset.trim_prefix("recon/") if asset.begins_with("recon/") else ""
	var part_group := TankRig.RECON_PARTS if recon_part!="" else TankRig.PARTS
	var target_part := recon_part if recon_part!="" else tank_part
	var scene := library.robot("recon" if recon_part!="" else "tank",lod) if target_part!="" else library.scene(path)
	var root := scene.instantiate()
	Anim.prepare(root)
	var mesh := ArrayMesh.new()
	var surfaces := {}
	if plane and not aircraft_ports.has(slug):
		# Giữ đúng tọa độ từng nòng cho đạn bắn từ lưới gộp.
		var ports := {}
		for tag: Node3D in root.find_children("*Muzzle*","Node3D",true,false):
			var pose := tag.transform
			var joint := tag.get_parent()
			while joint!=root:
				if joint is Node3D:
					pose = joint.transform*pose
				joint = joint.get_parent()
			ports[String(tag.name)] = pose.origin
		aircraft_ports[slug] = ports
	for piece: MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
		if plane:
			var name := String(piece.name)
			if "Flash" in name or "Gear" in name or ("Plume" in name)!=plume:
				continue
		if asset=="truck" and String(piece.name).begins_with("Trooper"):
			continue
		# Với xe tháp pháo 360°, gộp các mảnh tĩnh theo từng khớp thay vì hàn cả xe.
		var pivot := root
		if target_part!="":
			pivot = piece
			while pivot!=root and String(pivot.name) not in part_group:
				pivot = pivot.get_parent()
			if pivot.name!=target_part:
				continue
		var pose := Transform3D.IDENTITY if piece==pivot else piece.transform
		var parent := piece.get_parent()
		while piece!=pivot and parent and parent!=pivot:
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
	if team==2:
		var gold := StandardMaterial3D.new()
		gold.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		gold.albedo_color = Color(1.,.68,.12,.52)
		gold.emission_enabled = true
		gold.emission = Color(.9,.45,.05)
		for i in mesh.get_surface_count():
			mesh.surface_set_material(i,gold)
	elif team==1:
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i)
			if mat and (mat.resource_name.begins_with("Team") or mat.resource_name=="BS_Team"):
				var red_mat: StandardMaterial3D = mat.duplicate()
				red_mat.albedo_color = Color(R.COLORS[1])
				mesh.surface_set_material(i,red_mat)
	root.free()
	return mesh

func _motion_path(asset: String) -> String:
	return "res://assets/robots/transport/transport_lod0.glb" if asset=="truck" else "res://assets/expansion/motion/%s.glb" % asset

func _rig(model: Dictionary,b: State.Body,asset: String) -> Rig:
	if not model.has("rig"):
		model.rig = Rig.new(library.scene(_motion_path(asset)),model.node,Color(R.COLORS[b.team]))
		if b.kind==R.TRUCK:
			model.passengers = model.rig.root.find_children("Trooper*","Node3D",true,false)
		rig_created += 1
	return model.rig

func _recoil(id: int) -> void:
	if models.has(id):
		models[id].last_shot = time

# Một khung xương ẩn để lấy ma trận và vị trí nòng cho các xe vẽ bằng MultiMesh.
# Trạng thái ngắm và thời điểm khai hỏa thuộc từng xe, không thuộc khung xương.
func _tank_template(is_recon:=false) -> TankRig:
	if is_recon:
		if not recon_template:
			recon_template = TankRig.new(2,world,Color.WHITE,true,library)
			recon_template.root.visible = false
		return recon_template
	if not tank_template:
		tank_template = TankRig.new(2,world,Color.WHITE,false,library)
		tank_template.root.visible = false
	return tank_template

func _tank_batches(team: int,is_recon:=false) -> Array:
	var store := recon_batches if is_recon else tank_batches
	var parts: Array = store[team]
	if parts.is_empty():
		var names := TankRig.RECON_PARTS if is_recon else TankRig.PARTS
		var prefix := "recon/" if is_recon else "tank/"
		for part in names:
			parts.append(_batch_mesh(prefix+part,team,2))
	return parts

func _draw_tank(b: State.Body,model: Dictionary) -> void:
	var is_recon := b.kind==R.RECON
	var detail := models.size()<=R.crowd_limit and view.distance<90. and rig_count<24
	if detail and not model.has("rig") and rig_created<2:
		model.rig = TankRig.new(0 if view.distance<48. else 1,model.node,Color(R.COLORS[b.team]),is_recon,library)
		rig_created += 1
	if model.has("rig"):
		model.rig.root.visible = detail
		if detail:
			rig_count += 1
			model.rig.place(b,motion_delta,state.time,tank_phase)
			return
	var shared := _tank_template(is_recon)
	shared.batch_pose(b,state.time,tank_phase,_tank_batches(b.team,is_recon),batch_counts)

func _draw_mecha(b: State.Body,model: Dictionary,active: bool) -> bool:
	var rig: MechaRig = model.get("rig")
	var dense := models.size()>R.crowd_limit
	var budget := (10 if dense else (18 if R.lite else 48)) + (6 if active else 0)
	if dense and not active and view.distance>48.:
		budget = 0
	if view.distance>=125. or mecha_count>=budget:
		if rig:
			rig.root.visible = false
		return false
	var lod := 0 if view.distance<35. else (1 if view.distance<72. else 2)
	if dense:
		lod = 1 if active else 2
	elif rig and absf(view.distance-(35. if mini(lod,rig.lod)==0 else 72.))<4.:
		lod = rig.lod
	if (not rig or rig.lod!=lod) and rig_created<(2 if dense else 3):
		if rig:
			rig.root.visible = false
			rig.root.queue_free()
		rig = MechaRig.new(b.kind,lod,model.node,Color(R.COLORS[b.team]),library)
		model.rig = rig
		rig_created += 1
	if not rig:
		return false
	mecha_count += 1
	rig.root.visible = true
	rig.place(state,b,clampf(tank_phase/.05,0.,1.))
	return true

func _draw_vanguard(b: State.Body,model: Dictionary,active: bool) -> bool:
	var rig: VanguardRig = model.get("rig")
	# Khi có hàng trăm quân, giữ một LOD động ổn định qua các lần zoom.
	# Nhường chỗ cho đơn vị được chọn hoặc đang chém trước khi dùng lưới gộp.
	var dense := models.size()>400
	var priority := active or state.time-b.melee.started<.56
	var budget := (16 if priority else 10) if dense else (36 if priority else 24)
	var high := view.distance<132. and swords<budget
	if not high:
		if rig:
			rig.hide()
		return false
	var lod := 0 if view.distance<35. else (1 if view.distance<70. else 2)
	if dense:
		lod = 1 if active else 2
	elif rig and absf(view.distance-(35. if mini(lod,rig.lod)==0 else 70.))<4.:
		lod = rig.lod
	if (not rig or rig.lod!=lod) and rig_created<(2 if dense else 3):
		if rig:
			rig.dispose()
		rig = VanguardRig.new(lod,model.node,Color(R.COLORS[b.team]),library)
		model.rig = rig
		rig_created += 1
	if not rig:
		return false
	swords += 1
	rig.show_pose(b,state.time+tank_phase,clampf(tank_phase/.05,0.,1.))
	return true

func _blade_hit(point: Vector3) -> void:
	if view.distance>132. or sparks.size()>90 or not view.camera.is_position_in_frustum(point) or not view.visible(point):
		return
	var burst := VanguardRig.spark()
	effects.add_child(burst)
	# Đẩy vệt lóe lên mặt trước lớp giáp để lưới trang trí không che mất tia lửa.
	burst.position = point+view.camera.global_basis.z*.22
	burst.basis = view.camera.global_basis
	sparks.append({"node":burst,"velocity":point.normalized()*.7,"life":.19,"left":.19})
	_flash(burst.position,ring,.22,.1)
	for i in 5:
		var ray := Vector3(cos(1.26*i),sin(1.26*i),.48)
		_flash(burst.position,ring if i%2 else light,.065,.17,burst.basis*ray*6.)
	audio.cue("hit")

func _draw_burrower(b: State.Body,model: Dictionary,active: bool) -> bool:
	var rig: BurrowerRig = model.get("rig")
	var dense := models.size()>400
	var priority := active or b.burrow.anchored() or state.time-b.burrow.attack_started<.55
	var budget := (14 if priority else 8) if dense else (32 if priority else 22)
	var high := view.distance<135. and drills<budget
	if not high:
		if rig:
			rig.hide()
		return false
	var lod := 0 if view.distance<38. else (1 if view.distance<76. else 2)
	if dense:
		lod = 1 if priority else 2
	elif rig and absf(view.distance-(38. if mini(lod,rig.lod)==0 else 76.))<4.:
		lod = rig.lod
	if (not rig or rig.lod!=lod) and rig_created<(2 if dense else 3):
		if rig:
			rig.dispose()
		rig = BurrowerRig.new(lod,model.node,Color(R.COLORS[b.team]),library)
		model.rig = rig
		rig_created += 1
	if not rig:
		return false
	drills += 1
	rig.show_pose(b,state.time+tank_phase,clampf(tank_phase/.05,0.,1.),animation_speed)
	return true

func _drill_hit(id: int,point: Vector3,siege: bool) -> void:
	var tip_pt := point
	if models.has(id) and models[id].has("rig") and models[id].rig.root.visible and models[id].rig.tip!=null:
		tip_pt = models[id].rig.tip.global_position
	if view.distance>140. or sparks.size()>92 or not view.camera.is_position_in_frustum(tip_pt) or not view.visible(tip_pt):
		return
	var burst := VanguardRig.spark()
	effects.add_child(burst)
	burst.position = tip_pt+view.camera.global_basis.z*.24
	burst.basis = view.camera.global_basis
	burst.scale = Vector3.ONE*(1.28 if siege else 1.0)
	sparks.append({"node":burst,"velocity":tip_pt.normalized()*.85,"life":.21,"left":.21})
	_flash(burst.position,rifle_cyan,.28 if siege else .20,.11)
	if siege:
		_flash(burst.position,rifle_gold,.22,.14)
	# Tia lửa điện + mảnh kim loại văng tung tóe tại MeleeTip.
	var shard_count := 8 if siege else 6
	for i in shard_count:
		var ang := TAU*i/shard_count + randf_range(-.18,.18)
		var ray := Vector3(cos(ang),sin(ang),.55)
		var mat := rifle_cyan if i%3==0 else (rifle_gold if i%2==0 else amber)
		_flash(burst.position,mat,.085 if siege else .065,.22,burst.basis*ray*(8.2 if siege else 6.2))
	audio.cue("hit")

func _draw_missile_pad(b: State.Body,model: Dictionary,active: bool) -> bool:
	var rig: MissilePadRig = model.get("rig")
	var lod := 0 if view.distance<65. else (1 if view.distance<145. else 2)
	if rig and absf(view.distance-(65. if mini(lod,rig.lod)==0 else 145.))<5.:
		lod = rig.lod
	if not rig or rig.lod!=lod:
		if rig:
			rig.dispose()
		rig = MissilePadRig.new(lod,model.node,Color(R.COLORS[b.team]),library)
		model.rig = rig
		rig_created += 1
	model.node.transform = Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))
	if active and model.marker==null:
		model.marker = Geo.ring(model.node,ring,Vector3.UP*.16,b.radius+.35,.058)
	if model.marker!=null:
		model.marker.visible = active
	rig.show_pose(b,state.time+tank_phase,animation_speed)
	return true

func _on_icbm_spawned(flight: Dictionary) -> void:
	var pad_id: int = int(flight.pad_id)
	if models.has(pad_id) and models[pad_id].has("fleet") and state.bodies.has(pad_id):
		var rack: State.Platform = state.bodies[pad_id].platform
		var rig: FleetArt = models[pad_id].fleet
		if rack.slot>=0 and models[pad_id].node.visible and rig.model:
			rig._magazine(rack,state.time)
			var tag := "FwdLaunchClear%d" % (rack.slot+1)
			if rig.nodes.has(tag):
				flight.p0 = rig.nodes[tag].global_position-flight.pad_up*State.MissilePad.WARHEAD_OFFSET
	if models.has(pad_id) and models[pad_id].has("rig"):
		var rig: MissilePadRig = models[pad_id].rig
		if rig and rig.root.visible and rig.missile_root:
			rig.show_pose(state.bodies[pad_id],state.time)
			var pad_up: Vector3 = flight.pad_up
			flight.p0 = rig.missile_root.global_position + pad_up * State.MissilePad.NOZZLE_TO_COM
			rig.missile_root.visible = false
	var lod := 0 if view.distance<120. else (1 if view.distance<240. else 2)
	icbm_entities[int(flight.id)] = MissilePadRig.spawn_icbm_entity(effects,flight,lod,library)
	audio.cue("artillery")

func _on_icbm_exploded(flight: Dictionary) -> void:
	var fid: int = int(flight.id)
	if icbm_entities.has(fid):
		var leftover := MissilePadRig.release_icbm_entity(effects,icbm_entities[fid])
		lingering_fx.append_array(leftover)
		icbm_entities.erase(fid)
	strategic_blasts.append(MissilePadRig.spawn_strategic_explosion(effects,flight))
	audio.cue("burst")
	audio.cue("artillery")
	var ground_pt: Vector3 = flight.ground_pt
	var dest_up: Vector3 = flight.target_up
	if view.distance<480. and (view.visible(ground_pt) or dest_up.dot(view.axes.y)>.88):
		if view.camera.is_position_in_frustum(ground_pt) or dest_up.dot(view.axes.y)>.92:
			var intensity := clampf(1.35*(115./maxf(42.,view.distance)),.28,1.45)
			view.trigger_shake(intensity,.62)

func _draw_batch(b: State.Body, model: Dictionary, active: bool) -> void:
	# Đám đông dùng lưới cố định theo loại và phe, không tra tên GLB từng khung.
	if model.has("crowd") and not active and not b.decoy and not b.illusion:
		if model.marker!=null:
			model.marker.visible = false
		if b.mech and _draw_mecha(b,model,false):
			return
		if b.melee and _draw_vanguard(b,model,false):
			return
		if not model.has("crowd_batch"):
			model.crowd_batch = _batch_mesh(model.asset,b.team,2)
			model.crowd_size = Vector3.ONE*(MechaRig.scale_for(b.kind) if b.mech else .86)
			model.crowd_height = R.spec(b.kind).alt
		var p := b.up
		if b.mech and b.walking() and b.mech.step>.0001:
			p = b.mech.previous.lerp(b.up,clampf(tank_phase/.05,0.,1.)).normalized()
		var crowd_batch: MultiMesh = model.crowd_batch
		var pose := Transform3D(Sim.frame(p,b.forward).scaled_local(model.crowd_size),p*(Sim.R+b.altitude+float(model.crowd_height)))
		batch_counts[crowd_batch].append(pose)
		return
	var lod := 0 if view.distance<48. else (1 if view.distance<120. else 2)
	if model.has("crowd") or (models.size()>R.crowd_limit and b.kind>=R.TRUCK):
		lod = 2
	var normal := b.up
	var lift := b.altitude
	var scale := b.radius
	if b.kind==R.TRUCK:
		scale = 1.
	elif b.decoy and model.asset=="wukong":
		scale = 3.95
	elif b.kind==R.BURROWER:
		scale = BurrowerRig.SCALE
	elif b.kind==R.MISSILE_PAD:
		scale = State.MissilePad.PAD_SCALE
	elif model.has("crowd"):
		scale = MechaRig.scale_for(b.kind) if b.mech else .86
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
	if not b.locks.is_empty() and b.kind in [R.MORTAR,R.ARTILLERY,R.FLAK,R.COMMANDER]:
		var target: State.Body = state.bodies.get(b.locks.values()[0])
		if target:
			direction = Sim.tangent(normal,target.up)
	var frame := Sim.frame(normal,direction)
	var origin := normal*(Sim.R+lift)
	if active:
		model.node.transform = Transform3D(frame,normal*(Sim.R+b.altitude))
	if active and model.marker==null:
		model.marker = Geo.ring(model.node,ring,Vector3.UP*.16,b.radius+.35,.058)
	if model.marker!=null:
		model.marker.visible = active
	if b.mech and _draw_mecha(b,model,active):
		return
	if b.melee and _draw_vanguard(b,model,active):
		return
	if b.burrow and _draw_burrower(b,model,active):
		return
	if b.pad and _draw_missile_pad(b,model,active):
		return
	if b.turret:
		_draw_tank(b,model)
		return
	var sizes := Vector3(scale,scale*maxf(.07,b.built),scale)
	var jointed := b.titan or b.illusion or (b.kind>=R.TRUCK and b.kind<=R.RECON)
	var limit := 0 if models.size()>600 else (8 if models.size()>R.crowd_limit else 24)
	if jointed and view.distance<=90. and (b.titan or b.kind==R.TRUCK or (rig_count<limit and (model.has("rig") or rig_created<2))):
		var rig := _rig(model,b,model.asset)
		rig_count += 1
		model.node.transform = Transform3D(frame,normal*(Sim.R+b.altitude))
		rig.root.visible = true
		rig.root.position.y = lift-b.altitude
		rig.root.scale = sizes
		var age := state.time+tank_phase-b.cargo_started
		var shot_age: float = time-model.get("last_shot",-10.)
		if b.titan and b.transition>0.:
			var t := clampf(1.5-b.transition+state.time,0.,1.5)
			rig.sample(false,0.,-1.,"fold",minf(.75,t))
			rig.root.scale *= lerpf(1.,.42,smoothstep(.35,1.5,t))
			if t>.75 and not _custom_scene(state.sides[b.team].variant,false):
				if not model.has("shell"):
					var slug: String = R.HQ[state.sides[b.team].variant]
					var shell := Visual.new(library.robot(slug,0))
					model.node.add_child(shell.model)
					if b.team==1:
						shell.set_team_color(Color(R.COLORS[1]))
					model.shell = shell
				model.shell.model.visible = true
				model.shell.controller.transition("fold",2.*(1.5-t))
				model.shell.model.position.y = 0.
				model.shell.model.scale = Vector3.ONE*lerpf(.1,1.03,smoothstep(.75,1.47,t))
				rig.root.visible = t<1.27
		elif b.kind==R.TRUCK and age<3.:
			rig.sample(false,0.,-1.,"deploy" if age<1.5 else "fold",fmod(age,1.5))
		else:
			rig.sample(b.walking(),motion_delta*b.pace(),shot_age,"",0.)
		if b.kind==R.TRUCK:
			for i in model.passengers.size():
				model.passengers[i].visible = i<b.cargo.size()
		return
	if model.has("rig"):
		model.rig.root.visible = false
	if model.has("shell"):
		model.shell.model.visible = false
	var batch := _batch_mesh(model.asset,2 if b.decoy else b.team,lod)
	batch_counts[batch].append(Transform3D(frame.scaled_local(sizes),origin))

func _flush_batches() -> void:
	for batch: MultiMesh in batch_counts:
		var transforms: Array = batch_counts[batch]
		if transforms.size()>batch.instance_count:
			batch.instance_count = nearest_po2(transforms.size())
		for i in transforms.size():
			batch.set_instance_transform(i,transforms[i])
		if batch.visible_instance_count!=transforms.size():
			batch.visible_instance_count = transforms.size()
		transforms.clear()

func _init(match_state: State,root_node: Node3D,fx: Node3D,sound: Sound,orbit: Orbit) -> void:
	audio = sound
	world = root_node
	effects = fx
	combat_fx = CombatFX.new(fx)
	state = match_state
	skill_visuals = SkillVisuals.new(state,fx,models)
	skill_visuals.warm_up(orbit.camera)
	skill_visuals.warm.add_child(VanguardRig.spark())
	skill_visuals.warm.add_child(BurrowerRig.warm_node())
	skill_visuals.warm.add_child(MissilePadRig.warm_node())
	view = orbit
	if state.bodies.size()>400:
		var seen := {}
		for b: State.Body in state.bodies.values():
			if b.platform and b.layer==R.AIR and not seen.has(b.kind):
				seen[b.kind] = true
				var slug: String = R.spec(b.kind).id
				for team in 2:
					_batch_mesh("plane:"+slug,team,2)
				_batch_mesh("thrust:"+slug,0,2)
				continue
			if (b.mech or R.robot(b.kind)) and not seen.has(b.kind):
				seen[b.kind] = true
				var slug: String = R.spec(b.kind).id
				for team in 2:
					_batch_mesh("crowd_"+slug,team,2)
				continue
			if b.platform or b.kind<R.TRUCK or b.kind>R.RECON or seen.has(b.kind):
				continue
			seen[b.kind] = true
			if b.turret:
				var is_rec := b.kind==R.RECON
				_tank_template(is_rec)
				for team in 2:
					_tank_batches(team,is_rec)
				continue
			var asset: String = R.ASSETS[b.kind-15]
			for team in 2:
				_batch_mesh(asset,team,2)
	if state.sides[0].variant==6:
		_batch_mesh("crowd_"+R.spec(3).id,2,2)
		_batch_mesh("wukong",2,2)
	for id in state.bodies:
		create(id,2 if state.bodies.size()>R.crowd_limit else 1)
	state.created.connect(create)
	state.removed.connect(remove)
	state.crashed.connect(_crash_blast)
	state.changed.connect(_swap)
	state.fired.connect(_shot)
	state.titan_strike.connect(_titan_strike)
	state.embarked.connect(_embarked)
	state.launched.connect(_recoil)
	state.hit.connect(_hit)
	state.melee_hit.connect(_blade_hit)
	state.drill_hit.connect(_drill_hit)
	state.icbm_spawned.connect(_on_icbm_spawned)
	state.icbm_exploded.connect(_on_icbm_exploded)
	for existing_flight in state.icbms:
		_on_icbm_spawned(existing_flight)
	state.strike.connect(_strike)
	state.skill_used.connect(_skill_used)
	ghost = art.root(world)
	footprint = Geo.ring(ghost,ring,Vector3.UP*.23,1.,.026)
	ghost.visible = false

func _custom_scene(variant: int,titan: bool,form := "",lod := 0) -> PackedScene:
	var key := "%d:%d:%s:%d" % [variant,int(titan),form,lod]
	if not custom_scenes.has(key):
		var path := TitanArt.scene_path(variant,titan,form,lod)
		custom_scenes[key] = library.scene(path) if not path.is_empty() else null
	return custom_scenes[key]

func _swap(id: int) -> void:
	remove(id)
	create(id)

func create(id: int,lod:=1) -> void:
	var b: State.Body = state.bodies[id]
	var model := {}
	if b.historical_companion:
		var base := art.root(world)
		var holder := art.root(base)
		holder.scale *= 0.42
		var custom := TitanArt.new()
		var owner_variant: int = state.sides[b.team].variant
		var drone := _custom_scene(owner_variant,true,"scarab_drone",lod)
		if drone and custom.attach(holder,drone,owner_variant,true,b.team,"scarab_drone"):
			model = {"node":base,"custom":custom,"holder":holder,"marker":Geo.ring(base,ring,Vector3.UP*.16,b.radius+.35,.058)}
			model.package_lod = lod
			model.package_scene = drone
			_register_model(model,b,id)
			return
		base.queue_free()
	if not b.decoy and not b.illusion and state.bodies.size()>R.crowd_limit and (R.robot(b.kind) or b.kind>=R.TRUCK):
		var pool_key := b.kind*2+b.team
		if recycled.has(pool_key) and not recycled[pool_key].is_empty():
			model = recycled[pool_key].pop_back()
			model.born = time
			model.last_shot = -10.
			models[id] = model
			return
	var command := b.kind==R.COMMANDER
	var variant := state.sides[b.team].variant
	var use_titan := b.titan or b.illusion
	var form: String = state.sides[b.team].historical_form if use_titan else ""
	var scene := _custom_scene(variant,use_titan,form,lod) if command or b.illusion else null
	if scene:
		var base := art.root(world)
		var custom := TitanArt.new()
		var holder := art.root(base)
		if custom.attach(holder,scene,variant,use_titan,b.team,form):
			model = {"node":base,"custom":custom,"holder":holder,"marker":Geo.ring(base,ring,Vector3.UP*.16,b.radius+.35,.058)}
			if command and R.historical_slugs.has(variant):
				model.package_lod = lod
				model.package_scene = scene
			if b.illusion:
				holder.scale = Vector3.ONE*(1.85/3.95)
			elif variant == R.CLASSIC and not b.titan:
				holder.position.y = .64
				model.pad = art.root(base)
				art.foundation(model.pad,b.team,3.62)
				Geo.ring(model.pad,art.lights[b.team],Vector3.UP*.69,2.78,.046)
		else:
			base.queue_free()
	if not model.is_empty():
		_register_model(model,b,id)
		return
	if b.installation and StationArt.available(b.kind):
		var base := art.root(world)
		var pivot := art.root(base)
		if state.bodies.size()>R.crowd_limit:
			lod = 2
		var station := StationArt.new(pivot,b.kind,b.team,lod,library)
		if b.kind==R.MINE and b.layer==R.WATER:
			art.offshore(pivot,b.team)
		model = {"node":base,"pivot":pivot,"station":station,"lod":lod,"marker":Geo.ring(base,ring,Vector3.UP*.16,b.radius+.35,.058)}
	elif R.BAY_MODELS.has(b.kind):
		var base := art.root(world)
		var pivot := art.root(base)
		var bay := Bay.new(pivot,b.kind,b.team,lod,library)
		var marker := Geo.ring(base,ring,Vector3.UP*.16,b.radius+.35,.058)
		if b.kind==R.DOCK:
			marker.position += State.Harbor.SLIP_CENTER
			marker.scale = Bay.SLIP/(b.radius+.35)
			marker.scale.y = 1.
		model = {"node":base,"pivot":pivot,"bay":bay,"lod":lod,"marker":marker}
	elif b.platform:
		var base := art.root(world)
		var fleet := FleetArt.new()
		fleet.root = base
		fleet.library = library
		model = {"node":base,"fleet":fleet,"marker":_fleet_marker(base,b.radius+.35)}
		if b.layer==R.AIR:
			model.plane = R.spec(b.kind).id
			model.kind = b.kind
			model.team = b.team
	elif b.kind in [R.MISSILEWORKS,R.AIRBASE]:
		var base := art.root(world)
		model = {"node":base,"pivot":art.root(base),"marker":Geo.ring(base,ring,Vector3.UP*.16,b.radius+.35,.058)}
	elif b.mech or (R.robot(b.kind) and not b.illusion and (b.melee or b.decoy or state.bodies.size()>R.crowd_limit)):
		var base := art.root(world)
		model = {"node":base,"crowd":true,"asset":"crowd_"+R.spec(b.kind).id,"marker":null}
		if b.decoy and state.commander(b.team).titan:
			model.asset = "wukong"
	elif b.kind==R.BURROWER:
		var base := art.root(world)
		model = {"node":base,"asset":"crowd_burrower","marker":null}
	elif b.kind==R.MISSILE_PAD:
		var base := art.root(world)
		model = {"node":base,"asset":"crowd_missile_pad","marker":null}
	elif b.kind>=R.SILO and b.kind<=R.RECON:
		var base := art.root(world)
		model = {"node":base,"asset":"recon" if b.kind==R.RECON else R.ASSETS[b.kind-15],"born":time,"marker":null}
	elif b.kind==R.DRONE or R.building(b.kind):
		var base := art.root(world)
		var marker := Geo.ring(base,ring,Vector3.UP*.14,b.radius+.35,.058)
		if b.kind==R.DRONE:
			var worker := art.fabber(base,b.team)
			var beam := Geo.cylinder(world,art.lights[b.team],Vector3.ZERO,.086,1.,6,.43)
			beam.visible = false
			model = {"node":base,"marker":marker,"worker":worker,"beam":beam}
		elif b.kind==R.BARRACKS:
			var pivot := art.root(base)
			var rig := RobotFactoryRig.new(pivot,b.team,lod,library)
			model = {"node":base,"pivot":pivot,"factory_rig":rig,"marker":marker,"lod":lod}
		else:
			var pivot := art.root(base)
			var rotor := art.building(pivot,b.team,b.kind)
			if b.layer==R.WATER:
				art.offshore(pivot,b.team)
			model = {"node":base,"pivot":pivot,"rotor":rotor,"marker":marker}
	else:
		var fallback := mini(variant,R.CLASSIC)
		var hero := command or b.illusion
		var slug: String = ("titan" if fallback==R.CLASSIC else R.ASSETS[20+fallback]) if use_titan else R.HQ[fallback]
		var spec: Dictionary = {"id":slug,"width":b.radius,"alt":0.,"weapons":b.guns} if hero else R.spec(b.kind)
		var unit_scale := TitanArt.default_scale(fallback,use_titan)*(1.85/3.95 if b.illusion else 1.) if hero else (.86 if R.robot(b.kind) else 1.)
		model = make_robot(world,spec,0 if hero else lod,unit_scale)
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
	if model.has("plane"):
		if distant_view:
			node.visible = false
	elif model.has("asset") and b.mobile() and b.kind!=R.COMMANDER:
		if not b.decoy and not b.illusion and (R.robot(b.kind) or b.kind>=R.TRUCK):
			model.pool_key = b.kind*2+b.team
		if distant_view:
			node.visible = false
	else:
		distant_models[id] = true
	node.name = "%s_%d" % [R.NAMES[b.kind],id]
	node.transform = Bay.dock_pose(b.up,b.forward) if b.kind==R.DOCK else Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))
	models[id] = model

func _quiet(model: Dictionary) -> void:
	if model.has("bay"):
		model.bay.quiet()
	if model.has("station"):
		model.station.quiet()
	if model.has("factory_rig"):
		model.factory_rig.production.quiet()
	if model.has("custom") and model.custom.controller:
		model.custom.controller.cancel_event()
	if model.has("visual"):
		for gun in model.visual.weapons.values():
			gun.cancel_event()
	if model.has("fleet"):
		model.fleet.quiet()
	if model.has("rig") and model.rig.has_method("hide"):
		model.rig.hide()

func remove(id: int) -> void:
	distant_models.erase(id)
	var old: Dictionary = models[id]
	if state.fleet.crashes.has(id) and old.has("fleet") and old.node.visible:
		# Khi bị hạ, kể cả máy bay vẽ gộp cũng chuyển sang rig death_crash.
		var fleet: FleetArt = old.fleet
		if old.get("batched",false):
			old.node.transform = old.flight_pose
		if not fleet.model:
			fleet._load(old,2)
		fleet.model.visible = true
		old.marker.visible = false
		var impact: Vector3 = state.fleet.crashes[id].up
		old.fleet.fall(0.,state.terrain.surface(impact))
		falling[id] = old
		models.erase(id)
		return
	if old.has("pool_key") and state.bodies.size()>R.crowd_limit and (not old.has("rig") or old.rig is MechaRig):
		var key: int = old.pool_key
		if not recycled.has(key):
			recycled[key] = []
		if recycled[key].size()<(2 if old.has("rig") else 24):
			old.node.visible = false
			if old.has("rig"):
				old.rig.root.visible = false
			if old.marker!=null:
				old.marker.visible = false
			recycled[key].append(old)
			models.erase(id)
			return
	if models[id].has("beam"):
		models[id].beam.queue_free()
	if models[id].has("dish"):
		models[id].dish.queue_free()
	models[id].node.queue_free()
	models.erase(id)

func _crash_blast(up: Vector3) -> void:
	var center := state.terrain.surface(up)
	# Mô phỏng vừa xóa sự kiện va chạm. Chốt đúng khung cuối dù một
	# khung hình vừa chạy nhiều bước vật lý, rồi nổ tại lõi trên GLB.
	for id in falling.keys():
		if not state.fleet.crashes.has(id):
			var wreck: Dictionary = falling[id]
			wreck.fleet.fall(State.Platform.CRASH_TIME,center)
			center = wreck.fleet.point("CoreBlastOrigin",center)
			wreck.node.queue_free()
			falling.erase(id)
			break
	if not view.visible(center) or view.distance>340.:
		return
	_flash(center,rifle_cyan,4.2,.28)
	_flash(center,amber,3.2,.62,up*4.)
	var wave := Geo.ring(effects,rifle_cyan,Vector3.ZERO,1.,.045)
	wave.transform = Transform3D(Sim.frame(up,Vector3.RIGHT),center)
	shockwaves.append({"ring":wave,"age":0.})
	audio.cue("burst")
	if view.camera.is_position_in_frustum(center):
		view.trigger_shake(.5,.32)

func _wrecks(dt: float) -> void:
	for id in falling.keys():
		var wreck: Dictionary = falling[id]
		if state.fleet.crashes.has(id):
			var crash: Dictionary = state.fleet.crashes[id]
			wreck.fleet.fall(State.Platform.CRASH_TIME+state.time-crash.at,state.terrain.surface(crash.up))
		else:
			wreck.node.queue_free()
			falling.erase(id)
	for i in range(shockwaves.size()-1,-1,-1):
		var entry := shockwaves[i]
		entry.age += dt
		if entry.age>=.55:
			entry.ring.queue_free()
			shockwaves.remove_at(i)
		else:
			entry.ring.scale = Vector3.ONE*lerpf(.5,State.FleetOps.CRASH_RADIUS,entry.age/.55)

func _embarked(id: int) -> void:
	var passenger: State.Body = state.bodies.get(id)
	combat_fx.cancel(passenger)
	for i in range(traces.size()-1,-1,-1):
		if traces[i].get("follow")==passenger:
			traces[i].node.queue_free()
			traces.remove_at(i)

func _flash(pos: Vector3,mat: Material,size: float,life: float,velocity:=Vector3.ZERO) -> void:
	if models.size()>R.crowd_limit and mat is StandardMaterial3D and size<1.9 and mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED:
		combat_fx.flash(pos,mat.albedo_color,size,life,velocity)
	else:
		super._flash(pos,mat,size,life,velocity)

func _titan_strike(id: int,direction: Vector3) -> void:
	var model: Dictionary = models.get(id,{})
	if not model.has("custom"):
		return
	if model.custom.clips.has("melee"):
		model.custom.trigger("melee")
	else:
		model.strike_time = state.time
		model.strike_dir = direction

func _shot(id: int,channel: String,target: int,seconds: float) -> void:
	if models.size()>600 and view.distance>72. and not state.bodies[id].titan and not state.bodies[id].illusion and state.bodies[id].lock_until<=state.time:
		return
	var b: State.Body = state.bodies[id]
	# Khi dùng lưới đám đông, xe lấy độ giật trực tiếp từ TankAim.
	# Không tra mục tiêu hoặc tạo hiệu ứng ngoài tầm hiển thị.
	if models.has(id) and models[id].node.visible and not (b.hidden and b.team!=0):
		var model: Dictionary = models[id]
		if model.has("custom"):
			model.custom.trigger("fire",channel)
		elif model.has("visual") and not model.visual.fire(channel):
			model.visual.fire("ground")
	if models.size()>600 and not b.titan and not b.illusion and b.lock_until<=state.time:
		if view.distance>72. or traces.size()+combat_fx.flying>=32:
			return
	var victim: State.Body = state.bodies[target]
	if b.hidden and b.team!=0:
		return
	if b.titan or (b.kind>=R.TRUCK and not b.mech and not b.turret) or b.illusion:
		_recoil(id)
	if b.lock_until>state.time:
		skill_visuals.trace(b.center(),victim.center())
	var dense := models.size()>R.crowd_limit
	if view.distance>(72. if dense else 260.) or traces.size()+combat_fx.flying>=(20 if R.lite else (32 if dense else 90)):
		return
	if not models.has(id) or not models[id].node.visible or not view.visible(b.center()):
		return
	if models[id].has("station"):
		models[id].station.shot(b,self,victim,seconds)
		return
	if b.platform:
		var rig: FleetArt = models[id].fleet
		var muzzle := b.center()
		var plane: Dictionary = models[id]
		if plane.get("batched",false):
			muzzle = plane.flight_pose*aircraft_ports[plane.plane].get(b.platform.port,Vector3.ZERO)
		else:
			muzzle = rig.point(b.platform.port,muzzle)
		var rocket := b.platform.rocket
		var torpedo := b.platform.port.begins_with("Sea")
		if torpedo:
			muzzle = muzzle.normalized()*(Sim.R+.12)
		var arc := .04 if not rocket or torpedo else (4. if b.kind==R.SUB else 1.2)
		var spread := b.forward.cross(b.up)*sin(state.time*70.)*.45 if b.platform.port=="OuterPodMuzzle" else Vector3.ZERO
		_tracer(muzzle,victim,hot if b.team else (amber if rocket else rifle_cyan),.17 if rocket else .072,arc,seconds,spread)
		if rocket and not dense:
			traces.back().trail = foam if torpedo else exhaust
			traces.back().jitter = spread
		_flash(muzzle,rifle_gold,.15,.06)
		audio.cue(channel)
		return
	if b.mech:
		var rig: MechaRig = models[id].get("rig")
		var muzzle := b.center()
		if rig and rig.root.visible and rig.ports.has(b.mech.port):
			muzzle = rig.ports[b.mech.port].global_position
		var rocket := b.mech.port.begins_with("Air") or b.mech.port.begins_with("Missile")
		_tracer(muzzle,victim,hot if b.team else amber,.15 if rocket else .085,.65 if rocket else .04,seconds)
		_flash(muzzle,rifle_gold,.14,.05)
		audio.cue(channel)
		return
	if b.turret:
		var model: Dictionary = models[id]
		var is_recon := b.kind==R.RECON
		var rig: TankRig = model.rig if model.has("rig") and model.rig.root.visible else _tank_template(is_recon)
		# Tín hiệu bắn đến trước khung vẽ kế tiếp. Cập nhật cả thân và tháp
		# ngay tại đây để xe đang chạy không bắn từ vị trí của khung trước.
		rig.place(b,0.,state.time)
		if TankRig.diagnostics:
			var turret := rig.joints[1]
			var dir := Sim.tangent(b.up,victim.center()-turret.global_position)
			var aim: Vector3 = (victim.center()-turret.global_position).normalized()
			print("TANK FIRE t=%.3f id=%d moving=%s error=%.3f target_el=%.2f pitch=%.2f main=%s coax=%s" % [
				state.time,id,b.moving,rad_to_deg(dir.angle_to(turret.global_basis.z)),
				rad_to_deg(asin(clampf(aim.dot(b.up),-1.,1.))),rad_to_deg(b.turret.elevation),
				rig.tips[0].global_position,rig.tips[1].global_position])
		if is_recon:
			# Súng trường liên thanh 2 nòng luân phiên từ GroundMuzzleL / GroundMuzzleR:
			# vệt đạn mảnh dài (tracer) vàng sáng - xanh cyan, tia lửa đầu nòng nhỏ gọn.
			var tip_i := clampi(b.turret.last_muzzle,0,rig.tips.size()-1)
			var muzzle: Vector3 = rig.tips[tip_i].global_position
			var jacket_mat := hot if b.team else rifle_cyan
			var jitter := Vector3(randf_range(-.16,.16),randf_range(-.12,.12),randf_range(-.16,.16))
			_tracer(muzzle,victim,jacket_mat,.036,.015,seconds,jitter,true)
			_flash(muzzle,rifle_gold,.085,.042)
			_flash(muzzle,jacket_mat,.055,.032)
			audio.cue(channel)
			return
		var mat := hot if b.team else amber
		for i in rig.tips.size():
			var muzzle := rig.tips[i].global_position
			_tracer(muzzle,victim,mat,.19 if i==0 else .08,.27 if i==0 else .07,seconds)
			_flash(muzzle,light,.31 if i==0 else .16,.09)
		audio.cue(channel)
		return
	if models[id].has("asset") or models[id].has("custom"):
		_tracer(b.center(),victim,hot if b.team else amber,.21,10. if b.kind==R.MORTAR else .7,seconds)
		audio.cue("artillery" if b.kind==R.MORTAR else channel)
		return
	fire_visual(models[id],2 if b.kind==R.LEVIATHAN else b.kind,channel,victim.center(),seconds,b.team==1,victim,false)

func _tracer(start: Vector3,victim: State.Body,mat: StandardMaterial3D,radius: float,arc: float,span: float,jitter:=Vector3.ZERO,rifle:=false) -> void:
	if models.size()>R.crowd_limit:
		combat_fx.fire(start,victim,mat,radius,arc,span,jitter,rifle_gold.albedo_color if rifle else Color.TRANSPARENT)
		return
	var node := Geo.ball(effects,mat,start,radius)
	var trace := {"node":node,"start":start,"end":victim.center()+jitter,"arc":arc,"time":0.,"span":span,"follow":victim}
	if rifle:
		var core := Geo.ball(node,rifle_gold,Vector3.ZERO,.025)
		core.scale = Vector3(.82,.82,1.35)
		trace.jitter = jitter
		trace.stretch = Vector3(.52,.52,28.)
	traces.append(trace)

func _skill_used(id: int) -> void:
	if not models.has(id):
		return
	var unit = state.bodies.get(id)
	var hero: String = R.TITANS[state.sides[unit.team].variant].to_lower() if unit else ""
	if models[id].has("custom"):
		if unit and state.sides[unit.team].historical_top:
			var clip: String = state.sides[unit.team].historical_clip
			if not unit.titan:
				if not clip.is_empty() and models[id].custom.clips.has(clip):
					models[id].custom.trigger(clip)
				else:
					models[id].custom.command_fire(hero)
			else:
				models[id].custom.trigger_any([clip,"skill","fire_ground","deploy"])
		elif unit and not unit.titan and state.sides[unit.team].commander_skill:
			models[id].custom.command_fire(hero)
		else:
			models[id].custom.trigger("skill")
	elif models[id].has("visual") and unit and not unit.titan and state.sides[unit.team].commander_skill:
		if not models[id].visual.fire(StringName(hero)):
			models[id].visual.fire(&"ground")

func _strike(start: Vector3,point: Vector3,team: int,seconds: float) -> void:
	var node := Geo.ball(effects,hot if team else amber,start,1.74)
	Geo.ball(node,light,Vector3.BACK*.52,1.25)
	traces.append({"node":node,"start":start,"end":point,"arc":175.,"time":0.,"span":seconds,"follow":null,"strike":true})
	audio.cue("artillery")

func _hit(point: Vector3,dead: bool,light_hit:=false) -> void:
	if sparks.size()+combat_fx.flashing<(16 if R.lite else (24 if models.size()>R.crowd_limit else 100)) and view.distance<(72. if models.size()>R.crowd_limit else 300.) and view.camera.is_position_in_frustum(point) and view.visible(point):
		if light_hit and not dead:
			_rifle_impact(point)
		else:
			_impact(point,dead)

# Dùng chính mô hình xưởng và trục +Z như khi xây xong. Hai ray đánh dấu
# hành lang phải để trống, mũi tên ở giữa chỉ chiều tàu rời xưởng.
func _dock_preview() -> void:
	dock_ghost = art.root(ghost)
	Bay.new(dock_ghost,R.DOCK,0,2,library)
	for part: MeshInstance3D in dock_ghost.find_children("*","MeshInstance3D",true,false):
		part.material_override = dock_tint
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Tọa độ tương đối với tâm xưởng, các hằng số đường đi tính từ móc ven bờ.
	var gate := State.Harbor.SPAWN_Z
	var length := State.Harbor.EXIT_LENGTH-State.Harbor.SHORE_OFFSET-gate
	var arrow := State.Harbor.PILOT-State.Harbor.SHORE_OFFSET
	for side in [-1,1]:
		var x: float = side*State.Harbor.EXIT_CLEARANCE_RADIUS
		Geo.box(dock_ghost,lane_tint,Vector3(x,.27,gate+length*.5),Vector3(.22,.08,length)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		Geo.box(dock_ghost,lane_tint,Vector3(side*1.8,.3,arrow-2.),Vector3(.64,.1,5.6)).rotation.y = -side*.77
	Geo.box(dock_ghost,lane_tint,Vector3(0,.30,arrow-8.),Vector3(.6,.1,15.6))

func _robot_factory_preview() -> void:
	robot_factory_ghost = art.root(ghost)
	var mesh_root := library.robot("robot_factory",0).instantiate() as Node3D
	Production.new(mesh_root)
	robot_factory_ghost.add_child(mesh_root)
	for part: MeshInstance3D in robot_factory_ghost.find_children("*","MeshInstance3D",true,false):
		part.material_override = dock_tint
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sp := RobotFactoryRig.spawn_local()
	var ex := RobotFactoryRig.exit_local()
	var lane_len := maxf(3.0,ex.z-sp.z+3.2)
	var lane_mid := (sp.z+ex.z+3.2)*.5
	for side in [-1.,1.]:
		Geo.box(robot_factory_ghost,lane_tint,Vector3(side*1.55,.22,lane_mid),Vector3(.12,.06,lane_len)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		Geo.box(robot_factory_ghost,lane_tint,Vector3(side*.65,.24,ex.z+2.2),Vector3(.3,.08,1.9)).rotation.y = -side*.77
	Geo.box(robot_factory_ghost,lane_tint,Vector3(0,.24,lane_mid),Vector3(.24,.08,lane_len-.8))

func preview(kind: int,info: Dictionary) -> void:
	ghost.visible = kind>=0 and not info.is_empty() and not info.point.is_zero_approx()
	if not ghost.visible:
		return
	var p: Vector3 = info.point
	var radius: float = R.RADIUS[kind]
	ghost.transform = Transform3D(Sim.frame(p,info.get("forward",Vector3.BACK)),state.terrain.surface(p))
	footprint.position = Vector3.UP*.23
	footprint.scale = Vector3(radius,1.,radius)
	if kind==R.DOCK:
		ghost.transform = Bay.dock_pose(p,info.get("forward",Vector3.BACK))
		footprint.position += State.Harbor.SLIP_CENTER
		footprint.scale = Bay.SLIP
	elif R.BAY_MODELS.has(kind) and not facility_ghosts.has(kind):
		var bay := Bay.new(ghost,kind,0,2,library)
		for part: MeshInstance3D in bay.root.find_children("*","MeshInstance3D",true,false):
			part.material_override = dock_tint
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		facility_ghosts[kind] = bay.root
	var allowed: bool = info.error==""
	footprint.material_override = ring if allowed else hot
	if StationArt.available(kind) and not facility_ghosts.has(kind):
		var preview_rig := StationArt.new(ghost,kind,0,2,library)
		for part: MeshInstance3D in preview_rig.root.find_children("*","MeshInstance3D",true,false):
			part.material_override = dock_tint
		facility_ghosts[kind] = preview_rig.root
	if FACILITIES.has(kind) and not facility_ghosts.has(kind):
		var slug: String = FACILITIES[kind]
		var scene: PackedScene = library.robot(slug,2)
		var building: Node3D = scene.instantiate()
		Production.new(building)
		for part: Node3D in building.find_children("*","Node3D",true,false):
			if part.name in [&"MissileRoot",&"ExhaustPlume"]:
				part.visible = false
		ghost.add_child(building)
		if kind==R.MISSILE_PAD:
			building.scale = Vector3.ONE*State.MissilePad.PAD_SCALE
		for part: MeshInstance3D in building.find_children("*","MeshInstance3D",true,false):
			part.material_override = dock_tint
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		facility_ghosts[kind] = building
	for code in facility_ghosts:
		facility_ghosts[code].visible = code==kind
	if kind==R.DOCK or kind==R.BARRACKS or facility_ghosts.has(kind):
		if kind==R.DOCK and not dock_ghost:
			_dock_preview()
		elif kind==R.BARRACKS and not robot_factory_ghost:
			_robot_factory_preview()
		dock_tint.albedo_color = Color("23ef8fa8") if allowed else Color("ff3649be")
		if kind==R.DOCK:
			dock_tint.albedo_color.a = .24
		lane_tint.albedo_color = Color("60ffb3") if allowed else Color("ff4343")
		footprint.material_override = lane_tint
	if dock_ghost:
		dock_ghost.visible = kind==R.DOCK
	if robot_factory_ghost:
		robot_factory_ghost.visible = kind==R.BARRACKS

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
			var dish: Node3D
			if model.has("station"):
				if not model.node.visible or tower.installation.phase not in [State.Installation.OPENING,State.Installation.UP]:
					continue
			else:
				if not model.has("dish"):
					model.dish = _dish()
				dish = model.dish
			var turn := tower.forward.rotated(tower.up,time*.8)
			var focus: State.Body = state.bodies.get(tower.service_target)
			if focus and focus!=tower:
				turn = Sim.tangent(tower.up,focus.up)
			var axis := (tower.up*.69+turn*.72).normalized()
			var src: Vector3
			if dish:
				dish.transform = Transform3D(Sim.frame(axis,tower.up),tower.up*(Sim.R+tower.altitude+4.14))
				dish.visible = true
				src = dish.position+axis*1.04
			else:
				src = model.station.parts.AssistBeamOrigin.global_position
			var target := focus
			if not tower.service_active or not state._can_service(tower,target):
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
			if target.demolishing:
				tint = Color("ff784a")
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
	if view.distance>=210. and deposits.is_empty():
		return
	var camera := view.camera
	for i in state.deposits.size():
		var up := state.deposits[i]
		var show_it := view.distance<210. and not state.owners.has(i) and up.dot(view.axes.y)>.84
		if show_it:
			show_it = camera.is_position_in_frustum(state.ore_positions[i]-.9*up)
		if show_it and not deposits.has(i):
			var node: Node3D = art.ore(world) if spare_ores.is_empty() else spare_ores.pop_back()
			node.visible = true
			node.transform = Transform3D(Sim.frame(up,Vector3.BACK),state.terrain.surface(up))
			deposits[i] = node
		elif not show_it and deposits.has(i):
			var node: Node3D = deposits[i]
			if spare_ores.size()<32:
				node.visible = false
				spare_ores.append(node)
			else:
				node.queue_free()
			deposits.erase(i)

# Đội hình đông chỉ dùng rig riêng khi nhìn gần, chọn máy bay, cất/hạ cánh
# hoặc rơi. Thân và luồng phụt ở xa dùng cùng lưới GLB, đạn vẫn theo từng nòng.
func _draw_air_batch(b: State.Body,model: Dictionary,pose: Transform3D) -> void:
	if not model.has("air_batch"):
		model.air_batch = _batch_mesh("plane:"+model.plane,b.team,2)
		model.thrust_batch = _batch_mesh("thrust:"+model.plane,0,2)
	var rig: FleetArt = model.fleet
	if rig.model and rig.model.visible:
		rig.quiet()
		rig.model.visible = false
		rig.last_forward = Vector3.ZERO
	model.batched = true
	batch_counts[model.air_batch].append(pose)
	if b.walking():
		batch_counts[model.thrust_batch].append(pose)

func _titan_pace(b: State.Body) -> float:
	return b.pace()*(R.TITAN_PACE if b.titan else 1.)

func update(dt: float,selected: Array,inspected: int,speed: float,phase:=0.) -> void:
	time += dt
	_wrecks(dt)
	motion_delta = dt
	animation_speed = speed
	tank_phase = phase
	skill_visuals.update(speed,view,phase)
	rig_count = 0
	aircraft_rigs = 0
	mecha_count = 0
	swords = 0
	drills = 0
	rig_created = 0
	_ores()
	var swaps := 0
	var crowded := models.size()>R.crowd_limit
	var viewport := view.camera.get_viewport().get_visible_rect().grow(90.)
	var frame_id := Engine.get_process_frames()
	var near_limit := pow((view.distance*1.65+20.)/Sim.R,2.)
	var target_up := view.axes.y
	var camera := view.camera
	var eye := camera.global_position
	var axes := camera.global_basis.transposed()
	var half := camera.get_viewport().get_visible_rect().size*.5
	var focal := half.y/tan(deg_to_rad(camera.fov)*.5)
	var marked := {}
	if crowded:
		for uid in selected:
			marked[uid] = true
		for uid in group:
			marked[uid] = true
	# Sau khung chuyển sang ký hiệu chiến thuật, bỏ qua các lưới quân đã ẩn.
	var far_now := crowded and view.distance>72.
	var ids := distant_models.keys() if far_now and distant_view else models.keys()
	distant_view = far_now
	for id in ids:
		var b: State.Body = state.bodies[id]
		var model: Dictionary = models[id]
		if crowded and not distant_models.has(id) and (far_now or b.up.distance_squared_to(target_up)>near_limit):
			b.shot_visible = false
			if model.node.visible:
				model.node.visible = false
				_quiet(model)
			continue
		if model.has("dish"):
			model.dish.visible = false
		var small := crowded and b.kind!=R.COMMANDER and not b.structure and b.radius<8.
		var visible := b.riding<0 and (b.team==0 or not b.hidden) and view.distance<=(72. if small else 420.)
		if visible and small:
			# Dùng chung ma trận camera cho cả đội, loại điểm ngoài màn hình trước.
			var point := b.center()
			var local := axes*(point-eye)
			b.projected_frame = frame_id
			if local.z<-.01:
				var pixel := half-Vector2(local.x,-local.y)*(focal/local.z)
				b.projected = Vector3(pixel.x,pixel.y,local.z)
				visible = viewport.has_point(pixel)
			else:
				b.projected = Vector3.ZERO
				visible = false
			if visible:
				point += b.up*2.
				var ray := eye-point
				var closest := point+ray*clampf(-point.dot(ray)/maxf(ray.length_squared(),.000001),0.,1.)
				visible = closest.length_squared()>=(Sim.R-.12)*(Sim.R-.12)
		elif visible:
			visible = view.visible(model.node.position if b.kind==R.DOCK else b.center()+b.up*2.)
		if visible and swaps<5 and R.robot(b.kind) and not b.mech and not b.melee and not b.illusion and not b.decoy and model.has("crowd")!=crowded:
			remove(id)
			create(id)
			model = models[id]
			swaps += 1
		if visible and model.has("package_lod") and swaps<3 and b.transition<=0 and not model.custom.controller.pending:
			# Không tạo lại rig khi các mức chi tiết cùng trỏ về LOD0.
			var current: int = model.package_lod
			var wanted := current
			if view.distance>145.:
				wanted = 2
			elif view.distance<48.:
				wanted = 0
			elif (current==0 and view.distance>55.) or (current==2 and view.distance<105.):
				wanted = 1
			if wanted!=current:
				var form: String = "scarab_drone" if b.historical_companion else state.sides[b.team].historical_form
				var next := _custom_scene(state.sides[b.team].variant,b.titan or b.historical_companion,form,wanted)
				if next and next!=model.package_scene:
					remove(id)
					create(id,wanted)
					model = models[id]
					swaps += 1
				else:
					model.package_lod = wanted
		if visible and not crowded and b.kind!=R.COMMANDER and model.has("lod") and swaps<3:
			# Xưởng tàu chiếm hàng trăm pixel ngay cả ở góc toàn bến.
			var distance := view.distance*.45 if b.kind==R.DOCK else view.distance
			var wanted: int = 2 if distance>145. else (1 if distance<105. else model.lod)
			if (model.has("station") or model.has("bay")) and distance<105.:
				wanted = 0 if distance<48. else (1 if distance>55. else mini(model.lod,1))
			if wanted!=model.lod:
				remove(id)
				create(id,wanted)
				model = models[id]
				swaps += 1
		# Chỉ ẩn bản thật trong lúc bản trên bàn lắp đang đi qua cửa.
		if visible and b.launch_yard>=0:
			var yard: State.Body = state.bodies.get(b.launch_yard)
			if yard and not yard.demolishing and state.time-yard.rollout_start<Bay.handoff(yard.kind):
				visible = not models.has(yard.id) or not models[yard.id].node.visible
		b.shot_visible = visible
		var node: Node3D = model.node
		if node.visible!=visible:
			node.visible = visible
			if not visible:
				_quiet(model)
			if not model.has("asset"):
				node.process_mode = Node.PROCESS_MODE_INHERIT if visible else Node.PROCESS_MODE_DISABLED
		if not visible and not model.has("worker"):
			continue
		if model.has("fleet"):
			var height: float = b.altitude+R.HEIGHT[b.kind] if b.layer==R.AIR else 0.
			var pose := Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+height))
			model.marker.visible = id==inspected or (marked.has(id) if crowded else selected.has(id))
			if b.layer==R.AIR:
				var rig: FleetArt = model.fleet
				var special: bool = model.marker.visible or model.get("taking_off",false) or rig.gear>0. or (b.platform.landing_order and not b.walking())
				if crowded and not special:
					var near := view.distance<38. and aircraft_rigs<6 and b.up.distance_squared_to(view.axes.y)*Sim.R*Sim.R<144.
					if not near or (not rig.model and rig_created>=2):
						model.flight_pose = pose
						_draw_air_batch(b,model,pose)
						continue
					aircraft_rigs += 1
					if not rig.model:
						rig_created += 1
				model.batched = false
				if rig.model:
					rig.model.visible = true
			node.transform = pose
			model.marker.position.y = .16-(R.HEIGHT[b.kind] if b.layer==R.AIR else 0.)
			var detail := Bay.fleet_detail(b.kind,view.distance,crowded and not model.marker.visible)
			model.fleet.update(state,b,detail,dt,state.time+tank_phase,speed)
		elif model.has("custom"):
			node.transform = Transform3D(Sim.frame(b.up,b.forward),b.up*(Sim.R+b.altitude))
			model.marker.visible = id==inspected or selected.has(id) or group.has(id)
			if model.has("pad"):
				var amount := smoothstep(0.,1.5,b.transition-state.time) if b.transition>0. else 1.0
				model.pad.scale = Vector3.ONE*maxf(.01,amount)
				model.holder.position.y = amount*.64
			model.custom.sync(b,state.time,speed,_titan_pace(b))
			if model.has("strike_time"):
				var age: float = state.time-model.strike_time
				var amount := smoothstep(0.,.08,age)*(1.-smoothstep(.08,.36,age))
				var local_dir: Vector3 = node.basis.inverse()*model.strike_dir
				model.holder.position = local_dir*(1.4*amount)
				model.holder.basis = Basis(Vector3.UP.cross(local_dir).normalized(),.22*amount)
				if age>=.36:
					model.erase("strike_time")
					model.erase("strike_dir")
		elif model.has("asset"):
			_draw_batch(b,model,id==inspected or (marked.has(id) if crowded else (selected.has(id) or group.has(id))))
		elif model.has("visual"):
			var visual: Visual = model.visual
			for gun in visual.weapons.values():
				gun.player.speed_scale = speed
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
				pose(model,b,state.bodies,b.kind,selected.has(id) or id==inspected,dt,b.altitude,switching,speed*(R.TITAN_PACE if b.titan else 1.))
				if not switching.is_empty():
					var progress := clampf(1.5-b.transition+state.time,0.,1.5)
					var variant := state.sides[b.team].variant
					visual.controller.transition(switching,progress if variant>=R.CLASSIC else minf(1.5,progress*2.))
					if variant<R.CLASSIC and progress>.55 and not _custom_scene(variant,not b.titan):
						if not model.has("partner"):
							var slug: String = R.HQ[variant] if b.titan else R.ASSETS[20+variant]
							var partner := Visual.new(library.robot(slug,0))
							model.node.add_child(partner.model)
							if b.team==1:
								partner.set_team_color(Color(R.COLORS[1]))
							model.partner = partner
						model.partner.controller.transition("fold" if b.titan else "deploy",clampf(2.*(progress-.75),0.,1.5))
						model.partner.model.scale = Vector3.ONE*(1.03 if b.titan else 1.85)*smoothstep(.55,1.05,progress)
						visual.model.visible = progress<.93
					else:
						visual.model.visible = true
						if model.has("rig"):
							model.rig.root.visible = false
				if model.has("wake"):
					model.wake.visible = b.walking()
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
				if target.work_active and R.dist(b.up,target.up)<target.radius+1.4:
					var src: Vector3 = model.worker.global_position
					var dest := state.terrain.surface(target.up,target.built*R.HEIGHT[target.kind]+.24)
					var axis := (src-dest).normalized()
					beam.visible = true
					beam.transform = Transform3D(Sim.frame(axis,Vector3.RIGHT).scaled_local(Vector3(1,src.distance_to(dest),1)),(src+dest)*.5)
		elif visible:
			model.marker.visible = id==inspected or group.has(id)
			model.pivot.scale.y = maxf(.09,b.built)
			if model.has("station"):
				model.station.sync(state,b,dt,speed)
			elif model.has("bay"):
				model.bay.sync(state,b,speed,art,view.distance,crowded)
			elif model.has("factory_rig"):
				model.factory_rig.sync(b,state.time,speed)
			elif b.kind==R.MINE:
				if b.complete() and not b.demolishing:
					model.rotor.rotation.y = time*.72

	_flush_batches()
	_scan_beams()
	var active_icbm_ids := {}
	for flight in state.icbms:
		var fid: int = int(flight.id)
		active_icbm_ids[fid] = true
		if not icbm_entities.has(fid):
			_on_icbm_spawned(flight)
		var flight_view := flight.duplicate()
		flight_view.elapsed = float(flight.elapsed) + tank_phase
		MissilePadRig.update_icbm_entity(icbm_entities[fid],flight_view)
		icbm_entities[fid].smoke.speed_scale = speed
	for fid: int in icbm_entities.keys():
		if not active_icbm_ids.has(fid):
			lingering_fx.append_array(MissilePadRig.release_icbm_entity(effects,icbm_entities[fid]))
			icbm_entities.erase(fid)
	for bi in range(strategic_blasts.size()-1,-1,-1):
		if MissilePadRig.update_strategic_explosion(strategic_blasts[bi],dt):
			strategic_blasts.remove_at(bi)
	for li in range(lingering_fx.size()-1,-1,-1):
		var item: Dictionary = lingering_fx[li]
		item.left = float(item.left)-dt
		if float(item.left)<=0.:
			if is_instance_valid(item.node):
				item.node.queue_free()
			lingering_fx.remove_at(li)
	for f in traces:
		if f.has("trail") and dt>0. and sparks.size()<130:
			_flash(f.node.position,f.trail,.14,.21)
		if f.has("strike") and dt>0:
			_flash(f.node.position,amber,1.55,.28)
			_flash(f.node.position,exhaust,2.4,1.1,f.node.position.normalized()*1.8)
			if f.time+dt>=f.span:
				_flash(f.end,light,13.,.20)
				_flash(f.end,hot,16.,.65)
				audio.cue("burst")
	combat_fx.update(dt,view.distance<=80.)
	_animate(dt)
