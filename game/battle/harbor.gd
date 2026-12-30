extends RefCounted
## Toàn bộ khoảng cách tính bằng mét. Khoảng cách trên bờ dùng cung mặt cầu,
## hành lang ngắn dùng đoạn dây cung trong không gian 3D (không phụ thuộc cực).
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")
const Atlas = preload("res://battle/atlas.gd")
# ship_factory_lod*.glb, đơn vị mét. Móc ở bờ, trục +Z hướng ra biển.
# Bao cả bồn bên trái (x = -29,88) và ống sau nhà xưởng (z = -39,12)
# ở LOD0. Giữ khoảng trống phía cửa đến z = 31,2 để tàu quay an toàn.
const REAR := 39.2
const FRONT := 31.2
const LEFT := 30.
const RIGHT := 24.2
const SLIP := Vector3((LEFT+RIGHT)*.5,1.,(REAR+FRONT)*.5)
const SLIP_CENTER := Vector3((RIGHT-LEFT)*.5,0.,(FRONT-REAR)*.5)
const BUILD_GAP := 6.
const SHORE_OFFSET := REAR+BUILD_GAP
const SPAWN_Z := 25.8
const EXIT_Z := 48.
const DEPLOY_SECONDS := 1.5
const BOUND := ceilf(sqrt(LEFT*LEFT+REAR*REAR))
const MIN_SPACING := 2.*BOUND+BUILD_GAP
const SHORE_SEARCH_RADIUS := 18.0
const WATER_DEPTH_MIN := .08
const EXIT_CLEARANCE_RADIUS := 14.7 # nửa bề rộng lòng ụ
# Phép chiếu marker trên mặt phẳng tiếp tuyến xuống mặt cầu giống hệt preview.
const GATE := SHORE_OFFSET+S.R*atan(SPAWN_Z/S.R)
const LAUNCH := SHORE_OFFSET+S.R*atan(EXIT_Z/S.R)
# Lái thẳng tới khi đuôi mẫu hạm 45,6 m qua hoàn toàn hai cầu cảng.
const PILOT := SHORE_OFFSET+FRONT+22.8+6.
const EXIT_LENGTH := PILOT+4.
const HULL_GAP := 1.0
const TURN_RADIUS := 15.
const STAGING_RADIUS := 80.
const RETRY := .65
const TOO_CLOSE := "Quá gần xưởng tàu khác. Cần cách tâm ít nhất %d m." % MIN_SPACING
const BLOCKED := "Cần để trống quanh xưởng tàu và hành lang ra tàu."
const SHALLOW := "Nước quá nông hoặc luồng ra không đủ rộng cho tàu lớn."
const STEEP := "Bờ quá dốc hoặc thiếu nền đất phía sau xưởng."
const FAR := "Quá xa bờ. Chọn điểm trong vòng %d m từ mép nước." % SHORE_SEARCH_RADIUS
var terrain: Atlas
var yards: Array[int] = []
var next_sweep := 0.

func _init(atlas: Atlas) -> void:
	terrain = atlas
	terrain.index_shore()

static func pos(p: Vector3,dir: Vector3,d: float) -> Vector3:
	return S.point_on_sphere(p,dir*d)

static func center(shore: Vector3,forward: Vector3) -> Vector3:
	return pos(shore,S.tangent(shore,forward),SHORE_OFFSET)

# Kiểm tra bằng hình chữ nhật xoay trong mặt phẳng tiếp tuyến tại tâm GLB.
static func _footprint(p: Vector3,dir: Vector3,point: Vector3,r: float) -> bool:
	var middle := center(p,dir)
	var delta := (point-middle)*S.R
	if delta.length_squared()>(BOUND+r)*(BOUND+r):
		return false
	var local := S.frame(middle,dir).transposed()*delta-SLIP_CENTER
	var dx := maxf(0.,absf(local.x)-SLIP.x)
	var dz := maxf(0.,absf(local.z)-SLIP.z)
	return dx*dx+dz*dz<=r*r

static func _distance(p: Vector3,a: Vector3,b: Vector3) -> float:
	if a==b:
		return p.distance_to(a)*S.R
	return p.distance_to(Geometry3D.get_closest_point_to_segment(p*S.R,a*S.R,b*S.R)/S.R)*S.R

