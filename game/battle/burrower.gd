extends RefCounted
## Bộ điều khiển Robot khoan ngầm (Subterranean Drill Burrower):
## 1) Khai thác khoáng sản tự hành không cần xây Mỏ kim loại (deploy -> mine_loop -> fold).
## 2) Chiến đấu cận chiến mũi khoan xuyên giáp (+35% sát thương lên công trình, trụ & xe tăng).
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")

enum { IDLE = 0, APPROACH_ORE = 1, DEPLOYING = 2, MINING = 3, FOLDING = 4 }

const DEPLOY_TIME := 0.65
const FOLD_TIME := 0.28
const ATTACK_CLIP := 0.50
const CONTACT_TIME := 0.20
const VEIN_STANDOFF := 3.1
const CHARGE_BOOST := 1.18
const HIT_ARC := 0.45

var state := IDLE
var state_started := -10.0
var ore_id := -1
var slot_index := 0
var auto_mine := false
var resume_mining := false
var retreating := false
var next_mine_scan := 0.0

var pending_action := 0 # 0: nghỉ, 1: chạy lệnh hiện tại, 2: chuyển vỉa, 3: rút lui về căn cứ
var pending_ore := -1

var cooldown := 0.0
var attack_started := -10.0
var victim := -1
var lunge := 0.0
var chasing := -1
var destination := Vector3.ZERO
var repath := 0.0
var boost := 1.0
var step_length := 0.0
var stride := 0.0
var previous := Vector3.ZERO

func anchored() -> bool:
	return state in [DEPLOYING, MINING, FOLDING]

func is_mining() -> bool:
	return state == MINING and ore_id >= 0

func is_harvesting() -> bool:
	return state in [APPROACH_ORE, DEPLOYING, MINING] or (state == FOLDING and pending_action == 2)

static func is_siege_target(enemy) -> bool:
	if enemy == null:
		return false
	if enemy.structure or (enemy.kind == R.COMMANDER and not enemy.titan):
		return true
	return enemy.kind in [R.TANK, R.TRUCK, 2, R.BURROWER]

static func armor_scale(b, attacker_up: Vector3) -> float:
	if not attacker_up.is_zero_approx() and R.dist(b.up, attacker_up) > 0.05:
		if b.forward.dot(S.tangent(b.up, attacker_up)) >= 0.25:
			return R.BURROWER_FRONT_ARMOR
	return R.BURROWER_HULL_ARMOR

static func workers_on_vein(sim, vein: int, ignore_id := -1, anchored_only := false) -> Array:
	var list := []
	for other in sim.bodies.values():
		if other.id == ignore_id or other.hp <= 0. or other.riding >= 0 or not other.burrow:
			continue
		var br = other.burrow
		var matches: bool = (br.ore_id == vein and (br.state in [DEPLOYING, MINING] if anchored_only else br.state in [APPROACH_ORE, DEPLOYING, MINING]))
		if not matches and not anchored_only and br.state == FOLDING and br.pending_action == 2 and br.pending_ore == vein:
			matches = true
		if matches:
			list.append(other)
	return list

static func rim_point(sim, b, vein: int, slot: int) -> Vector3:
	var vein_up: Vector3 = sim.deposits[vein]
	var base_dir := S.tangent(vein_up, sim.homes[b.team])
	if base_dir.is_zero_approx():
		base_dir = S.tangent(vein_up, Vector3.RIGHT)
	var angles := [0.0, 0.52, -0.52, 1.05, -1.05, 1.57, -1.57, PI] if slot == 0 else [PI, 2.55, -2.55, 1.85, -1.85, 1.25, -1.25, 0.0]
	for ang: float in angles:
		var candidate := S.point_on_sphere(vein_up, base_dir.rotated(vein_up, ang) * VEIN_STANDOFF)
		if sim.nav.valid(R.LAND, candidate) and not sim.occupied(candidate, b.radius):
			return candidate
	return vein_up if sim.nav.valid(R.LAND, vein_up) else Vector3.ZERO

