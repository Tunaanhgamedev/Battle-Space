extends RefCounted
## The bot can control either side, including offline spectator battles.
const R = preload("res://battle/rules.gd")
var infantry_index := 0
const SEQUENCE = [R.RECON,R.TANK,R.HOVERTANK,R.SIEGE,R.TANK]
var drill_due := false
const SITES = [Vector2(-14,-8),Vector2(15,-8),Vector2(0,13),Vector2(11,11),
	Vector2(-14,11),Vector2(-7,16),Vector2(18,9),Vector2(-17,-15),Vector2(15,-17)]
var team := 1
var next_upgrade := 145.
var next_wave := 0.
var next_think := .5
var counter := 0
var fleet := 0
var wave := 0
var warned := false
var defense_until := 0.
var raid := -1
var next_raid := 90.
var next_expansion := 65.
var next_dock := 0.
var next_patrol := 140.
var advance_until := 0.
var next_outpost := 0.
var next_relief := 0.
var last_enemy := Vector3.ZERO

func start(level: int,side:=1) -> void:
	team = side
	next_wave = R.FIRST_WAVE[level]

func _plan(sim) -> int:
	var mines: int = sim.building_ids(team,R.MINE,false).size()
	var power: int = sim.building_ids(team,R.POWER,false).size()
	var plants: int = sim.building_ids(team,R.FACTORY,false).size()
	var ports: int = sim.building_ids(team,R.DOCK,false).size()
	if mines==0:
		return R.MINE
	if power==0:
		return R.POWER
	if plants==0:
		return R.FACTORY
	if sim.building_ids(team,R.SUPPORT_FACTORY,false).is_empty() and (sim.drones(team).size()<3 or sim.time>=60.):
		return R.SUPPORT_FACTORY
	if mines<2:
		return R.MINE
	if power<2:
		return R.POWER
	if sim.time>maxf(72.,next_dock) and ports==0:
		return R.DOCK
	if sim.time>100. and power<4:
		return R.POWER
	if sim.time>maxf(196.,next_outpost) and plants<2:
		return R.FACTORY
	if sim.time>240. and power<6:
		return R.POWER
	if sim.time>150.:
		for kind in [R.DEPOT,R.BATTERY]:
			if sim.building_ids(team,kind,false).size()<2:
				return kind
	if sim.time>170. and sim.building_ids(team,R.BARRACKS,false).is_empty():
		return R.BARRACKS
	if sim.time>250. and sim.building_ids(team,R.AIRBASE,false).is_empty():
		return R.AIRBASE
	if sim.time>350.:
		for kind in [R.ARTILLERY,R.FLAK,R.REPAIR,R.SHIELD,R.MISSILEWORKS,R.SILO]:
			if sim.building_ids(team,kind,false).is_empty():
				return kind
	if sim.time>=next_expansion or (raid>=0 and not sim.owners.has(raid)):
		return R.MINE
	return -1

func _claim(sim) -> void:
	var nearest := INF
	var ore := -1
	var count: int = sim.building_ids(team,R.MINE,false).size()
	var offshore := count>=3 and count%3==0
	var coast := count>=3 and count%3==1
	for i in sim.deposits.size():
		if sim.owners.has(i):
			continue
		var p: Vector3 = sim.deposits[i]
		var d := R.dist(sim.homes[team],p)
		if i==raid:
			d = -1.
		elif R.dist(sim.homes[1-team],p)<38.:
			continue
		elif (offshore and not R.Maps.offshore(i)) or (coast and not R.Maps.coastal(i)):
			d += 1700.
		if d<nearest and sim.placement(team,R.MINE,p).error=="":
			nearest = d
			ore = i
	if ore>=0 and sim.construct(team,R.MINE,sim.deposits[ore])=="":
		if ore==raid:
			raid = -1
		next_expansion = sim.time+42.

func _build(sim,kind: int) -> void:
	if kind==R.MINE:
		_claim(sim)
		return
	if kind==R.DOCK:
		var coast: Dictionary = sim.harbor.suggest(sim,sim.homes[team],true)
		if coast.is_empty() or sim.construct(team,kind,coast.point)!="":
			next_dock = sim.time+12.
		return
	if kind==R.FACTORY and not sim.building_ids(team,kind).is_empty():
		next_outpost = sim.time+65.
		# Expand on a route that actually reaches the opposing base.
		var route: PackedVector3Array = sim.nav.path(R.LAND,sim.homes[team],sim.homes[1-team])
		for k in range(route.size()/3,0,-1):
			if sim.construct(team,kind,route[k])=="":
				return
	for offset in SITES:
		if sim.construct(team,kind,sim.local(team,offset))=="":
			return
	for i in 30:
		if sim.construct(team,kind,sim.local(team,Vector2.from_angle(i*TAU/30)*21.))=="":
			return