func reserved(sim,p: Vector3,radius: float,ignore:=-1,build_gap:=0.) -> bool:
	for id in yards:
		var yard = sim.bodies[id]
		if id==ignore or p.distance_squared_to(yard.up)*S.R*S.R>pow(EXIT_LENGTH+EXIT_CLEARANCE_RADIUS+radius,2.):
			continue
		if _footprint(yard.up,yard.forward,p,radius+build_gap):
			return true
		if _distance(p,pos(yard.up,yard.forward,GATE),pos(yard.up,yard.forward,EXIT_LENGTH))<EXIT_CLEARANCE_RADIUS+radius:
			return true
	return false

# Kiểm tra cả hai chiều: cửa mới không chạm nền cũ và ngược lại.
func _obstructed(sim,p: Vector3,dir: Vector3) -> String:
	var mid := center(p,dir)
	var a := pos(p,dir,GATE)
	var b := pos(p,dir,EXIT_LENGTH)
	for id in yards:
		var yard = sim.bodies[id]
		var other := center(yard.up,yard.forward)
		if R.dist(mid,other)<MIN_SPACING:
			return TOO_CLOSE
		var c := pos(yard.up,yard.forward,GATE)
		var d := pos(yard.up,yard.forward,EXIT_LENGTH)
		if _distance(other,a,b)<BOUND+EXIT_CLEARANCE_RADIUS or _distance(mid,c,d)<BOUND+EXIT_CLEARANCE_RADIUS:
			return BLOCKED
		var pair := Geometry3D.get_closest_points_between_segments(a*S.R,b*S.R,c*S.R,d*S.R)
		if pair[0].distance_to(pair[1])<EXIT_CLEARANCE_RADIUS*2.+HULL_GAP:
			return BLOCKED
	for base in sim.sides:
		for id in base.buildings:
			var wall = sim.bodies[id]
			if wall.kind==R.DOCK or p.distance_squared_to(wall.up)*S.R*S.R>pow(EXIT_LENGTH+EXIT_CLEARANCE_RADIUS+wall.radius,2.):
				continue
			if _footprint(p,dir,wall.up,wall.radius+BUILD_GAP) or _distance(wall.up,a,b)<EXIT_CLEARANCE_RADIUS+wall.radius:
				return BLOCKED
		var cmd = sim.bodies.get(base.commander)
		if cmd and (_footprint(p,dir,cmd.up,cmd.radius+BUILD_GAP) or _distance(cmd.up,a,b)<EXIT_CLEARANCE_RADIUS+cmd.radius):
			return BLOCKED
	return ""

func _normal(p: Vector3) -> Vector3:
	var x := S.tangent(p,Vector3.RIGHT)
	var z := p.cross(x)
	var dx := terrain.sample(pos(p,-x,3.)).x-terrain.sample(pos(p,x,3.)).x
	var dz := terrain.sample(pos(p,-z,3.)).x-terrain.sample(pos(p,z,3.)).x
	return S.tangent(p,x*dx+z*dz)

func _foundation(p: Vector3,dir: Vector3) -> bool:
	var side := p.cross(dir)
	var rear := terrain.sample(pos(p,dir,-2.4))
	if rear.x<0. or rear.z>.70 or rear.y>2.:
		return false
	for sign_x in [-1.,1.]:
		var corner := terrain.sample(S.point_on_sphere(p,side*3.1*sign_x-dir*3.))
		if corner.x<-.15 or corner.z>.70 or absf(corner.y-rear.y)>1.25:
			return false
	return true

# Giá trị âm là không đạt. Ưu tiên hướng vuông góc bờ, sâu và còn trống xa hơn cửa.
func _water(p: Vector3,dir: Vector3) -> float:
	var side := p.cross(dir)
	var score := 0.
	# Quét lòng ụ và toàn luồng theo mét, kể cả khi bờ cong hoặc có doi đất.
	for i in range(0,22):
		var z := lerpf(10.,EXIT_LENGTH,float(i)/21.)
		var at := pos(p,dir,z)
		var half := EXIT_CLEARANCE_RADIUS*minf(1.,z/SHORE_OFFSET)
		for j in [0,-3,3,-1,1,-2,2]:
			var depth := -terrain.sample(pos(at,side,half*j/3.)).x
			if depth<(WATER_DEPTH_MIN if z>=SHORE_OFFSET else .001):
				return -1.
			score += minf(1.5,depth)*.012
	return score

