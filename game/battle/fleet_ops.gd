extends RefCounted
## Mô phỏng tàu đặc biệt, độc lập với camera và hoạt ảnh.
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")
const Platform = preload("res://battle/platform.gd")
const CROSSING := 1.
const RAMP_TIME := 1.5
const CRASH_RADIUS := 9.
enum { IDLE, APPROACH, OPENING, TRANSFER, CLOSING }

var ships := {}
var crashes := {}

func step(sim,dt: float) -> void:
	for id in crashes.keys():
		var event: Dictionary = crashes[id]
		if sim.time<event.at:
			continue
		crashes.erase(id)
		sim.crashed.emit(event.up)
		for b in sim.bodies.values():
			if b.riding>=0 or b.hp<=0.:
				continue
			var distance := R.dist(b.up,event.up)
			if distance<CRASH_RADIUS:
				sim._impact(b,1450.*(1.-distance/CRASH_RADIUS))
				if sim.winner>=0:
					return
	for b in ships.values():
		var p: Platform = b.platform
		if b.stunned>sim.time:
			p.fabricating = false
			continue
		match b.kind:
			R.CRUISER:
				p.magazine(sim,b,dt)
				if sim.sides[b.team].ai and not p.radar and b.staging<0:
					p.set_radar(b,sim.time,true)
			R.SUB:
				if sim.sides[b.team].ai and not p.dive and b.staging<0:
					toggle(sim,b)
			R.CARRIER:
				if p.support_at<=sim.time:
					p.support_at = sim.time+1.
					_service(sim,b)
			R.FERRY:
				if p.ramp!=IDLE:
					_transfer(sim,b,p,dt)

func _service(sim,b) -> void:
	var deck := S.point_on_sphere(b.up,b.up.cross(b.forward)*4.44-b.forward*15.3)
	for id in sim.sides[b.team].units:
		var ally = sim.bodies[id]
		if ally.layer==R.AIR and R.dist(deck,ally.up)<=16.:
			ally.hp = minf(ally.maximum,ally.hp+28.*(.2 if ally.missile_wound_until>sim.time else 1.))
			if ally.platform:
				ally.platform.deck_until = sim.time+1.1
				ally.platform.deck_height = 6.57
				ally.platform.boost_reload(.25)

func toggle(sim,b) -> void:
	var p: Platform = b.platform
	if b.stunned>sim.time or sim.time-p.toggle_time<1.5:
		return
	if b.kind==R.SUB:
		p.dive = not p.dive
		p.toggle_time = sim.time
		p.detected_until = -1.
		b.vision_range = R.vision_range(b.kind)*(.75 if p.dive else 1.)
		b.stamp.clear()
	elif b.kind==R.CRUISER:
		p.set_radar(b,sim.time,not p.radar)
	detect(sim)
	sim._scan = 0.

func detect(sim) -> void:
	for sub in ships.values():
		if sub.kind!=R.SUB:
			continue
		var p: Platform = sub.platform
		if not p.dive:
			sub.hidden = false
			continue
		var signature := S.point_on_sphere(sub.up,sub.forward*.1)
		for source in ships.values():
			if source.team==sub.team or source.kind!=R.CRUISER or source.stunned>sim.time:
				continue
			if R.dist(source.up,signature)<=Platform.RADAR*(2. if source.platform.radar else 1.):
				p.detected_until = sim.time+1.5
				break
		# Radar chiến thuật của bộ binh hỗ trợ phát hiện ở sát bờ.
		if p.detected_until<sim.time+1.5:
			for id in sim.sides[1-sub.team].units:
				var scout = sim.bodies[id]
				if scout.kind==R.TACTICAL and scout.riding<0 and scout.stunned<=sim.time and R.dist(signature,scout.up)<=R.AURA_RADIUS:
					p.detected_until = sim.time+1.5
					break
		sub.hidden = sim.time>p.detected_until

# Tàu lặn không nằm trong danh sách mục tiêu chung. Dò riêng ba miền,
# tránh để một tàu mặt nước chiếm luôn khóa mục tiêu của hầm VLS.
func scan(sim) -> void:
	for sub in ships.values():
		if sub.kind!=R.SUB or sub.stunned>sim.time:
			continue
		var p: Platform = sub.platform
		var best := [INF,INF,INF]
		var targets := [-1,-1,-1]
		for other in sim.bodies.values():
			if not sub.can_target(other):
				continue
			var d2: float = sub.up.distance_squared_to(other.up)*S.R*S.R
			if d2>38.*38.:
				continue
			var domain: int = other.layer
			if other.id==sub.focus:
				d2 = -1.
			if d2<best[domain]:
				best[domain] = d2
				targets[domain] = other.id
		p.sea_target = targets[R.WATER]
		p.land_target = targets[R.LAND]
		sub.locks.clear()
		if p.land_target>=0 or p.sea_target>=0:
			sub.locks.ground = p.land_target if best[R.LAND]<best[R.WATER] else p.sea_target
		if targets[R.AIR]>=0:
			sub.locks.air = targets[R.AIR]

static func weight(kind: int) -> int:
	if kind in [R.SIEGE_WALKER,R.HEXAPOD]:
		return 4
	if kind in [R.TANK,R.SIEGE,R.BURROWER]:
		return 3
	if kind in [R.RECON,R.RECON_WALKER,R.HOVERTANK]:
		return 2
	return 1

