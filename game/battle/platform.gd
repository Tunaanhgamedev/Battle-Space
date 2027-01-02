extends RefCounted
## Đồng hồ riêng cho từng cụm. Không tạo Timer/Node cho từng loạt đạn.
const R = preload("res://battle/rules.gd")
const State = preload("res://battle/state.gd")
const S = preload("res://scripts/simulation.gd")
const Pad = preload("res://battle/missile_pad.gd")
const GROUND := 1
const AIR := 2
const BOTH := 3
const SEA := 4
const VLS := 5
const RIGHT_GUN := 6
const CRASH_TIME := 1.5
const RELOAD_TIME := 2.
const RADAR := 60.

class Battery:
	var ports: Array
	var clip: String
	var reach: float
	var period: float
	var power: float
	var domain: int
	var count: int
	var gap: float
	var splash: float
	var pierce: bool
	# Mỗi đơn vị có một đồng hồ, theo sau là mốc nạp xong từng cụm.
	var schedule: PackedFloat64Array
	var clock := 0
	var slot: int
	var cooldown: float:
		get:
			return maxf(0.,schedule[clock+slot]-schedule[clock])
		set(value):
			schedule[clock+slot] = schedule[clock]+maxf(0.,value)
	var selector: int
	var targets: PackedInt32Array
	var burst_tick := -1
	# Cụm bắn giữ mục tiêu cũ đến hết tick cuối của loạt, kể cả khi đổi khóa.
	var aim: int:
		get:
			return target if burst_tick==targets[0] else targets[selector]
	var due := 0.
	var pending := 0
	var cursor := 0
	var target := -1
	var pivot: String
	var speed: float
	var fired_at := -10.
	var fired_clip := ""

# Ô 0 đếm lượt cập nhật. Các ô còn lại giữ mục tiêu theo loại súng.
var _targets := PackedInt32Array([0,-1,-1,-1,-1,-1,-1])
var _armed := false
var _bursts := 0
var _schedule := PackedFloat64Array([0.])
var _clock := 0
var _selectors := 0
var plan_slot := -1

# Tàu sân bay chỉ rút ngắn thời gian nạp, không rút ngắn khoảng cách giữa các viên.
func boost_reload(seconds: float) -> void:
	_schedule[_clock] += seconds

var banks: Array[Battery] = []
var port := ""
var rocket := false
var bomb_time := -10.
var shot_time := -10.
var fabricating := false
var dive := false
var detected_until := -1.
var radar := false
var toggle_time := -10.
var sea_target := -1
var land_target := -1
var slots := [false,false,false,false]
var reserve := 0
var production := 0.
var production_duration := 0. # Khác 0 khi đã trả tiền cho quả đang chế tạo.
var slot := -1
var dest := Vector3.ZERO
var launched := false
var launch_time := -10.
var reload_time := -10.
var reload_slot := -1
var turn := 0.
var armor := 1.
var close_range := 0.
var support_at := 0.
var landing_order := false
var deck_until := -1.
var deck_height := 0.
var ramp := 0
var ramp_time := 0.
var passengers: Array[int] = []
var landing := Vector3.ZERO
var beach := Vector3.ZERO
var unloading := false
var passenger_id := -1
var crossing := 0.
var loaded_weight := 0

func _pair(tag: String) -> Array:
	return [tag+"R",tag+"L"]

func _bank(ports: Array,clip: String,reach: float,period: float,power: float,domain:=BOTH,count:=0,gap:=0.,splash:=0.,pierce:=false,pivot:="",speed:=115.) -> void:
	var w := Battery.new()
	w.ports = ports
	w.clip = clip
	w.reach = reach
	w.period = period
	w.power = power
	w.domain = domain
	w.count = count if count>0 else ports.size()
	w.gap = gap
	w.splash = splash
	w.pierce = pierce
	w.pivot = pivot
	w.speed = speed if splash==0. or speed!=115. else 52.
	w.selector = RIGHT_GUN if domain==BOTH and pivot.ends_with("R") else domain
	w.targets = _targets
	w.slot = _schedule.size()
	w.schedule = _schedule
	_schedule.append(0.)
	# Two bits per bank. Sea and VLS use their own targets at firing time.
	var channels := domain if domain==GROUND or domain==AIR else BOTH
	_selectors |= channels << (2*banks.size())
	banks.append(w)

