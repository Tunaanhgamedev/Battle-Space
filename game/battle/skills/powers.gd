extends RefCounted
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")
signal fx(code: String,origin: Vector3,point: Vector3,radius: float,life: float,tint: Color,target: int)
const AEGIS_SHIELD_HP := 1800.0
const AEGIS_REFLECT_RATIO := 1.0
const AEGIS_BASE_DAMAGE := 200.0
const AEGIS_EMP_DURATION := 3.0
const OLYMPUS_WINDUP := 0.5
const OLYMPUS_AOE_DAMAGE := 1240.0
const OLYMPUS_CHAIN_DAMAGE := 120.0
const OLYMPUS_CHAIN_MAX := 6
const OLYMPUS_EMP_DURATION := 4.0

var zones: Array[Dictionary] = []
var ghosts: Array[int] = []
var shield := 0.0
var shield_max := AEGIS_SHIELD_HP
var absorbed_damage := 0.0
var aegis_active := false
var last_reflect_damage := 0.0
var emp_expiry := 0.0
var dash_end := 0.0
var dash_from := Vector3.ZERO
var dash_to := Vector3.ZERO
var missiles: Array[Dictionary] = []
var next_scan := 0.0

# Hiệu ứng gắn với cơ thể Titan không đi theo Commander khi hạ trụ.
func leave_titan() -> void:
	shield = 0.
	absorbed_damage = 0.
	aegis_active = false
	dash_end = 0.
	for z in zones.duplicate():
		if z.code in ["aegis","salvo","lock","siphon","repair"]:
			zones.erase(z)


const REPAIR_RATE := 900.0
const REPAIR_STEP := 0.25
const REPAIR_TICKS := 20
const REPAIR_HEAL := REPAIR_RATE * REPAIR_STEP

func around(sim,team: int,p: Vector3,r: float) -> Array:
	var list := []
	var chord_sq := (r + .01) * (r + .01)
	for b in sim.bodies.values():
		if b.team == team and (team==0 or not b.hidden) and b.hp > 0 and b.riding < 0 and b.up.distance_squared_to(p)*S.R*S.R <= chord_sq and R.dist(b.up,p)<=r+.001:
			list.append(b)
	return list

func spawn_ghost(sim,p: Vector3,life: float,ignore := -1) -> bool:
	if sim.sides[0].units.size()+sim.sides[0].queued >= R.LIMIT or not sim.nav.valid(R.LAND,p) or sim.occupied(p,1.72,ignore):
		return false
	var id: int = sim._spawn(0,3,p,false,true)
	var b = sim.bodies[id]
	b.expiry = sim.time+life
	b.maximum = 180
	b.hp = 180
	ghosts.append(id)
	return true

