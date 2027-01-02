extends RefCounted
## Bộ điều khiển công trình chiến lược Bệ Phóng Tên Lửa (missile_pad) & quỹ đạo ICBM (icbm_missile).
## STANDBY / READY giữ kẹp đóng kể cả lúc chọn mục tiêu.
## PRODUCING chỉ chạy khi có tiến độ. LAUNCHING bàn giao ở HANDOFF_RATIO.
## RELOADING thu tay cẩu và đóng bệ trước khi nạp đạn tiếp.
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")

enum { STANDBY = 0, PRODUCING = 1, READY = 2, LAUNCHING = 3, RELOADING = 4 }

const FOLD_SECONDS := 1.50
const LAUNCH_SECONDS := 3.00
const HANDOFF_RATIO := .72 # Bàn giao cả mô hình và đạn trong cùng một bước.
const WARHEAD_OFFSET := 2.92
const NOZZLE_TO_COM := 2.50
const PAD_SCALE := 1.0

const ICBM_RADIUS := 56.0

var state := STANDBY
var state_started := 0.0
var progress := 0.0
var auto_produce := true
var aiming := false
var working := false
var handoff_done := false
var launch_bonus := 0.
var target_up := Vector3.ZERO
var flight_id := -1

func set_aiming(_now: float, active: bool) -> void:
	aiming = active and state==READY

func _auto_load(sim, b) -> void:
	if not auto_produce or b.upgrading:
		return
	var base = sim.sides[b.team]
	if base.ammo>0 or R.can_fund_missile(base):
		start_produce(sim,b)

func start_produce(sim, b, manual := false) -> String:
	if sim.winner >= 0 or not b or not b.complete() or b.demolishing or b.upgrading:
		return "Bệ phóng chưa sẵn sàng chế tạo."
	if not sim.is_player(b.team):
		return "Tên lửa chiến lược là vũ khí độc quyền của người chơi."
	if state == PRODUCING:
		return "Bệ phóng đang chế tạo tên lửa."
	if state == READY:
		return "Tên lửa trên bệ đã sẵn sàng phóng."
	if state in [LAUNCHING, RELOADING]:
		return "Bệ phóng đang hoàn tất chu kỳ phóng."
	var base = sim.sides[b.team]
	# Ưu tiên đạn đã trả chi phí tại xưởng, mỗi bệ nhận đúng một quả.
	if base.ammo>0:
		base.ammo -= 1
		progress = 1.
		state = READY
		state_started = sim.time
		handoff_done = false
		aiming = false
		return ""
	if not R.pay_missile(base):
		return R.missile_shortage(base) if manual else "shortage"
	state = PRODUCING
	state_started = sim.time
	progress = 0.0
	handoff_done = false
	aiming = false
	return ""

func cancel_produce(sim, b) -> bool:
	if state != PRODUCING:
		return false
	var refund_ratio := clampf(1.0 - progress, 0.0, 1.0)
	var base = sim.sides[b.team]
	base.metal += R.MISSILE_METAL * refund_ratio
	base.power += R.MISSILE_POWER * refund_ratio
	state = STANDBY
	working = false
	progress = 0.0
	auto_produce = false
	return true

func begin_launch(sim, b, point: Vector3) -> String:
	if sim.winner >= 0 or not b or not b.complete() or b.demolishing or b.upgrading:
		return "Bệ phóng chưa sẵn sàng."
	if not sim.is_player(b.team):
		return "Tên lửa chiến lược chỉ dành cho người chơi."
	if state != READY:
		if state == PRODUCING:
			return "Tên lửa đang nạp (%d%%)." % int(progress * 100.0)
		return "Bệ phóng chưa có tên lửa sẵn sàng."
	var issue := R.missile_target_error(b.up,point)
	if not issue.is_empty():
		return issue
	aiming = false
	target_up = point.normalized()
	launch_bonus = R.launcher_bonus(b.level)
	state = LAUNCHING
	state_started = sim.time
	handoff_done = false
	progress = 0.0
	sim.launched.emit(b.id)
	sim.message.emit("Đã phóng ICBM • %d giây tới mục tiêu." % R.MISSILE_FLIGHT)
	return ""

# Nội suy chiều cao MissileRoot.y trong clip launch_seq (3.0s) để khớp 1:1 tại thời điểm chuyển giao.
static func launch_seq_lift(u: float) -> float:
	var keys := [
		Vector2(0.00, 0.00), Vector2(0.24, 0.00), Vector2(0.30, 0.06),
		Vector2(0.35, 0.04), Vector2(0.40, 0.14), Vector2(0.48, 0.55),
		Vector2(0.58, 1.85), Vector2(0.70, 4.60), Vector2(0.84, 9.60),
		Vector2(1.00, 16.50)
	]
	var clamped := clampf(u, 0.0, 1.0)
	for i in keys.size() - 1:
		var a: Vector2 = keys[i]
		var c: Vector2 = keys[i + 1]
		if clamped <= c.x:
			var f := (clamped - a.x) / maxf(0.0001, c.x - a.x)
			return lerpf(a.y, c.y, smoothstep(0.0, 1.0, f))
	return 16.50

