extends Resource
## Immutable terrain shared by the renderer and the match simulation.
const Planets = preload("res://battle/planets.gd")
const N = 288
const SIZE = N+1
@export var chunks: Array[ArrayMesh] = []
@export var cells: PackedInt32Array
@export var points: PackedVector3Array
@export var fields: PackedVector3Array
@export var edges: PackedInt32Array
@export var ports: PackedInt32Array
@export var launches: PackedInt32Array
@export var veins: PackedInt32Array
@export var nearest_land: PackedInt32Array
@export var nearest_sea: PackedInt32Array

# Face, row and column are the inverse of the cube projection in tools/planets.py.
func _uv(p: Vector3) -> Vector3:
	var a := p.abs()
	var v: Vector3
	if a.z>=a.x and a.z>=a.y:
		v = Vector3(p.x/p.z,p.y/a.z,0 if p.z>0 else 1)
	elif a.x>=a.y:
		v = Vector3(-p.z/p.x,p.y/a.x,2 if p.x>0 else 3)
	else:
		v = Vector3(p.x/a.y,-p.z/p.y,4 if p.y>0 else 5)
	return Vector3((v.x+1.)*(N/2),(v.y+1.)*(N/2),v.z)

func index(p: Vector3) -> int:
	var uv := _uv(p)
	return cells[(int(uv.z)*SIZE+roundi(uv.y))*SIZE+roundi(uv.x)]

# Signed coastline, height above sea level and local incline. Interpolate the
# same triangle as the GPU, including a shore triangle with a submerged corner.
func sample(p: Vector3) -> Vector3:
	var uv := _uv(p)
	var x := mini(int(uv.x),N-1)
	var y := mini(int(uv.y),N-1)
	var i := (int(uv.z)*SIZE+y)*SIZE+x
	var u := uv.x-x
	var v := uv.y-y
	var b := fields[cells[i+1]]
	var c := fields[cells[i+SIZE]]
	var a := fields[cells[i if u+v<=1 else i+SIZE+1]]
	if u+v>1:
		var prev := u
		u = 1.-v
		v = 1.-prev
	var k := 1.-u-v
	return Vector3(a.x*k+b.x*u+c.x*v,maxf(a.x,0)*k+maxf(b.x,0)*u+maxf(c.x,0)*v,a.y*k+b.y*u+c.y*v)

func surface(p: Vector3,offset:=0.0) -> Vector3:
	return p*(Planets.RADIUS+sample(p).y+offset)

func dock(p: Vector3) -> int:
	var best := -1
	var d := INF
	for i in ports.size():
		var gap := points[ports[i]].distance_squared_to(p)
		if gap<d:
			d = gap
			best = i
	return best
