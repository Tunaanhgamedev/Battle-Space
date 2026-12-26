extends "res://scripts/unit_art.gd"

const BladeRig = preload("res://battle/vanguard_rig.gd")
var sim: Sim
var squad: Array[Dictionary] = []
var dummies: Array[Node3D] = []

func _init(state: Sim, root: Node3D, fx: Node3D, sound: Sound) -> void:
	sim = state
	audio = sound
	effects = fx
	sim.shot.connect(_shot)
	sim.impact.connect(_impact)
	for spec in Data.UNITS:
		if spec.id=="vanguard":
			var base := Node3D.new()
			root.add_child(base)
			squad.append({"rig":BladeRig.new(0,base,Color("2382ff")),
				"marker":Geo.ring(base,ring,Vector3.UP*.16,1.85,.058)})
		else:
			squad.append(make_robot(root,spec))
	for target in sim.targets:
		var model := _dummy(target.kind=="air")
		root.add_child(model)
		model.transform = Transform3D(Sim.frame(target.up,Vector3.BACK),target.center())
		dummies.append(model)
	update(0.0,[])

func _dummy(air: bool) -> Node3D:
	var node := Node3D.new()
	node.name = "AerialDrone" if air else "Target"
	if air:
		for side in [-1,1]:
			var pos := Vector3(side*1.41,0,0)
			Geo.box(node,red,pos*.74,Vector3(1.12,.43,.71))
			Geo.cylinder(node,dark,pos,.54,.31,10)
			Geo.ring(node,hot,pos+Vector3.UP*.15,.44,.064)
			Geo.cylinder(node,amber,pos-Vector3.UP*.35,.16,.42,8,2.0)
		Geo.cylinder(node,red,Vector3.ZERO,1.0,.74,8,.69)
		Geo.cylinder(node,dark,Vector3.UP*.39,.64,.21,8,.65)
		Geo.ball(node,hot,Vector3.UP*.56,.21)
	else:
		Geo.cylinder(node,dark,Vector3.DOWN*1.39,1.42,.35,8,.8)
		Geo.cylinder(node,red,Vector3.DOWN*1.14,1.06,.38,8,.78)
		Geo.cylinder(node,dark,Vector3.DOWN*.69,.42,1.03,8)
		Geo.ring(node,hot,Vector3.DOWN*1.45,1.63,.042)
	var disk := Node3D.new()
	node.add_child(disk)
	disk.rotation.x = .91
	var r := .76 if air else 1.16
	for layer in [[dark,1.0],[red,.91],[light,.66],[red,.46],[hot,.23]]:
		Geo.cylinder(disk,layer[0],Vector3.UP*(1.0-layer[1])*.46,r*layer[1],.34,16)
	return node

func update(dt: float, selected: Array) -> void:
	time += dt
	for i in squad.size():
		var robot := squad[i]
		var u := sim.units[i]
		if u.melee:
			robot.rig.show_pose(u,sim.time,1.)
			robot.marker.visible = selected.has(i)
		else:
			pose(robot,u,sim.targets,i,selected.has(i),dt)
	for j in dummies.size():
		var t := sim.targets[j]
		var node := dummies[j]
		node.visible = t.hp>0
		if t.kind=="air":
			node.position = t.center()+t.up*(.16*sin(time*2.25+j))
	_animate(dt)

func _shot(i: int,channel: String,finish: Vector3,duration: float) -> void:
	var robot := squad[i]
	fire_visual(robot,i,channel,finish,duration)