func cancel_combat() -> void:
	victim = -1
	attack_started = -10.0
	chasing = -1
	boost = 1.0
	lunge = 0.0

func cancel_mining(sim, b) -> void:
	var was_mining := is_mining()
	state = IDLE
	ore_id = -1
	pending_action = 0
	pending_ore = -1
	resume_mining = false
	retreating = false
	cancel_combat()
	if was_mining:
		sim._income(b.team)

func _begin_fold(sim, b, next_act: int, next_vein := -1) -> void:
	var was_mining := is_mining()
	state = FOLDING
	state_started = sim.time
	ore_id = -1
	pending_action = next_act
	pending_ore = next_vein
	b.moving = false
	cancel_combat()
	if was_mining:
		sim._income(b.team)

func interrupt_for_order(sim, b, clear_auto := true) -> void:
	if clear_auto:
		auto_mine = false
	resume_mining = false
	retreating = false
	pending_ore = -1
	if state in [DEPLOYING, MINING]:
		_begin_fold(sim, b, 1)
	elif state == FOLDING:
		ore_id = -1
		pending_action = 1
	else:
		state = IDLE
		ore_id = -1
		pending_action = 0

func assign_vein(sim, b, vein: int, keep_auto := false) -> String:
	if vein < 0 or vein >= sim.deposits.size():
		return "Hãy chọn một vỉa quặng trống trên cạn."
	if sim.owners.has(vein):
		return "Vỉa quặng này đã có Mỏ kim loại."
	if R.Maps.offshore(vein) or sim.terrain.sample(sim.deposits[vein]).x < 0.:
		return "Vỉa ngoài khơi — Robot khoan chỉ khai thác trên đất liền."
	if ore_id == vein and state in [APPROACH_ORE, DEPLOYING, MINING]:
		if keep_auto:
			auto_mine = true
		return ""
	var workers := workers_on_vein(sim, vein, b.id)
	if workers.size() >= R.BURROWER_MAX_PER_VEIN:
		return "Vỉa quặng này đã đủ %d robot khoan." % R.BURROWER_MAX_PER_VEIN
	var chosen_slot := 0
	for w in workers:
		if w.burrow.slot_index == 0:
			chosen_slot = 1
			break
	var rim := rim_point(sim, b, vein, chosen_slot)
	if rim.is_zero_approx():
		return "Không có mép đất trống quanh vỉa quặng này."
	var route: PackedVector3Array = sim.nav.path(R.LAND, b.up, rim)
	if route.is_empty():
		return "Không có đường bộ tới vỉa quặng này."
	if keep_auto:
		auto_mine = true
	resume_mining = false
	retreating = false
	cancel_combat()
	b.focus = -1
	b.locks.clear()
	if state in [DEPLOYING, MINING]:
		_begin_fold(sim, b, 2, vein)
		return ""
	if state == FOLDING:
		pending_action = 2
		pending_ore = vein
		return ""
	ore_id = vein
	slot_index = chosen_slot
	state = APPROACH_ORE
	state_started = sim.time
	b.mode = R.TRAVEL
	b.goal = rim
	b.path = route
	b.waypoint = 0
	b.retarget = sim.time + 1.5
	b.blocked = 0.0
	b.replans = 0
	return ""

func find_free_vein(sim, b, exclude := -1) -> int:
	var best := -1
	var best_score := INF
	var enemy_home: Vector3 = sim.homes[1 - b.team]
	for i in sim.deposits.size():
		if i == exclude or sim.owners.has(i) or R.Maps.offshore(i):
			continue
		var p: Vector3 = sim.deposits[i]
		if sim.terrain.sample(p).x < 0. or R.dist(p, enemy_home) < 42.:
			continue
		var workers := workers_on_vein(sim, i, b.id)
		if workers.size() >= R.BURROWER_MAX_PER_VEIN:
			continue
		if _vein_threatened(sim, b.team, p, 24.):
			continue
		var d := R.dist(b.up, p) + workers.size() * 8.
		if d >= best_score:
			continue
		var slot := 1 if (workers.size() == 1 and workers[0].burrow.slot_index == 0) else 0
		var rim := rim_point(sim, b, i, slot)
		if rim.is_zero_approx() or sim.nav.path(R.LAND, b.up, rim).is_empty():
			continue
		best_score = d
		best = i
	return best

