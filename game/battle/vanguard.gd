extends "res://scripts/sword_motion.gd"
## Đột kích của từng Vanguard. Tính cả nhát chém khi ngoài màn hình hoặc chơi headless.
const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")
const ARC := .78801075 # cos(38°), góc mở 76°
const MAX_CLEAVE := 2
var cooldown := 0.
var chasing := -1
var destination := Vector3.ZERO
var repath := 0.
var boost := 1.

func cancel() -> void:
	super()
	boost = 1.

func _valid(b: State.Body,enemy: State.Body) -> bool:
	return enemy != null and enemy.team!=b.team and enemy.hp>0. and enemy.layer==R.LAND and enemy.riding<0

func _inside(b: State.Body,enemy: State.Body,edge:=false) -> bool:
	if not _valid(b,enemy) or b.up.distance_squared_to(enemy.up)*S.R*S.R>pow(R.MELEE_REACH+enemy.radius,2.):
		return false
	var direction := S.tangent(b.up,enemy.up)
	if edge:
		# Tính phần mép giáp bộ binh chạm nón, kể cả khi tâm ở ngoài nón.
		var angle := maxf(0.,b.forward.angle_to(direction)-acos(ARC))
		return angle<PI*.5 and sin(angle)*R.dist(b.up,enemy.up)<=enemy.radius*.45
	return b.forward.dot(direction)>=ARC

# Collider bộ binh chừa khoảng trống quanh thân. Chỉ hiệu ứng dùng mép giáp
# thật, tầm đánh vẫn được kiểm tra từ mép collider.
func _armor(enemy: State.Body) -> float:
	return minf(.6,enemy.radius) if enemy.kind in R.INFANTRY else enemy.radius

func _contact(b: State.Body,enemy: State.Body) -> Vector3:
	var distance := R.dist(b.up,enemy.up)
	var contact: Vector3 = enemy.up.slerp(b.up,minf(1.,_armor(enemy)/maxf(.01,distance)))
	return contact*(S.R+enemy.altitude+.85)

func _strike(sim: State,b: State.Body,enemy: State.Body) -> void:
	# Khóa hướng khi bắt đầu bổ. Địch có thể lùi ra xa hoặc lách sang bên.
	if not _inside(b,enemy):
		if sim.melee_log:
			print("VANGUARD MISS t=%.2f id=%d target=%d" % [sim.time,b.id,victim])
		return
	var damage: float = b.guns.ground[2]*(1.1 if b.tactical_buff else 1.)*(.12 if b.decoy else (1.2 if b.rally>sim.time else 1.))
	var distance := R.dist(b.up,enemy.up)
	sim._impact(enemy,damage,false,false,_contact(b,enemy),b.up)
	# Không quét xe, công trình hay quân đang ở trong xe. Đọc danh sách trước khi xóa quân.
	var adjacent: Array[State.Body] = []
	if sim.winner<0:
		for id in sim.sides[enemy.team].units:
			var other: State.Body = sim.bodies[id]
			# Loại từ xa bằng bình phương dây cung trước khi đo góc quét.
			var reach := R.MELEE_REACH+other.radius
			if id==victim or b.up.distance_squared_to(other.up)*S.R*S.R>reach*reach or other.kind not in R.INFANTRY:
				continue
			if _inside(b,other,true) and R.dist(enemy.up,other.up)<=enemy.radius+other.radius+1.4:
				adjacent.append(other)
				if adjacent.size()==MAX_CLEAVE:
					break
	for other in adjacent:
		sim._impact(other,damage*.30,false,false,_contact(b,other),b.up)
	if sim.melee_log:
		print("VANGUARD HIT t=%.2f id=%d target=%d kind=%d edge=%.2f phase=%.3f damage=%.1f cleave=%d" % [
			sim.time,b.id,victim,enemy.kind,distance-enemy.radius,(sim.time-started)*SPEED/CLIP,damage,adjacent.size()])

func _move(sim: State,b: State.Body,dt: float,charge: bool) -> void:
	var before: Vector3 = b.up
	sim._advance(b,dt,charge)
	step_length = R.dist(before,b.up)
	if step_length>dt*30.: # Dịch chuyển tức thời khi thoát kẹt, không chạy bù quãng đường.
		step_length = 0.
	previous = before
	stride += step_length
	b.moving = step_length>.001

func step(sim: State,b: State.Body,dt: float) -> void:
	step_length = 0.
	b.moving = false
	var rate := .60 if b.disarmed_until>sim.time else (.65 if b.emp_until>sim.time else 1.)
	cooldown = cooldown-dt*rate*(1.15 if b.tactical_buff else 1.) if cooldown>.00001 else 0.
	var age: float = sim.time-started
	if victim>=0 and age+.00001>=CONTACT:
		_strike(sim,b,sim.bodies.get(victim))
		victim = -1
	if age<CLIP/SPEED:
		return
	var focused: bool = b.mode==R.FOCUS
	var enemy: State.Body = sim.bodies.get(b.focus if focused else b.locks.get("ground",-1))
	# Lệnh đi thường cho phép rút lui. Đứng chờ và vừa đi vừa đánh đều chủ động áp sát.
	if b.mode==R.TRAVEL or not _valid(b,enemy) or (not focused and R.dist(b.up,enemy.up)>R.MELEE_ENGAGE):
		if focused:
			b.mode = R.HOLD
			b.focus = -1
		if chasing>=0 and b.mode==R.MARCH:
			b.path = sim.nav.path(b.layer,b.up,b.goal)
			b.waypoint = 0
		chasing = -1
		boost = 1.
		if b.mode in [R.TRAVEL,R.MARCH] and b.rooted<=sim.time and b.lock_until<=sim.time:
			_move(sim,b,dt,false)
		return
	var gap: float = R.dist(b.up,enemy.up)-enemy.radius
	if gap<=R.MELEE_REACH:
		b.forward = S.tangent(b.up,enemy.up)
		boost = 1.
		b.jam_time = 0.
		if cooldown<.00001:
			begin(sim.time,enemy.id,gap+enemy.radius-_armor(enemy))
			cooldown += b.guns.ground[1]
		return
	if b.rooted>sim.time or b.lock_until>sim.time:
		return
	# Dùng đường địa hình và né công trình như bộ binh. Giữ b.goal để tiếp tục hành quân.
	var moved := chasing>=0 and R.dist(destination,enemy.up)>1.4
	if chasing!=enemy.id or (sim.time>=repath and (moved or b.waypoint>=b.path.size())):
		if not (focused and chasing<0 and not b.path.is_empty() and R.dist(b.goal,enemy.up)<1.4):
			b.path = sim.nav.path(b.layer,b.up,enemy.up)
			b.waypoint = 0
		destination = enemy.up
		chasing = enemy.id
		repath = sim.time+(.18 if gap<30. else .75)
	if b.waypoint<b.path.size():
		boost = move_toward(boost,SPRINT,dt*1.6)
		_move(sim,b,dt,true)