func start(sim,c,k,p: Vector3) -> String:
	if not sim.is_player_controlled(c) or c.hp <= 0 or sim.winner >= 0:
		return "Không thể dùng kỹ năng."
	var now: float = sim.time
	var z := {"code":k.code,"p":p,"r":k.radius,"end":now+k.duration,"next":now+1.0,"count":0,"target":-1,"color":k.tint}
	match k.code:
		"mark":
			var best := -INF
			for b in around(sim,1,c.up,k.reach):
				if b.structure or (b.kind==R.COMMANDER and not b.titan):
					continue
				var gap := R.dist(b.up,p)
				var score: float = 1000.-gap if gap<=k.radius else b.radius
				if score>best:
					best = score
					z.target = b.id
			if z.target < 0:
				return "Không có đơn vị địch trong tầm."
			sim.bodies[z.target].marked = z.end
		"vault":
			if R.dist(c.up,p)<2 or not sim.nav.clear(c.layer,c.up,p) or sim.occupied(p,c.radius,c.id):
				return "Chọn điểm đáp trống trên đất liền."
			var side = sim.sides[0]
			if side.units.size()+side.queued+2>R.LIMIT:
				return "Cần 2 chỗ trống để tạo phân thân."
			var second := Vector3.ZERO
			var axis := S.tangent(c.up,p)
			for i in 12:
				var point := S.point_on_sphere(c.up,axis.rotated(c.up,PI/2+i*TAU/12)*4.)
				if R.dist(point,p)>2. and sim.nav.valid(R.LAND,point) and not sim.occupied(point,1.72,c.id):
					second = point
					break
			if second.is_zero_approx() or not spawn_ghost(sim,c.up,k.duration,c.id):
				return "Không đủ đất trống cho 2 phân thân."
			spawn_ghost(sim,second,k.duration,c.id)
			dash_from = c.up
			dash_to = p
			dash_end = now+.32
			c.mode = R.HOLD
			c.path.clear()
			c.moving = false
		"drop":
			var n := 0
			for i in 12:
				var pos := S.point_on_sphere(p,S.tangent(p,Vector3.RIGHT).rotated(p,i*TAU/12)*9)
				if spawn_ghost(sim,pos,8):
					n += 1
				if n == 5:
					break
			if n == 0:
				return "Cần đất trống và chỗ trong giới hạn quân."
		"storm":
			z.next = now+.35
			z.end += .35
		"repair":
			if not c.titan or c.transition > 0:
				return "Cần dạng Titan."
			for old in zones.duplicate():
				if old.code == "repair":
					zones.erase(old)
			z.p = c.up
			z.next = now + REPAIR_STEP
		"tempest":
			z.next = now+.4
		"tide":
			z.next = now+.8
			z.end += .8
		"aegis":
			shield = AEGIS_SHIELD_HP
			shield_max = AEGIS_SHIELD_HP
			absorbed_damage = 0.0
			aegis_active = true
			for old in zones.duplicate():
				if old.code == "aegis":
					zones.erase(old)
		"olympus":
			z.next = now + OLYMPUS_WINDUP
			z.end = now + OLYMPUS_WINDUP + OLYMPUS_EMP_DURATION
		"salvo":
			var targets := around(sim,1,p,k.radius)
			if targets.is_empty():
				return "Không có địch trong tầm."
			targets.sort_custom(func(a,b):
				var small_a: bool = not a.structure and a.radius<=2.5
				var small_b: bool = not b.structure and b.radius<=2.5
				return small_a if small_a!=small_b else a.up.distance_squared_to(p)<b.up.distance_squared_to(p))
			c.salvo = z.end
			for i in 12:
				missiles.append({"side":i%2,"id":targets[i%mini(targets.size(),12)].id,"launch":now+i*.09,"sent":false})
		"surge":
			for b in around(sim,1,p,k.radius):
				sim._impact(b,1000.)
				if b.hp<=0.:
					continue
				b.surge_until = z.end
				if b.mobile():
					var dest := S.point_on_sphere(b.up,-S.tangent(b.up,p)*9)
					if sim.nav.clear(b.layer,b.up,dest) and not sim.occupied(dest,b.radius,b.id):
						move_to(sim,b,dest)
		"lock":
			c.lock_until = z.end
			for gun in c.guns.values():
				gun[0] *= 1.2
	# Chỉ gây sát thương sau khi triệu hồi thành công, không lặp theo nhịp quét vùng.
	if k.code in ["ankh","drop","rally"]:
		for b in around(sim,1,p,k.radius):
			sim._impact(b,1260. if k.code=="ankh" else 1000.)
	fx.emit(k.code,c.up,p,k.radius,k.duration,k.tint,z.target)
	zones.append(z)
	next_scan = now
	return ""

func move_to(sim,b,p: Vector3) -> void:
	b.up = p
	b.forward = S.tangent(p,b.forward)
	var f: Vector3 = sim.terrain.sample(p)
	b.altitude = f.y
	b.slope = f.z

func soak(sim,c,amount: float) -> float:
	if not aegis_active or shield <= 0.0 or not c.titan or not sim.is_player_controlled(c):
		return amount
	var used := minf(amount,shield)
	shield -= used
	absorbed_damage += used
	if shield <= 0.0:
		emp(sim,c)
	return amount-used