func _vein_threatened(sim, team: int, point: Vector3, radius: float) -> bool:
	var limit_sq := pow(radius / S.R, 2.) * 1.05
	for uid in sim.sides[1 - team].units + [sim.sides[1 - team].commander]:
		var foe = sim.bodies.get(uid)
		if foe and foe.hp > 0. and foe.riding < 0 and not foe.guns.is_empty():
			if point.distance_squared_to(foe.up) <= limit_sq and R.dist(point, foe.up) <= radius:
				return true
	return false

func _nearest_ground_threat(sim, b, radius: float):
	var locked = sim.bodies.get(b.locks.get("ground", -1))
	if _valid(b, locked) and R.dist(b.up, locked.up) <= radius:
		return locked
	var best = null
	var best_d := radius
	for uid in sim.sides[1 - b.team].units + [sim.sides[1 - b.team].commander]:
		var foe = sim.bodies.get(uid)
		if not _valid(b, foe):
			continue
		var d := R.dist(b.up, foe.up)
		if d <= best_d:
			best_d = d
			best = foe
	return best

func _start_retreat(sim, b) -> void:
	var to_home := S.tangent(b.up, sim.homes[b.team])
	var behind := S.tangent(sim.homes[b.team], to_home) if not to_home.is_zero_approx() else S.tangent(sim.homes[b.team], -S.tangent(sim.homes[b.team], sim.homes[1 - b.team]))
	var safe := Vector3.ZERO
	for dist_home: float in [10.0, 14.0, 8.0]:
		for ang: float in [0.0, 0.6, -0.6, 1.2, -1.2, PI]:
			var cand := S.point_on_sphere(sim.homes[b.team], behind.rotated(sim.homes[b.team], ang) * dist_home)
			if sim.nav.valid(R.LAND, cand) and not sim.occupied(cand, b.radius) and R.dist(b.up, cand) > 6.0:
				safe = cand
				break
		if not safe.is_zero_approx():
			break
	if safe.is_zero_approx():
		safe = sim.homes[b.team]
	var route: PackedVector3Array = sim.nav.path(R.LAND, b.up, safe)
	cancel_combat()
	b.focus = -1
	b.locks.clear()
	if route.is_empty():
		retreating = false
		b.mode = R.HOLD
		return
	retreating = true
	b.mode = R.TRAVEL
	b.goal = safe
	b.path = route
	b.waypoint = 0
	b.retarget = sim.time + 1.5
	b.blocked = 0.0
	b.replans = 0

func _seek_auto_vein(sim, b, exclude := -1) -> bool:
	next_mine_scan = sim.time + 0.65
	var next_vein := find_free_vein(sim, b, exclude)
	if next_vein < 0:
		return false
	return assign_vein(sim, b, next_vein, auto_mine) == ""

func _over_vein_cap(sim, b) -> bool:
	if ore_id < 0:
		return true
	var anchored_workers := workers_on_vein(sim, ore_id, -1, true)
	if anchored_workers.size() <= R.BURROWER_MAX_PER_VEIN:
		return false
	anchored_workers.sort_custom(func(a, c): return a.id < c.id)
	for idx in mini(R.BURROWER_MAX_PER_VEIN, anchored_workers.size()):
		if anchored_workers[idx].id == b.id:
			return false
	return true

func _valid(b, enemy) -> bool:
	return enemy != null and enemy.team != b.team and enemy.hp > 0. and enemy.layer == R.LAND and enemy.riding < 0