# Một hành lang thẳng không có chỗ quay ở cuối vẫn có thể là ngõ cụt.
func _turning_room(p: Vector3,dir: Vector3) -> bool:
	var pilot := pos(p,dir,PILOT)
	var forward := S.tangent(pilot,dir)
	var r := 4.4 # Cửa tiêu chuẩn. Kiểm tra riêng thân tàu lớn khi xếp hàng.
	for angle in [0.,-.75,.75,-PI*.5,PI*.5]:
		var q := pos(pilot,forward.rotated(pilot,angle),TURN_RADIUS)
		if _wet(pilot,q,r+.35) and _wet(pos(q,forward,-r),pos(q,forward,r),r):
			return true
	return false

func site(sim,cursor: Vector3) -> Dictionary:
	var points := terrain.shore_candidates(cursor,SHORE_SEARCH_RADIUS)
	if points.is_empty():
		return {"point":cursor,"forward":S.tangent(cursor,Vector3.BACK),"ore":-1,"error":FAR}
	var first := _site_at(sim,points[0])
	if first.error=="":
		return first
	# Thử các đoạn bờ lân cận theo khoảng cách. Nếu đều hỏng, báo lỗi của điểm gần nhất.
	for i in range(1,points.size()):
		var candidate := _site_at(sim,points[i])
		if candidate.error=="":
			return candidate
	return first

func _site_at(sim,p: Vector3) -> Dictionary:
	var info := {"point":p,"ore":-1,"error":""}
	var normal := _normal(p)
	info.forward = normal
	for id in yards:
		# Nếu hai móc quá gần, mọi góc xoay đều không đủ chỗ.
		if R.dist(p,sim.bodies[id].up)<MIN_SPACING-2.*SHORE_OFFSET:
			info.error = TOO_CLOSE
			return info
	if reserved(sim,p,R.RADIUS[R.DOCK]):
		info.error = BLOCKED
		return info
	if sim.occupied(p,R.RADIUS[R.DOCK]) or sim._ramp_reserved(p,R.RADIUS[R.DOCK]) or sim.nearest_ore(p)>=0:
		info.error = "Bờ bị công trình, lối xuất quân hoặc vỉa quặng chắn."
		return info
	var best := -INF
	var foundation := false
	var blocked := ""
	for degrees in [0.,-12.,12.,-24.,24.,-36.,36.,-48.,48.,-60.,60.]:
		var dir := normal.rotated(p,deg_to_rad(degrees))
		if not _foundation(p,dir):
			continue
		foundation = true
		var depth := _water(p,dir)
		if depth<0.:
			continue
		var score := depth+3.*dir.dot(normal)
		if score<=best:
			continue
		var reason := _obstructed(sim,p,dir)
		if reason!="":
			if blocked.is_empty():
				blocked = reason
			continue
		if not _turning_room(p,dir):
			continue
		best = score
		info.forward = dir
	info.error = "" if best>-INF else (blocked if blocked!="" else (SHALLOW if foundation else STEEP))
	return info

# Gợi ý cho N, AI và bãi tập. Dùng cùng bộ kiểm tra với con trỏ, không lọc đảo/hồ.
func suggest(sim,origin: Vector3,ocean_first:=false) -> Dictionary:
	# Sắp xếp các ô gần trước. Chỉ mở rộng tìm kiếm khi vùng gần đã kín.
	var here := origin*S.R
	var occupied_cells := []
	for key: Vector3i in terrain.shore_cells:
		var cell_center := (Vector3(key)+Vector3.ONE*.5)*Atlas.SHORE_CELL
		occupied_cells.append([cell_center.distance_squared_to(here),key])
	occupied_cells.sort_custom(func(a,b): return a[0]<b[0])
	if occupied_cells.is_empty():
		return {}
	var first := 0
	var limit := sqrt(occupied_cells.front()[0])+64.
	while first<occupied_cells.size():
		var candidates := []
		while first<occupied_cells.size() and occupied_cells[first][0]<=limit*limit:
			for i in terrain.shore_cells[occupied_cells[first][1]]:
				var a := terrain.shoreline[i]
				var b := terrain.shoreline[i+1]
				var point := Geometry3D.get_closest_point_to_segment(here,a,b)
				candidates.append([point.distance_squared_to(here),point.normalized()])
			first += 1
		var choice := _choose(sim,candidates,ocean_first)
		if not choice.is_empty():
			return choice
		limit += 96.
	return {}