func emp(sim,c) -> void:
	if not aegis_active:
		return
	aegis_active = false
	var reflect := absorbed_damage * AEGIS_REFLECT_RATIO + AEGIS_BASE_DAMAGE
	last_reflect_damage = reflect
	shield = 0.0
	absorbed_damage = 0.0
	for z in zones.duplicate():
		if z.code == "aegis":
			zones.erase(z)
	var hits := around(sim,1,c.up,36.0)
	var arcs := 0
	for b in hits:
		if b.hp <= 0.0:
			continue
		b.slow = maxf(b.slow,sim.time + AEGIS_EMP_DURATION)
		b.disarmed_until = maxf(b.disarmed_until,sim.time + AEGIS_EMP_DURATION)
		b.emp_until = maxf(b.emp_until,sim.time + AEGIS_EMP_DURATION)
		if reflect > 0.0:
			sim._impact(b,reflect)
			if arcs < 12:
				fx.emit("chain",c.up,b.up,2.0,0.45,Color("8cf6ff"),-1)
				arcs += 1
		if sim.winner >= 0:
			break
	if not hits.is_empty():
		emp_expiry = maxf(emp_expiry,sim.time + AEGIS_EMP_DURATION)
		sim._income(1)
	if reflect > 0.0:
		sim.message.emit("Quá Tải Khiên Điện phản %d sát thương!" % roundi(reflect))
	fx.emit("emp",c.up,c.up,36.0,0.9,Color("69eeff"),-1)

func death(sim,b) -> void:
	if b.decoy:
		fx.emit("dust",b.up,b.up,3,.6,Color.GOLD,-1)
	if b.team != 1:
		return
	for z in zones:
		if z.code=="mist" and sim.time <= z.end and R.dist(b.up,z.p)<=z.r:
			var c = sim.commander(0)
			if c.hp>0:
				c.hp = minf(c.maximum,c.hp+160.*c.healing_scale(sim.time))
				fx.emit("soul",b.up,c.up,3,.85,z.color,c.id)

