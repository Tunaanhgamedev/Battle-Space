extends RefCounted
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")

const ANUBIS_BREAK_REACH := 100.0

# Tên tiếng Việt, tên tiếng Anh, hồi chiêu, tầm, bán kính/nửa rộng, sát thương, màu và mô tả.
const DATA = {
	"Titan gốc":["Pháo Plasma Công Phá","Siege Plasma Cannon",10,90,15,1360,"58efff","Tụ 0,4s, bắn đạn đại bác plasma gây 1.360 sát thương nổ AOE, đẩy lùi nhẹ lính nhỏ và phá 20% giáp trong 4s."],
	"Thor":["Ném Búa Hồi Quy","Mjolnir Throw",9,84,5,710,"498fff","Ném búa Mjolnir xuyên thẳng 2 lượt (đi + về), mỗi lượt 710 sát thương. Lượt về kéo nhẹ lính địch 5 m, Titan 2 m (không kéo công trình)."],
	"Zeus":["Xạ Tuyến Railgun","Split-Rail Piercer",10,110,3,1430,"87ffff","Tụ điện 0,35s ở Railgun 2 nòng tay phải, phóng tia plasma xuyên thẳng toàn bộ địch (1.430 sát thương; +30% lên xe bọc thép nặng & công trình)."],
	"Achilles":["Thương Kỵ Xung Phong","Spartan Charge",11,32,5,1540,"ffbc44","Dồn lực Khiên Hoplite & Thương Pháo lao nhanh: hất văng & gây 1.190 sát thương lính nhỏ, đâm mục tiêu lớn đầu tiên gây 1.540 sát thương và phá 30% giáp 4s."],
	"Poseidon":["Thủy Lao Đinh Ba","Trident Hydro-Cage",12,70,13,1100,"32cfff","Gây 1.100 sát thương khi lồng nước xuất hiện. Dựng lồng nước trong 2,5s: trói chân (Root — không thể di chuyển, vẫn xoay bắn được) quân địch trong vùng và khiến chúng chịu thêm +15% sát thương."],
	"Hades":["Song Kích Đoạt Mệnh","Bident Execution",9,58,12,1370,"b19aff","Vung Song Kích chém sóng băng hồn bán nguyệt gây 1.370 sát thương (gấp đôi x2 nếu địch dưới 30% máu) và giảm 50% hiệu quả hồi máu/sửa chữa trong 4s."],
	"Anubis":["Hội Tụ Thái Dương","Obelisk Convergence",11,85,0,1838.5,"ffd567","6 trụ Obelisk chiếu tia hội tụ đốt 1 mục tiêu trong 2,5s (0,25s/lần: tổng 1.838,5 sát thương qua 10 nhịp tăng dần, cộng hưởng Ấn Ký [G]). Tự ngắt nếu chết hoặc vượt 100 m."],
	"Wukong":["Như Ý Biến Đại","Jingu Extend Slam",10,70,6,1325,"ffce46","Phóng đại Gậy Như Ý gấp đôi rồi đập thẳng xuống dải đường dài 70 m, gây 1.325 sát thương và làm choáng (Stun) 1,2s."],
	"Vigilante":["Phản Lực Lùi Bắn","Afterburner Evade",10,22,10,1510.0/6.0,"54eeff","Kích hoạt cánh X-Wing giật lùi nhanh tối đa 22 m (kiểm tra va chạm) và xả 6 micro-rocket gây tổng cộng 1.510 sát thương nổ liên hoàn vào vị trí vừa đứng."]
}

var hero: String
var title: String
var english: String
var cooldown: float
var reach: float
var radius: float
var damage: float
var tint: Color
var tip: String
var ready_at := 0.
var events: Array[Dictionary] = []
var moving := false

func _init(name: String) -> void:
	hero = name
	var row: Array = DATA[name]
	title = row[0]
	english = row[1]
	cooldown = float(row[2])
	reach = float(row[3])
	radius = float(row[4])
	damage = float(row[5])
	tint = Color(String(row[6]))
	tip = row[7]

