extends RefCounted
## Procedural low-poly structures, built in local coordinates with +Y up.
const Geo = preload("res://scripts/geometry.gd")
const R = preload("res://battle/rules.gd")
var hull := Geo.paint(Color("d6e4ef"))
var alloy := Geo.paint(Color("60768c"))
var dark := Geo.paint(Color("1b2a40"))
var window := Geo.paint(Color("071423"))
var gold := Geo.paint(Color("ffb936"), true)
var copper := Geo.paint(Color("e77a26"))
var cyan := Geo.paint(Color("65fcea"),true)
var team := [Geo.paint(Color("1764d7")),Geo.paint(Color("d82929"))]
var lights := [Geo.paint(Color("65fcea"),true),Geo.paint(Color("ff7646"),true)]

func root(parent: Node3D,at:=Vector3.ZERO) -> Node3D:
	var node := Node3D.new()
	parent.add_child(node)
	node.position = at
	return node

func foundation(base: Node3D,team_id: int,radius: float) -> void:
	Geo.cylinder(base,dark,Vector3.UP*.12,radius,.60,12,.91)
	Geo.cylinder(base,team[team_id],Vector3.UP*.46,radius*.92,.21,12,.97)
	Geo.cylinder(base,alloy,Vector3.UP*.58,radius*.78,.16,12)
	for j in 4:
		var pad := root(base)
		pad.rotation.y = j*PI/2
		Geo.box(pad,lights[team_id],Vector3(0,.55,radius*.87),Vector3(.82,.12,.13))

func commander(base: Node3D,side: int) -> void:
	foundation(base,side,3.62)
	Geo.ring(base,lights[side],Vector3.UP*.68,2.78,.046)
	for s in [-1,1]:
		var x: float = s*2.28
		Geo.cylinder(base,dark,Vector3(x,1.83,-1.49),.48,2.90,6,.68)
		Geo.cylinder(base,hull,Vector3(x,3.31,-1.49),.39,1.27,6,.83)
		Geo.cylinder(base,team[side],Vector3(x,3.9,-1.49),.39,.42,6,.62)
		Geo.cylinder(base,dark,Vector3(x,4.6,-1.49),.085,1.35,6)
		Geo.ball(base,lights[side],Vector3(x,5.24,-1.49),.17)

func building(base: Node3D,side: int,kind: int) -> Node3D:
	foundation(base,side,R.RADIUS[kind])
	if kind==R.MINE:
		return _mine(base,side)
	if kind==R.POWER:
		return _power(base,side)
	if kind==R.DOCK:
		return _dock(base,side)
	return _factory(base,side)

func _dock(base: Node3D,side: int) -> Node3D:
	Geo.box(base,dark,Vector3(0,1.17,-2.1),Vector3(6.1,1.19,2.1))
	Geo.box(base,team[side],Vector3(0,1.94,-2.1),Vector3(6.4,.55,2.3))
	for sign_x in [-1,1]:
		var x: float = sign_x*3.02
		Geo.box(base,alloy,Vector3(x,.26,1.47),Vector3(1.24,.96,7.3))
		Geo.box(base,team[side],Vector3(x,.81,1.47),Vector3(1.1,.21,7.1))
		Geo.box(base,hull,Vector3(x,2.3,-.7),Vector3(.82,4.21,.79))
		Geo.box(base,lights[side],Vector3(x,.98,2.4),Vector3(.21,.11,4.5))
		Geo.cylinder(base,dark,Vector3(x,.12,4.9),.62,2.4,8)
		Geo.cylinder(base,gold,Vector3(x,1.39,4.9),.47,.14,8)
	Geo.box(base,team[side],Vector3(0,4.51,-.7),Vector3(7.1,.55,1.27))
	var hook := root(base,Vector3(0,4.26,-.7))
	Geo.box(hook,hull,Vector3.ZERO,Vector3(1.28,.48,1.45))
	Geo.box(hook,gold,Vector3.DOWN*.4,Vector3(.54,.52,.54))
	return hook

func offshore(base: Node3D,side: int) -> void:
	for i in 4:
		var arm := root(base)
		arm.rotation.y = i*PI*.5+PI*.25
		Geo.cylinder(arm,team[side],Vector3(0,.15,2.),.54,1.31,8)
		Geo.cylinder(arm,gold,Vector3(0,.82,2.),.43,.14,8)
		Geo.box(arm,alloy,Vector3(0,.49,1.5),Vector3(.78,.35,1.16))

func _mine(base: Node3D,side: int) -> Node3D:
	Geo.cylinder(base,dark,Vector3.UP*.97,1.52,.66,10,.81)
	Geo.cylinder(base,gold,Vector3.UP*1.3,1.20,.22,10)
	var rig := root(base,Vector3.UP*1.47)
	Geo.cylinder(rig,team[side],Vector3.ZERO,1.39,.31,10,.93)
	Geo.cylinder(rig,window,Vector3.UP*.19,1.10,.17,10,1.)
	Geo.cylinder(rig,copper,Vector3.UP*.59,.67,.86,8,.31)
	Geo.cylinder(rig,gold,Vector3.UP*.98,.37,.23,8,.71)
	for i in 6:
		var arm := root(rig)
		arm.rotation.y = TAU*i/6
		Geo.box(arm,hull,Vector3(0,.22,1.12),Vector3(.55,.38,.77)).rotation.x=.28
		Geo.box(arm,gold,Vector3(0,.44,1.02),Vector3(.33,.09,.3)).rotation.x=.28
	return rig

