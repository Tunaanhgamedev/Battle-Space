extends RefCounted
## Tìm 10 điểm hạ cánh cho người chơi và điểm đối diện cho AI trên mỗi hành tinh.
const R = preload("res://battle/rules.gd")
const Sphere = preload("res://scripts/simulation.gd")
const COUNT := 10
const CANDIDATES := 500

# Trả về tối đa COUNT cặp [căn cứ người chơi, căn cứ AI].
static func pads(state) -> Array:
	var spots := _candidates(state)
	var pairs := []
	# Ưu tiên đối diện hẳn; bản đồ nhiều biển thì nới dần góc giữa hai căn cứ.
	for limit: float in [150.,125.,100.]:
		pairs.clear()
		var most := cos(deg_to_rad(limit))
		for home: Vector3 in spots:
			var far := spots.filter(func(q): return home.dot(q)<=most)
			far.sort_custom(func(a,b): return home.dot(a)<home.dot(b))
			for enemy: Vector3 in far.slice(0,12):
				if _fits(state,home,enemy) and _fits(state,enemy,home):
					pairs.append([home,enemy])
					break
		if pairs.size()>=COUNT*4:
			break
	if pairs.is_empty():
		return [R.HOMES.duplicate()]
	return _spread(pairs)

# Đất bằng nằm cùng lục địa với hai căn cứ gốc, nên luôn có đường bộ nối nhau.
static func _candidates(state) -> Array:
	var atlas = state.terrain
	var links := {}
	for i in range(0,atlas.edges.size(),2):
		var a: int = atlas.edges[i]
		var b: int = atlas.edges[i+1]
		if not links.has(a):
			links[a] = []
		if not links.has(b):
			links[b] = []
		links[a].append(b)
		links[b].append(a)
	var first: int = atlas.nearest_land[atlas.index(R.HOMES[0])]
	var seen := {first:true}
	var queue := [first]
	var head := 0
	while head<queue.size():
		for next: int in links.get(queue[head],[]):
			if not seen.has(next):
				seen[next] = true
				queue.append(next)
		head += 1
	var rng := RandomNumberGenerator.new()
	rng.seed = 7310
	for i in range(queue.size()-1,0,-1):
		var j := rng.randi_range(0,i)
		var swap: int = queue[i]
		queue[i] = queue[j]
		queue[j] = swap
	var spots := []
	for index: int in queue:
		var p: Vector3 = atlas.points[index]
		if state.flat(p,6.):
			spots.append(p)
			if spots.size()>=CANDIDATES:
				break
	return spots

# Đội hình đầu trận phải đứng được trên đất: trụ sở, 3 vỉa, quân và chỗ xây nhà.
static func _fits(state,home: Vector3,toward: Vector3) -> bool:
	if not state.flat(home,R.RADIUS[R.COMMANDER]):
		return false
	for offset: Vector2 in R.ORES:
		if not state.flat(R.local_at(home,toward,offset),2.2):
			return false
	for offset: Vector2 in [Vector2(-7,-7.6),Vector2(2.5,-10),Vector2(7,-7.6),Vector2(-5,5.4),Vector2(5.6,5.4)]:
		if not state.nav.clear(R.LAND,home,R.local_at(home,toward,offset)):
			return false
	var room := 0
	for offset: Vector2 in state.Bot.SITES:
		if state.flat(R.local_at(home,toward,offset),R.RADIUS[R.FACTORY]):
			room += 1
	return room>=3

# Chọn các điểm cách xa nhau nhất, bắt đầu gần căn cứ gốc.
static func _spread(pairs: Array) -> Array:
	var chosen := []
	var first: Array = pairs[0]
	for pair: Array in pairs:
		if pair[0].dot(R.HOMES[0])>first[0].dot(R.HOMES[0]):
			first = pair
	chosen.append(first)
	while chosen.size()<mini(COUNT,pairs.size()):
		var best: Array = []
		var gap := -1.
		for pair: Array in pairs:
			var nearest := INF
			for other: Array in chosen:
				nearest = minf(nearest,pair[0].angle_to(other[0]))
			if nearest>gap:
				gap = nearest
				best = pair
		chosen.append(best)
	return chosen
