extends RefCounted
## Cùng một ảnh chụp cho GDScript và BattleSpatial.scan_v2 (tools/battle_spatial.cpp).
## Mỗi hàng: vị trí theo mét (0..2), bán kính, lớp, phe, ID, di động, loại (1 công trình, 2 bay cao),
## tầm đất/không, ưu tiên, tầm quan sát, giới hạn lớp. Đầu ra ở cột 14..19.
const STRIDE := 20
const CELL := 24.
const ANY := -1
const LOW_ONLY := -2
const HIGH_FLIGHT := 2
const CONCEALED := 3
const LAND := 0
const SHIP := 1
const AIR := 2
const PUSH := 14
const GROUND_LOCK := 17
const AIR_LOCK := 18
const SPOTTED := 19

class Bucket:
	var key: Vector3i
	var low := Vector3.INF
	var high := -Vector3.INF
	var ids: Array[int] = []
	var teams := 0
	var layers := 0
	var max_radius := 0.

# Truy vấn từ cùng dữ liệu trước khi đẩy. Mỗi cặp chỉ cộng lực đúng một lần.
static func scan(rows: PackedFloat32Array, radius: float) -> PackedFloat32Array:
	var grid := {}
	var columns := {}
	var positions := PackedVector3Array()
	for i in range(0,rows.size(),STRIDE):
		var p := Vector3(rows[i],rows[i+1],rows[i+2])
		positions.append(p)
		var cell := Vector3i((p/CELL).floor())
		if rows[i+8]!=CONCEALED:
			var bin: Bucket = grid.get(cell)
			if not bin:
				bin = Bucket.new()
				bin.key = cell
				grid[cell] = bin
				if not columns.has(cell.x):
					columns[cell.x] = []
				columns[cell.x].append(bin)
			bin.ids.append(i)
			bin.low = bin.low.min(p)
			bin.high = bin.high.max(p)
			bin.max_radius = maxf(bin.max_radius,rows[i+3])
			bin.teams |= 1 << int(rows[i+5])
			bin.layers |= 1 << int(rows[i+4])
		rows[i+PUSH] = 0.
		rows[i+PUSH+1] = 0.
		rows[i+PUSH+2] = 0.
		rows[i+GROUND_LOCK] = -1.
		rows[i+AIR_LOCK] = -1.
		rows[i+SPOTTED] = -1.
	# Bỏ qua ô trống, giữ thứ tự x/y/z để lực đẩy không đổi do làm tròn.
	for column: Array in columns.values():
		column.sort_custom(func(a: Bucket,b: Bucket) -> bool: return a.key < b.key)
	var diameter := 2.*radius
	for i in range(0,rows.size(),STRIDE):
		@warning_ignore("integer_division")
		var p := positions[i/STRIDE]
		var ground := rows[i+9]
		var air := rows[i+10]
		var vision := rows[i+12]
		var filter_layer := int(rows[i+13])
		var span := Vector3.ONE*maxf(10.,maxf(vision,maxf(ground,air)))
		var lo := Vector3i(((p-span)/CELL).floor())
		var hi := Vector3i(((p+span)/CELL).floor())
		var best_ground := INF
		var best_air := INF
		var best_spot := INF
		var team := rows[i+5]
		var opponents := ~(1 << int(team))
		var layer_bit := 1 << int(rows[i+4])
		var max_range := maxf(vision,maxf(ground,air))
		for x in range(lo.x,hi.x+1):
			if not columns.has(x):
				continue
			for bin: Bucket in columns[x]:
				var key := bin.key
				if key.y<lo.y or key.y>hi.y or key.z<lo.z or key.z>hi.z:
					continue
				var gap := p.distance_squared_to(p.clamp(bin.low,bin.high))
				var limit_max := (rows[i+3]+bin.max_radius)*.91
				var pushes := bin.ids[-1]>i and rows[i+8]!=CONCEALED and (bin.layers & layer_bit)!=0 and gap<limit_max*limit_max
				var targets := (bin.teams & opponents)!=0 and max_range>0. and gap<=max_range*max_range
				if not pushes and not targets:
					continue
				for j in bin.ids:
					if i==j or (not pushes and team==rows[j+5]) or (not targets and j<i):
						continue
					@warning_ignore("integer_division")
					var delta := p-positions[j/STRIDE]
					var d2 := delta.length_squared()
					if pushes and j>i and rows[i+4]==rows[j+4] and (rows[i+7] or rows[j+7]):
						var limit := (rows[i+3]+rows[j+3])*.91
						if d2<limit*limit:
							var d := sqrt(d2)
							if d<.0001:
								delta = Vector3.RIGHT if absf(p.x)<radius*.85 else Vector3.BACK
							var f := (limit-d)*(.5 if rows[i+7]==rows[j+7] else 1.)/(1. if d<.0001 else d)
							var push := delta*f
							for axis in 3:
								if rows[i+7] and (not rows[j+7] or rows[i+7]<=rows[j+7]):
									rows[i+PUSH+axis] += push[axis]
								if rows[j+7] and (not rows[i+7] or rows[j+7]<=rows[i+7]):
									rows[j+PUSH+axis] -= push[axis]
					if not targets or team==rows[j+5]:
						continue
					var layer := int(rows[j+4])
					if filter_layer==LOW_ONLY and rows[j+8]==HIGH_FLIGHT:
						continue
					if filter_layer>=0 and (filter_layer!=layer or (filter_layer==SHIP and not rows[j+7])):
						continue
					var reach := air if layer==AIR else maxf(vision,ground)
					if reach<=0. or d2>reach*reach:
						continue
					var distance := diameter*asin(sqrt(d2)/diameter)
					if distance>reach:
						continue
					var id := rows[j+6]
					var score := -1. if id==rows[i+11] else distance+(35. if rows[j+8]==1. else 0.)
					if layer==AIR:
						if score<best_air or (score==best_air and id<rows[i+AIR_LOCK]):
							best_air = score
							rows[i+AIR_LOCK] = id
					elif distance<=ground:
						if score<best_ground or (score==best_ground and id<rows[i+GROUND_LOCK]):
							best_ground = score
							rows[i+GROUND_LOCK] = id
					elif score<best_spot or (score==best_spot and id<rows[i+SPOTTED]):
						best_spot = score
						rows[i+SPOTTED] = id
		if vision>0. and rows[i+GROUND_LOCK]>=0.:
			rows[i+SPOTTED] = rows[i+GROUND_LOCK]
	return rows
