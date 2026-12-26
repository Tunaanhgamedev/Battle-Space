extends RefCounted

const Data = preload("res://scripts/roster.gd")
const Sim = preload("res://scripts/simulation.gd")
const Geo = preload("res://scripts/geometry.gd")
const Visual = preload("res://assets/robots/robot_visual.gd")
const Sound = preload("res://scripts/sound.gd")

var audio: Sound
var effects: Node3D
var traces: Array[Dictionary] = []
var sparks: Array[Dictionary] = []
var dark := Geo.paint(Color("233247"))
var red := Geo.paint(Color("ef4337"))
var ring := Geo.paint(Color("39f9e3"),true)
var hot := Geo.paint(Color("ff774e"),true)
var light := Geo.paint(Color("fff2d3"),true)
var amber := Geo.paint(Color("ffbe39"),true)
var halo := Geo.paint(Color("07152283"),true)
var time := 0.0
var robot_scenes := {}

func make_robot(root: Node3D,spec: Dictionary,lod:=0,model_scale:=1.14) -> Dictionary:
	var path := "res://assets/robots/%s/%s_lod%d.glb" % [spec.id,spec.id,lod]
	if not robot_scenes.has(path):
		robot_scenes[path] = load(path)
	var actor := Visual.new(robot_scenes[path])
	var base := Node3D.new()
	root.add_child(base)
	base.name = spec.id.capitalize()
	base.add_child(actor.model)
	actor.model.position.y = spec.alt
	actor.model.scale = Vector3.ONE*model_scale
	var marker := Node3D.new()
	base.add_child(marker)
	var radius: float = spec.width+.31
	# A planar torus sits just above the curved surface under its rim.
	var ring_y := sqrt(Sim.R*Sim.R-radius*radius)-Sim.R+.08
	Geo.ring(marker,ring,Vector3.UP*ring_y,radius,.062)
	Geo.ring(marker,halo,Vector3.UP*(ring_y-.073),radius,.098)
	var guns := {}
	for channel in spec.weapons:
		var prefix: String = channel.capitalize()
		var pitch: Node3D = actor.model.find_child(prefix+"Pitch",true,false)
		guns[channel] = {
			"yaw":actor.model.find_child(prefix+"Yaw",true,false),
			"pitch":pitch,"rest":pitch.rotation.x if pitch else 0.,
			"tips":actor.model.find_children(prefix+"Muzzle*","Node3D",true,false)
		}
	return {"visual":actor,"node":base,"marker":marker,"guns":guns}

func pose(robot: Dictionary,u,tracked,i: int,active: bool,dt: float,ground:=0.,transition:="") -> void:
	var base: Node3D = robot.node
	base.transform = Transform3D(Sim.frame(u.up,u.forward),u.up*(Sim.R+ground))
	if transition.is_empty():
		robot.visual.set_moving(u.moving)
	elif not robot.get("switching",false):
		robot.switching = true
		robot.visual.motion.play(transition,0.)

	robot.marker.visible = active
	for channel in robot.guns:
		var weapon: Dictionary = robot.guns[channel]
		var yaw: Node3D = weapon.yaw
		var pitch: Node3D = weapon.pitch
		if not yaw or not pitch:
			if channel=="ground" and u.locks.has(channel) and tracked is Dictionary and tracked.has(u.locks[channel]):
				for pivot: Node3D in robot.get("swivels",[]):
					var delta: Vector3 = pivot.get_parent().global_basis.inverse()*(tracked[u.locks[channel]].center()-pivot.global_position)
					pivot.rotation.y = lerp_angle(pivot.rotation.y,atan2(delta.x,delta.z),1.-exp(-dt*21.))
			continue
		var az := 0.0
		var el: float = weapon.rest
		if u.locks.has(channel) and (not tracked is Dictionary or tracked.has(u.locks[channel])):
			var target: Vector3 = tracked[u.locks[channel]].center()
			var vector: Vector3 = yaw.get_parent().global_basis.inverse()*(target-yaw.global_position)
			az = atan2(vector.x,vector.z)
			el = -atan2(vector.y,Vector2(vector.x,vector.z).length())
			if i==2:
				el -= .31
			el = clampf(el,-1.24,1.16)
		yaw.rotation.y = lerp_angle(yaw.rotation.y,az,1.-exp(-dt*21.))
		pitch.rotation.x = lerpf(pitch.rotation.x,el,1.-exp(-dt*18.))

