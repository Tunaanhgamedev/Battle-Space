extends RefCounted

const Data = preload("res://scripts/roster.gd")
const R = preload("res://battle/planets.gd").RADIUS
const Blade = preload("res://scripts/sword_motion.gd")
const TARGET_RADIUS := 1.16
const RESPAWN = 4.0
signal shot(index: int, channel: String, finish: Vector3, duration: float)
signal impact(point: Vector3, destroyed: bool)

class Unit:
	var id: int
	var altitude := 0.
	var melee: Blade
	var up: Vector3
	var forward: Vector3
	var goal: Vector3
	var manual := false
	var moving := false
	var motion_speed := 0.
	var stride_rate := 1.

	func walking() -> bool:
		return moving and motion_speed>preload("res://scripts/action_anim.gd").MIN_SPEED

	func pace() -> float:
		return stride_rate if walking() else 1.
	var locks := {}
	var cooldown := {}
	var focus := -1

class Dummy:
	var up: Vector3
	var kind: String
	var hp := 160
	var life := 0
	var timer := 0.0

	func center() -> Vector3:
		return up * (R + (5.0 if kind == "air" else 1.52))

var units: Array[Unit] = []
var targets: Array[Dummy] = []
var flights: Array[Dictionary] = []
var score := 0
var time := 0.

static func point_on_sphere(up: Vector3, offset: Vector3) -> Vector3:
	if offset.is_zero_approx():
		return up
	return up.rotated(up.cross(offset).normalized(), offset.length() / R).normalized()

static func at(p: Vector2) -> Vector3:
	return point_on_sphere(Vector3.UP, Vector3(p.x,0,p.y))

static func tangent(up: Vector3, direction: Vector3) -> Vector3:
	var side := direction.slide(up)
	if side.length_squared() < 0.0000001:
		side = (Vector3.RIGHT if absf(up.x) < .85 else Vector3.BACK).slide(up)
	return side.normalized()

# Hai điểm đối cực không xác định duy nhất một cung. Chọn một điểm trung gian
# trên xích đạo của điểm phóng để không nội suy qua tâm hành tinh.
static func arc_direction(start: Vector3, dest: Vector3, t: float) -> Vector3:
	if start.dot(dest)>-.99999:
		return start.slerp(dest,t)
	var mid := tangent(start,dest)
	return start.slerp(mid,2.*t) if t<.5 else mid.slerp(dest,2.*t-1.)

static func frame(up: Vector3, forward: Vector3) -> Basis:
	var z := tangent(up, forward)
	return Basis(up.cross(z).normalized(), up, z)

func _init() -> void:
	for p in Data.START:
		var unit := Unit.new()
		unit.id = units.size()
		if unit.id==Data.VANGUARD:
			unit.melee = Blade.new()
		unit.up = at(p)
		unit.goal = unit.up
		unit.forward = tangent(unit.up, Vector3(-.72,0,1))
		units.append(unit)
	for entry in Data.TARGETS:
		var target := Dummy.new()
		target.up = at(entry[0])
		target.kind = entry[1]
		targets.append(target)

func halt(indices: Array) -> void:
	for i in indices:
		var unit := units[i]
		unit.manual = false
		if unit.melee:
			unit.melee.cancel()
		unit.moving = false
		unit.focus = -1
		unit.locks.clear()
		unit.goal = unit.up

func move(indices: Array, point: Vector3, right: Vector3) -> void:
	halt(indices)
	var side := tangent(point, right)
	var depth := side.cross(point)
	# Assign the leftmost robot to the leftmost slot to limit crossing paths.
	var order := indices.duplicate()
	order.sort_custom(func(a,b): return units[a].up.dot(side) < units[b].up.dot(side))
	for k in order.size():
		var unit := units[order[k]]
		var row := k / 3
		var slots := mini(3, order.size() - 3*row)
		var dx := float(k % 3) - (slots-1) * .5
		var dz := row-.5 if order.size() > 3 else 0.0
		unit.goal = point_on_sphere(point, (side*dx + depth*dz) * 5.8)
		unit.manual = true

func nearest(i: int, channel: String) -> int:
	var best := -1
	var distance := INF
	for j in targets.size():
		var t := targets[j]
		if t.kind != channel or t.hp <= 0:
			continue
		var d := units[i].up.angle_to(t.up)
		if d < distance:
			distance = d
			best = j
	return best