func valid(b) -> bool:
	return is_instance_valid(b) and b.hp>0 and b.riding<0 and not b.hidden

func endpoint(c,p: Vector3) -> Vector3:
	if not p.is_finite() or p.is_zero_approx():
		return Vector3.ZERO
	var d: float = R.dist(c.up,p)
	if d<.1:
		if hero in ["Poseidon","Titan gốc"]:
			return c.up
		return S.point_on_sphere(c.up,c.forward*reach)
	var length: float = minf(reach,d) if hero in ["Poseidon","Titan gốc"] else reach
	return S.point_on_sphere(c.up,S.tangent(c.up,p)*length)

func find_lock_target(sim,c,p: Vector3) -> int:
	if not p.is_finite() or p.is_zero_approx():
		return -1
	var best_id := -1
	var best_d := INF
	for b in sim.bodies.values():
		if not valid(b) or b.team==c.team:
			continue
		var gap: float = R.dist(b.up,p)
		if gap<=b.radius+4.5 and gap<best_d:
			best_d = gap
			best_id = b.id
	return best_id

func cast(sim,c,p: Vector3,id: int) -> String:
	if not valid(c) or not sim.is_player_controlled(c) or sim.secondary(c.team)!=self or sim.time<ready_at:
		return "Chiêu chưa sẵn sàng."
	var dest := endpoint(c,p)
	var aim_dir: Vector3 = c.forward
	if hero=="Anubis":
		var lock: int = id if id>=0 else find_lock_target(sim,c,p)
		var victim = sim.bodies.get(lock)
		if not valid(victim) or victim.team==c.team or R.dist(c.up,victim.up)>reach+.05:
			return "Chọn mục tiêu địch trong %d m." % roundi(reach)
		id = victim.id
		dest = victim.up
		if R.dist(c.up,dest)>.1:
			aim_dir = S.tangent(c.up,dest)
			c.forward = aim_dir
	elif hero=="Vigilante":
		if c.lock_until>sim.time:
			return "Đang cố định song pháo."
		var back_dir: Vector3 = -S.tangent(c.up,p) if p.is_finite() and not p.is_zero_approx() and R.dist(c.up,p)>.5 else -c.forward
		c.forward = -back_dir
		aim_dir = back_dir
		dest = S.point_on_sphere(c.up,back_dir*reach)
	elif dest.is_zero_approx():
		return "Chọn hướng trên hành tinh."
	else:
		if R.dist(c.up,dest)>.1:
			aim_dir = S.tangent(c.up,dest)
			c.forward = aim_dir
	var dash: bool = hero in ["Achilles","Vigilante"]
	var life: float = {"Thor":1.35,"Anubis":2.5,"Poseidon":2.7,"Vigilante":1.,"Achilles":.48,"Titan gốc":.75,"Zeus":.35,"Hades":.52,"Wukong":.4}[hero]
	var e := {"hero":hero,"from":c.up,"to":dest,"dir":aim_dir,"pos":c.up,"id":id,"start":sim.time,"life":life,"count":0,"hits":{},"done":false,"radius":radius,"tint":tint}
	if dash:
		moving = true
		c.mode = R.HOLD
		c.path.clear()
		c.moving = false
	events.append(e)
	ready_at = sim.time+cooldown
	sim.secondary_fx.emit(e)
	sim.skill_used.emit(c.id)
	return ""

func large(b) -> bool:
	return b.titan or b.structure or b.kind in [R.TANK,R.COMMANDER] or b.radius>=3.

func heavy_armored(b) -> bool:
	return b.structure or b.titan or b.kind in [2,R.TRUCK,R.TANK,R.LEVIATHAN,R.CRUISER,R.CARRIER,R.COMMANDER]