func _raid(sim,army: Array) -> void:
	if sim.time<next_raid or army.size()<4:
		return
	var distance := INF
	var target := -1
	for id in sim.building_ids(1-team,R.MINE,false):
		var mine = sim.bodies[id]
		var d := R.dist(mine.up,sim.homes[team])
		if R.dist(mine.up,sim.homes[1-team])>38. and d<distance:
			distance = d
			target = id
	if target<0:
		return
	var squad := []
	for id in army:
		var b = sim.bodies[id]
		if b.can_target(sim.bodies[target]) and (b.layer==R.AIR or b.layer==sim.bodies[target].layer):
			squad.append(id)
		if squad.size()==2:
			break
	if not squad.is_empty():
		raid = sim.bodies[target].ore
		sim.order(team,squad,R.FOCUS,Vector3.ZERO,target)
		next_raid = sim.time+92.
		if team==1:
			sim.message.emit("Quân đỏ đang tiến tới một mỏ tiền tuyến của bạn!")

func _protect_mines(sim,available: Array) -> void:
	if sim.time<next_relief:
		return
	for id in sim.building_ids(team,R.MINE,false):
		var rig = sim.bodies[id]
		if rig.under_fire<sim.time:
			continue
		var nearest := 62.
		var target := -1
		for uid in sim.sides[1-team].units+[sim.sides[1-team].commander]:
			var hostile = sim.bodies[uid]
			var gap := R.dist(rig.up,hostile.up)
			if gap<nearest and hostile.can_target(rig):
				target = uid
				nearest = gap
		if target<0:
			continue
		var guard := []
		for uid in available:
			var unit = sim.bodies[uid]
			if unit.layer!=rig.layer and unit.layer!=R.AIR:
				continue
			if unit.can_target(sim.bodies[target]):
				guard.append(uid)
		if guard.is_empty():
			continue
		guard.sort_custom(func(a,b):return sim.bodies[a].up.distance_squared_to(rig.up)<sim.bodies[b].up.distance_squared_to(rig.up))
		if sim.order(team,guard.slice(0,3),R.FOCUS,Vector3.ZERO,target)>0:
			next_relief = sim.time+14.
			return

func can_use_titan_skill(_sim) -> bool:
	return false

func _command(sim,army: Array) -> void:
	var cmd = sim.commander(team)
	var enemy = sim.commander(1-team)
	if not cmd or not enemy or cmd.transition>0:
		return
	# AI bị khóa hoàn toàn kỹ năng độc quyền của Titan (kể cả Trường Sửa Chữa).
	if can_use_titan_skill(sim):
		sim.use_tactical(team,cmd.up)
	if cmd.level<5 or (sim.sides[team].workers.is_empty() and sim.building_ids(team,R.SUPPORT_FACTORY).is_empty()):
		return
	if not cmd.titan:
		if cmd.hp>cmd.maximum*.42 and cmd.morph_wait(sim.time)==0:
			sim.transform_commander(team)
	elif cmd.hp<cmd.maximum*.34 and cmd.morph_wait(sim.time)==0:
		if sim.transform_commander(team)!="" and cmd.mode==R.HOLD:
			sim.order(team,[cmd.id],R.TRAVEL,sim.homes[team])
	elif sim.time>advance_until:
		sim.order(team,[cmd.id],R.MARCH,enemy.up)
		sim.order(team,army.slice(0,6),R.MARCH,enemy.up)
		advance_until = sim.time+18.