func fire_visual(robot: Dictionary,i: int,channel: String,finish: Vector3,duration: float,enemy:=false,follow=null) -> void:
	if not robot.visual.fire(channel):
		robot.visual.fire("ground")
	var air := channel=="air"
	var mat := hot if enemy else (amber if air else ring)
	var height := 5.4 if i==2 else (2.35 if air else .42)
	audio.cue("artillery" if i==2 else channel)
	var tips: Array = robot.guns[channel].tips
	if tips.is_empty() and robot.guns.has("ground"):
		tips = robot.guns.ground.tips
	for j in tips.size():
		var from: Vector3 = tips[j].global_position
		var trail := Geo.ball(effects,mat,from,.16 if i==2 else .104)
		var core := Geo.ball(trail,light,Vector3.ZERO,.12 if i==2 else .082)
		core.scale = Vector3(1.08,1.08,1.2)
		var start := -.19*duration if air and j==1 else 0.0
		trail.visible = start==0.0
		traces.append({"node":trail,"start":from,"end":finish,"arc":height,"time":start,"span":duration+start,"follow":follow})
		_flash(from,mat,.32,.116)

func _flash(pos: Vector3,mat: Material,size: float,life: float,velocity:=Vector3.ZERO) -> void:
	var node := Geo.ball(effects,mat,pos,size)
	sparks.append({"node":node,"velocity":velocity,"life":life,"left":life})

func _impact(pos: Vector3, destroyed: bool) -> void:
	var size := 1.6 if destroyed else .60
	audio.cue("burst" if destroyed else "hit")
	_flash(pos,light,size,.16)
	_flash(pos,hot,size*.88,.36)
	for k in (17 if destroyed else 6):
		var direction := Vector3(randf_range(-1,1),randf_range(-1,1),randf_range(-1,1)).normalized()
		_flash(pos,amber if k%2 else hot,size*.153,randf_range(.24,.49),direction*randf_range(5,13))

func _rifle_impact(pos: Vector3) -> void:
	_flash(pos,light,.13,.065)
	for k in 3:
		var direction := Vector3(randf_range(-1,1),randf_range(-.3,1),randf_range(-1,1)).normalized()
		_flash(pos,amber if k%2==0 else ring,.036,randf_range(.11,.19),direction*randf_range(4.5,9.5))

func _animate(dt: float) -> void:
	for k in range(traces.size()-1,-1,-1):
		var f := traces[k]
		var node: Node3D = f.node
		f.time += dt
		if f.time < 0:
			continue
		var t := clampf(f.time/f.span,0,1)
		var a: Vector3 = f.start
		var b: Vector3 = (f.follow.center()+f.get("jitter",Vector3.ZERO)) if f.follow else f.end
		var next: Vector3 = a.normalized().slerp(b.normalized(),t) * (lerpf(a.length(),b.length(),t)+4.*t*(1.-t)*f.arc)
		var velocity := next-node.position
		if velocity.length_squared() > .000001:
			var stretch: Vector3 = f.get("stretch",Vector3(1.,1.,6.7))
			node.basis = Sim.frame(Sim.tangent(velocity.normalized(),next),velocity).scaled_local(stretch)
		node.position = next
		node.visible = true
		if t>=1:
			node.queue_free()
			traces.remove_at(k)
	for k in range(sparks.size()-1,-1,-1):
		var s := sparks[k]
		s.left -= dt
		if s.left<=0:
			s.node.queue_free()
			sparks.remove_at(k)
		else:
			s.node.position += s.velocity*dt
			s.node.scale = Vector3.ONE*(s.left/s.life)