func step(sim, b, dt: float) -> void:
	working = false
	if not b.complete() or b.demolishing:
		if state == PRODUCING:
			cancel_produce(sim, b)
		if aiming:
			set_aiming(sim.time, false)
		return
	if not sim.is_player(b.team):
		return
	match state:
		STANDBY:
			_auto_load(sim,b)
		PRODUCING:
			if b.upgrading:
				return
			var rate: float = sim.sides[b.team].rate
			progress = minf(1.0, progress + dt * rate / R.missile_seconds(b.level))
			working = dt*rate>0. and progress<1.-1.e-8
			if progress >= 1.0-1.e-8:
				progress = 1.0
				state = READY
				state_started = sim.time
				aiming = false
				if b.team == 0:
					sim.message.emit("Tên lửa chiến lược đã nạp xong • Sẵn sàng khai hỏa!")
		READY:
			pass
		LAUNCHING:
			var age: float = sim.time - state_started
			var ratio := clampf(age / LAUNCH_SECONDS, 0.0, 1.0)
			if not handoff_done and ratio >= HANDOFF_RATIO:
				handoff_done = true
				var lift_y := (0.72 + launch_seq_lift(ratio) + NOZZLE_TO_COM) * PAD_SCALE
				var start_pos: Vector3 = b.up * (S.R + float(b.altitude) + lift_y)
				var flight := build_flight(sim, b.team, b.id, b.up, b.forward, start_pos, target_up, state_started)
				flight_id = int(flight.id)
				flight.launch_bonus = launch_bonus
				sim.icbms.append(flight)
				sim.icbm_spawned.emit(flight)
			if age >= LAUNCH_SECONDS:
				state = RELOADING
				state_started = sim.time
		RELOADING:
			if sim.time - state_started >= FOLD_SECONDS:
				state = STANDBY
				state_started = sim.time
				handoff_done = false
				_auto_load(sim,b)

# Phân phối tham số thời gian: vọt khỏi bệ -> lướt qua đỉnh apex -> bổ nhào tăng tốc mạnh ở giai đoạn cuối.
static func warp_progress(raw_t: float) -> float:
	var t := clampf(raw_t, 0.0, 1.0)
	return clampf(0.62 * t + 0.38 * t * t, 0.0, 1.0)

static func flight_point(flight: Dictionary, raw_t: float) -> Vector3:
	var u := warp_progress(raw_t)
	# Tách độ cao khỏi góc bay để tên lửa luôn bay vòng theo mặt cầu.
	# Làm chậm chuyển động ngang ở hai đầu để rời bệ và bổ nhào thẳng đứng.
	var travel := smoothstep(0.,1.,u)
	var start: Vector3 = flight.p0
	var up := S.arc_direction(start.normalized(),flight.target_up,travel)
	var radius := lerpf(start.length(),flight.ground_pt.length()+WARHEAD_OFFSET,travel)
	return up*(radius+4.*u*(1.-u)*flight.apex)

static func flight_tangent(flight: Dictionary, raw_t: float) -> Vector3:
	var delta := flight_point(flight,raw_t+.001)-flight_point(flight,raw_t-.001)
	return delta.normalized() if not delta.is_zero_approx() else -flight.target_up

static func build_flight(sim, team: int, pad_id: int, pad_up: Vector3, pad_forward: Vector3, start_pos: Vector3, dest_up: Vector3, launch_time: float) -> Dictionary:
	var arc_dist := R.dist(pad_up, dest_up)
	var ground_pt: Vector3 = sim.terrain.surface(dest_up, 0.0)
	var apex_alt := clampf(85.0 + arc_dist * 0.22, 105.0, 340.0)
	# Thời gian rời bệ đã nằm trong 10 giây từ lệnh phóng đến lúc nổ.
	var due := launch_time + R.MISSILE_FLIGHT
	var span := maxf(0.001, due - sim.time)
	sim._icbm_serial += 1
	return {
		"id": sim._icbm_serial,
		"team": team,
		"pad_id": pad_id,
		"pad_up": pad_up,
		"pad_forward": pad_forward,
		"target_up": dest_up,
		"ground_pt": ground_pt,
		"p0": start_pos,
		"apex": apex_alt,
		"elapsed": 0.0,
		"span": span,
		"due": due
	}

static func step_flights(sim) -> void:
	if sim.icbms.is_empty():
		return
	for i in range(sim.icbms.size() - 1, -1, -1):
		var f: Dictionary = sim.icbms[i]
		var remaining: float = f.due - sim.time
		f.elapsed = clampf(f.span - remaining, 0., f.span)
		if remaining > 1.e-6:
			continue
		sim.icbms.remove_at(i)
		_detonate(sim, f)
		if sim.winner >= 0:
			return

static func _detonate(sim, f: Dictionary) -> void:
	var team: int = int(f.team)
	var dest_up: Vector3 = f.target_up
	sim.icbm_exploded.emit(f)
	for b in sim.bodies.values():
		if b.team == team or b.riding >= 0 or b.hp <= 0. or not sim.bodies.has(b.id):
			continue
		var d: float = R.dist(b.up, dest_up) - float(b.radius) * 0.5
		if d >= ICBM_RADIUS:
			continue
		var ratio := clampf(d / ICBM_RADIUS, 0.0, 1.0)
		var falloff := lerpf(1.0, 0.25, ratio * ratio * (3.0 - 2.0 * ratio))
		var dmg := (R.missile_damage(b) + float(f.get("launch_bonus",0.))) * falloff
		sim._impact(b, dmg, false, false, Vector3.ZERO, dest_up, team==0)
		if sim.winner >= 0:
			return
