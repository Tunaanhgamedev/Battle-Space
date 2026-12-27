extends RefCounted
## Bộ điều khiển công trình chiến lược Bệ Phóng Tên Lửa (missile_pad) & quỹ đạo ICBM (icbm_missile).
## Vòng đời 4 trạng thái rõ ràng:
##   1) PRODUCING  : chế tạo/nạp tên lửa (produce_loop), có thanh tiến trình.
##   2) READY      : sẵn sàng phóng (idle_loop; mở ngắm chọn vùng phát deploy, hủy ngắm phát fold).
##   3) LAUNCHING  : phát launch_seq (3.0s), vượt LaunchClearance (~66%) ẩn MissileRoot & sinh icbm_missile.
##   4) RELOADING  : phát fold (1.5s) thu lá chắn & tay cẩu, chuyển sang chu kỳ sản xuất tiếp theo.
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")

enum { STANDBY = 0, PRODUCING = 1, READY = 2, LAUNCHING = 3, RELOADING = 4 }

const ICBM_METAL := 260.0
const ICBM_POWER := 300.0
const PRODUCE_SECONDS := 28.0
const DEPLOY_SECONDS := 1.50
const FOLD_SECONDS := 1.50
const LAUNCH_SECONDS := 3.00
const HANDOFF_RATIO := 0.66 # t = 1.98s / 3.0s: mũi tên lửa vượt qua LaunchClearance (9.50 m)
const CLEARANCE_HEIGHT := 9.50
const WARHEAD_OFFSET := 2.92
const NOZZLE_TO_COM := 2.50
const PAD_SCALE := 1.0

const ICBM_RADIUS := 56.0
const ICBM_DAMAGE := 2200.0
const ICBM_STRUCT_MULT := 1.45

var state := STANDBY
var state_started := 0.0
var progress := 0.0
var auto_produce := true
var aiming := false
var aim_changed := -10.0
var aim_base := 0.0
var pre_open := 0.0
var handoff_done := false
var target_up := Vector3.ZERO
var flight_id := -1

static func produce_duration(level: int) -> float:
	return PRODUCE_SECONDS / (1.0 + 0.18 * maxi(0, level - 1))

func aim_open_at(now: float) -> float:
	if state != READY:
		return 0.0
	var dt := maxf(0.0, now - aim_changed)
	if aiming:
		return clampf(aim_base + dt / DEPLOY_SECONDS, 0.0, 1.0)
	return clampf(aim_base - dt / FOLD_SECONDS, 0.0, 1.0)

func set_aiming(now: float, active: bool) -> void:
	if state != READY or aiming == active:
		if not active:
			aiming = false
		return
	aim_base = aim_open_at(now)
	aim_changed = now
	aiming = active

func can_afford(base) -> bool:
	return base.metal >= ICBM_METAL and base.power >= ICBM_POWER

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
	if base.metal < ICBM_METAL or base.power < ICBM_POWER:
		if manual:
			return "Cần %d KL và %d điện để chế tạo tên lửa." % [roundi(ICBM_METAL), roundi(ICBM_POWER)]
		return "shortage"
	base.metal -= ICBM_METAL
	base.power -= ICBM_POWER
	state = PRODUCING
	state_started = sim.time
	progress = 0.0
	handoff_done = false
	aiming = false
	aim_base = 0.0
	return ""

func cancel_produce(sim, b) -> bool:
	if state != PRODUCING:
		return false
	var refund_ratio := clampf(1.0 - progress, 0.0, 1.0)
	var base = sim.sides[b.team]
	base.metal += ICBM_METAL * refund_ratio
	base.power += ICBM_POWER * refund_ratio
	state = STANDBY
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
	if not point.is_finite() or point.is_zero_approx():
		return "Hãy chọn tọa độ mục tiêu trên hành tinh."
	var dest := point.normalized()
	var d := R.dist(b.up, dest)
	if d < R.STRIKE_MIN or d > R.STRIKE_RANGE + 0.05:
		return "Chọn mục tiêu từ %d m đến %s." % [roundi(R.STRIKE_MIN), R.STRIKE_TEXT]
	pre_open = aim_open_at(sim.time)
	aiming = false
	aim_base = 0.0
	target_up = dest
	state = LAUNCHING
	state_started = sim.time
	handoff_done = false
	progress = 0.0
	sim.launched.emit(b.id)
	sim.message.emit("Bệ phóng mở chốt khai hỏa • Tên lửa chiến lược rời bệ!")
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
			if auto_produce and not b.upgrading and can_afford(sim.sides[b.team]):
				start_produce(sim, b, false)
		PRODUCING:
			if b.upgrading:
				return
			var rate: float = sim.sides[b.team].rate
			progress = minf(1.0, progress + dt * rate / produce_duration(b.level))
			if progress >= 1.0:
				progress = 1.0
				state = READY
				state_started = sim.time
				aiming = false
				aim_base = 0.0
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
				var flight := build_flight(sim, b.team, b.id, b.up, b.forward, start_pos, target_up)
				flight_id = int(flight.id)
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
				if auto_produce and not b.upgrading and can_afford(sim.sides[b.team]):
					start_produce(sim, b, false)

