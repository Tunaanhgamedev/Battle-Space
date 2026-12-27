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

# Dữ liệu ports/launches cũ chỉ để đọc được các .res đã đóng gói.
# Đường bờ lấy trực tiếp từ hai tam giác của từng ô, kể cả ở mép 6 mặt.
# Lưu cặp đầu mút theo mét để chiếu điểm trỏ lên đoạn, không làm tròn về đỉnh.
var shoreline := PackedVector3Array()
var shore_cells := {}
const SHORE_CELL := 32.

func _crossing(a: int,b: int) -> Vector3:
	var h := fields[a].x
	return points[a].lerp(points[b],h/(h-fields[b].x)).normalized()*Planets.RADIUS

func _segment(a: int,b: int,c: int) -> void:
	# a nằm ở phía đối diện b,c so với mực nước.
	var start := _crossing(a,b)
	var end := _crossing(a,c)
	if start.distance_squared_to(end)<.000001:
		return
	var key := Vector3i(((start+end)*(.5/SHORE_CELL)).floor())
	if not shore_cells.has(key):
		shore_cells[key] = []
	shore_cells[key].append(shoreline.size())
	shoreline.append(start)
	shoreline.append(end)

func index_shore() -> void:
	if not shoreline.is_empty():
		return
	for face in 6:
		for row in N:
			var base := (face*SIZE+row)*SIZE
			for col in N:
				var k := base+col
				var a := cells[k]
				var b := cells[k+1]
				var c := cells[k+SIZE]
				var d := cells[k+SIZE+1]
				var sea := fields[b].x<0.
				if sea==(fields[c].x<0.):
					if sea!=(fields[a].x<0.):
						_segment(a,b,c)
					if sea!=(fields[d].x<0.):
						_segment(d,b,c)
				else:
					if sea==(fields[a].x<0.):
						_segment(c,a,b)
					else:
						_segment(b,a,c)
					if sea==(fields[d].x<0.):
						_segment(c,d,b)
					else:
						_segment(b,d,c)

func shore_candidates(up: Vector3,reach: float) -> PackedVector3Array:
	index_shore()
	var point := up*Planets.RADIUS
	var cell := Vector3i((point/SHORE_CELL).floor())
	# Nửa đường chéo một ô địa hình nhỏ hơn 5 m.
	var span := ceili((reach+5.)/SHORE_CELL)
	var nearby := []
	for x in range(-span,span+1):
		for y in range(-span,span+1):
			for z in range(-span,span+1):
				var key := cell+Vector3i(x,y,z)
				if not shore_cells.has(key):
					continue
				for i in shore_cells[key]:
					var p := Geometry3D.get_closest_point_to_segment(point,shoreline[i],shoreline[i+1])
					var gap := p.distance_squared_to(point)
					if gap<reach*reach:
						nearby.append([gap,p])
	nearby.sort_custom(func(a,b): return a[0]<b[0])
	var points := PackedVector3Array()
	for entry in nearby:
		var p: Vector3 = entry[1].normalized()
		var duplicate_point := false
		for q in points:
			if p.distance_squared_to(q)*Planets.RADIUS*Planets.RADIUS<2.25:
				duplicate_point = true
				break
		if not duplicate_point:
			points.append(p)
		if points.size()==6:
			break
	return points

func shore_point(up: Vector3,reach: float) -> Vector3:
	var points := shore_candidates(up,reach)
	return Vector3.ZERO if points.is_empty() else points[0]