func _power(base: Node3D,side: int) -> Node3D:
	Geo.cylinder(base,dark,Vector3.UP*1.13,1.37,.97,8,.76)
	Geo.cylinder(base,lights[side],Vector3.UP*2.41,.92,2.42,8,.49)
	for j in 3:
		Geo.cylinder(base,team[side],Vector3.UP*(1.87+.61*j),1.11-.10*j,.22,8,.86)
	for i in 4:
		var leg := root(base)
		leg.rotation.y = TAU*i/4+PI*.25
		Geo.box(leg,hull,Vector3(0,1.95,1.22),Vector3(.49,2.89,.50)).rotation.x=-.21
		Geo.box(leg,team[side],Vector3(0,1.1,1.41),Vector3(.69,1.1,.69)).rotation.x=-.21
	var cap := root(base,Vector3.UP*3.55)
	Geo.cylinder(cap,dark,Vector3.ZERO,1.13,.42,8,.79)
	Geo.cylinder(cap,hull,Vector3.UP*.28,.94,.23,8,.79)
	Geo.ring(cap,lights[side],Vector3.UP*.43,.51,.099)
	return cap

func _factory(base: Node3D,side: int) -> Node3D:
	Geo.box(base,dark,Vector3(0,1.26,0),Vector3(5.43,1.81,4.91))
	Geo.box(base,window,Vector3(0,1.5,2.43),Vector3(3.32,2.12,.17))
	Geo.box(base,alloy,Vector3(0,.38,3.14),Vector3(3.3,.17,1.76)).rotation.x=.35
	Geo.box(base,team[side],Vector3(0,2.27,-1.15),Vector3(5.45,1.47,2.60))
	Geo.box(base,hull,Vector3(0,3.04,-1.15),Vector3(4.88,.20,2.1))
	Geo.box(base,hull,Vector3(0,2.64,2.12),Vector3(4.3,.46,.84))
	Geo.box(base,lights[side],Vector3(0,2.51,2.55),Vector3(2.60,.12,.11))
	for i in 5:
		Geo.box(base,dark,Vector3(i*.56-1.12,3.15,-1.25),Vector3(.32,.10,1.05))
		Geo.box(base,gold,Vector3(i*.6-1.2,.437,3.31),Vector3(.32,.06,.21)).rotation.x=.35
	for s in [-1,1]:
		var x: float = s*2.25
		Geo.box(base,hull,Vector3(x,1.82,1.03),Vector3(1.18,2.75,3.32))
		Geo.box(base,team[side],Vector3(x,2.36,1.36),Vector3(1.27,1.18,2.79))
		Geo.box(base,dark,Vector3(x,3.19,1.13),Vector3(.88,.23,1.89))
		Geo.box(base,lights[side],Vector3(x,3.325,1.13),Vector3(.36,.06,1.42))
		Geo.cylinder(base,dark,Vector3(x,3.26,-1.78),.54,1.67,8,.78)
		Geo.cylinder(base,hull,Vector3(x,3.88,-1.78),.51,.46,8)
		Geo.cylinder(base,lights[side],Vector3(x,4.11,-1.78),.4,.11,8)
	var press := root(base,Vector3.UP*2.28)
	Geo.cylinder(press,dark,Vector3.BACK*.92,1.18,.40,8)
	Geo.ring(press,lights[side],Vector3(0,.24,.92),.74,.12)
	return press

func ore(parent: Node3D) -> Node3D:
	var base := root(parent)
	Geo.ring(base,gold,Vector3.UP*.056,1.97,.058)
	Geo.cylinder(base,dark,Vector3.UP*.08,1.38,.39,7,.83)
	for j in 5:
		var shard := root(base)
		shard.rotation.y = TAU*j/5
		var height := 1.65 if j==2 else .96
		Geo.cylinder(shard,copper,Vector3(0,height*.5,.60),.45,height,5,.73).rotation.x=.19
		Geo.cylinder(shard,gold,Vector3(0,height,.68),.35,.54,5,.06).rotation.x=.19
	return base

func fabber(parent: Node3D,side: int) -> Node3D:
	var base := root(parent)
	Geo.cylinder(base,team[side],Vector3.ZERO,.76,.72,6,.85)
	Geo.cylinder(base,hull,Vector3.UP*.38,.65,.25,6,.59)
	Geo.cylinder(base,lights[side],Vector3.DOWN*.42,.35,.31,6,.53)
	for j in 3:
		var arm := root(base)
		arm.rotation.y = TAU*j/3.
		Geo.box(arm,dark,Vector3(0,0,.88),Vector3(.29,.31,.74))
		Geo.cylinder(arm,hull,Vector3(0,.03,1.16),.37,.39,6)
		Geo.cylinder(arm,lights[side],Vector3(0,-.27,1.16),.17,.31,6,1.58)
	return base