func shove(sim,b,dir: Vector3,length: float) -> void:
	if not b.mobile() or b.rooted>sim.time or dir.is_zero_approx():
		return
	for i in range(ceili(length),0,-1):
		var q: Vector3 = S.point_on_sphere(b.up,dir*i)
		if sim.nav.clear(b.layer,b.up,q) and not sim.occupied(q,b.radius,b.id):
			sim.powers.move_to(sim,b,q)
			break

# Dải quét trên mặt cầu, gồm cả hai đầu đoạn.
func near_line(b,a: Vector3,z: Vector3,pad:=0.) -> bool:
	var v := z-a
	var closest := a+v*clampf((b.up-a).dot(v)/maxf(1e-12,v.length_squared()),0.,1.)
	return b.up.distance_squared_to(closest)*S.R*S.R<=pow(radius+pad+b.radius,2.)

func sweep(sim,c,e: Dictionary,a: Vector3,z: Vector3,back:=false) -> void:
	var first = null
	var nearest := INF
	var charge_dir: Vector3 = e.get("dir",S.tangent(a,z))
	var spear_z: Vector3 = S.point_on_sphere(z,charge_dir*1.8) if hero=="Achilles" else z
	for b in sim.bodies.values():
		if sim.winner>=0:
			return
		if not valid(b) or b.team==c.team or e.hits.has(b.id):
			continue
		if hero=="Achilles" and large(b):
			if not near_line(b,a,spear_z,.6):
				continue
			var dist: float = R.dist(a,b.up)
			if dist<nearest:
				first = b
				nearest = dist
			continue
		if not near_line(b,a,z):
			continue
		e.hits[b.id] = true
		var hit := damage
		match hero:
			"Thor":
				if back and R.dist(b.up,c.up)>.25:
					shove(sim,b,S.tangent(b.up,c.up),2. if b.titan else 5.)
			"Achilles":
				hit = 1190.
				var side_axis := a.cross(charge_dir).normalized()
				var sign_s := 1. if (b.up-a).dot(side_axis)>=0. else -1.
				var push_dir: Vector3 = S.tangent(b.up,b.up+side_axis*sign_s+charge_dir*.35)
				shove(sim,b,push_dir,6.)
			"Zeus":
				if heavy_armored(b):
					hit *= 1.3
			"Hades":
				b.wounded_until = maxf(b.wounded_until,sim.time+4.)
				sim.debuff_until = maxf(sim.debuff_until,b.wounded_until)
				if b.hp<b.maximum*.3:
					hit *= 2.
					sim.powers.fx.emit("exec",b.up,b.up,maxf(4.5,b.radius*1.6),.55,Color("7ef9ff"),-1)
			"Wukong":
				b.stunned = maxf(b.stunned,sim.time+1.2)
				sim.debuff_until = maxf(sim.debuff_until,b.stunned)
		sim._impact(b,hit)
	if sim.winner<0 and valid(first):
		sim._impact(first,damage)
		if valid(first):
			first.pierced = maxf(first.pierced,sim.time+4.)
			sim.debuff_until = maxf(sim.debuff_until,first.pierced)
		e.done = true

func burst(sim,p: Vector3) -> void:
	for b in sim.powers.around(sim,1,p,radius):
		if sim.winner>=0:
			return
		sim._impact(b,damage,false,false,Vector3.ZERO,Vector3.ZERO,hero=="Vigilante")
		if hero=="Titan gốc" and valid(b):
			b.shredded = maxf(b.shredded,sim.time+4.)
			sim.debuff_until = maxf(sim.debuff_until,b.shredded)
			if not large(b) and R.dist(p,b.up)>.05:
				shove(sim,b,S.tangent(p,b.up),4.)

func cancel() -> void:
	for e in events:
		e.done = true
	events.clear()
	moving = false