static func bezier(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, u: float) -> Vector3:
	var inv := 1.0 - u
	var inv2 := inv * inv
	var u2 := u * u
	return p0 * (inv2 * inv) + p1 * (3.0 * inv2 * u) + p2 * (3.0 * inv * u2) + p3 * (u2 * u)

static func bezier_tangent(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, u: float) -> Vector3:
	var inv := 1.0 - u
	return (p1 - p0) * (3.0 * inv * inv) + (p2 - p1) * (6.0 * inv * u) + (p3 - p2) * (3.0 * u * u)

# Phân phối tham số thời gian: vọt khỏi bệ -> lướt qua đỉnh apex -> bổ nhào tăng tốc mạnh ở giai đoạn cuối.
static func warp_progress(raw_t: float) -> float:
	var t := clampf(raw_t, 0.0, 1.0)
	return clampf(0.62 * t + 0.38 * t * t, 0.0, 1.0)

static func flight_point(flight: Dictionary, raw_t: float) -> Vector3:
	var u := warp_progress(raw_t)
	return bezier(flight.p0, flight.p1, flight.p2, flight.p3, u)

static func flight_tangent(flight: Dictionary, raw_t: float) -> Vector3:
	var u := warp_progress(raw_t)
	var tang := bezier_tangent(flight.p0, flight.p1, flight.p2, flight.p3, u)
	if tang.length_squared() < 0.0001:
		var fallback: Vector3 = flight.p3 - flight.p0
		return fallback.normalized()
	return tang.normalized()

static func build_flight(sim, team: int, pad_id: int, pad_up: Vector3, pad_forward: Vector3, start_pos: Vector3, dest_up: Vector3) -> Dictionary:
	var arc_dist := R.dist(pad_up, dest_up)
	var theta := pad_up.angle_to(dest_up)
	var ground_pt: Vector3 = sim.terrain.surface(dest_up, 0.0)
	# Độ võng dây cung trên mặt cầu R=1000m để đỉnh quỹ đạo luôn vọt cao trên bầu trời, không cắt xuyên lòng hành tinh.
	var chord_sag := S.R * (1.0 - cos(theta * 0.5))
	var apex_alt := clampf(85.0 + arc_dist * 0.22, 105.0, 340.0)
	var half_cos := maxf(0.32, cos(theta * 0.5))
	var control_lift := (chord_sag + apex_alt) / (0.75 * half_cos)
	# P1 thẳng đứng hoàn toàn theo pad_up để tiếp tuyến lúc chuyển giao khớp 100% hướng phóng thẳng đứng.
	var p1 := start_pos + pad_up * control_lift
	var approach_back := S.tangent(dest_up, pad_up)
	if approach_back.is_zero_approx():
		approach_back = pad_forward
	var lateral_lead := clampf(arc_dist * 0.16, 18.0, 140.0)
	var p2 := ground_pt + dest_up * (control_lift * 0.92) + approach_back * lateral_lead
	# P3 đặt lùi đúng bằng chiều dài mũi WarheadTip (2.92 m) dọc hướng bổ nhào để tại t=1.0 WarheadTip chạm mặt đất chuẩn xác!
	var terminal_dir := (ground_pt - p2).normalized()
	var p3 := ground_pt - terminal_dir * WARHEAD_OFFSET
	var span := clampf(4.6 + arc_dist * 0.0024, 4.8, 8.8)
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
		"p1": p1,
		"p2": p2,
		"p3": p3,
		"elapsed": 0.0,
		"span": span,
		"due": sim.time + span
	}

static func step_flights(sim, dt: float) -> void:
	if sim.icbms.is_empty():
		return
	for i in range(sim.icbms.size() - 1, -1, -1):
		var f: Dictionary = sim.icbms[i]
		var next_elapsed: float = float(f.elapsed) + dt
		f.elapsed = next_elapsed
		var span: float = float(f.span)
		var raw_t := clampf(next_elapsed / span, 0.0, 1.0)
		var center_pos := flight_point(f, raw_t)
		var dir := flight_tangent(f, raw_t)
		var tip_pos := center_pos + dir * WARHEAD_OFFSET
		var hit_ground := raw_t >= 1.0
		if not hit_ground and raw_t > 0.55:
			var tip_up := tip_pos.normalized()
			var floor_h: float = S.R + sim.terrain.sample(tip_up).y
			if tip_pos.length() <= floor_h + 0.08:
				hit_ground = true
		if not hit_ground:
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
		var dmg := ICBM_DAMAGE * falloff
		if b.structure or (b.kind == R.COMMANDER and not b.titan):
			dmg *= ICBM_STRUCT_MULT
		sim._impact(b, dmg, false, false, Vector3.ZERO, dest_up)
		if sim.winner >= 0:
			return