func _choose(sim,candidates: Array,ocean_first: bool) -> Dictionary:
	candidates.sort_custom(func(a,b): return a[0]<b[0])
	var fallback := {}
	for entry in candidates:
		var check := _site_at(sim,entry[1])
		if check.error!="" or sim.occupied(check.point,R.RADIUS[R.DOCK]) or sim.nearest_ore(check.point)>=0:
			continue
		if ocean_first:
			var start := pos(check.point,check.forward,PILOT)
			var sea := terrain.points[terrain.nearest_sea[terrain.index(start)]]
			if R.dist(start,sea)>24. or not sim.nav.clear(R.WATER,start,sea):
				if fallback.is_empty():
					fallback = check
				continue
		return check
	return fallback

# Kiểm tra cả bề rộng thân tàu. Các vũng nhỏ cắt chéo đường đi cũng phải được xét.
func _wet(a: Vector3,b: Vector3,radius: float) -> bool:
	var count := maxi(1,ceili(R.dist(a,b)/2.))
	var side := a.cross(S.tangent(a,b))
	for i in range(count+1):
		var p := a.slerp(b,float(i)/count)
		for x in [-radius,0.,radius]:
			if terrain.sample(pos(p,side,x)).x>-WATER_DEPTH_MIN:
				return false
	return true

func _traffic(sim,origin: Vector3,skip: int) -> Array:
	# Ghi nhận cả nơi đang đứng và ô đã cấp cho tàu đang di chuyển.
	var result := []
	var reach: float = STAGING_RADIUS+EXIT_LENGTH+2.*R.RADIUS[R.CARRIER]+HULL_GAP
	for base in sim.sides:
		for id in base.units:
			var ship = sim.bodies[id]
			if id==skip or ship.layer!=R.WATER:
				continue
			if ship.up.distance_squared_to(origin)*S.R*S.R<reach*reach:
				result.append([ship.up,ship.radius])
			if ship.staging>=0:
				# Đặt trước cả đoạn còn phải đi để hai xưởng không cấp
				# hai đường cắt nhau trong cùng một bước mô phỏng.
				var cursor: Vector3 = ship.up
				for k in range(ship.waypoint,ship.path.size()):
					var next: Vector3 = ship.path[k]
					if cursor.distance_squared_to(next)>1.e-9:
						result.append([cursor,ship.radius,next])
					cursor = next
				result.append([ship.goal,ship.radius])
		for id in base.buildings:
			var wall = sim.bodies[id]
			if wall.up.distance_squared_to(origin)*S.R*S.R<reach*reach:
				result.append([wall.up,wall.radius])
	return result

func _clear(a: Vector3,b: Vector3,r: float,traffic: Array,leaving:=false) -> bool:
	for entry in traffic:
		var distance: float
		if entry.size()==3 and a==b:
			distance = _distance(a,entry[0],entry[2])
		elif entry.size()==3:
			var pair := Geometry3D.get_closest_points_between_segments(a*S.R,b*S.R,entry[0]*S.R,entry[2]*S.R)
			distance = pair[0].distance_to(pair[1])
		else:
			distance = _distance(entry[0],a,b)
		if distance<r+entry[1]+HULL_GAP:
			# Cho tàu đã đỗ sát nhau tách ra theo hướng tăng khoảng cách.
			if leaving and entry.size()==2 and (a-entry[0]).dot(b-a)>=0. and R.dist(b,entry[0])>=r+entry[1]+HULL_GAP:
				continue
			return false
	return true

func _free_water(sim,owner: int,a: Vector3,b: Vector3,r: float) -> bool:
	for id in yards:
		if id==owner:
			continue
		var other = sim.bodies[id]
		if _distance(center(other.up,other.forward),a,b)<BOUND+r+HULL_GAP:
			return false
		var c := pos(other.up,other.forward,GATE)
		var d := pos(other.up,other.forward,EXIT_LENGTH)
		var pair := Geometry3D.get_closest_points_between_segments(a*S.R,b*S.R,c*S.R,d*S.R)
		if pair[0].distance_to(pair[1])<EXIT_CLEARANCE_RADIUS+r:
			return false
	return true

