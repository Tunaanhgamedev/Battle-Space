extends RefCounted
## --frontline --naval. Cảnh đo riêng, dùng nguyên hàng đợi, AI và mô phỏng của trận đấu.
const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
const S = preload("res://scripts/simulation.gd")
const H = State.Harbor
const CYCLE := [R.MANTA,R.BARRACUDA,R.KRAKEN,R.MANTA]
const DURATION := 36.
var sim: State
var yards: Array[State.Body] = []
var gates: Array[Vector3] = []
var shots := [0,0,0,0]
var launched := [0,0,0,0]
var pending := {}
var parked_cleared := 0
var parked_sunk := 0
var last := [-1,-1,-1,-1]
var waiting := [0.,0.,0.,0.]
var max_wait := 0.
var max_cross := 0.
var cleared := 0
var sunk := 0
var min_live := Vector2i(R.LIMIT,R.LIMIT)

func setup(world: State) -> void:
	sim = world
	var escort := "--escort" in OS.get_cmdline_user_args()
	for i in 4:
		var site := sim.harbor.suggest(sim,sim.homes[0])
		if site.is_empty():
			push_error("Không tìm được vị trí xưởng %d" % i)
			return
		var yard: State.Body = sim.bodies[sim._spawn(i%2,R.DOCK,site.point,false,false,site.forward)]
		yard.level = 3
		yards.append(yard)
		gates.append(H.pos(yard.up,yard.forward,H.LAUNCH))
		# Tàu chờ đúng cửa để thử tự nhường luồng trong lúc bị tấn công.
		var id := sim._spawn(yard.team,R.KRAKEN,gates[i])
		pending[id] = 0.
		for team in 2:
			var flank := yard.forward.cross(yard.up)*(1. if team else -1.)
			for j in 5:
				var p := S.point_on_sphere(gates[i],flank*(19.+6.*(j%2))+yard.forward*(j-2)*7.)
				if sim.nav.valid(R.WATER,p) and not sim.harbor.reserved(sim,p,3.):
					# Lượt hộ tống dùng Manta giữ hai bên luồng. Máy bay địch vẫn tấn công.
					if escort:
						sim._spawn(yard.team,R.MANTA,p)
					else:
						sim._spawn(team,R.KRAKEN,p)
	for team in 2:
		sim._income(team)
	sim.fired.connect(_shot)

func _shot(id: int,_channel: String,target: int,_seconds: float) -> void:
	var a: State.Body = sim.bodies[id]
	var b: State.Body = sim.bodies[target]
	for i in gates.size():
		if minf(a.up.distance_squared_to(gates[i]),b.up.distance_squared_to(gates[i]))*S.R*S.R<=25.*25.:
			shots[i] += 1

# Chia đều không quân giữa các cửa. Bộ binh vẫn giao chiến trên bờ.
func wing(team: int,n: int) -> Array:
	var i := n%yards.size()
	var slot := n/yards.size()
	var dir := yards[i].forward.cross(yards[i].up)*(1. if team else -1.)
	var goal := H.pos(gates[i],yards[i].forward,18.)
	var p := S.point_on_sphere(goal,dir*(12.+5.*floori(slot/4.))+yards[i].forward*(slot%4-1.5)*5.)
	var kind: int = [R.FIGHTER,R.INTERCEPTOR,R.GUNSHIP_DRONE,R.MISSILE_JET][slot%4]
	return [kind,p,PackedVector3Array([goal]),goal]

func tick(dt: float) -> void:
	# Như --mixed, giữ mục tiêu và nguồn cung để đo đủ lượt xoay.
	for team in 2:
		var base := sim.sides[team]
		base.power = base.power_cap
		base.metal = base.metal_cap
	if int(round(sim.time/dt))%120==0:
		print("WAVE t=",sim.time," launches=",launched," cleared=",cleared," sunk=",sunk," waiting=",waiting)
	for i in yards.size():
		var yard := yards[i]
		if not sim.bodies.has(yard.id):
			continue
		yard.hp = yard.maximum
		var id := yard.rollout_unit
		if id>=0 and last[i]!=id:
			last[i] = id
			launched[i] += 1
			pending[id] = sim.time
		waiting[i] = waiting[i]+dt if yard.progress>=1. else 0.
		max_wait = maxf(max_wait,waiting[i])
		if yard.jobs.size()<2:
			sim.train(yard.team,yard.id,CYCLE[(launched[i]+yard.jobs.size()+i/2)%CYCLE.size()])
	for id in pending.keys():
		var boat: State.Body = sim.bodies.get(id)
		var age: float = sim.time-pending[id]
		if not boat:
			if pending[id]==0.:
				parked_sunk += 1
			else:
				sunk += 1
		elif sim.harbor.reserved(sim,boat.up,boat.radius):
			max_cross = maxf(max_cross,age)
			continue
		elif pending[id]==0.:
			parked_cleared += 1
		else:
			cleared += 1
		pending.erase(id)

# Chờ tàu cuối qua cửa, vẫn chạy sản xuất và giao chiến. Giới hạn để phát hiện kẹt.
func finished() -> bool:
	return sim.time>=DURATION and ((pending.is_empty() and waiting.max()==0.) or sim.time>=DURATION+10.)

func report() -> void:
	print("NAVAL yards=",sim.harbor.yards.size()," shots25=",shots," launches=",launched,
		" parked_cleared=",parked_cleared," parked_sunk=",parked_sunk," cleared=",cleared," sunk_in_lane=",sunk,
		" in_lane=",pending.size()," max_lane_s=",max_cross," max_wait_s=",max_wait,
		" waiting=",waiting," min_live=",min_live)
