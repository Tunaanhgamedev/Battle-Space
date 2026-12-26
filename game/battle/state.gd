extends RefCounted
## Fixed-step, two-sided battle. Rendering and input hold only the IDs of entities.
const Sphere = preload("res://scripts/simulation.gd")
const Vanguard = preload("res://battle/vanguard.gd")
signal melee_hit(point: Vector3)
var melee_log := "--melee-log" in OS.get_cmdline_user_args()
const TankAim = preload("res://battle/tank_aim.gd")
const Rules = preload("res://battle/rules.gd")
const Roster = preload("res://scripts/roster.gd")
const Bot = preload("res://battle/opponent.gd")
const Atlas = preload("res://battle/atlas.gd")
const Harbor = preload("res://battle/harbor.gd")
const Navigation = preload("res://battle/navigation.gd")
signal changed(id: int)
const Forms = preload("res://battle/skills/forms.gd")
const Ground = preload("res://battle/skills/ground_target.gd")
const Secondary = preload("res://battle/skills/secondary.gd")
signal secondary_fx(event: Dictionary)
var powers := preload("res://battle/skills/powers.gd").new()
signal skill_used(id: int)
signal strike(start: Vector3, point: Vector3, team: int)
signal launched(id: int)
signal fired(id: int, channel: String, target: int, seconds: float)
signal hit(pos: Vector3, destroyed: bool, light_hit: bool)
signal message(text: String)
signal created(id: int)
signal removed(id: int)

class Body:
	var id: int
	var team: int
	var kind: int
	var up: Vector3
	var forward: Vector3
	var goal: Vector3
	var hp: float
	var built := 1.0
	var jobs: Array[int] = []
	var progress := 0.0
	var mode := Rules.HOLD
	var focus := -1
	var moving := false
	var locks := {}
	var timers := {}
	var guns: Dictionary
	var turret: TankAim
	var melee: Vanguard
	var ore := -1
	var under_fire := 0.
	var next_pulse := 0.
	var service_target := -1
	var service_active := false
	var next_search := 0.

	func service_speed() -> float:
		return pow(1.1,level-1)

	func pulse_hp() -> float:
		return 25.*pow(1.2,level-1)

	var layer := Rules.LAND
	var altitude := 0.
	var radius := 0.
	var travel_speed := 0.
	var vision_range := 42.
	var spotted := -1
	var structure := false
	var maximum := 0.
	var path := PackedVector3Array()
	var waypoint := 0
	var retarget := 0.
	var site := -1
	var upgrading := false
	var upgrade_progress := 0.
	var upgrade_speed := 1.
	var demolishing := false
	var demolish_progress := 0.
	var mend := -1   # đơn vị mà drone đang sửa
	var queue: Array[int] = []   # các việc drone sẽ chuyển sang sau việc hiện tại
	var builders: Array[int] = []
	var waiting := false
	var staging := -1 # xưởng đã cấp ô đậu cho tàu đang ra bến
	var launch_retry := 0.
	var level := 1:
		set(value):
			if kind==Rules.COMMANDER and value!=level:
				# Tăng cả máu hiện tại và trần máu, giữ nguyên số HP đã mất.
				# Dùng chung khi nạp cấp trong trận và đặt thẳng C5 ở bãi tập.
				var total := Rules.commander_hp(value,titan)
				if hp>0.:
					hp = clampf(hp+total-maximum,1.,total)
				maximum = total
			level = value
	var charge := 0.
	var short_warned := false
	var paused := false
	var titan := false
	var cooldown := 0.
	var missile := 0.
	var transition := 0.
	var blocked := 0.
	var jam_time := 0.0
	var jam_distance := 0.0
	var near_wall := false
	var slope := 0.
	var replans := 0
	var cargo: Array[int] = []
	var riding := -1
	var fabricating := false
	var rooted := 0.
	var wounded_until := 0.
	var shredded := 0.
	var pierced := 0.
	var skill_time := 0.
	var stunned := 0.
	var slow := 0.
	var fragile := 0.
	var marked := 0.
	var cursed := 0.
	var rally := 0.
	var emp_until := 0.
	var salvo := 0.
	var lock_until := 0.
	var disarmed_until := 0.
	var decoy := false
	var guard_until := 0.
	var illusion := false
	var expiry := 0.

	func seats() -> int:
		return 6 if kind==Rules.TRUCK else (10 if kind==Rules.FERRY else 0)

	func commander_metal() -> float:
		return Rules.METAL_BASE + (level-1)*Rules.METAL_PER_LEVEL

	func training_seconds(unit: int) -> int:
		var bonus := Rules.TRAINING_REDUCTION*(level-1) if kind in Rules.PLANTS else 0
		return maxi(1,Rules.SECONDS[unit]-bonus)

	func commander_power() -> float:
		return Rules.POWER_BASE + (level-1)*Rules.POWER_PER_LEVEL

	func mobile() -> bool:
		return titan or (kind!=Rules.COMMANDER and not structure)

	func center() -> Vector3:
		return up*(Sphere.R+altitude+(6.1 if titan else Rules.HEIGHT[kind]))

	func channel() -> String:
		return "air" if layer==Rules.AIR else "ground"

	func complete() -> bool:
		return built>=1.0

class Base:
	var ai := false
	var metal_cap := 500
	var power_cap := 500
	var ammo := 0
	var slots := 0
	var shields: Array[int] = []
	var second := Secondary.new("Titan gốc")
	var commander_skill: Forms
	var titan_skill := Forms.new("Titan gốc",true)
	var skill := Rules.new_skill(Rules.CLASSIC)
	var variant := Rules.CLASSIC:
		set(value):
			variant = value
			skill = Rules.new_skill(value)
			var hero: String = Rules.TITANS[value]
			second = Secondary.new(hero) if Secondary.DATA.has(hero) else null
			commander_skill = Forms.new(hero,false) if Forms.commander_skills.has(hero) else null
			titan_skill = Forms.new(hero,true) if Forms.titan_skills.has(hero) else null
	var metal := 500.0:
		set(value): metal = clampf(value,0.,metal_cap)
	var power := 500.0:
		set(value): power = clampf(value,0.,power_cap)
	var income := 0.0
	var generation := 0.0
	var drain := 0.0
	var build_drain := 0.0
	var rate := 1.0
	var commander: int
	var sites: Array[int] = []
	var units: Array[int] = []
	var workers: Array[int] = []
	var carriers: Array[int] = []
	var buildings: Array[int] = []
	var charging := 0.
	var produced := 0
	var kills := 0
	var queued := 0

var sides: Array[Base] = [Base.new(),Base.new()]
var bodies := {}
var builders: Array[Body] = []
var deposits: Array[Vector3] = []
var ore_positions := PackedVector3Array()
var owners := {}
var time := 0.0
var winner := -1
var difficulty := 1
var bot := Bot.new()
var terrain: Atlas
var nav: Navigation
var harbor: Harbor
var planet: int
var homes: Array = []   # [căn cứ phe xanh, căn cứ phe đỏ] của trận này
var strikes: Array[Dictionary] = []
var _nearby := {}
const CELL := 32.0
var _enemies: Array = [{},{},{},{}]
var _serial := 0
var _flights: Array[Dictionary] = []
var _padding := 0.0
var _batch := 0
var _scan := 0.0
var _warning_until := 0.0
var debuff_until := 0.0

func _init(level:=1,map_id:=0,world: Atlas=null,landing: Array=[]) -> void:
	difficulty = level
	sides[1].ai = true
	homes = landing.duplicate() if landing.size()==2 else Rules.HOMES.duplicate()
	planet = map_id
	terrain = world if world else load("res://battle/planet%d.res" % planet)
	nav = Navigation.new(terrain)
	harbor = Harbor.new(terrain)
	for team in 2:
		for offset in Rules.ORES:
			deposits.append(local(team,offset))
		var base := sides[team]
		base.commander = _spawn(team,Rules.COMMANDER,homes[team])
		for j in 3:
			_spawn(team,Rules.DRONE,local(team,Vector2((j-1)*7+(2.5 if j==1 else 0.),-7.6 if j!=1 else -10.)))
		_spawn(team,0,local(team,Vector2(-5,5.4)))
		_spawn(team,3,local(team,Vector2(5.6,5.4)))
		_income(team)
	_scatter()
	for up in deposits:
		ore_positions.append(terrain.surface(up,1.9))
	bot.start(level)

func _scatter() -> void:
	# Pools are pre-spaced across categories, including a 61 m home exclusion.
	for g in Rules.Maps.POOLS.size():
		var group: Array = Rules.Maps.POOLS[g]
		var pool := range(group[0],group[1])
		pool.shuffle()
		var picked := 0
		for j in pool:
			if picked>=group[2]:
				break
			var point := terrain.points[terrain.veins[j]]
			if _near_home(point):
				continue
			deposits.append(point)
			picked += 1
		# Căn cứ mới có thể đè lên vài vỉa dựng sẵn: bù vỉa ở chỗ khác.
		while picked<group[2]:
			deposits.append(_spare_vein(g))
			picked += 1
	# Shift a seam-safe, pre-spaced layout between matches, keeping the three
	# coastal categories and never rejecting the final deposits on dense maps.
	for i in range(Rules.Maps.FIRST_COAST,deposits.size()):
		var up := deposits[i]
		var room := 16.
		for other in deposits:
			if other==up:
				continue
			room = minf(room,up.distance_to(other)*Sphere.R-Rules.SPACING-.01)
		if room<.4:
			continue
		var direction := Sphere.tangent(up,Vector3.RIGHT).rotated(up,randf()*TAU)
		var p := Sphere.point_on_sphere(up,direction*randf_range(.2,minf(5.,room)))
		if (Rules.Maps.offshore(i) and terrain.sample(p).x<Rules.Maps.SEA_LEVEL) or (not Rules.Maps.offshore(i) and flat(p,2.)):
			deposits[i] = p

func local(team: int,offset: Vector2) -> Vector3:
	return Rules.local_at(homes[team],homes[1-team],offset)

func _near_home(p: Vector3) -> bool:
	return Rules.dist(p,homes[0])<60. or Rules.dist(p,homes[1])<60.