func tick(sim) -> void:
	if events.is_empty():
		return
	var c = sim.commander(0)
	if not valid(c) or not c.titan or c.transition>0 or not sim.is_player_controlled(c):
		cancel()
		return
	for e in events.duplicate():
		if sim.winner>=0:
			cancel()
			return
		var t: float = sim.time-float(e.start)+.00001
		match hero:
			"Anubis":
				var b = sim.bodies.get(e.id)
				if not valid(b) or R.dist(c.up,b.up)>ANUBIS_BREAK_REACH:
					e.done = true
				else:
					e.to = b.up
					if R.dist(c.up,b.up)>.1:
						c.forward = S.tangent(c.up,b.up)
					while valid(b) and int(e.count)<10 and t>=(int(e.count)+1)*.25:
						var idx: int = int(e.count)
						var mult := 1. if idx<4 else (1.35 if idx<8 else 1.75)
						# Tổng trọng số 4 + 4 × 1,35 + 2 × 1,75 = 12,9.
						sim._impact(b,damage*mult/12.9)
						e.count = idx+1
						if sim.winner>=0 or not valid(b):
							e.done = true
							break
			"Thor":
				if t>=.15:
					var back := t>.751
					if back and int(e.count)==0:
						var end_out: Vector3 = e.to
						if not (e.pos as Vector3).is_equal_approx(end_out):
							sweep(sim,c,e,e.pos,end_out,false)
							e.pos = end_out
						e.hits.clear()
						e.count = 1
					var q: Vector3 = (e.to as Vector3).slerp(c.up,minf(1.,(t-.75)/.6)) if back else (e.from as Vector3).slerp(e.to,minf(1.,(t-.15)/.6))
					sweep(sim,c,e,e.pos,q,back)
					e.pos = q
			"Achilles","Vigilante":
				if moving and t>=.1:
					var q: Vector3 = (e.from as Vector3).slerp(e.to,minf(1.,(t-.1)/.36))
					var steps := maxi(1,ceili(R.dist(c.up,q)))
					var start: Vector3 = c.up
					for i in range(1,steps+1):
						var next := start.slerp(q,float(i)/steps)
						if not sim.nav.clear(c.layer,c.up,next):
							moving = false
							break
						if hero=="Achilles":
							sweep(sim,c,e,c.up,next)
						if bool(e.done) or sim.occupied(next,c.radius,c.id):
							moving = false
							break
						sim.powers.move_to(sim,c,next)
						e.pos = next
					if t>=.46 or not moving:
						moving = false
						if hero=="Achilles":
							e.done = true
				if hero=="Vigilante":
					while int(e.count)<6 and t>=.35+.09*int(e.count):
						burst(sim,e.from)
						e.count = int(e.count)+1
						if sim.winner>=0:
							break
			"Poseidon":
				if t>=.2 and e.count==0:
					e.count = 1
					burst(sim,e.to)
				if t>=.2 and t<float(e.life):
					var until: float = float(e.start)+float(e.life)
					for b in sim.powers.around(sim,1,e.to,radius):
						if b.mobile():
							b.rooted = maxf(b.rooted,until)
							sim.debuff_until = maxf(sim.debuff_until,until)
			"Hades":
				var q: Vector3 = (e.from as Vector3).slerp(e.to,clampf((t-.12)/.4,0.,1.))
				if t>=.12:
					sweep(sim,c,e,e.pos,q)
				e.pos = q
			_:
				if t<.4 and hero in ["Zeus","Wukong"]:
					e.from = c.up
					var locked_dir: Vector3 = S.tangent(c.up,c.up+(e.dir as Vector3))
					e.to = S.point_on_sphere(c.up,locked_dir*reach)
				elif t<.4 and hero=="Titan gốc":
					e.from = c.up
				if t>=float(e.life):
					if hero=="Titan gốc":
						burst(sim,e.to)
					else:
						sweep(sim,c,e,e.from,e.to)
		if bool(e.done) or t>=float(e.life):
			e.done = true
			events.erase(e)