func cancel(b,now:=-1.) -> void:
	var p: Platform = b.platform
	if now>=0. and p.ramp in [OPENING,TRANSFER,CLOSING]:
		if p.ramp!=CLOSING:
			var duration := clampf(RAMP_TIME+now-p.ramp_time,0.,RAMP_TIME) if p.ramp==OPENING else RAMP_TIME
			p.ramp = CLOSING
			p.ramp_time = now+duration
	else:
		p.ramp = IDLE
	p.passengers.clear()
	p.passenger_id = -1
	p.crossing = 0.

# Chọn bãi có đường đi cho cả mũi tàu và lính, đo trong mặt phẳng
# tiếp tuyến địa phương. BeachRally cách tâm tàu 21,32 m.
func _moor(sim,b,point: Vector3,unloading: bool) -> bool:
	for shore in sim.terrain.shore_candidates(point,32.):
		var toward := S.tangent(shore,b.up)
		for i in 16:
			var out := toward.rotated(shore,TAU*i/16.)
			var beach := S.point_on_sphere(shore,-out*3.32)
			if not sim.nav.valid(R.LAND,beach) or sim.occupied(beach,1.):
				continue
			var anchor := S.point_on_sphere(shore,out*18.)
			if not sim.nav.valid(R.WATER,anchor) or sim.occupied(anchor,b.radius,b.id):
				continue
			if not sim.harbor._wet(S.point_on_sphere(shore,out*3.),S.point_on_sphere(shore,out*33.),10.):
				continue
			if R.dist(b.up,anchor)>1.:
				if sim.order(b.team,[b.id],R.TRAVEL,anchor)==0:
					continue
			else:
				sim.order(b.team,[b.id],R.HOLD)
			var p: Platform = b.platform
			p.beach = beach
			p.landing = anchor
			p.unloading = unloading
			p.ramp = APPROACH
			p.ramp_time = sim.time+R.dist(b.up,anchor)/3.+35.
			return true
	return false

func embark(sim,b,ids: Array) -> int:
	var p: Platform = b.platform
	if p.ramp!=IDLE:
		return 0
	var selected: Array[int] = []
	var total := p.loaded_weight
	for uid in ids:
		var unit = sim.bodies.get(uid)
		if not unit or unit.team!=b.team or unit.layer!=R.LAND or not unit.mobile() or unit.kind in [R.TRUCK,R.COMMANDER] or unit.riding>=0 or unit.staging>=0 or unit.illusion or unit.decoy or unit.hp<=0. or selected.has(uid):
			continue
		var cost := weight(unit.kind)
		if total+cost<=b.seats():
			selected.append(uid)
			total += cost
	if selected.is_empty() or not _moor(sim,b,sim.bodies[selected[0]].up,false):
		return 0
	for uid in selected:
		if R.dist(sim.bodies[uid].up,p.beach)<4. or sim.order(b.team,[uid],R.TRAVEL,p.beach)>0:
			p.passengers.append(uid)
	if p.passengers.is_empty():
		cancel(b)
	return p.passengers.size()

func disembark(sim,b,beach: Vector3) -> int:
	if b.cargo.is_empty() or b.platform.ramp!=IDLE or beach.is_zero_approx() or not beach.is_finite():
		return 0
	return b.cargo.size() if _moor(sim,b,beach.normalized(),true) else 0

func _close(sim,p: Platform) -> void:
	p.ramp = CLOSING
	p.ramp_time = sim.time+RAMP_TIME
	p.passenger_id = -1

func _transfer(sim,b,p: Platform,dt: float) -> void:
	match p.ramp:
		APPROACH:
			if sim.time>p.ramp_time:
				cancel(b)
				return
			if R.dist(b.up,p.landing)>1.:
				return
			b.mode = R.HOLD
			b.path.clear()
			b.moving = false
			var forward := S.tangent(b.up,p.beach)
			var angle: float = b.forward.signed_angle_to(forward,b.up)
			b.forward = b.forward.rotated(b.up,clampf(angle,-dt,dt))
			if absf(angle)<.04:
				p.ramp = OPENING
				p.ramp_time = sim.time+RAMP_TIME
		OPENING:
			if sim.time>=p.ramp_time:
				p.ramp = TRANSFER
				p.ramp_time = sim.time+15.
		TRANSFER:
			if p.passenger_id>=0:
				p.crossing = minf(1.,p.crossing+dt/CROSSING)
				if p.crossing<1.:
					return
				if p.unloading and sim.unload(b.team,b.id,p.beach,true)==0:
					_close(sim,p)
					return
				p.passenger_id = -1
				p.ramp_time = sim.time+15.
			p.crossing = 0.
			if p.unloading:
				if not b.cargo.is_empty():
					p.passenger_id = b.cargo.back()
					return
			else:
				while not p.passengers.is_empty():
					var unit = sim.bodies.get(p.passengers.front())
					if unit and unit.riding<0 and R.dist(unit.up,p.beach)>6. and sim.time<p.ramp_time:
						return
					var uid: int = p.passengers.pop_front()
					if unit and R.dist(unit.up,p.beach)<=6. and sim.load_troops(b.team,b.id,[uid],true)>0:
						p.passenger_id = uid
						return
			_close(sim,p)
		CLOSING:
			if sim.time>=p.ramp_time:
				cancel(b)