# group: 0 ven bờ, 1 ngoài khơi, 2 đất liền (cùng thứ tự với Maps.POOLS).
func _spare_vein(group: int) -> Vector3:
	for spacing: float in [Rules.SPACING,20.,8.]:
		for attempt in 3000:
			var p := terrain.points[randi()%terrain.points.size()]
			if _near_home(p):
				continue
			var fits := terrain.sample(p).x<0 if group==1 else flat(p,2.)
			if fits and group==0:
				fits = _beside_water(p)
			if not fits:
				continue
			var crowded := false
			for other in deposits:
				if Rules.dist(p,other)<spacing:
					crowded = true
					break
			if not crowded:
				return p
	return terrain.points[terrain.veins[0]]

func _beside_water(p: Vector3) -> bool:
	var tangent := Sphere.tangent(p,Vector3.RIGHT)*14.
	for i in 8:
		if terrain.sample(Sphere.point_on_sphere(p,tangent.rotated(p,i*TAU/8))).x<0:
			return true
	return false

func deploy_reserves(team: int,count: int) -> void:
	# Optional starting forces for offline AI skirmishes. Normal duels start with five units.
	var total := mini(count,Rules.LIMIT-sides[team].units.size()-sides[team].queued)
	var start := sides[team].units.size()
	for j in 1500:
		if sides[team].units.size()-start>=total:
			break
		var offset := Vector2.from_angle(j*2.39996)*(25.+sqrt(j)*4.)
		var up := local(team,offset)
		var kind := j%5
		if nav.valid(Rules.layer(kind),up):
			_spawn(team,kind,up)


func _spawn(team: int, kind: int, normal: Vector3, site:=false, decoy:=false, facing:=Vector3.ZERO) -> int:
	var b := Body.new()
	b.decoy = decoy
	b.id = _serial
	_serial += 1
	b.up = normal.normalized()
	b.goal = b.up
	b.forward = Sphere.tangent(b.up,homes[1-team])
	if team==0:
		b.forward = Sphere.tangent(b.up,-Sphere.tangent(homes[0],homes[1]))
	if kind==Rules.DOCK:
		harbor.yards.append(b.id)
		b.forward = Sphere.tangent(b.up,facing)
	b.team = team
	b.kind = kind
	if kind==Rules.VANGUARD:
		b.melee = Vanguard.new()
	if kind in [Rules.TANK,Rules.RECON]:
		b.turret = TankAim.new(kind==Rules.RECON)
	b.vision_range = Rules.vision_range(kind)
	b.structure = Rules.building(kind)
	b.guns = Rules.weapon_set(kind)
	b.built = 0.0 if site else 1.0
	b.layer = Rules.layer(kind)
	b.maximum = Rules.HEALTH[kind]
	b.radius = Rules.RADIUS[kind]
	if b.mobile() or kind==Rules.COMMANDER:
		b.travel_speed = Rules.speed(kind)
	var floor_data := terrain.sample(normal)
	b.altitude = floor_data.y
	b.slope = floor_data.z
	if kind==Rules.MINE and floor_data.x<0:
		b.layer = Rules.WATER
	b.hp = Rules.HEALTH[kind]*(.20 if site else 1.0)
	bodies[b.id] = b
	if b.mobile():
		sides[team].units.append(b.id)
		if kind==Rules.DRONE:
			sides[team].workers.append(b.id)
			builders.append(b)
		elif kind==Rules.CARRIER:
			sides[team].carriers.append(b.id)
	elif Rules.building(kind):
		obstacles_dirty = true
		sides[team].buildings.append(b.id)
		if site:
			sides[team].sites.append(b.id)
	created.emit(b.id)
	return b.id

func building_ids(team: int,kind: int,finished:=true) -> Array[int]:
	var result: Array[int] = []
	for id in sides[team].buildings:
		var b: Body = bodies[id]
		if b.kind==kind and (not finished or b.complete()):
			result.append(id)
	return result

func nearest_ore(point: Vector3) -> int:
	var best := -1
	var distance := Rules.SNAP
	for j in deposits.size():
		var d := Rules.dist(point,deposits[j])
		if d < distance:
			best = j
			distance = d
	return best

func commander(team: int) -> Body:
	return bodies.get(sides[team].commander)

func drones(team: int,idle:=false) -> Array[int]:
	var result: Array[int] = []
	for id in sides[team].workers:
		var unit: Body = bodies[id]
		if not idle or (unit.site<0 and unit.mend<0 and unit.mode==Rules.HOLD):
			result.append(id)
	return result

func flat(p: Vector3,r: float) -> bool:
	var floor_data := terrain.sample(p)
	if floor_data.x<0 or floor_data.z>.38:
		return false
	var tangent := Sphere.tangent(p,Vector3.RIGHT)*r
	for i in 8:
		var q := terrain.sample(Sphere.point_on_sphere(p,tangent.rotated(p,i*TAU/8)))
		if q.x<0 or absf(q.y-floor_data.y)>.86:
			return false
	return true

func occupied(p: Vector3,r: float,ignore:=-1) -> bool:
	for base in sides:
		var cmd: Body = bodies.get(base.commander)
		if cmd and cmd.id!=ignore and Rules.dist(p,cmd.up)<r+cmd.radius+.75:
			return true
		for id in base.buildings:
			var wall: Body = bodies[id]
			if id!=ignore and Rules.dist(p,wall.up)<r+wall.radius+.75:
				return true
	return false

func placement(team: int,kind: int,point: Vector3) -> Dictionary:
	var info := {"point":point,"ore":-1,"error":""}
	var base := sides[team]
	if not Rules.building(kind) or point.is_zero_approx():
		info.error = "Hãy chọn một điểm trên hành tinh."
		return info
	if kind==Rules.MINE:
		info.ore = nearest_ore(point)
		if info.ore<0:
			info.error = "Chọn vỉa vàng trên đất hoặc vỉa xanh ngoài khơi."
			return info
		info.point = deposits[info.ore]
		if owners.has(info.ore):
			info.error = "Vỉa này đã có mỏ."
			return info
	elif kind==Rules.DOCK:
		info = harbor.site(self,point)
		if info.error!="":
			return info
	elif not flat(point,Rules.RADIUS[kind]):
		info.error = "Cần vùng đất bằng phẳng, đủ rộng."
		return info
	if kind!=Rules.MINE and nearest_ore(info.point)>=0:
		info.error = "Giữ vỉa quặng cho mỏ kim loại."
	elif kind!=Rules.DOCK and harbor.reserved(self,info.point,Rules.RADIUS[kind]):
		info.error = "Cần để trống hành lang ra tàu của xưởng."
	elif occupied(info.point,Rules.RADIUS[kind]):
		info.error = "Vị trí quá sát công trình khác."
	elif drones(team).is_empty():
		info.error = "Hãy sản xuất drone ở nhà máy hoặc Commander."
	elif base.sites.size()>=Rules.QUEUE:
		info.error = "Đã có 8 công trình chờ hoàn thành."
	elif base.metal<Rules.PRICE[kind]:
		info.error = "Thiếu %d kim loại." % ceili(Rules.PRICE[kind]-base.metal)
	return info

func _detach(worker: Body) -> void:
	if bodies.has(worker.site):
		bodies[worker.site].builders.erase(worker.id)
	worker.site = -1
	worker.mend = -1
	worker.mode = Rules.HOLD
	worker.moving = false

func assist(team: int,ids: Array,id: int) -> int:
	var task: Body = bodies.get(id)
	if not task or task.team!=team or task.complete():
		return 0
	var count := 0
	for uid in ids:
		var worker: Body = bodies.get(uid)
		if not worker or worker.team!=team or worker.kind!=Rules.DRONE:
			continue
		count += _assign(worker,task,true)
	return count

# Drone đang bận thì xếp việc mới vào hàng đợi, rảnh thì nhận việc ngay.
func _assign(worker: Body,task: Body,build: bool) -> int:
	if worker.site==task.id or worker.mend==task.id or worker.queue.has(task.id):
		return 0
	if worker.site>=0 or worker.mend>=0:
		worker.queue.append(task.id)
		return 1
	_begin(worker,task,build)
	return 1

func _begin(worker: Body,task: Body,build: bool) -> void:
	_detach(worker)
	if build:
		worker.site = task.id
		task.builders.append(worker.id)
		task.waiting = false
	else:
		worker.mend = task.id
	worker.mode = Rules.TRAVEL
	worker.goal = task.up
	worker.path = PackedVector3Array([task.up])
	worker.waypoint = 0

# Hết việc hiện tại thì chuyển sang việc đã bấm trước đó, bỏ qua mục tiêu vô dụng.
func _next_task(b: Body) -> void:
	_detach(b)
	while not b.queue.is_empty():
		var id: int = b.queue.pop_front()
		var task: Body = bodies.get(id)
		if not task or task.team!=b.team:
			continue
		if task.complete():
			if task.hp<task.maximum or task.upgrading:
				_begin(b,task,false)
				return
		else:
			_begin(b,task,true)
			return

const REPAIR := 2.0            # HP mỗi giây cho mỗi drone
const WORK_RANGE := 6.0        # drone phải ở trong tầm này (tính từ mép mục tiêu)
# Số giây nâng lên [cấp 2, cấp 3] khi không có drone. Công trình càng quan trọng càng lâu.
const UPGRADE_SECONDS := {
	Rules.MINE: [60.0, 120.0],
	Rules.POWER: [75.0, 150.0],
	Rules.DOCK: [105.0, 210.0],
	Rules.FACTORY: [120.0, 240.0],
	15: [60.,120.],
	16: [120.,240.],
	17: [120.,240.],
	18: [60.,120.],
	19: [60.,120.],
	20: [60.,120.],
	21: [60.,120.],
	22: [60.,120.],
	23: [60.,120.],
	24: [60.,120.],
}
const DRONE_BONUS := 2.0       # mỗi drone làm đồng hồ trôi thêm 2 giây mỗi giây


func repair(team: int,ids: Array,id: int) -> int:
	var target: Body = bodies.get(id)
	if winner>=0 or not target or target.team!=team or not target.complete() or (target.hp>=target.maximum and not target.upgrading):
		return 0
	var count := 0
	for uid in ids:
		var worker: Body = bodies.get(uid)
		if not worker or uid==id or worker.team!=team or worker.kind!=Rules.DRONE:
			continue
		count += _assign(worker,target,false)
	return count