func tick(sim) -> void:
	var now: float = sim.time
	if emp_expiry > 0.0 and now >= emp_expiry:
		emp_expiry = 0.0
		sim._income(1)
	if zones.is_empty() and ghosts.is_empty() and missiles.is_empty():
		return
	var c = sim.commander(0)
	if not sim.is_player_controlled(c) or c.hp<=0:
		leave_titan()
		return
	if not c.titan or c.transition>0:
		leave_titan()
	if dash_end>0:
		move_to(sim,c,dash_from.slerp(dash_to,smoothstep(0.,.32,now-dash_end+.32)))
		if now>=dash_end:
			dash_end = 0
	for id in ghosts.duplicate():
		var g = sim.bodies.get(id)
		if not g or g.expiry<=now:
			ghosts.erase(id)
			if g:
				fx.emit("dust",g.up,g.up,3,.6,Color.GOLD,-1)
				sim._erase(g,false)
	for m in missiles.duplicate():
		if now<m.launch:
			continue
		var enemy = sim.bodies.get(m.id)
		if enemy and enemy.hidden:
			enemy = null
		if not enemy and not m.sent:
			var options := around(sim,1,c.up,48.)
			if not options.is_empty():
				enemy = options[0]
				m.id = enemy.id
		if not enemy:
			missiles.erase(m)
		elif not m.sent:
			m.sent = true
			m.launch = now+.42
			fx.emit("rocket",c.up,enemy.up,2+m.side,.42,Color.GOLD,m.id)
		else:
			missiles.erase(m)
			sim._impact(enemy,165.,false,false,Vector3.ZERO,Vector3.ZERO,c.team==0)
	var scan := now>=next_scan
	if scan:
		next_scan = now+.1
	for z in zones.duplicate():
		if sim.winner>=0:
			return
		if z.code in ["siphon","repair"]:
			z.p = c.up
		if z.code=="repair":
			while now+.00001>=z.next and z.count<REPAIR_TICKS:
				z.next += REPAIR_STEP
				z.count += 1
				for ally in around(sim,c.team,c.up,z.r):
					if ally.complete() and not ally.demolishing:
						ally.hp = minf(ally.maximum,ally.hp+REPAIR_HEAL*ally.healing_scale(now))
		if z.code=="storm" and z.count==0 and now+.00001>=z.next:
			z.count = 1
			for b in around(sim,1,z.p,z.r):
				b.stunned = maxf(b.stunned,z.end)
				sim.debuff_until = maxf(sim.debuff_until,b.stunned)
				sim._impact(b,1620.)

		if z.code=="olympus" and z.count==0 and now+.00001>=z.next:
			z.count = 1
			var victims := around(sim,1,z.p,z.r)
			for b in victims:
				if b.hp <= 0.0:
					continue
				b.emp_until = maxf(b.emp_until,now + OLYMPUS_EMP_DURATION)
				sim._impact(b,OLYMPUS_AOE_DAMAGE)
				if sim.winner >= 0:
					return
			# Sét dây chuyền nhảy tuần tự qua tối đa 6 mục tiêu địch còn sống trong vùng.
			var pool := []
			for b in around(sim,1,z.p,z.r):
				if b.hp > 0.0:
					pool.append(b)
			var from_up: Vector3 = z.p
			var shocked := {}
			for _jump in OLYMPUS_CHAIN_MAX:
				var best_target = null
				var best_d := INF
				for b in pool:
					if b.hp <= 0.0 or shocked.has(b.id):
						continue
					var d := R.dist(from_up,b.up)
					if d < best_d:
						best_d = d
						best_target = b
				if not best_target:
					break
				shocked[best_target.id] = true
				fx.emit("chain",from_up,best_target.up,1.5,0.55,z.color,-1)
				from_up = best_target.up
				best_target.emp_until = maxf(best_target.emp_until,now + OLYMPUS_EMP_DURATION)
				sim._impact(best_target,OLYMPUS_CHAIN_DAMAGE)
				if sim.winner >= 0:
					return
			if not victims.is_empty():
				emp_expiry = maxf(emp_expiry,now + OLYMPUS_EMP_DURATION)
				sim._income(1)
		if z.code=="tempest" and now>=z.next and z.count<5:
			var strike := S.point_on_sphere(z.p,S.tangent(z.p,Vector3.BACK).rotated(z.p,z.count*TAU/5)*13)
			z.count += 1
			z.next += .8
			fx.emit("bolt",strike,strike,20,.46,z.color,-1)
			# Tia sét xoay quanh tâm, cả vùng ngắm nhận đủ năm nhịp.
			for b in around(sim,1,z.p,z.r):
				b.stunned = maxf(b.stunned,now+.8)
				sim.debuff_until = maxf(sim.debuff_until,b.stunned)
				sim._impact(b,345.)
		if z.code=="tide" and now>=z.next and z.count==0:
			z.count = 1
			for b in around(sim,1,z.p,z.r):
				sim._impact(b,1280.)
		if z.code in ["mist","siphon"] and now+.00001>=z.next and z.next<=z.end+.00001:
			z.next += 1.
			z.count = 0
			for b in around(sim,1,z.p,z.r):
				var hp: float = b.hp
				sim._impact(b,1450./6. if z.code=="mist" else 410.)
				if z.code=="siphon":
					c.hp = minf(c.maximum,c.hp+(hp-b.hp)*.85*c.healing_scale(now))
					if hp>b.hp and z.count<6:
						fx.emit("soul",b.up,c.up,2,.65,z.color,c.id)
						z.count += 1
		if now>=z.end:
			if z.code=="aegis":
				emp(sim,c)
			if z.code=="rail":
				for b in around(sim,1,z.p,z.r):
					sim._impact(b,1800.*(1.-.5*R.dist(z.p,b.up)/z.r),true)
			if z.code=="lock" and c.titan:
				for gun in c.guns.values():
					gun[0] /= 1.2
			zones.erase(z)
			if z.code=="olympus":
				sim._income(1)
			continue
		if not scan or z.code not in ["rally","mist","ankh","tide"]:
			continue
		var until := minf(z.end,now+.15)
		for b in around(sim,0 if z.code=="rally" else 1,z.p,z.r):
			match z.code:
				"rally":
					if b.mobile():
						b.rally = until
						sim.debuff_until = maxf(sim.debuff_until,until)
				"mist","ankh":
					b.fragile = until
					if z.code=="ankh":
						b.cursed = until
				"tide":
					if z.count>0:
						b.slow = until