func _init(kind: int) -> void:
	var spec := R.spec(kind)
	turn = spec.turn
	armor = spec.armor
	match kind:
		R.VTOL:
			_bank(["InnerGunMuzzleL","InnerGunMuzzleR"],"fire_blasters",16.,1.,18.,BOTH,4,.1)
			_bank(_pair("OuterMissileMuzzle"),"fire_missiles",22.,3.2,76.,BOTH,2,.15,2.5,true)
		R.HEAVY_GUNSHIP:
			_bank(_pair("InnerGunMuzzle"),"fire_inner",16.,.1,10.,BOTH,1)
			_bank(_pair("MidPodMuzzle"),"fire_mid_pods",18.,2.,18.,BOTH,6,.1,1.8)
			_bank(["OuterPodMuzzle"],"fire_mid_pods",20.,2.4,21.,BOTH,6,.08,2.)
			_bank(["HeavyMissileMuzzle1","HeavyMissileMuzzle2","HeavyMissileMuzzle3","HeavyMissileMuzzle4"],"fire_heavy_missiles",24.,4.,62.,BOTH,4,.15,4.,true)
		R.FIGHTER:
			_bank(["NoseGunMuzzle"],"fire_gun",17.,.15,13.)
			_bank(_pair("TipMissileMuzzle")+_pair("MidMissileMuzzle"),"fire_air",29.,2.8,46.,AIR,4,.1,1.6,false,"",110.)
			_bank(_pair("InnerPodMuzzle"),"fire_bombs",25.,3.5,89.,GROUND,2,.1,3.,true)
		R.GUNSHIP_DRONE:
			_bank(["GatlingMuzzle"],"fire_gatling",16.,.12,11.)
			_bank(_pair("RocketMuzzle"),"fire_rockets",20.,2.9,32.,BOTH,6,.12,2.)
		R.MISSILE_JET:
			_bank(_pair("PlasmaMuzzle"),"fire_plasma",15.,1.,12.,BOTH,4,.1)
			_bank(_pair("MidMissileMuzzle")+_pair("TipMissileMuzzle"),"fire_missiles",21.,3.,27.,BOTH,4,.12,1.7)
		R.SUPERSONIC:
			_bank(_pair("TipLaserMuzzle"),"fire_lasers",16.,.9,16.,BOTH,4,.09,0.,false,"",200.)
			_bank(_pair("InnerMissileMuzzle")+_pair("OuterMissileMuzzle"),"fire_missiles",22.,3.25,36.,BOTH,4,.12,1.9)
		R.HEAVY_FIGHTER:
			_bank(["MainCannonMuzzle"],"fire_siege",23.,1.8,175.,BOTH,1,0.,2.4,true)
			for tag in ["L","R"]:
				_bank(["DorsalMuzzle"+tag],"fire_turrets",18.,.2,14.,BOTH,1,0.,0.,false,"DorsalTurret"+tag)
			_bank(_pair("HeavyBombMuzzle"),"fire_bombs",22.,4.4,162.,GROUND,2,.15,5.,true)
			_bank(_pair("MidMissileMuzzle")+_pair("OuterMissileMuzzle"),"fire_bombs",25.,3.8,64.,BOTH,4,.15,2.7,true)
		R.SUB:
			_bank(_pair("SeaTorpedoMuzzle"),"fire_sea",38.,2.4,92.,SEA,2,.12,2.2)
			_bank(["MultiMuzzle1","MultiMuzzle2","MultiMuzzle3","MultiMuzzle4"],"fire_ground",38.,3.7,47.,VLS,4,.15,2.)
		R.CARRIER:
			for tag in ["L","R","Mid"]:
				var missile: bool = tag=="Mid"
				_bank(["AAMuzzle"+tag],"fire_air",48.,2. if missile else .23,90. if missile else 17.,AIR,1,0.,2. if missile else 0.,false,"AATurret"+tag)
		R.CRUISER:
			for tag in ["MidL","MidR","AftL","AftR"]:
				_bank(_pair("GunMuzzle"+tag),"fire_ground",36.,.55,13.,BOTH,2,.08,0.,false,"Turret"+tag)
	if kind in R.FLIGHT_DECK:
		close_range = banks[0].reach

# Chỉ đổi nơi lưu khi vào hoặc rời lô. Bộ đếm thời gian vẫn thuộc từng tàu.
func bind_clocks(clocks: PackedFloat64Array,slot: int,offset: int) -> void:
	clocks[offset] = _selectors
	for i in banks.size()+1:
		clocks[offset+1+i] = _schedule[i]
	_set_schedule(clocks,slot,offset+1)