func attack(indices: Array, target: int = -1) -> int:
	var count := 0
	for i in indices:
		var unit := units[i]
		var channels: Dictionary = Data.UNITS[i].weapons
		if target >= 0 and (targets[target].hp <= 0 or not channels.has(targets[target].kind)):
			continue
		if target >= 0:
			unit.locks[targets[target].kind] = target
			unit.focus = target
		else:
			unit.locks.clear()
			unit.focus = -1
			var closest := INF
			for channel in channels:
				var j := nearest(i, channel)
				if j < 0:
					continue
				unit.locks[channel] = j
				var distance := unit.up.angle_to(targets[j].up)
				if distance < closest:
					closest = distance
					unit.focus = j
		if unit.focus >= 0:
			unit.manual = false
			count += 1
	return count

func tick(delta: float) -> void:
	time += delta
	for t in targets:
		if t.hp <= 0:
			t.timer -= delta
			if t.timer <= 0:
				t.hp = 160
				t.life += 1
	for k in range(flights.size()-1,-1,-1):
		var f := flights[k]
		f.left -= delta
		if f.left > 0:
			continue
		flights.remove_at(k)
		var t := targets[f.target]
		if t.life != f.life or t.hp <= 0:
			continue
		_hit(t,f.damage)
	for i in units.size():
		_step(i,delta)

func _hit(t: Dummy,damage: int) -> void:
	t.hp = maxi(t.hp-damage,0)
	if t.hp == 0:
		t.timer = RESPAWN
		score += 1
	impact.emit(t.center(),t.hp == 0)

func _step(i: int, delta: float) -> void:
	var unit := units[i]
	var spec: Dictionary = Data.UNITS[i]
	unit.motion_speed = 0.
	if unit.melee:
		var blade := unit.melee
		blade.step_length = 0.
		if blade.victim>=0 and time-blade.started>=Blade.CONTACT:
			var dummy := targets[blade.victim]
			if dummy.hp>0 and unit.up.angle_to(dummy.up)*R<=Data.MELEE_REACH+TARGET_RADIUS:
				_hit(dummy,spec.weapons.ground[2])
			blade.victim = -1
		if time-blade.started<Blade.CLIP/Blade.SPEED:
			unit.cooldown.ground = maxf(0.,unit.cooldown.ground-delta)
			return
	for channel in unit.locks.keys():
		var j: int = unit.locks[channel]
		if targets[j].hp <= 0:
			unit.locks.erase(channel)
			if unit.focus == j:
				unit.focus = -1
	if unit.focus < 0 and not unit.locks.is_empty():
		unit.focus = unit.locks.values()[0]
	var stop := 0.035
	var direction := unit.forward
	var distance := 0.0
	if unit.focus >= 0:
		var t := targets[unit.focus]
		unit.goal = t.up
		stop = Data.MELEE_REACH+.65 if unit.melee else spec.weapons[t.kind][0] * .85
	if unit.manual or unit.focus >= 0:
		distance = unit.up.angle_to(unit.goal) * R
		if distance > .01:
			direction = tangent(unit.up,unit.goal)
		var turn := unit.forward.signed_angle_to(direction,unit.up)
		unit.forward = unit.forward.rotated(unit.up,clampf(turn,-delta*5.2,delta*5.2))
	unit.moving = distance > stop + .002
	if unit.moving:
		var sprint := Blade.SPRINT if unit.melee and unit.focus>=0 else 1.
		var step := minf(distance-stop, spec.speed * delta*sprint)
		unit.motion_speed = step/maxf(.001,delta)
		unit.stride_rate = unit.motion_speed/maxf(.1,spec.speed)
		if unit.melee:
			unit.melee.previous = unit.up
			unit.melee.step_length = step
			unit.melee.stride += step
		var axis := unit.up.cross(direction).normalized()
		unit.up = unit.up.rotated(axis,step/R).normalized()
		unit.forward = tangent(unit.up,unit.forward.rotated(axis,step/R))
	else:
		unit.manual = false
	for channel in spec.weapons:
		unit.cooldown[channel] = maxf(0.0,unit.cooldown.get(channel,0.0)-delta)
		if not unit.locks.has(channel) or unit.cooldown[channel] > 0.0:
			continue
		var j: int = unit.locks[channel]
		var t := targets[j]
		var gun: Array = spec.weapons[channel]
		var d := unit.up.angle_to(t.up)*R
		if unit.melee:
			if d<=gun[0]+TARGET_RADIUS and unit.forward.dot(direction)>=.94:
				unit.melee.begin(time,j,d-TARGET_RADIUS)
				unit.cooldown[channel] = gun[1]
				unit.moving = false
			continue
		if d > gun[0] or (j == unit.focus and unit.forward.dot(direction)<.94):
			continue
		var duration := maxf(.16, d / gun[3])
		unit.cooldown[channel] = gun[1]
		flights.append({"target":j,"life":t.life,"damage":gun[2],"left":duration})
		shot.emit(i,channel,t.center(),duration)