func _contact(b, enemy) -> Vector3:
	var distance := R.dist(b.up, enemy.up)
	var edge_r: float = minf(.65, float(enemy.radius)) if enemy.kind in R.INFANTRY else float(enemy.radius)
	var pt: Vector3 = enemy.up.slerp(b.up, minf(1., edge_r / maxf(.01, distance)))
	return pt * (S.R + float(enemy.altitude) + .72)

func _strike(sim, b, enemy) -> void:
	if not _valid(b, enemy):
		return
	var edge_gap: float = R.dist(b.up, enemy.up) - enemy.radius
	if edge_gap > R.BURROWER_REACH + 0.65:
		return
	var dir := S.tangent(b.up, enemy.up)
	if not dir.is_zero_approx() and b.forward.dot(dir) < HIT_ARC:
		return
	var damage: float = b.guns.ground[2] * (1.1 if b.tactical_buff else 1.) * (.12 if b.decoy else (1.2 if b.rally > sim.time else 1.0))
	var siege := is_siege_target(enemy)
	if siege:
		damage *= R.BURROWER_SIEGE_MULT
	var contact_pt := _contact(b, enemy)
	sim.drill_hit.emit(b.id, contact_pt, siege)
	sim._impact(enemy, damage, true, false, Vector3.ZERO, b.up)

func _move(sim, b, dt: float, charge: bool) -> void:
	var before: Vector3 = b.up
	sim._advance(b, dt, charge)
	step_length = R.dist(before, b.up)
	if step_length > dt * 30.:
		step_length = 0.0
	previous = before
	stride += step_length
	b.moving = step_length > .001

