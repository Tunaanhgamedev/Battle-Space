extends RefCounted
## Vệt đạn và tia lửa khi có nhiều quân. Không xử lý trúng đích ở lớp hiển thị.
const Sim = preload("res://scripts/simulation.gd")
const State = preload("res://battle/state.gd")
const MAX_TRAILS := 32
const MAX_SPARKS := 64

class Trail:
	var start: Vector3
	var target: State.Body
	var jitter: Vector3
	var size: Vector3
	var arc: float
	var span: float
	var age: float
	var color: Color
	var core: Color

class Spark:
	var origin: Vector3
	var velocity: Vector3
	var radius: float
	var life: float
	var age: float
	var color: Color

var trails: Array[Trail] = []
var sparks: Array[Spark] = []
var flying := 0
var flashing := 0
var batch := MultiMesh.new()
var count := 0

func _init(parent: Node3D) -> void:
	var mesh := SphereMesh.new()
	mesh.radius = 1.
	mesh.height = 2.
	mesh.radial_segments = 8
	mesh.rings = 4
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.vertex_color_use_as_albedo = true
	mesh.material = paint
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.mesh = mesh
	batch.instance_count = MAX_TRAILS*2+MAX_SPARKS
	batch.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.name = "CombatFX"
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.multimesh = batch
	parent.add_child(node)

func fire(start: Vector3,target: State.Body,mat: StandardMaterial3D,radius: float,arc: float,span: float,jitter:=Vector3.ZERO,core:=Color.TRANSPARENT) -> void:
	if flying==MAX_TRAILS:
		return
	if flying==trails.size():
		trails.append(Trail.new())
	var f := trails[flying]
	flying += 1
	f.start = start
	f.target = target
	f.jitter = jitter
	f.size = (Vector3(.52,.52,28.) if core.a>0. else Vector3(1.,1.,6.7))*radius
	f.arc = arc
	f.span = maxf(.001,span)
	f.age = 0.
	f.color = mat.albedo_color
	f.core = core

func flash(pos: Vector3,color: Color,radius: float,life: float,velocity: Vector3) -> void:
	if flashing==MAX_SPARKS:
		return
	if flashing==sparks.size():
		sparks.append(Spark.new())
	var s := sparks[flashing]
	flashing += 1
	s.origin = pos
	s.velocity = velocity
	s.radius = radius
	s.life = life
	s.age = 0.
	s.color = color

func _draw(pose: Transform3D,color: Color) -> void:
	batch.set_instance_transform(count,pose)
	batch.set_instance_color(count,color)
	count += 1

func cancel(passenger: State.Body) -> void:
	for i in range(flying-1,-1,-1):
		if trails[i].target==passenger:
			_retire(i)

func _retire(i: int) -> void:
	var f := trails[i]
	f.target = null
	flying -= 1
	trails[i] = trails[flying]
	trails[flying] = f

func update(dt: float,visible: bool) -> void:
	if not flying and not flashing and not count:
		return
	count = 0
	for i in range(flying-1,-1,-1):
		var f := trails[i]
		f.age += dt
		if f.age>=f.span or f.target.riding>=0:
			_retire(i)
			continue
		if not visible:
			continue
		var t := f.age/f.span
		var end := f.target.center()+f.jitter
		var point := f.start.lerp(end,t)
		var normal := point.normalized()
		var height := lerpf(f.start.length(),end.length(),t)+4.*t*(1.-t)*f.arc
		var tangent := (end-f.start).slide(normal)+normal*(end.length()-f.start.length()+4.*(1.-2.*t)*f.arc)
		if tangent.length_squared()<.000001:
			continue
		var pose := Transform3D(Basis.looking_at(tangent,Vector3.RIGHT if absf(tangent.normalized().y)>.98 else Vector3.UP).scaled_local(f.size),normal*height)
		_draw(pose,f.color)
		if f.core.a>0.:
			_draw(pose.scaled_local(Vector3(.57,.57,1.35)),f.core)
	for i in range(flashing-1,-1,-1):
		var s := sparks[i]
		s.age += dt
		if s.age>=s.life:
			flashing -= 1
			sparks[i] = sparks[flashing]
			sparks[flashing] = s
		elif visible:
			var radius := s.radius*(1.-s.age/s.life)
			_draw(Transform3D(Basis.from_scale(Vector3.ONE*radius),s.origin+s.velocity*s.age),s.color)
	batch.visible_instance_count = count