func _mend(dt: float) -> void:
	for b in builders:
		if b.mend<0:
			continue
		var target: Body = bodies.get(b.mend)
		if not target or (target.hp>=target.maximum and not target.upgrading):
			_next_task(b)
			continue
		var distance := Rules.dist(b.up,target.up)
		# Trong tầm làm việc thì hồi máu. Nhiều drone thì cộng dồn.
		if distance<=target.radius+WORK_RANGE:
			target.hp = minf(target.maximum,target.hp+REPAIR*dt*(.5 if target.wounded_until>time else 1.))
		if distance<=target.radius+WORK_RANGE*.7:
			b.mode = Rules.HOLD
			b.moving = false
		else:
			b.mode = Rules.TRAVEL
			b.goal = target.up
			b.path = PackedVector3Array([target.up])
			b.waypoint = 0

func _dispatch(team: int) -> void:
	var idle := drones(team,true)
	for id in sides[team].sites:
		if idle.is_empty():
			return
		var task: Body = bodies[id]
		if not task.waiting:
			continue
		var closest := idle[0]
		for uid in idle:
			if task.up.distance_squared_to(bodies[uid].up)<task.up.distance_squared_to(bodies[closest].up):
				closest = uid
		assist(team,[closest],id)
		idle.erase(closest)

func construct(team: int,kind: int,point: Vector3,workers: Array=[]) -> String:
	if winner>=0:
		return "Trận đấu đã kết thúc."
	var check := placement(team,kind,point)
	if check.error!="":
		return check.error
	if kind not in [Rules.MINE,Rules.POWER,Rules.BATTERY,Rules.DEPOT] and _saving(team,Rules.PRICE[kind]):
		return "Đang để dành kim loại cho Commander."
	sides[team].metal -= Rules.PRICE[kind]
	var id := _spawn(team,kind,check.point,true,false,check.get("forward",Vector3.ZERO))
	var task: Body = bodies[id]
	if check.ore>=0:
		task.ore = check.ore
		owners[check.ore] = id
	if assist(team,workers,id)==0:
		task.waiting = true
		_dispatch(team)
	return ""

func factories(team: int) -> Array[int]:
	var result := building_ids(team,Rules.FACTORY)
	result.append_array(building_ids(team,Rules.DOCK))
	result.append_array(building_ids(team,Rules.AIRBASE))
	result.append_array(sides[team].carriers)
	return result

func can_rescue(team: int) -> bool:
	# Hết drone là Commander (dạng trụ) được tạo lại, dù còn nhà máy hay không.
	return drones(team).is_empty() and not commander(team).titan

func train(team: int,factory: int,kind: int) -> String:
	var b: Body = bodies.get(factory)
	if winner>=0 or not b or b.team!=team or not b.complete() or b.demolishing:
		return "Chọn nhà máy đã hoàn thành."
	var allowed := b.kind in Rules.PLANTS and kind in Rules.line(b.kind)
	var rescue := b.kind==Rules.COMMANDER and kind==Rules.DRONE and can_rescue(team) and b.jobs.is_empty()
	if not allowed and not rescue:
		return "Chọn đúng loại nhà máy để sản xuất."
	var base := sides[team]
	if b.jobs.size()>=Rules.QUEUE:
		return "Hàng đợi đã đủ 8 robot."
	if base.units.size()+base.queued>=Rules.LIMIT:
		return "Đã đạt giới hạn quân số."
	if not rescue and _saving(team,Rules.PRICE[kind]):
		return "Đang để dành kim loại cho Commander."
	if base.metal < Rules.PRICE[kind]:
		return "Thiếu %d kim loại." % ceili(Rules.PRICE[kind]-base.metal)
	base.metal -= Rules.PRICE[kind]
	base.queued += 1
	b.jobs.append(kind)
	return ""

func cancel(team: int,id: int) -> void:
	var b: Body = bodies.get(id)
	if not b or b.team!=team or winner>=0:
		return
	var base := sides[team]
	if b.demolishing:
		b.demolishing = false
		b.demolish_progress = 0.
		_income(team)
	elif b.fabricating and not b.upgrading:
		base.metal += 300.*(1.-b.progress)
		base.power += 400.*(1.-b.progress)
		b.fabricating = false
		b.progress = 0.
	elif not b.complete():
		base.metal += Rules.PRICE[b.kind]*(1.-b.built)
		_erase(b,false)
	elif b.upgrading:
		base.metal += Rules.PRICE[b.kind]*b.level*(1.-b.upgrade_progress)
		b.upgrading = false
		b.upgrade_progress = 0.
	elif not b.jobs.is_empty():
		var kind: int = b.jobs.pop_back()
		base.queued -= 1
		base.metal += Rules.PRICE[kind]*(1.-b.progress if b.jobs.is_empty() else 1.)
		if b.jobs.is_empty():
			b.progress = 0.
			
func demolish_seconds(b: Body) -> float:
	return maxf(1.,Rules.SECONDS[b.kind]*maxf(.2,b.built))
	
func demolish_refund(b: Body) -> float:
	var invested: float = Rules.PRICE[b.kind]*b.built
	for lvl in range(1,b.level):
		invested += Rules.PRICE[b.kind]*lvl
	return invested*.25