func unbind_clocks() -> Vector2i:
	var free := Vector2i(plan_slot,_clock-1)
	_schedule[_clock-1] = -banks.size()
	_set_schedule(_schedule.slice(_clock,_clock+1+banks.size()),-1,0)
	return free

func _set_schedule(clocks: PackedFloat64Array,slot: int,offset: int) -> void:
	_schedule = clocks
	_clock = offset
	plan_slot = slot
	for w in banks:
		w.schedule = clocks
		w.clock = offset

func fire(sim: State,b: State.Body,dt: float,plan:=Vector3(-1,-1,-1)) -> void:
	var weapon_time := _schedule[_clock]+dt
	_schedule[_clock] = weapon_time
	_targets[0] += 1
	var ground: int = b.locks.get("ground",-1)
	var air: int = b.locks.get("air",-1)
	if ground<0 and air<0 and sea_target<0 and land_target<0 and not _bursts:
		if _armed:
			for slot in range(1,_targets.size()):
				_targets[slot] = -1
			_armed = false
		return
	_armed = true
	var prefer_air := air>=0 and (ground<0 or b.focus==air or b.kind==R.FIGHTER)
	var face := air if prefer_air else ground
	_targets[GROUND] = ground
	_targets[AIR] = air
	_targets[BOTH] = face
	_targets[RIGHT_GUN] = air if air>=0 else ground
	_targets[SEA] = sea_target
	_targets[VLS] = air if air>=0 and (land_target<0 or b.focus==air) else land_target
	var measured_id := -1
	var victim: State.Body
	var distance := 0.
	if close_range>0. and not b.moving and face>=0:
		victim = sim.bodies.get(face)
		if b.can_target(victim):
			var toward := S.tangent(b.up,victim.up)
			var angle := b.forward.signed_angle_to(toward,b.up)
			b.forward = b.forward.rotated(b.up,clampf(angle,-turn*dt,turn*dt))
	# Khi một cụm bị loại có thể vừa nạp xong, tra lại tất cả các mốc.
	# Các cụm trong mặt nạ cũng có thể đã khai hỏa từ lúc lập lô.
	var threshold := weapon_time+.00001
	var ready := -1
	if threshold<plan.z:
		if air<0:
			ready = int(plan.x)
		elif ground<0:
			ready = int(plan.y)
		else:
			ready = int(plan.x)|int(plan.y)
		ready |= _bursts
		if not ready:
			return
	# Bỏ qua cụm đang nạp trước khi đọc đối tượng Battery. Loạt đang bắn
	# vẫn kiểm tra tầm và mục tiêu trong từng bước, kể cả lúc chưa đến viên kế.
	for index in banks.size():
		if ready==0:
			break
		var selected := ready&1
		ready >>= 1
		if not selected:
			continue
		var bit := 1<<index
		var bursting := (_bursts&bit)!=0
		var schedule_index := _clock+index+1
		if not bursting and _schedule[schedule_index]>threshold:
			continue
		var w := banks[index]
		var id: int
		if bursting:
			w.due -= dt
			w.burst_tick = _targets[0]
			id = w.target
		else:
			id = _targets[w.selector]
		if id<0:
			continue
		if measured_id!=id:
			measured_id = id
			victim = sim.bodies.get(id)
			if b.can_target(victim):
				distance = R.dist(b.up,victim.up)
			else:
				distance = INF
		if distance>w.reach*(1.4 if radar else 1.):
			w.pending = 0
			_bursts &= ~bit
			continue
		if w.pending==0:
			_schedule[schedule_index] = weapon_time+w.period
			w.pending = w.count
			w.target = id
			w.due = 0.
			if w.count>1:
				w.cursor = 0
		if w.due>.00001:
			continue
		var domain: String = victim.channel()
		while w.pending>0 and w.due<=.00001:
			port = w.ports[w.cursor%w.ports.size()]
			rocket = w.splash>0.
			var span := maxf(.08,distance/w.speed)
			var damage := w.power*(1.1 if b.tactical_buff else 1.)*(1.2 if b.rally>sim.time else 1.)
			if b.kind==R.HEAVY_FIGHTER and victim.structure and port.begins_with("HeavyBomb"):
				damage *= 1.6
			var missile := "Missile" in port or w.clip in ["fire_rockets","fire_mid_pods"] or w.domain==VLS or port=="AAMuzzleMid"
			sim.projectile(b,victim,damage,span,not rocket,w.splash,w.pierce,missile)
			# Mỗi cụm có đồng hồ riêng, kể cả khi nhiều cụm bắn cùng một tick.
			shot_time = sim.time
			w.fired_at = shot_time
			w.fired_clip = w.clip
			if b.kind==R.SUB:
				w.fired_clip = "fire_submerged" if dive else ("fire_sea" if w.domain==SEA else "fire_"+domain)
			elif b.kind==R.CRUISER:
				w.fired_clip = "fire_"+domain
			elif b.kind==R.FIGHTER and w.clip=="fire_bombs":
				bomb_time = shot_time
			if b.shot_visible or b.lock_until>sim.time:
				sim.fired.emit(b.id,domain,id,span)
			if sim.combat_log:
				print("BATTERY ",b.id," ",port," -> ",id," t=",snappedf(sim.time,.01))
			w.cursor += 1
			w.pending -= 1
			w.due += w.gap
		if w.pending>0:
			_bursts |= bit
		else:
			_bursts &= ~bit

