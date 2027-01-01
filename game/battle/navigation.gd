extends RefCounted
const R = preload("res://battle/rules.gd")
const Atlas = preload("res://battle/atlas.gd")
const Sim = preload("res://scripts/simulation.gd")
var atlas: Atlas
var graph: AStar3D
var cache := {}
var cached_goals := {}

func _init(world: Atlas) -> void:
	atlas = world

# Landing checks only sample terrain. Prepare the graph before combat or
# on the first path query for callers that run the simulation without a view.
func prepare_routes() -> void:
	if graph:
		return
	graph = AStar3D.new()
	graph.reserve_space(60000)
	for i in range(0,atlas.edges.size(),2):
		var a := atlas.edges[i]
		var b := atlas.edges[i+1]
		if not graph.has_point(a):
			graph.add_point(a,atlas.points[a]*Sim.R,1.+atlas.fields[a].y)
		if not graph.has_point(b):
			graph.add_point(b,atlas.points[b]*Sim.R,1.+atlas.fields[b].y)
		graph.connect_points(a,b)

func valid(layer: int,p: Vector3) -> bool:
	if layer==R.AIR:
		return true
	return valid_surface(layer,atlas.sample(p))

func valid_surface(layer: int,f: Vector3) -> bool:
	if layer==R.AIR:
		return true
	return f.x<0 if layer==R.WATER else f.x>=0 and f.z<.76

func clear(layer: int,a: Vector3,b: Vector3) -> bool:
	var count := maxi(1,ceili(R.dist(a,b)/1.6))
	for j in range(1,count+1):
		if not valid(layer,a.slerp(b,float(j)/count)):
			return false
	return true

func nearest(layer: int,p: Vector3) -> int:
	var idx := atlas.index(p)
	var first := atlas.nearest_sea[idx] if layer==R.WATER else atlas.nearest_land[idx]
	# nearest_sea chỉ lưu đại dương chính. Tránh nối tàu trong hồ vào
	# đỉnh ở bên kia dải đất mỏng nếu hai bờ nằm trong cùng một ô.
	var water := layer==R.WATER
	if not valid(layer,p) or (R.dist(p,atlas.points[first])<11. and (not water or clear(layer,p,atlas.points[first]))):
		return first
	# Isolated islands can contain a forward factory built by aircraft.
	var key := idx*2+layer
	if cached_goals.has(key) and (not water or clear(layer,p,atlas.points[cached_goals[key]])):
		return cached_goals[key]
	var face := atlas._uv(p)
	var d := INF
	prepare_routes()
	for x in range(maxi(0,roundi(face.x)-7),mini(Atlas.SIZE,roundi(face.x)+8)):
		for y in range(maxi(0,roundi(face.y)-7),mini(Atlas.SIZE,roundi(face.y)+8)):
			var i := atlas.cells[(int(face.z)*Atlas.SIZE+y)*Atlas.SIZE+x]
			if not graph.has_point(i) or (atlas.fields[i].x<0)!=(layer==R.WATER):
				continue
			var gap := atlas.points[i].distance_squared_to(p)
			if gap<d and (not water or clear(layer,p,atlas.points[i])):
				d = gap
				first = i
	cached_goals[key] = first
	return first

enum Arrival { BLOCKED, EXACT, APPROACH }

static func arrival(route: PackedVector3Array,goal: Vector3) -> Arrival:
	if route.is_empty():
		return Arrival.BLOCKED
	return Arrival.EXACT if R.dist(route[-1],goal)<.12 else Arrival.APPROACH

# Lệnh di chuyển thường phải tới đích. Chỉ cho phép dừng gần bờ khi có chủ ý.
func path(layer: int,origin: Vector3,goal: Vector3,approach:=0.) -> PackedVector3Array:
	var route := _route(layer,origin,goal)
	if arrival(route,goal)==Arrival.APPROACH and R.dist(route[-1],goal)>approach:
		return PackedVector3Array()
	return route

func _route(layer: int,origin: Vector3,goal: Vector3,attempts:=0) -> PackedVector3Array:
	if layer==R.AIR or (R.dist(origin,goal)<(112. if layer==R.WATER else 32.) and clear(layer,origin,goal)):
		return PackedVector3Array([goal])
	var a := nearest(layer,origin)
	var b := nearest(layer,goal)
	var key := Vector2i(a,b)
	if not cache.has(key):
		prepare_routes()
		if cache.size()>512:
			cache.clear()
		cache[key] = graph.get_id_path(a,b)
	var ids: PackedInt64Array = cache[key]
	var result := PackedVector3Array()
	if ids.is_empty():
		return result
	# Skip redundant grid nodes only when the shortcut remains traversable.
	var cursor := origin
	var j := 0
	while j<ids.size():
		var end := mini(ids.size()-1,j+5)
		while end>j and not clear(layer,cursor,atlas.points[ids[end]]):
			end -= 1
		var next := atlas.points[ids[end]]
		if end==j and not clear(layer,cursor,next):
			if j==0 and ids.size()>1 and clear(layer,cursor,atlas.points[ids[1]]):
				j += 1
				continue
			# A quarter-cell shoreline can cut across a diagonal even if its
			# endpoints are safe. Exclude that link and retry the full route.
			if j>0 and attempts<8:
				graph.disconnect_points(ids[j-1],ids[j])
				cache.clear()
				return _route(layer,origin,goal,attempts+1)
			return PackedVector3Array()
		if R.dist(cursor,next)>.35:
			result.append(next)
		cursor = next
		j = end+1
	if R.dist(cursor,goal)<24. and clear(layer,cursor,goal):
		result.append(goal)
	return result