func demolish(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	if winner>=0 or not b or b.team!=team or not Rules.building(b.kind):
		return "Chọn công trình của bạn để tháo dỡ."
	if b.demolishing:
		return "Công trình này đang được tháo dỡ."
	var base := sides[team]
	if b.upgrading:
		base.metal += Rules.PRICE[b.kind]*b.level*(1.-b.upgrade_progress)
		b.upgrading = false
		b.upgrade_progress = 0.
	if not b.jobs.is_empty():
		for j in b.jobs.size():
			var kind: int = b.jobs[j]
			base.metal += Rules.PRICE[kind]*(1.-b.progress if j==0 else 1.)
		base.queued -= b.jobs.size()
		b.jobs.clear()
		b.progress = 0.
	b.demolishing = true
	b.demolish_progress = 0.
	_income(team)
	return ""
	
func upgrade_cost(b: Body) -> int:
	if not b or not b.complete() or b.upgrading or b.demolishing or not Rules.building(b.kind) or b.level>=3:
		return 0
	return Rules.PRICE[b.kind]*b.level

func upgrade(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	if b and b.upgrading:
		return "Công trình này đang được nâng cấp."
	var cost := upgrade_cost(b)
	if winner>=0 or not b or b.team!=team or cost==0:
		return "Chọn công trình đã hoàn thành dưới cấp 3."
	if sides[team].metal<cost:
		return "Cần %d kim loại để nâng cấp." % cost
	sides[team].metal -= cost
	b.upgrading = true
	b.upgrade_progress = 0.
	return ""

const EMP_RESOURCE_PENALTY := 0.35

func _income(team: int) -> void:
	var base := sides[team]
	var mult: float = Rules.AI_INCOME[difficulty] if team==1 else 1.
	capacity(team)
	var cmd := commander(team)
	var cmd_emp := (1.0 - EMP_RESOURCE_PENALTY) if cmd.emp_until > time else 1.0
	base.income = maxf(0.0,cmd.commander_metal()*cmd_emp)
	base.generation = maxf(0.0,cmd.commander_power()*cmd_emp)
	for id in building_ids(team,Rules.MINE):
		if not bodies[id].demolishing:
			var emp_scale := (1.0 - EMP_RESOURCE_PENALTY) if bodies[id].emp_until > time else 1.0
			base.income += Rules.METAL_MINE*bodies[id].level*mult*emp_scale
	for id in building_ids(team,Rules.POWER):
		if not bodies[id].demolishing:
			var emp_scale := (1.0 - EMP_RESOURCE_PENALTY) if bodies[id].emp_until > time else 1.0
			base.generation += Rules.POWER_PLANT*bodies[id].level*mult*emp_scale

func _can_service(tower: Body, target: Body) -> bool:
	return target!=null and tower!=target and target.team==tower.team and target.riding<0 and target.hp>0. and not target.demolishing and (not target.complete() or target.upgrading or target.hp<target.maximum) and Rules.dist(tower.up,target.up)<=Rules.SERVICE_RANGE

func direct_stations(team: int,ids: Array,id: int) -> String:
	var target: Body = bodies.get(id)
	if winner>=0 or not target or target.team!=team or target.riding>=0 or target.demolishing:
		return "Chọn mục tiêu đồng minh hợp lệ."
	if target.complete() and not target.upgrading and target.hp>=target.maximum:
		return "Mục tiêu đầy máu. Chọn công trình và nhấn U để nâng cấp." if upgrade_cost(target)>0 else "Mục tiêu đã đầy máu."
	var count := 0
	for uid in ids:
		var tower: Body = bodies.get(uid)
		if not tower or tower.team!=team or tower.kind!=Rules.REPAIR or not tower.complete() or tower.demolishing or not _can_service(tower,target):
			continue
		if tower.service_target!=id:
			tower.service_target = id
			tower.service_active = false
		count += 1
	if count==0:
		return "Trạm không thể tự hỗ trợ." if ids.size()==1 and ids[0]==id else "Ngoài tầm 38 m. Trạm giữ việc hiện tại."
	var task := "phụ xây" if not target.complete() else ("phụ nâng cấp" if target.upgrading else "sửa")
	return "%d/%d trạm %s %s" % [count,ids.size(),task,Rules.NAMES[target.kind]]

func _stations(team: int) -> Array[Body]:
	var result: Array[Body] = []
	var base := sides[team]
	for id in building_ids(team,Rules.REPAIR):
		var tower: Body = bodies[id]
		if tower.demolishing:
			tower.service_target = -1
			tower.service_active = false
			continue
		var target: Body = bodies.get(tower.service_target)
		if not _can_service(tower,target):
			tower.service_active = false
			if tower.service_target<0 and time<tower.next_search:
				continue
			tower.service_target = -1
			tower.next_search = time+.25
			var best := INF
			for candidate: Body in bodies.values():
				if not _can_service(tower,candidate):
					continue
				var d := tower.up.distance_squared_to(candidate.up)
				if d<best:
					best = d
					tower.service_target = candidate.id
					target = candidate
			if tower.service_target<0:
				continue
		if not target.complete() or target.upgrading:
			tower.service_active = true
			result.append(tower)
			continue
		if time<tower.next_pulse:
			continue
		if base.power<4.:
			tower.service_active = false
			continue
		var interval := 1./tower.service_speed()
		tower.next_pulse = (tower.next_pulse if tower.next_pulse>time-.1 else time)+interval
		target.hp = minf(target.maximum,target.hp+tower.pulse_hp()*(.5 if target.wounded_until>time else 1.))
		tower.service_active = true
		base.power -= 4.
	return result

func _economy(team: int,dt: float) -> void:
	var base := sides[team]
	base.metal += base.income*dt
	base.drain = 0.
	var build_drain := 0.
	if not base.sites.is_empty():
		_dispatch(team)
	var active := {}
	var stations := _stations(team)
	for id in base.sites:
		var site: Body = bodies[id]
		var n := 0.
		for uid in site.builders:
			if Rules.dist(bodies[uid].up,site.up)<=site.radius+WORK_RANGE:
				n += 1
		for station in stations:
			if station.service_target==id:
				n += station.service_speed()
		if n>0:
			active[id] = n
			build_drain += Rules.DRAIN[site.kind]*n
	var plants := factories(team)
	plants.append(base.commander)
	for id in plants:
		var b: Body = bodies[id]
		if not b.upgrading and not b.jobs.is_empty():
			base.drain += Rules.DRAIN[b.jobs.front()]
	# Đồng hồ nâng cấp tự chạy 1 giây/giây, mỗi drone trong tầm cộng thêm DRONE_BONUS.
	var upgrades := {}
	for id in base.buildings:
		var target: Body = bodies[id]
		if not target.upgrading:
			continue
		var helpers := 0.
		for station in stations:
			if station.service_target==id:
				helpers += station.service_speed()
		for uid in base.workers:
			var worker: Body = bodies[uid]
			if worker.mend==id and Rules.dist(worker.up,target.up)<=target.radius+WORK_RANGE:
				helpers += 1
		upgrades[id] = 1.+DRONE_BONUS*helpers
		base.drain += Rules.DRAIN[target.kind]*(1+helpers)
	var demand := dt*base.drain
	base.power += dt*base.generation
	base.rate = minf(1.,base.power/demand) if demand>0 else 1.
	base.power = maxf(0.,base.power-demand*base.rate)
	# Thi công chỉ dùng phần điện còn lại: cạn kho làm chậm việc xây, không kéo sản xuất.
	base.build_drain = build_drain
	var build := dt*build_drain
	var build_rate := minf(1.,base.power/build) if build>0 else 1.
	base.power = maxf(0.,base.power-build*build_rate)
	_charge(team,dt)
	for id in building_ids(team,Rules.MISSILEWORKS):
		var shop: Body = bodies[id]
		if shop.fabricating and not shop.upgrading and not shop.demolishing:
			shop.progress = minf(1.,shop.progress+dt/(90.-2.*(shop.level-1)))
			if shop.progress>=1. and base.ammo<base.slots:
				base.ammo += 1
				shop.fabricating = false
				shop.progress = 0.
	var work := dt*base.rate
	var build_work := dt*build_rate
	for tower in stations:
		var job: Body = bodies[tower.service_target]
		tower.service_active = work>0. if job.upgrading else build_work>0.
	for id in upgrades:
		var target: Body = bodies[id]
		target.upgrade_speed = upgrades[id]*base.rate
		target.upgrade_progress += work*upgrades[id]/UPGRADE_SECONDS[target.kind][target.level-1]
		if target.upgrade_progress>=1.:
			target.upgrading = false
			target.upgrade_progress = 0.
			
			var hp_bonus := target.maximum * (1. if target.kind==Rules.REPAIR else .5)
			target.maximum += hp_bonus
			target.hp += hp_bonus
			target.level += 1
			for gun: Array in target.guns.values():
				gun[2] *= 1.25
			
			_income(team)
			if team==0:
				message.emit("%s đã lên cấp %d." % [Rules.NAMES[target.kind],target.level])
	for id in active:
		var site: Body = bodies[id]
		if site.demolishing:
			continue
		var step := minf(1.-site.built,build_work*active[id]/Rules.SECONDS[site.kind])
		site.built = minf(1.,site.built+step)
		site.hp = minf(site.maximum,site.hp+.80*site.maximum*step)
		if site.complete():
			base.sites.erase(id)
			for uid in site.builders.duplicate():
				_next_task(bodies[uid])
			_income(team)
			if team==0:
				message.emit("Đã hoàn thành %s." % Rules.NAMES[site.kind])
	for id in plants:
		var b: Body = bodies[id]
		if b.jobs.is_empty() or upgrades.has(id):
			continue
		var kind: int = b.jobs.front()
		b.progress = minf(1.,b.progress+work/b.training_seconds(kind))
		if b.progress>=1. and time>=b.launch_retry:
			var naval := b.kind==Rules.DOCK and Rules.layer(kind)==Rules.WATER
			var route := harbor.departure(self,b,kind) if naval else PackedVector3Array()
			var next := Harbor.pos(b.up,b.forward,Harbor.LAUNCH) if naval else _rally_point(b,kind)
			if (naval and route.is_empty()) or next.is_zero_approx():
				b.launch_retry = time+Harbor.RETRY
				continue
			b.progress = 0.
			b.jobs.pop_front()
			base.queued -= 1
			base.produced += 1
			var uid := _spawn(team,kind,next)
			if naval:
				harbor.stage(bodies[uid],b,route)
			if team==0:
				message.emit("%s đã sẵn sàng." % Rules.NAMES[kind])
	for id in base.buildings.duplicate():
		var target: Body = bodies.get(id)
		if not target or not target.demolishing:
			continue
		target.demolish_progress += dt/demolish_seconds(target)
		if target.demolish_progress>=1.:
			var removed_name: String = Rules.NAMES[target.kind]
			var refund := demolish_refund(target)
			if not target.complete():
				refund += Rules.PRICE[target.kind]*(1.-target.built)
			base.metal += refund
			_erase(target,false)
			if team==0:
				message.emit("Đã tháo dỡ %s (+%d KL)." % [removed_name,roundi(refund)])

func _rally_point(factory: Body,kind: int) -> Vector3:
	var best := Vector3.ZERO
	var margin := -INF
	var layer := Rules.layer(kind)
	if factory.kind==Rules.DOCK and layer==Rules.WATER:
		var route := harbor.departure(self,factory,kind)
		return Vector3.ZERO if route.is_empty() else route[-1]
	var center := factory.up
	for i in 25:
		var distance := 8.+4.*(i/12)
		var tangent := Sphere.tangent(center,factory.forward).rotated(center,i*TAU/12)
		var p := Sphere.point_on_sphere(center,tangent*distance)
		if not nav.valid(layer,p) or occupied(p,Rules.RADIUS[kind]):
			continue
		if layer!=Rules.AIR and not nav.clear(layer,center,p):
			continue
		var gap := 20.
		for b: Body in bodies.values():
			if b.layer==layer and p.distance_squared_to(b.up)*Sphere.R*Sphere.R < (gap+b.radius)*(gap+b.radius):
				gap = minf(gap,Rules.dist(p,b.up)-b.radius)
		if gap>margin:
			best = p
			margin = gap
		if gap>Rules.RADIUS[kind]+1.:
			break
	return best

func _charge(team: int,dt: float) -> void:
	var cmd := commander(team)
	var base := sides[team]
	base.charging = 0.
	if cmd.level>=2:
		var regen_multiplier := 1.5 if cmd.titan else 1.0
		cmd.hp = minf(cmd.maximum,cmd.hp+15.*regen_multiplier*dt*(.5 if cmd.wounded_until>time else 1.))
	if cmd.transition>0 and time>=cmd.transition:
		cmd.transition = 0.
		cmd.titan = not cmd.titan
		if not cmd.titan and is_player(team):
			powers.leave_titan()
		cmd.salvo = 0.0
		cmd.guard_until = 0.0
		cmd.lock_until = 0.0
		cmd.radius = 4.6 if cmd.titan else 3.5
		var ratio := cmd.hp/cmd.maximum
		cmd.maximum = Rules.commander_hp(cmd.level,cmd.titan)
		cmd.hp = cmd.maximum*ratio
		cmd.guns = Rules.weapon_set(cmd.kind,cmd.level,cmd.titan)
		cmd.layer = Rules.LAND
		if cmd.titan and is_player(team):
			base.skill.on_transform(self,cmd)
		obstacles_dirty = true
		changed.emit(cmd.id)
	if cmd.paused or cmd.level==5:
		return
	# Lên cấp cần cả hai: đủ thời gian, rồi đủ kim loại và điện để trả một lần.
	var cost: Array = Rules.LEVEL_COSTS[cmd.level-1]
	cmd.charge = minf(1.,cmd.charge+dt/cost[0])
	if cmd.charge<.9999999:
		return
	if base.metal<cost[1] or base.power<cost[2]:
		if team==0 and not cmd.short_warned:
			cmd.short_warned = true
			message.emit("Đủ thời gian. Cần %d kim loại và %d điện để lên cấp %d." % [cost[1],cost[2],cmd.level+1])
		return
	base.metal -= cost[1]
	base.power -= cost[2]
	cmd.short_warned = false
	cmd.charge = 0.
	cmd.level += 1
	_income(team)
	cmd.guns = Rules.weapon_set(cmd.kind,cmd.level,cmd.titan)
	message.emit("Commander %s đạt cấp %d." % ["xanh" if team==0 else "đỏ",cmd.level])

# AI để dành kim loại khi đã đủ thời gian lên cấp (vẫn được xây mỏ và điện).
func _saving(team: int,price: float) -> bool:
	var cmd := commander(team)
	if team!=1 or cmd.paused or cmd.level==5 or cmd.charge<.9999999:
		return false
	return sides[team].metal-price<Rules.LEVEL_COSTS[cmd.level-1][1]

func transform_commander(team: int) -> String:
	var cmd := commander(team)
	if not cmd or cmd.level<5 or cmd.cooldown>time or cmd.transition>0 or winner>=0:
		return "Cần cấp 5 và chờ hết thời gian hồi đổi dạng."
	if cmd.titan and (not nav.valid(Rules.LAND,cmd.up) or not flat(cmd.up,3.5) or occupied(cmd.up,3.5,cmd.id) or nearest_ore(cmd.up)>=0):
		return "Di chuyển Titan tới đất phẳng, trống để hạ trụ."
	if cmd.titan and is_player(team):
		if sides[team].second:
			sides[team].second.cancel()
		powers.leave_titan()
	cmd.cooldown = time+30.
	cmd.transition = time+1.5
	cmd.mode = Rules.HOLD
	cmd.jam_time = 0.0
	cmd.moving = false
	cmd.locks.clear()
	return ""

func is_player(team: int) -> bool:
	return team == 0 and not sides[0].ai

func is_player_controlled(b: Body) -> bool:
	return b != null and is_player(b.team)

func primary(team: int) -> Rules.Skill:
	var base := sides[team]
	if base.commander_skill:
		return base.titan_skill if commander(team).titan else base.commander_skill
	return base.skill

func secondary(team: int) -> Secondary:
	if not is_player(team) or winner>=0:
		return null
	var c := commander(team)
	if not is_instance_valid(c) or not c.titan or c.hp<=0 or c.level<5 or c.transition>0:
		return null
	return sides[team].second

func use_secondary(team: int,point:=Vector3.ZERO,id:=-1) -> String:
	var k := secondary(team)
	if not k:
		return "Chỉ Titan của người chơi được dùng chiêu này."
	return k.cast(self,commander(team),point,id)

func tactical(team: int) -> Forms:
	var unit := commander(team)
	if not is_player_controlled(unit) or winner>=0:
		return null
	if not unit.titan or unit.transition>0 or unit.hp<=0 or unit.level<5:
		return null
	var k := sides[team].titan_skill
	return k if k and k.unlocked(unit) else null

func use_tactical(team: int,point := Vector3.ZERO) -> String:
	var unit := commander(team)
	if not is_player_controlled(unit):
		return "Kỹ năng độc quyền chỉ dành cho người chơi."
	var k := tactical(team)
	if not k or time<k.ready_at:
		return "Kỹ năng phụ chưa sẵn sàng."
	if k.mode==Rules.Skill.Mode.POINT:
		point = Ground.constrain(k,unit.up,point,Rules)
		var problem := Ground.check(k,unit.up,point,Rules)
		if problem!="":
			return problem
	var result := k.cast(self,unit,point)
	if result.is_empty():
		k.ready_at = time+k.cooldown
		skill_used.emit(unit.id)
	return result

func can_use_titan_skill(team: int) -> bool:
	if not is_player(team) or winner >= 0:
		return false
	var cmd := commander(team)
	return cmd.hp>0 and (cmd.titan or not sides[team].commander_skill) and sides[team].skill.unlocked(cmd) and cmd.skill_time <= time

func launch(team: int,p: Vector3) -> String:
	if not is_player(team) or sides[team].variant != Rules.CLASSIC:
		return "Tên lửa riêng chỉ dành cho Titan gốc của người chơi."
	return use_skill(team,p)

func use_skill(team: int,point := Vector3.ZERO) -> String:
	if not is_player(team):
		return "Kỹ năng độc quyền chỉ dành cho người chơi."
	var cmd := commander(team)
	var skill := primary(team)
	if skill is Forms:
		if cmd.titan:
			return use_tactical(team,point)
		if winner>=0 or not skill.unlocked(cmd) or skill.ready_at>time:
			return "Kỹ năng chưa sẵn sàng."
		if skill.mode == Rules.Skill.Mode.POINT:
			var error := Ground.check(skill,cmd.up,point,Rules)
			if error!="":
				return error
			point = point.normalized()
		var result := skill.cast(self,cmd,point)
		if result.is_empty():
			skill.ready_at = time + skill.cooldown
			skill_used.emit(cmd.id)
		return result
	# Classic và thư mục mẫu giữ nguyên cách kích hoạt cũ.
	if (cmd.titan and sides[team].second) or not skill.active() or not can_use_titan_skill(team):
		return "Kỹ năng chưa sẵn sàng."
	if skill.mode == Rules.Skill.Mode.POINT:
		if not point.is_finite() or point.is_zero_approx():
			return "Hãy chọn một điểm trên hành tinh."
		point = point.normalized()
		var distance := Rules.dist(cmd.up,point)
		if skill.reach > 0 and distance > skill.reach + .05:
			return "Ngoài tầm %d m." % roundi(skill.reach)
		if distance < skill.minimum:
			return "Quá gần! Khoảng cách tối thiểu %d m." % roundi(skill.minimum)
	var issue := skill.cast(self,cmd,point)
	if issue.is_empty():
		cmd.skill_time = time + skill.cooldown
		skill_used.emit(cmd.id)
	return issue

func _impact(b: Body,damage: float,pierce:=false,light_hit:=false,blade_point:=Vector3.ZERO) -> void:
	if b.riding>=0 or b.hp<=0 or not bodies.has(b.id) or winner>=0:
		return
	if b.rooted>time:
		damage *= 1.15
	if b.marked>time:
		damage *= 1.25
	if b.cursed>time:
		damage *= 1.2
	if not pierce:
		if b.pierced>time:
			damage *= 1.3
		elif b.shredded>time:
			damage *= 1.2
		if b.fragile>time:
			damage *= 1.25
		if b.rally>time:
			damage *= .8
		if b.salvo>time:
			damage *= .65
	if b.titan and not pierce:
		var guard := is_player(b.team) and b.guard_until>time
		damage *= .35 if guard else (sides[b.team].skill.damage_taken if is_player(b.team) else 1.0)
	if b.team==0 and b.titan and powers.shield>0:
		damage = powers.soak(self,b,damage)
	b.hp = maxf(0.,b.hp-damage)
	b.under_fire = time+2.
	if not blade_point.is_zero_approx():
		melee_hit.emit(blade_point)
	if blade_point.is_zero_approx() or b.hp<=0.:
		hit.emit(b.center(),b.hp<=0.,light_hit and b.hp>0.)
	if b.kind==Rules.COMMANDER and b.team==0 and time>_warning_until:
		message.emit("Commander đang bị tấn công! Nhấn Home để xem.")
		_warning_until = time+7.
	if b.hp<=0:
		if b.kind==Rules.COMMANDER and is_player(b.team):
			if sides[b.team].second:
				sides[b.team].second.cancel()
			powers.leave_titan()
		powers.death(self,b)
		if b.kind==Rules.COMMANDER:
			winner = 1-b.team
		else:
			_erase(b,true)

# Đổi cung 9 m sang bình phương dây cung, tránh gọi angle_to cho từng cặp.
var splash_distance_sq := pow(2. * Sphere.R * sin(4.5 / Sphere.R), 2.)

func _damage(dt: float) -> void:
	# Các vụ nổ cùng bước dùng chung danh sách. _impact bỏ qua quân đã chết.
	var splash_targets: Array[Body] = []
	for f in strikes.duplicate():
		if f.due>time:
			continue
		strikes.erase(f)
		hit.emit(terrain.surface(f.up,.6),true,false)
		for b: Body in bodies.values():
			if b.team==f.team or b.riding>=0 or b.hp<=0 or not bodies.has(b.id):
				continue
			var distance := Rules.dist(b.up,f.up)
			if distance<Rules.BLAST:
				_impact(b,1500.*(1.-distance/Rules.BLAST))
				if winner>=0:
					return
	for i in range(_flights.size()-1,-1,-1):
		var f := _flights[i]
		f.left -= dt
		if f.left>0:
			continue
		_flights.remove_at(i)
		if bodies.has(f.target):
			var victim: Body = bodies[f.target]
			if victim.team==0 and victim.titan and powers.dash_end>time:
				continue
			var damage: float = f.damage
			if f.air and not sides[victim.team].shields.is_empty():
				for id in sides[victim.team].shields:
					var shield: Body = bodies[id]
					if not shield.demolishing and sides[victim.team].power>=3. and Rules.dist(shield.up,victim.up)<=Rules.SHIELD_RANGE:
						damage *= 1.-.2*shield.level
						sides[victim.team].power -= 3.
						break
			if victim.guard_until>time and is_player(victim.team) and bodies.has(f.source):
				_impact(bodies[f.source],damage*.3)
				if winner>=0:
					return
			if f.splash:
				if splash_targets.is_empty():
					for unit: Body in bodies.values():
						if unit.layer!=Rules.AIR:
							splash_targets.append(unit)
				for other in splash_targets:
					if other.team==victim.team and other!=victim and other.up.distance_squared_to(victim.up)<splash_distance_sq:
						_impact(other,damage*.45)
						if winner>=0:
							return
			_impact(victim,damage,false,bool(f.get("rifle",false)))
			if winner>=0:
				return

func order(team: int,ids: Array,mode: int,goal:=Vector3.ZERO,target:=-1,axis:=Vector3.RIGHT) -> int:
	if winner>=0:
		return 0
	var enemy: Body = bodies.get(target)
	if mode==Rules.FOCUS:
		if not enemy or enemy.team==team:
			return 0
		goal = enemy.up
	if goal.is_zero_approx() and mode!=Rules.HOLD:
		return 0
	var valid := []
	var fixed := 0
	for id in ids:
		var b: Body = bodies.get(id)
		# Commander dạng trụ không di chuyển được nhưng vẫn nhận mục tiêu ưu tiên.
		if b and b.team==team and b.kind==Rules.COMMANDER and not b.mobile() and b.transition==0:
			if mode==Rules.HOLD:
				b.focus = -1
			elif mode==Rules.FOCUS and b.guns.has(enemy.channel()):
				b.focus = target
				fixed += 1
		if b and b.riding<0 and b.team==team and b.mobile() and b.transition==0:
			if b.staging>=0 and sides[team].ai and b.mode==Rules.TRAVEL:
				continue
			# Chỉ định địch đang trong tầm không thay đường xe đang chạy.
			if mode==Rules.FOCUS and b.turret and b.mode in [Rules.TRAVEL,Rules.MARCH] and enemy.channel()=="ground" and Rules.dist(b.up,enemy.up)<=b.guns.ground[0]:
				b.focus = target
				b.locks.ground = target
				fixed += 1
				continue
			if b.melee and mode==Rules.FOCUS and (enemy.layer!=Rules.LAND or enemy.riding>=0):
				continue
			if b.kind==Rules.DRONE and mode==Rules.MARCH:
				continue
			if mode!=Rules.FOCUS or (b.guns.has(enemy.channel()) and (b.kind!=Rules.SUB or enemy.layer==Rules.WATER)):
				valid.append(id)
	var side := Sphere.tangent(goal,axis) if mode!=Rules.HOLD else Vector3.RIGHT
	valid.sort_custom(func(a,c):return bodies[a].up.dot(side)<bodies[c].up.dot(side))
	var formation_width := 4.25
	for uid in valid:
		var member: Body = bodies[uid]
		if member.layer==Rules.WATER:
			formation_width = maxf(formation_width,member.radius*2.+Harbor.HULL_GAP)
	var cols := maxi(1,ceili(sqrt(valid.size()*1.45)))
	var rows := ceili(float(valid.size())/cols)
	var accepted := 0
	for k in valid.size():
		var b: Body = bodies[valid[k]]
		b.staging = -1
		if b.kind==Rules.DRONE:
			_detach(b)
			b.queue.clear()
		if mode == Rules.HOLD or mode != b.mode or target != b.focus or (mode != Rules.FOCUS and Rules.dist(b.goal,goal)>5.):
			b.jam_time = 0.0
		if b.melee:
			b.melee.chasing = -1
			if mode==Rules.TRAVEL:
				b.melee.cancel()
		b.mode = mode
		b.focus = target if mode==Rules.FOCUS else -1
		b.moving = false
		b.goal = b.up
		b.locks.clear()
		if mode==Rules.TRAVEL or mode==Rules.MARCH:
			var row := k/cols
			var width := mini(cols,valid.size()-row*cols)
			var x := k%cols-(width-1)*.5
			var z := row-(rows-1)*.5
			b.goal = Sphere.point_on_sphere(goal,(side*x+side.cross(goal)*z)*formation_width)
		if mode==Rules.FOCUS:
			b.goal = goal
		if mode!=Rules.HOLD:
			b.path = nav.path(b.layer,b.up,b.goal)
			b.waypoint = 0
			b.retarget = time+1.5
			b.blocked = 0.
			b.replans = 0
			if b.path.is_empty():
				b.mode = Rules.HOLD
				continue
		accepted += 1
	_scan = 0.
	return accepted+fixed

func _torpedo_lock(b: Body) -> void:
	b.locks.clear()
	var best: float = b.guns.ground[0]
	for id in sides[1-b.team].units:
		var ship: Body = bodies[id]
		if ship.layer!=Rules.WATER or ship.riding>=0:
			continue
		var distance := Rules.dist(b.up,ship.up)
		if distance>b.guns.ground[0]:
			continue
		if id==b.focus or distance<=best:
			b.locks.ground = id
			best = distance
			if id==b.focus:
				break

func _acquire(b: Body) -> void:
	b.spotted = -1
	if b.kind==Rules.SUB:
		_torpedo_lock(b)
		return
	if b.guns.is_empty():
		return
	b.locks.clear()
	var focus: Body = bodies.get(b.focus)
	var pos := b.up*Sphere.R
	for channel in b.guns:
		var reach: float = Rules.MELEE_ENGAGE if b.melee else b.guns[channel][0]
		var scan_reach: float = maxf(reach,b.vision_range) if channel=="ground" and b.kind==Rules.RECON else reach
		if focus and focus.riding<0 and focus.channel()==channel:
			var focus_d := Rules.dist(b.up,focus.up)
			if focus_d<=reach:
				b.locks[channel] = focus.id
				b.spotted = focus.id
				continue
			if focus_d<=scan_reach:
				b.spotted = focus.id
		var extent := Vector3.ONE*(scan_reach+_padding)
		var low := Vector3i(((pos-extent)/CELL).floor())
		var high := Vector3i(((pos+extent)/CELL).floor())
		var best := INF
		var closest := -1
		var limit := reach*reach/(Sphere.R*Sphere.R)
		var spot_best := INF
		var spot_id := b.spotted
		var spot_limit := scan_reach*scan_reach/(Sphere.R*Sphere.R)
		var grid: Dictionary = _enemies[b.team+(2 if channel=="air" else 0)]
		for x in range(low.x,high.x+1):
			for y in range(low.y,high.y+1):
				for z in range(low.z,high.z+1):
					var key := Vector3i(x,y,z)
					if not grid.has(key):
						continue
					for other: Body in grid[key]:
						var gap := b.up.distance_squared_to(other.up)
						if gap>spot_limit or other.hp<=0. or (b.melee and (other.layer!=Rules.LAND or other.riding>=0)):
							continue
						var distance := Rules.dist(b.up,other.up)
						if distance>scan_reach:
							continue
						var score := distance + (35. if Rules.building(other.kind) else 0.)
						if (b.focus<0 or spot_id!=b.focus) and (score<spot_best or (score==spot_best and other.id<spot_id)):
							spot_best = score
							spot_id = other.id
						if gap<=limit and distance<=reach:
							if score<best or (score==best and other.id<closest):
								best = score
								closest = other.id
								limit = minf(limit,best*best/(Sphere.R*Sphere.R))
		if closest>=0:
			b.locks[channel] = closest
		if channel=="ground":
			b.spotted = closest if closest>=0 else spot_id

func _advance(b: Body,dt: float,charging:=false) -> void:
	var focus: Body = bodies.get(b.focus)
	if not charging and b.mode==Rules.FOCUS:
		if not focus or focus.riding>=0 or not b.guns.has(focus.channel()):
			b.mode = Rules.HOLD
			b.focus = -1
		elif time>=b.retarget and Rules.dist(b.goal,focus.up)>5.:
			b.goal = focus.up
			b.path = nav.path(b.layer,b.up,b.goal)
			b.waypoint = 0
			b.retarget = time+1.5
	if not charging and b.waypoint>=b.path.size() and b.mode!=Rules.FOCUS:
		b.mode = Rules.HOLD
	var closing := (charging or b.mode!=Rules.HOLD) and b.waypoint<b.path.size()
	if not b.melee and not b.turret and b.mode==Rules.MARCH and not b.locks.is_empty():
		closing = false
	if not charging and b.mode==Rules.FOCUS and focus and Rules.dist(b.up,focus.up)<=b.guns[focus.channel()][0]*(1. if b.turret else .93):
		closing = false
	if b.site>=0 and Rules.dist(b.up,b.goal)<bodies[b.site].radius+WORK_RANGE*.7:
		closing = false
	b.moving = closing
	if not closing:
		if b.mode==Rules.HOLD:
			b.staging = -1
		b.jam_time = 0.0
		return
	var target := b.path[b.waypoint]
	var d := Rules.dist(b.up,target)
	if d<.12 or (b.staging<0 and d<2.6 and b.waypoint+1<b.path.size() and nav.clear(b.layer,b.up,b.path[b.waypoint+1])):
		b.waypoint += 1
		b.jam_time = 0.0
		return
	# Ở R=1.000 m, còn dưới 32 cm dễ kích hoạt hướng dự phòng của tangent.
	# Dùng độ lệch theo mét để thân xe không đảo hướng khi sắp dừng.
	var route_dir := Sphere.tangent(b.up,(target-b.up)*Sphere.R if b.turret or b.melee or b.staging>=0 else target)
	var dir := route_dir
	if b.layer!=Rules.AIR:
		b.near_wall = false
		dir = _steer(b,dir)
		if not b.near_wall or b.waypoint>=b.path.size() or b.path[b.waypoint]!=target:
			b.jam_time = 0.0
		else:
			# Đi vòng hoặc rung tại chỗ vẫn là kẹt nếu không tiến gần điểm kế tiếp.
			if b.jam_time == 0.0 or d <= b.jam_distance - 1.0:
				b.jam_distance = d
				b.jam_time = 0.0
			b.jam_time += dt
			if b.jam_time >= JAM_DELAY:
				if _escape_buildings(b,target):
					return
				b.jam_time = JAM_DELAY - 1.0
	var angle := b.forward.signed_angle_to(dir,b.up)
	var turn_rate := (13. if b.melee else 5.4)*(Rules.TITAN_PACE if b.titan else 1.0)
	b.forward = b.forward.rotated(b.up,clampf(angle,-turn_rate*dt,turn_rate*dt))
	if b.melee and absf(angle)>turn_rate*dt:
		return # Xoay tại chỗ trước khi chạy, tránh trượt chân ngang.
	var speed := b.travel_speed*(sides[b.team].skill.speed_factor if b.titan and is_player(b.team) else 1.)
	if charging:
		speed *= b.melee.boost
	if b.layer==Rules.LAND:
		speed /= 1.+b.slope
	if b.slow>time:
		speed *= .55
	elif b.emp_until>time:
		speed *= .75
	if b.rally>time:
		speed *= 1.25
	var step := minf(d,dt*speed)
	var p := Sphere.point_on_sphere(b.up,dir*step)
	var surface := terrain.sample(p)
	if not nav.valid_surface(b.layer,surface):
		dir = route_dir
		p = Sphere.point_on_sphere(b.up,dir*step)
		surface = terrain.sample(p)
		if not nav.valid_surface(b.layer,surface):
			b.blocked += dt
			if b.blocked>.35 and b.jam_time == 0.0:
				b.replans += 1
				b.blocked = 0.
				if b.replans<=2:
					b.path = nav.path(b.layer,b.up,b.melee.destination if charging else b.goal)
					b.waypoint = 0
				else:
					b.mode = Rules.HOLD
					b.moving = false
			return
	# Sau khi né nhiều góc liên tiếp, hướng cuối có thể xuyên vào vật cản đầu.
	# Cho phép đi ra nếu công trình mới được đặt chồng lên đơn vị.
	if b.layer != Rules.AIR and b.near_wall:
		var cell := Vector3i((b.up*(Sphere.R/32.)).floor())
		for wall: Body in obstacles[cell]:
			var gap := p.distance_to(wall.up)*Sphere.R
			if gap < (b.radius+wall.radius)*.91 and gap < b.up.distance_to(wall.up)*Sphere.R:
				return
	b.blocked = 0.
	b.up = p
	b.forward = Sphere.tangent(b.up,b.forward)
	b.altitude = surface.y
	b.slope = surface.z

const JAM_DELAY := 3.5

# Thử các vòng đồng tâm, ưu tiên lối ra gần nhất về hướng đang đi.
func _escape_buildings(b: Body,target: Vector3) -> bool:
	var forward := Sphere.tangent(b.up,target)
	for distance in range(4,49,2):
		for i in 16:
			var angle := ceilf(i*.5)*TAU/16.0 * (-1.0 if i%2 else 1.0)
			var point := Sphere.point_on_sphere(b.up,forward.rotated(b.up,angle)*distance)
			if not _free_exit(b,point) or not nav.clear(b.layer,b.up,point):
				continue
			var ahead := Sphere.point_on_sphere(point,Sphere.tangent(point,target)*minf(4.,Rules.dist(point,target)))
			if not _free_exit(b,ahead) or not nav.clear(b.layer,point,ahead):
				continue
			var crowded := false
			for other: Body in bodies.values():
				if other!=b and other.riding<0 and other.layer==b.layer and point.distance_to(other.up)*Sphere.R < b.radius+other.radius:
					crowded = true
					break
			if crowded:
				continue
			var route := nav.path(b.layer,point,b.goal)
			if route.is_empty():
				continue
			var surface := terrain.sample(point)
			b.up = point
			b.altitude = surface.y
			b.slope = surface.z
			b.forward = Sphere.tangent(point,route[0])
			b.path = route
			b.waypoint = 0
			b.jam_time = 0.0
			b.blocked = 0.0
			b.replans = 0
			b.locks.clear()
			_scan = 0.0
			return true
	return false

func _free_exit(b: Body,point: Vector3) -> bool:
	var key := Vector3i((point*(Sphere.R/32.)).floor())
	if obstacles.has(key):
		for wall: Body in obstacles[key]:
			if point.distance_to(wall.up)*Sphere.R < b.radius+wall.radius+1.0:
				return false
	return true

# Expand each stationary obstacle into neighbouring cells at indexing time.
# A unit then checks just its own cell instead of scanning both bases.
var obstacles := {}
var obstacles_dirty := true

func _index_obstacles() -> void:
	obstacles.clear()
	for side in sides:
		for id in [side.commander]+side.buildings:
			var other: Body = bodies[id]
			if other.titan:
				continue
			var pos := other.up*Sphere.R
			var pad := Vector3.ONE*12.
			var lo := Vector3i(((pos-pad)/32.).floor())
			var hi := Vector3i(((pos+pad)/32.).floor())
			for x in range(lo.x,hi.x+1):
				for y in range(lo.y,hi.y+1):
					for z in range(lo.z,hi.z+1):
						var key := Vector3i(x,y,z)
						if not obstacles.has(key):
							obstacles[key] = []
						obstacles[key].append(other)
	obstacles_dirty = false

func _steer(b: Body,dir: Vector3) -> Vector3:
	if obstacles_dirty:
		_index_obstacles()
	var key := Vector3i((b.up*(Sphere.R/32.)).floor())
	if not obstacles.has(key):
		return dir
	for other: Body in obstacles[key]:
		var radius: float = (b.radius+other.radius)*.91
		var distance := b.up.distance_to(other.up)*Sphere.R
		if distance>radius+2.4:
			continue
		b.near_wall = true
		if Rules.dist(b.path[b.waypoint],other.up)<radius+.3:
			if b.melee and b.melee.chasing==other.id:
				continue
			b.waypoint += 1
			return dir
		if distance<.01:
			continue
		var to_wall := Sphere.tangent(b.up,other.up)
		if dir.dot(to_wall)<.04:
			continue
		var along := b.up.cross(to_wall)
		if dir.dot(along)<0.:
			along = -along
		# Keep tangential motion until clear of the footprint.
		var ratio := clampf((radius+.35)/maxf(.1,distance),0.,1.)
		if absf(dir.dot(along))<ratio:
			dir = (along*ratio+to_wall*sqrt(1.-ratio*ratio)).normalized()
	return dir

func _push(b: Body,delta: Vector3) -> void:
	if not b.mobile() or b.transition>0 or b.lock_until>time or b.rooted>time:
		return
	var p := (b.up+delta).normalized()
	var surface := terrain.sample(p)
	if nav.valid_surface(b.layer,surface):
		b.up = p
		b.altitude = surface.y
		b.slope = surface.z

func _rebuild_grid() -> void:
	# Broad phase for both armies. Buckets are larger than the largest pair.
	_nearby.clear()
	_enemies = [{},{},{},{}]
	for b: Body in bodies.values():
		if b.riding>=0:
			continue
		var grid: Dictionary = _enemies[1-b.team+(2 if b.layer==Rules.AIR else 0)]
		var cell := Vector3i((b.up*Sphere.R/CELL).floor())
		if not grid.has(cell):
			grid[cell] = []
		grid[cell].append(b)
		var key := Vector3i((b.up*(Sphere.R/10.)).floor())
		if not _nearby.has(key):
			_nearby[key] = []
		_nearby[key].append(b)

func _separate(parts: int) -> void:
	for a: Body in bodies.values():
		if a.riding>=0 or a.id%parts!=_batch or not a.mobile():
			continue
		var pos := a.up*Sphere.R
		var extent := Vector3.ONE*(a.radius+4.6+_padding)
		var low := Vector3i(((pos-extent)/10.).floor())
		var high := Vector3i(((pos+extent)/10.).floor())
		for x in range(low.x,high.x+1):
			for y in range(low.y,high.y+1):
				for z in range(low.z,high.z+1):
					var bucket = _nearby.get(Vector3i(x,y,z))
					if bucket==null:
						continue
					for b: Body in bucket:
						if a.layer!=b.layer or b==a or b.hp<=0.:
							continue
						var gap := a.up.distance_squared_to(b.up)*Sphere.R*Sphere.R
						if gap>100.:
							continue
						if b.id<a.id and b.mobile():
							continue
						var limit := (a.radius+b.radius)*.91
						if gap>=limit*limit:
							continue
						var away := Sphere.tangent(a.up,-b.up)
						var push := (limit-sqrt(gap))/Sphere.R
						if b.mobile():
							push *= .5
							_push(b,-away*push)
						_push(a,away*push)

func _fire(b: Body,dt: float) -> void:
	if b.melee:
		return # Kiếm gây sát thương ngay khi chạm, không tạo đường đạn.
	if b.team==1 and not powers.ghosts.is_empty() and not b.guns.is_empty():
		for uid in powers.ghosts:
			var ghost: Body = bodies.get(uid)
			if ghost and b.guns.has("ground") and Rules.dist(b.up,ghost.up)<=b.guns.ground[0]:
				b.locks.ground = uid
				break
	# Góc tháp pháo cập nhật cả khi nạp đạn. Hiệu ứng chậm bắn chỉ làm chậm bộ đếm.
	var aligned := true
	if b.turret:
		var track_id: int = b.locks.get("ground",b.spotted)
		aligned = b.turret.update(b,bodies.get(track_id),time,dt)
	if b.lock_until>time:
		dt *= 1.6
	if b.disarmed_until>time:
		dt *= .6
	elif b.emp_until>time:
		dt *= .65
	for channel in b.guns:
		var wait: float = b.timers.get(channel,0.)
		if wait>0.:
			b.timers[channel] = maxf(0.,wait-dt)
		if wait>dt or not aligned or not b.locks.has(channel):
			continue
		var target: Body = bodies.get(b.locks[channel])
		if not target or target.riding>=0:
			continue
		var gun: Array = b.guns[channel]
		var distance := Rules.dist(b.up,target.up)
		if distance>gun[0]:
			continue
		var is_recon := b.kind==Rules.RECON
		var duration := maxf(.045 if is_recon else .12,distance/gun[3])
		b.timers[channel] = gun[1]
		if b.turret:
			b.turret.last_shot = time
			b.turret.last_muzzle = b.turret.muzzle_index
			b.turret.muzzle_index = 1-b.turret.muzzle_index
		var shot_dmg: float = gun[2]*(.12 if b.decoy else (1.2 if b.rally>time else 1.0))
		if is_recon:
			if target.titan or target.kind in [Rules.TANK,Rules.COMMANDER]:
				shot_dmg *= .65
			elif not target.structure and (target.kind<5 or target.kind in [Rules.DRONE,Rules.RECON,Rules.INTERCEPTOR]):
				shot_dmg *= 1.15
		_flights.append({"target":target.id,"damage":shot_dmg,"left":duration,"source":b.id,"air":b.kind in Rules.AIR_LINE,"splash":b.kind==Rules.MORTAR,"rifle":is_recon})
		fired.emit(b.id,channel,target.id,duration)

func _erase(b: Body,combat: bool) -> void:
	if not b or not bodies.has(b.id):
		return
	var base := sides[b.team]
	if b.site>=0:
		var task: Body = bodies[b.site]
		_detach(b)
		task.waiting = task.builders.is_empty()
	for worker in b.builders.duplicate():
		_next_task(bodies[worker])
	for uid in b.cargo.duplicate():
		if bodies.has(uid):
			_erase(bodies[uid],combat)
	base.units.erase(b.id)
	if b.kind==Rules.DRONE:
		base.workers.erase(b.id)
		builders.erase(b)
	elif b.kind==Rules.CARRIER:
		base.carriers.erase(b.id)
	if b.kind==Rules.DOCK:
		harbor.yards.erase(b.id)
	if Rules.building(b.kind):
		obstacles_dirty = true
	base.buildings.erase(b.id)
	base.sites.erase(b.id)
	base.queued -= b.jobs.size()
	if b.ore>=0:
		owners.erase(b.ore)
	bodies.erase(b.id)
	if not combat:
		_nearby.clear()
	if Rules.building(b.kind):
		_income(b.team)
	if combat:
		sides[1-b.team].kills += 1
		if b.team==0 and Rules.building(b.kind):
			message.emit("%s đã bị phá hủy." % Rules.NAMES[b.kind])
	removed.emit(b.id)
	if bodies.size()<=200:
		_scan = 0.

var support_timer := 0.
var clones: Array[int] = []

func capacity(team: int) -> void:
	var base := sides[team]
	var metal := 500
	var power := 500
	var slots := 0
	for id in base.buildings:
		var b: Body = bodies[id]
		if b.demolishing or not b.complete():
			continue
		var bonus: int = [100,150,225][b.level-1]
		if b.kind==Rules.DEPOT:
			metal += bonus
		if b.kind==Rules.BATTERY:
			power += bonus
		if b.kind==Rules.MISSILEWORKS:
			slots += 3
	base.shields = building_ids(team,Rules.SHIELD)
	base.metal_cap = metal
	base.power_cap = power
	base.metal = minf(metal,base.metal)
	base.power = minf(power,base.power)
	base.slots = slots
	base.ammo = mini(base.ammo,slots)

func fabricate(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	var base := sides[team]
	if winner>=0 or not b or b.team!=team or b.kind!=Rules.MISSILEWORKS or not b.complete() or b.demolishing or b.upgrading or b.fabricating:
		return "Xưởng tên lửa chưa sẵn sàng."
	var reserved := base.ammo
	for uid in building_ids(team,Rules.MISSILEWORKS):
		if bodies[uid].fabricating:
			reserved += 1
	if reserved>=base.slots:
		return "Kho tên lửa đã đầy."
	if base.metal<300 or base.power<400:
		return "Cần 300 KL và 400 điện."
	base.metal -= 300
	base.power -= 400
	b.fabricating = true
	b.progress = 0.
	return "Đang chế tạo tên lửa."

func fire_ammo(team: int,id: int,p: Vector3) -> String:
	var b: Body = bodies.get(id)
	if not b or b.team!=team or b.kind not in Rules.LAUNCHERS or not b.complete() or b.demolishing or b.upgrading or b.missile>time or winner>=0:
		return "Bệ phóng chưa sẵn sàng."
	if sides[team].ammo<=0:
		return "Hết đạn. Hãy chế tạo ở xưởng tên lửa."
	var d := Rules.dist(b.up,p)
	if p.is_zero_approx() or d>Rules.STRIKE_RANGE+.05 or d<Rules.STRIKE_MIN:
		return "Chọn mục tiêu từ 100 m đến "+Rules.STRIKE_TEXT
	sides[team].ammo -= 1
	b.missile = time+60.
	strikes.append({"team":team,"up":p,"due":time+6.})
	launched.emit(b.id)
	strike.emit(b.center(),terrain.surface(p),team)
	message.emit("Tên lửa đang bay • 6 giây tới mục tiêu.")
	return ""

func upgrade_group(team: int,ids: Array) -> String:
	var count := 0
	var skipped := 0
	for id in ids:
		var b: Body = bodies.get(id)
		if b and b.team==team and upgrade_cost(b)>0:
			if upgrade(team,id)=="":
				count += 1
			else:
				skipped += 1
	return "Đang nâng %d công trình • %d chưa đủ KL" % [count,skipped]

func load_troops(team: int,id: int,ids: Array) -> int:
	var car: Body = bodies.get(id)
	if not car or car.team!=team or car.kind not in [Rules.TRUCK,Rules.FERRY]:
		return 0
	var n := 0
	for uid in ids:
		var b: Body = bodies.get(uid)
		if car.cargo.size()>=car.seats():
			break
		if not b or b.team!=team or b.layer!=Rules.LAND or not b.mobile() or b.kind in [Rules.TRUCK,Rules.COMMANDER] or b.riding>=0 or b.illusion or b.decoy or Rules.dist(b.up,car.up)>16.:
			continue
		b.riding = id
		b.locks.clear()
		b.mode = Rules.HOLD
		b.moving = false
		b.path.clear()
		car.cargo.append(uid)
		n += 1
	if n>0:
		_nearby.clear()
		_scan = 0.
	return n

func unload(team: int,id: int) -> int:
	var car: Body = bodies.get(id)
	if not car or car.team!=team:
		return 0
	var n := 0
	for uid in car.cargo.duplicate():
		var b: Body = bodies.get(uid)
		if not b:
			car.cargo.erase(uid)
			continue
		for j in 96:
			var offset := Sphere.tangent(car.up,car.forward).rotated(car.up,TAU*j/16.)*(5.+floori(j/16.)*2.)
			var p := Sphere.point_on_sphere(car.up,offset)
			if not nav.valid(Rules.LAND,p) or occupied(p,b.radius):
				continue
			var clear := true
			for other: Body in bodies.values():
				if other.riding<0 and other.layer==Rules.LAND and Rules.dist(p,other.up)<other.radius+b.radius:
					clear = false
					break
			if clear:
				b.riding = -1
				b.up = p
				var surface := terrain.sample(p)
				b.altitude = surface.y
				b.slope = surface.z
				car.cargo.erase(uid)
				n += 1
				break
	return n

func _support() -> void:
	for team in 2:
		if not is_player(team):
			continue
		var base := sides[team]
		var cmd := commander(team)
		var skill := base.skill
		if base.second or skill.mode != Rules.Skill.Mode.AUTO or not can_use_titan_skill(team):
			continue
		var result := skill.cast(self,cmd,Vector3.ZERO)
		cmd.skill_time = time + (skill.cooldown if result.is_empty() else 1.0)
		if result.is_empty():
			skill_used.emit(cmd.id)
		if winner>=0:
			return
	for uid in clones.duplicate():
		if not bodies.has(uid):
			clones.erase(uid)
		elif bodies[uid].expiry<=time:
			_erase(bodies[uid],false)
			clones.erase(uid)

# 'scan' takes 17 floats per body; see tools/battle_spatial.cpp.
var use_spatial := ClassDB.class_exists(&"BattleSpatial") and Sphere.R==1000. and "--script-grid" not in OS.get_cmdline_user_args()

func _spatial_tick() -> void:
	var units := bodies.values()
	var rows := PackedFloat32Array()
	rows.resize(units.size()*17)
	var k := 0
	for b: Body in units:
		if b.riding>=0:
			rows[k+4] = -1.
			rows[k+5] = -1.
			rows[k+6] = -1.
			k += 17
			continue
		var p := b.up*Sphere.R
		rows[k] = p.x
		rows[k+1] = p.y
		rows[k+2] = p.z
		rows[k+3] = b.radius
		rows[k+4] = b.layer
		rows[k+5] = b.team
		rows[k+6] = b.id
		rows[k+7] = float(b.mobile())
		rows[k+8] = float(b.structure)
		if b.complete() and not b.demolishing and b.transition<=0:
			if b.guns.has("ground"):
				rows[k+9] = Rules.MELEE_ENGAGE if b.melee else b.guns.ground[0]
			if b.guns.has("air"):
				rows[k+10] = b.guns.air[0]
		rows[k+11] = b.focus
		k += 17
	var indexed_land := false
	var result: PackedFloat32Array = ClassDB.class_call_static(&"BattleSpatial",&"scan",rows)
	k = 0
	for b: Body in units:
		if b.riding<0:
			var shift := Vector3(result[k+12],result[k+13],result[k+14])
			if not shift.is_zero_approx():
				_push(b,shift.limit_length(b.radius)/Sphere.R)
			b.locks.clear()
			if b.kind==Rules.SUB:
				_torpedo_lock(b)
			elif result[k+15]>=0:
				var id := int(result[k+15])
				if b.melee and bodies[id].layer!=Rules.LAND:
					# Bản native gộp tàu và bộ binh. Chỉ tìm lại khi nó trả về tàu.
					if not indexed_land:
						_rebuild_grid()
						indexed_land = true
					_acquire(b)
				else:
					b.locks.ground = id
			if result[k+16]>=0:
				b.locks.air = int(result[k+16])
		k += 17

func tick(dt: float) -> void:
	if winner>=0:
		return
	time += dt
	powers.tick(self)
	if sides[0].second and is_player(0):
		sides[0].second.tick(self)
	if winner>=0:
		return
	_damage(dt)
	if winner>=0:
		return
	for team in 2:
		_economy(team,dt)
	support_timer -= dt
	if support_timer<=0:
		support_timer = 1.
		_support()
	if winner>=0:
		return
	bot.think(self)
	harbor.clear_gates(self)
	_mend(dt)
	_scan -= dt
	var parts := 4 if bodies.size()>200 else 1
	if use_spatial and parts>1:
		if _scan<=0:
			_spatial_tick()
			_scan = .15
	elif parts>1 or _scan<=0:
		_batch = (_batch+1)%parts
		# Refresh every two ticks. Include an extra metre for movement
		# between grid rebuilds, then check current positions exactly.
		_padding = 1. if parts>1 else 0.
		if _batch%2==0 or _nearby.is_empty():
			_rebuild_grid()
		_separate(parts)
		for b: Body in bodies.values():
			if b.riding<0 and b.id%parts==_batch and b.complete() and not b.demolishing:
				_acquire(b)
		_scan = .15
	for b: Body in bodies.values():
		if b.hp<=0. or b.riding>=0 or not b.complete() or b.demolishing or b.transition>0:
			if b.melee:
				b.melee.cancel()
			b.locks.clear()
			continue
		if b.stunned>time or (b.team==0 and b.titan and powers.dash_end>time):
			if b.melee:
				b.melee.cancel()
			b.moving = false
			b.locks.clear()
			continue
		if b.melee:
			if b.guns.is_empty():
				continue
			b.melee.step(self,b,dt)
			if winner>=0:
				return
			continue
		if b.lock_until>time or b.rooted>time or (b.titan and b.team==0 and sides[0].second and sides[0].second.moving):
			b.moving = false
			if not b.turret and b.rooted>time and not b.locks.is_empty():
				var aim_target: Body = bodies.get(b.locks.values()[0])
				if aim_target:
					b.forward = Sphere.tangent(b.up,aim_target.up)
		elif not b.turret and b.mode==Rules.MARCH and not b.locks.is_empty() and b.waypoint<b.path.size():
			b.moving = false
			b.jam_time = 0.
		elif b.mobile():
			_advance(b,dt)
		if not b.guns.is_empty():
			_fire(b,dt)