func interrupt() -> void:
	_bursts = 0
	for w in banks:
		w.pending = 0

func set_radar(b,now: float,on: bool) -> void:
	radar = on
	toggle_time = now
	for gun in b.guns.values():
		gun[0] = 36.*(1.4 if radar else 1.)
	b.stamp.clear()

func launch(sim,b,index: int,target: Vector3) -> String:
	if index<0 or index>=4 or not slots[index] or slot>=0 or reload_slot>=0 or b.stunned>sim.time:
		return "Hầm chưa sẵn sàng phóng."
	var issue := R.missile_target_error(b.up,target)
	if not issue.is_empty():
		return issue
	fabricating = false
	slot = index
	slots[slot] = false
	launch_time = sim.time
	launched = false
	dest = target.normalized()
	sim.launched.emit(b.id)
	if sim.is_player(b.team):
		sim.message.emit("Tuần dương đã phóng tên lửa • %d giây tới mục tiêu." % R.MISSILE_FLIGHT)
	return ""

func next_build_time() -> float:
	# Chốt thời gian khi thanh toán. Phóng hoặc chuyển đạn giữa chừng không đổi giá hay thời hạn.
	if production_duration>0.:
		return production_duration
	var stock := slots.count(true)+reserve
	var discount_steps := clampi(stock-3,0,4)
	return R.MISSILE_SECONDS*(10-discount_steps)/10.

func magazine(sim,b,dt: float) -> void:
	fabricating = false
	if slot>=0:
		if not launched and sim.time-launch_time>=1.4:
			# Tàu có thể di chuyển trong lúc mở hầm. Hủy và trả đạn trước khi rời tàu.
			var issue := R.missile_target_error(b.up,dest)
			if not issue.is_empty():
				slots[slot] = true
				slot = -1
				if sim.is_player(b.team):
					sim.message.emit("Hủy phóng, đã trả đạn. "+issue)
				return
			launched = true
			var offset := Vector3(-.64 if slot%2==0 else .64,8.42-Pad.WARHEAD_OFFSET,4.62 if slot<2 else 3.48)
			var start: Vector3 = b.up*S.R+S.frame(b.up,b.forward)*offset
			var flight := Pad.build_flight(sim,b.team,b.id,b.up,b.forward,start,dest,launch_time)
			sim.icbms.append(flight)
			sim.icbm_spawned.emit(flight)
		if sim.time-launch_time>=2.:
			slot = -1
		return
	if reload_slot>=0:
		if sim.time-reload_time>=RELOAD_TIME:
			slots[reload_slot] = true
			reserve -= 1
			reload_slot = -1
		return
	var empty := slots.find(false)
	if empty>=0 and reserve>0:
		reload_slot = empty
		reload_time = sim.time
		return
	if production_duration>0.:
		production += dt
		fabricating = dt>0. and production<production_duration-1.e-6
		if production<production_duration-1.e-6:
			return
		production = 0.
		production_duration = 0.
		if empty>=0:
			slots[empty] = true
		else:
			reserve += 1
	# Có thể trả tiền cho quả tiếp ngay khi giao đạn. Tính tiến độ từ bước sau.
	if reserve<4 and R.pay_missile(sim.sides[b.team]):
		production_duration = next_build_time()