func think(sim) -> void:
	if not sim.sides[team].ai:
		sim.set_ai(team,true)
	if sim.time<next_think:
		return
	next_think = sim.time+.85
	var side = sim.sides[team]
	var workers: Array = sim.drones(team)
	if workers.is_empty():
		if sim.can_rescue(team):
			if side.metal>=R.PRICE[R.SUPPORT_FACTORY]:
				_build(sim,R.SUPPORT_FACTORY)
		elif sim.building_ids(team,R.SUPPORT_FACTORY).is_empty() and sim.commander(team).titan:
			var cmd = sim.commander(team)
			if cmd.transition<=0. and cmd.morph_wait(sim.time)==0 and sim.transform_commander(team)!="":
				sim.order(team,[cmd.id],R.TRAVEL,sim.homes[team])
		for id in sim.building_ids(team,R.SUPPORT_FACTORY):
			var workshop = sim.bodies[id]
			if workshop.jobs.is_empty() and sim.train(team,id,R.DRONE)=="":
				break
	if side.ammo>0:
		for launch in sim.building_ids(team,R.SILO):
			if sim.fire_ammo(team,launch,sim.commander(1-team).up)=="":
				break
	elif side.metal>=R.MISSILE_METAL and sim.commander(team).charge<.8:
		for shop in sim.building_ids(team,R.MISSILEWORKS):
			sim.fabricate(team,shop)
	var plan := _plan(sim)
	var saving: bool = sim.commander(team).level<5 and sim.commander(team).charge>=.98
	if saving and plan not in [R.DEPOT,R.BATTERY,R.MINE,R.POWER]:
		plan = -1
	var reserve := 0
	if plan>=0 and not workers.is_empty() and side.sites.size()<3:
		if side.metal>=R.PRICE[plan]:
			_build(sim,plan)
		else:
			reserve = R.PRICE[plan]
	if side.sites.size()==1 and sim.time>15.:
		var site = sim.bodies[side.sites.front()]
		var idle: Array = sim.drones(team,true)
		if site.builders.size()<2 and not idle.is_empty() and R.dist(sim.bodies[idle[0]].up,site.up)<35.:
			sim.assist(team,[idle[0]],site.id)
	var army := []
	var navy := []
	var defense := []
	var flyers := 0
	var aa := 0
	var closest := 55.
	var threat := -1
	for id in sim.sides[1-team].units:
		var enemy = sim.bodies[id]
		if enemy.hidden or enemy.riding>=0:
			continue
		if enemy.layer==R.AIR and enemy.kind!=R.DRONE:
			flyers += 1
		var d := R.dist(enemy.up,sim.commander(team).up)
		if d<closest:
			threat = id
			closest = d
	for id in side.units:
		var b = sim.bodies[id]
		if b.riding>=0:
			continue
		if b.guns.has("air"):
			aa += 1
		if b.kind==R.DRONE or b.mode!=R.HOLD:
			continue
		defense.append(id)
		if b.layer==R.WATER:
			navy.append(id)
		else:
			army.append(id)
	for id in sim.factories(team):
		var plant = sim.bodies[id]
		if workers.is_empty() or saving or not plant.jobs.is_empty():
			continue
		var sea: bool = plant.kind==R.DOCK
		var unit: int = [R.BARRACUDA,R.MANTA,R.LEVIATHAN,R.KRAKEN,R.SUB,R.CARRIER,R.CRUISER][fleet%7] if sea else SEQUENCE[counter%SEQUENCE.size()]
		if sea and not sim.harbor.restriction(plant,unit).is_empty():
			unit = R.SUB
		if plant.kind==R.ROBOT_FACTORY:
			unit = R.ROBOT_LINE[infantry_index%R.ROBOT_LINE.size()]
		elif plant.kind in [R.AIRBASE,R.CARRIER]:
			unit = R.INTERCEPTOR if flyers>aa+1 else R.FLIGHT_DECK[counter%R.FLIGHT_DECK.size()]
		if plant.kind==R.SUPPORT_FACTORY:
			if workers.size()>=3 and not drill_due:
				continue
			unit = R.DRONE if workers.size()<3 else R.BURROWER
		if sea and fleet>=4 and fleet>counter/3:
			continue
		var buffer := 175 if sim.time>58. and not workers.is_empty() else 0
		if side.metal>=mini(side.metal_cap,R.PRICE[unit]+reserve+buffer) and sim.train(team,id,unit)=="":
			if plant.kind==R.ROBOT_FACTORY:
				infantry_index += 1
			elif plant.kind==R.SUPPORT_FACTORY:
				if unit==R.BURROWER:
					drill_due = false
			elif sea:
				fleet += 1
			else:
				counter += 1
				# Giữ vị trí máy khoan sau ba đơn vị đầu của chu kỳ cũ.
				if counter%SEQUENCE.size()==3:
					drill_due = true
	if not saving and sim.time>=next_upgrade:
		for kind in [R.POWER,R.MINE] if side.generation-side.drain<12. else [R.MINE,R.POWER]:
			for id in sim.building_ids(team,kind):
				var price: int = sim.upgrade_cost(sim.bodies[id])
				if price>0 and side.metal>=price+reserve+220 and sim.upgrade(team,id)=="":
					next_upgrade = sim.time+45.
					break
			if next_upgrade>sim.time:
				break
	_command(sim,army)
	var goal: Vector3 = sim.commander(1-team).up
	if last_enemy==Vector3.ZERO:
		last_enemy = goal
	elif R.dist(last_enemy,goal)>75.:
		var advancing := []
		for uid in side.units:
			if sim.bodies[uid].mode==R.MARCH:
				advancing.append(uid)
		sim.order(team,advancing,R.MARCH,goal)
		last_enemy = goal
	if threat>=0 and sim.time>=defense_until:
		sim.order(team,defense,R.FOCUS,Vector3.ZERO,threat)
		defense_until = sim.time+4.
		return
	if sim.time>=next_patrol and not navy.is_empty():
		var front := goal
		var best := INF
		for id in sim.sides[1-team].buildings:
			var b = sim.bodies[id]
			if b.layer==R.WATER or b.kind==R.DOCK:
				var d := R.dist(b.up,sim.bodies[navy[0]].up)
				if d<best:
					best = d
					front = b.up
		sim.order(team,navy,R.MARCH,front)
		next_patrol = sim.time+46.
	if sim.time>=next_wave-12. and not warned and team==1:
		warned = true
		sim.message.emit("Trinh sát phát hiện quân đỏ đang tập kết!")
	if sim.time>=next_wave and army.size()>=5:
		var cap: int = [3,6,9][sim.difficulty]+wave*2
		var squad := army.slice(0,mini(cap,maxi(4,army.size()-2)))
		sim.order(team,squad,R.MARCH,goal)
		wave += 1
		if team==1:
			sim.message.emit("Đợt tiến công %d của quân đỏ đang tới!" % wave)
		next_wave = sim.time+R.INTERVAL[sim.difficulty]
		warned = false
	elif sim.time<next_wave-18.:
		_raid(sim,defense)
	_protect_mines(sim,defense)