# Đường ra gồm một hoặc hai chặng sau điểm phân luồng. Đặt trước cả
# đường đi lẫn ô cuối, giữ vành trong thông thoáng đến khi vòng ngoài đã đầy.
func _leg(sim,id: int,a: Vector3,b: Vector3,r: float,traffic: Array,leaving:=false) -> bool:
	return _clear(a,b,r,traffic,leaving) and _free_water(sim,id,a,b,r) and _wet(a,b,r+.35)

func _turns(sim,yard,anchor: Vector3,heading: Vector3,r: float,traffic: Array,leaving: bool) -> Array[Vector3]:
	var result: Array[Vector3] = []
	for distance in [TURN_RADIUS,TURN_RADIUS*.6,TURN_RADIUS*1.6]:
		for angle in [0.,-.48,.48,-.94,.94,-PI*.5,PI*.5]:
			var turn := pos(anchor,heading.rotated(anchor,angle),distance)
			if _leg(sim,yard.id,anchor,turn,r,traffic,leaving):
				result.append(turn)
	return result

# Chỉ lấy mẫu một lần cho mỗi xưởng và loại tàu. Dừng tìm kiếm ngay khi
# đủ diện tích, không duyệt cả đại dương hay đi xuyên qua doi đất.
const LARGE := {R.CARRIER:[3165.,23.1*1.5,"Mẫu Hạm"],R.FERRY:[2100.,21.3*1.4,"tàu đổ bộ"]}
const CELL := 2.
var clearance := {}

static func launch_distance(_kind: int) -> float:
	return LAUNCH

func restriction(yard,kind: int) -> String:
	if not LARGE.has(kind):
		return ""
	if not clearance.has(yard.id):
		clearance[yard.id] = {}
	var cache: Dictionary = clearance[yard.id]
	if not cache.has(kind):
		var data: Array = LARGE[kind]
		cache[kind] = "" if _fits(yard,kind,data[0],data[1]) else (
			"Không thể đóng %s tại đây — Cần vùng biển lớn gấp ít nhất 3 lần kích thước tàu!" % data[2])
	return cache[kind]

func _fits(yard,kind: int,area: float,width: float) -> bool:
	var origin: Vector3 = yard.up
	var forward: Vector3 = yard.forward
	var side := origin.cross(forward)
	var distance := launch_distance(kind)
	var steps := ceili(width/(CELL*2.))
	for z in range(floori(SHORE_OFFSET),ceili(PILOT+R.RADIUS[kind])+1,2):
		for x in range(-steps,steps+1):
			var at := pos(pos(origin,forward,z),side,width*.5*x/steps)
			if terrain.sample(at).x>-WATER_DEPTH_MIN:
				return false
	var queue: Array[Vector2i] = [Vector2i.ZERO]
	var seen := {Vector2i.ZERO:true}
	var head := 0
	while head<queue.size():
		var cell := queue[head]
		head += 1
		if head*CELL*CELL>=area:
			return true
		for delta: Vector2i in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var next := cell+delta
			if seen.has(next):
				continue
			seen[next] = true
			var at := S.point_on_sphere(origin,forward*(distance+next.y*CELL)+side*next.x*CELL)
			if terrain.sample(at).x<=-WATER_DEPTH_MIN:
				queue.append(next)
	return false

func _large_route(sim,yard,start: Vector3,kind: int,traffic: Array,leaving: bool) -> PackedVector3Array:
	# Dùng nửa bề rộng khi thử mớn nước và nửa chiều dài khi giữ chỗ.
	# Bán kính bao tròn của mẫu hạm lớn hơn hẳn chiều ngang của thân tàu.
	var r: float = R.RADIUS[kind]
	var half_width: float = {R.CARRIER:11.55,R.FERRY:10.65}.get(kind,r*.6)
	var forward := S.tangent(start,yard.forward)
	# Quét đủ nửa vòng phía trước, kể cả hướng ngang trong eo biển.
	for distance in [STAGING_RADIUS,65.,55.,48.,42.,36.,28.,20.]:
		for i in 21:
			var angle := ceili(i*.5)*PI/20.*(-1. if i%2 else 1.)
			var direction := forward.rotated(start,angle)
			var p := pos(start,direction,distance)
			if reserved(sim,p,r+HULL_GAP) or not _clear(start,p,r,traffic,leaving):
				continue
			if _free_water(sim,yard.id,start,p,r) and _wet(pos(start,direction,-r),pos(p,direction,r),half_width+.35):
				return PackedVector3Array([p])
	return PackedVector3Array()