func step(sim, b, dt: float) -> void:
	step_length = 0.0
	b.moving = false
	var rate := .60 if b.disarmed_until > sim.time else (.65 if b.emp_until > sim.time else 1.0)
	cooldown = maxf(0., cooldown - dt * rate * (1.15 if b.tactical_buff else 1.))
	var atk_age: float = sim.time - attack_started
	if victim >= 0 and atk_age + .00001 >= CONTACT_TIME:
		_strike(sim, b, sim.bodies.get(victim))
		victim = -1

	if state == FOLDING:
		if sim.time - state_started < FOLD_TIME:
			return
		var act := pending_action
		var next_vein := pending_ore
		state = IDLE
		pending_action = 0
		pending_ore = -1
		if act == 2:
			if next_vein >= 0:
				if assign_vein(sim, b, next_vein, auto_mine) != "" and auto_mine:
					_seek_auto_vein(sim, b)
				return
			elif auto_mine:
				_seek_auto_vein(sim, b)
				return
		elif act == 3:
			_start_retreat(sim, b)
			return

	if state in [DEPLOYING, MINING]:
		if ore_id < 0 or sim.owners.has(ore_id) or _over_vein_cap(sim, b):
			_begin_fold(sim, b, 2 if auto_mine else 0, -1)
			return
		var threat = _nearest_ground_threat(sim, b, R.BURROWER_GUARD)
		var low_hp: bool = b.hp < b.maximum * 0.28
		if b.under_fire > sim.time and (threat == null or low_hp):
			resume_mining = auto_mine
			_begin_fold(sim, b, 3)
			return
		if threat != null and not low_hp:
			resume_mining = true
			b.mode = R.HOLD
			b.locks.ground = threat.id
			_begin_fold(sim, b, 1)
			return
		var vein_up: Vector3 = sim.deposits[ore_id]
		if R.dist(b.up, vein_up) > 0.15:
			b.forward = S.tangent(b.up, vein_up)
		if state == DEPLOYING and sim.time - state_started >= DEPLOY_TIME:
			state = MINING
			state_started = sim.time
			sim._income(b.team)
		return

	if state == APPROACH_ORE:
		if ore_id < 0 or sim.owners.has(ore_id) or workers_on_vein(sim, ore_id, b.id, true).size() >= R.BURROWER_MAX_PER_VEIN:
			var old_vein := ore_id
			state = IDLE
			ore_id = -1
			b.mode = R.HOLD
			if auto_mine:
				_seek_auto_vein(sim, b, old_vein)
			return
		var ambush = _nearest_ground_threat(sim, b, 16.0)
		if b.under_fire > sim.time and (ambush == null or b.hp < b.maximum * 0.28):
			resume_mining = auto_mine
			state = IDLE
			ore_id = -1
			_start_retreat(sim, b)
			return
		if ambush != null:
			resume_mining = true
			state = IDLE
			ore_id = -1
			b.mode = R.HOLD
			b.locks.ground = ambush.id
		else:
			var vein_up: Vector3 = sim.deposits[ore_id]
			var d_vein := R.dist(b.up, vein_up)
			if d_vein <= VEIN_STANDOFF + 1.15 or (b.waypoint >= b.path.size() and d_vein <= VEIN_STANDOFF + 2.2):
				if d_vein > 0.15:
					b.forward = S.tangent(b.up, vein_up)
				b.mode = R.HOLD
				b.moving = false
				state = DEPLOYING
				state_started = sim.time
				return
			if b.rooted <= sim.time and b.lock_until <= sim.time:
				if b.waypoint >= b.path.size():
					var rim := rim_point(sim, b, ore_id, slot_index)
					b.path = sim.nav.path(R.LAND, b.up, rim) if not rim.is_zero_approx() else PackedVector3Array()
					b.waypoint = 0
					if b.path.is_empty():
						state = IDLE
						ore_id = -1
						b.mode = R.HOLD
						return
				_move(sim, b, dt, false)
			return

	if atk_age < ATTACK_CLIP:
		return

	if retreating:
		if b.mode == R.TRAVEL and b.waypoint < b.path.size() and R.dist(b.up, b.goal) > 3.5:
			if b.rooted <= sim.time and b.lock_until <= sim.time:
				_move(sim, b, dt, false)
			return
		retreating = false
		b.mode = R.HOLD

	var focused: bool = b.mode == R.FOCUS
	var enemy = sim.bodies.get(b.focus if focused else b.locks.get("ground", -1))
	if b.mode == R.TRAVEL or not _valid(b, enemy) or (not focused and R.dist(b.up, enemy.up) > R.BURROWER_GUARD):
		if focused:
			b.mode = R.HOLD
			b.focus = -1
		if chasing >= 0 and b.mode == R.MARCH:
			b.path = sim.nav.path(b.layer, b.up, b.goal)
			b.waypoint = 0
		chasing = -1
		boost = 1.0
		if b.mode in [R.TRAVEL, R.MARCH] and b.rooted <= sim.time and b.lock_until <= sim.time:
			_move(sim, b, dt, false)
			return
		if b.mode == R.HOLD and (auto_mine or resume_mining) and b.under_fire <= sim.time and sim.time >= next_mine_scan:
			resume_mining = false
			_seek_auto_vein(sim, b)
		return

	var gap: float = R.dist(b.up, enemy.up) - enemy.radius
	if gap <= R.BURROWER_REACH:
		b.forward = S.tangent(b.up, enemy.up)
		boost = 1.0
		b.jam_time = 0.0
		if cooldown < .00001:
			attack_started = sim.time
			victim = enemy.id
			lunge = clampf(gap - 0.85, 0.0, 1.35)
			cooldown = b.guns.ground[1]
		return

	if b.rooted > sim.time or b.lock_until > sim.time:
		return

	var moved := chasing >= 0 and R.dist(destination, enemy.up) > 1.4
	if chasing != enemy.id or (sim.time >= repath and (moved or b.waypoint >= b.path.size())):
		if not (focused and chasing < 0 and not b.path.is_empty() and R.dist(b.goal, enemy.up) < 1.4):
			b.path = sim.nav.path(b.layer, b.up, enemy.up)
			b.waypoint = 0
		destination = enemy.up
		chasing = enemy.id
		repath = sim.time + (.20 if gap < 30. else .75)
	if b.waypoint < b.path.size():
		boost = move_toward(boost, CHARGE_BOOST, dt * 1.5)
		_move(sim, b, dt, true)