func departure(sim,yard,kind: int,ship=null) -> PackedVector3Array:
	var r: float = R.RADIUS[kind]
	var pilot := pos(yard.up,yard.forward,PILOT)
	var start: Vector3 = ship.up if ship else pos(yard.up,yard.forward,launch_distance(kind))
	var traffic := _traffic(sim,yard.up,ship.id if ship else -1)
	# Cùng một đoạn thẳng thoát cửa cho mọi lớp tàu trước khi rẽ ra ô đậu.
	if not ship:
		if not _clear(pos(yard.up,yard.forward,GATE),pilot,r,traffic) or not _free_water(sim,yard.id,start,pilot,r):
			return PackedVector3Array()
	if r>7.:
		var leg := _large_route(sim,yard,start if ship else pilot,kind,traffic,ship!=null)
		if not ship and not leg.is_empty():
			leg.insert(0,pilot)
		return leg
	var heading := S.tangent(pilot,yard.forward)
	var anchor := start if ship else pilot
	var spacing := 2.*r+HULL_GAP
	var rings := floori((STAGING_RADIUS-TURN_RADIUS)/spacing)+1
	var route := PackedVector3Array() if ship else PackedVector3Array([pilot])
	var turns: Array[Vector3] = []
	for detour in 2:
		if detour:
			turns = _turns(sim,yard,anchor,S.tangent(anchor,heading),r,traffic,ship!=null)
			if turns.is_empty():
				break
		for band in range(rings-1,-1,-1):
			var dist := TURN_RADIUS+band*spacing
			var samples := maxi(2,ceili(dist*PI*.5/spacing))
			for j in range(samples,-1,-1):
				for side in [-1,1]:
					if j==0 and side==1:
						break
					var angle: float = side*j*PI*.5/samples
					var q := pos(pilot,heading.rotated(pilot,angle),dist)
					if terrain.sample(q).x>-WATER_DEPTH_MIN or reserved(sim,q,r+HULL_GAP):
						continue
					if not _clear(q,q,r,traffic):
						continue
					if not detour:
						if not _leg(sim,yard.id,anchor,q,r,traffic,ship!=null):
							continue
					if not _wet(pos(q,heading,-r),pos(q,heading,r),r):
						continue
					if detour:
						var bend := Vector3.ZERO
						for turn in turns:
							if R.dist(turn,q)>1. and _leg(sim,yard.id,turn,q,r,traffic):
								bend = turn
								break
						if bend.is_zero_approx():
							continue
						route.append(bend)
					route.append(q)
					return route
	return PackedVector3Array()

func stage(ship,yard,route: PackedVector3Array) -> void:
	ship.staging = yard.id
	ship.mode = R.TRAVEL
	ship.goal = route[-1]
	ship.waypoint = 0
	ship.focus = -1
	ship.forward = S.tangent(ship.up,route[0])
	ship.path = route

func clear_gates(sim) -> void:
	if yards.is_empty() or sim.time<next_sweep:
		return
	next_sweep = sim.time+RETRY
	for id in yards:
		var yard = sim.bodies[id]
		if not yard.complete() or yard.demolishing:
			continue
		var end := pos(yard.up,yard.forward,EXIT_LENGTH)
		for uid in sim.sides[yard.team].units:
			var ship = sim.bodies[uid]
			if (ship.kind==R.FERRY and ship.platform.ramp!=0) or ship.layer!=R.WATER or ship.mode!=R.HOLD or ship.stunned>sim.time or ship.rooted>sim.time:
				continue
			if ship.up.distance_squared_to(yard.up)*S.R*S.R>pow(EXIT_LENGTH+EXIT_CLEARANCE_RADIUS+ship.radius,2.):
				continue
			if _distance(ship.up,center(yard.up,yard.forward),end)>=EXIT_CLEARANCE_RADIUS+ship.radius:
				continue
			var route := departure(sim,yard,ship.kind,ship)
			if not route.is_empty():
				stage(ship,yard,route)
