extends RefCounted
## Một đồng hồ cho mỗi cụm súng vật lý, không nhân đôi khi có cả hai loại mục tiêu.
const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
const GUNNER_PORTS := ["GroundMuzzleT","GroundMuzzleB"]
const SIEGE_ROCKET := [49.,3.6,69.,57.]
const COAX_GUN := [52.,.25,12.,110.]
const RIFLES := ["GroundMuzzleL","GroundMuzzleR"]
const ROCKETS := ["AirMuzzleL","AirMuzzleR"]
const PLASMA := ["PlasmaMuzzleL","PlasmaMuzzleR"]
const MISSILES := ["MissileMuzzleL","MissileMuzzleR"]
var kind: int
var multi := false
var primary := 0.
var rockets := 0.
var coax := 0.
var burst_target := -1
var remaining := 0
var interval := 0.
var port := ""
var aim := -1
var stride := 0.
var step := 0.
var previous := Vector3.ZERO
var actions := {}
var kneel := 0.
var deploying := false

func _init(unit: int) -> void:
	kind = unit
	multi = kind==R.GUNNER or kind==R.RECON_WALKER or kind==R.HEXAPOD

func interrupt() -> void:
	burst_target = -1
	remaining = 0
	aim = -1
	kneel = 0.
	step = 0.
	actions.clear()

func has_stance() -> bool:
	return kind in [R.SCOUT,R.GUNNER,R.SIEGE,R.SIEGE_WALKER,R.HEXAPOD]

func walk(sim: State,b: State.Body,from: Vector3,dt: float) -> void:
	previous = from
	step = 0. if from==b.up else R.dist(from,b.up)
	if step>dt*30.:
		step = 0.
	stride += step
	if kneel>0. or (b.mode==R.FOCUS and has_stance()):
		var focus: State.Body = sim.bodies.get(b.focus)
		deploying = b.mode==R.FOCUS and not b.walking() and b.can_target(focus) and R.dist(b.up,focus.up)<=b.guns[focus.channel()][0]
		kneel = move_toward(kneel,1. if deploying else 0.,dt/1.5)

# Chỉ dùng trong lượt bắn hiện tại. Hai nòng và tên lửa cùng đích dùng chung
# khoảng cách, kể cả khi bệ phòng không đang bắn xuống mặt đất.
func _distance(b: State.Body,enemy: State.Body,key: String) -> float:
	if not b.can_target(enemy,key):
		return -1.
	var metres := b.up.angle_to(enemy.up)*R.Sphere.R
	return metres if metres<=b.guns[key][0] else -1.

func _shoot(sim: State,b: State.Body,target: State.Body,gun: Array,metres: float,muzzle: String,animation: String,damage: float,missile:=false) -> void:
	var span := maxf(.05,metres/float(gun[3]))
	var power := damage*(1.1 if b.tactical_buff else 1.)*(1.2 if b.rally>sim.time else 1.)
	sim.projectile(b,target,power,span,not missile and damage<=30.,0.,false,missile)
	if sim.combat_log:
		var key := "%s %s %s %s" % [R.spec(kind).id,muzzle,animation,target.channel()]
		if not sim.logged_weapons.has(key):
			sim.logged_weapons[key] = 0
		if sim.logged_weapons[key]<3:
			print("SHOT t=%.2f id=%d %s target=%d kind=%d distance=%.2f dmg=%.1f aura=%s" % [
				sim.time,b.id,key,target.id,target.kind,metres,power,b.tactical_buff])
			sim.logged_weapons[key] += 1
	port = muzzle
	actions["coax" if muzzle=="CoaxMuzzle" else animation] = sim.time
	if b.shot_visible or b.lock_until>sim.time:
		sim.fired.emit(b.id,target.channel(),target.id,span)

func _pair(sim: State,b: State.Body,target: State.Body,gun: Array,metres: float,ports: Array,animation: String,missile:=false) -> void:
	for muzzle in ports:
		_shoot(sim,b,target,gun,metres,muzzle,animation,gun[2],missile)

func fire(sim: State,b: State.Body,dt: float,locks: Dictionary,focus: int,spotted: int) -> void:
	# Giữ phần lẻ của tick khi bắn liên tục để +15% tác dụng cả với súng 0,2 s.
	# Không tích lũy lượt bắn trong thời gian mất mục tiêu.
	primary = primary-dt if primary>.00001 else 0.
	if rockets!=0.:
		rockets = rockets-dt if rockets>.00001 else 0.
	if coax!=0.:
		coax = coax-dt if coax>.00001 else 0.
	if locks.is_empty() and remaining==0:
		aim = spotted
		return
	if remaining>0:
		interval -= dt
		var locked: State.Body = sim.bodies.get(burst_target)
		var key := locked.channel() if locked else ""
		var metres := _distance(b,locked,key) if locked and (focus<0 or focus==burst_target) else -1.
		if metres<0.:
			remaining = 0
			burst_target = -1
		else:
			aim = burst_target
			if interval<=.00001:
				var gun: Array = b.guns[key]
				_shoot(sim,b,locked,gun,metres,"GroundMuzzle","fire_"+key,gun[2])
				remaining -= 1
				interval += .1
				if remaining==0:
					burst_target = -1
			return
	# Khi đang nạp, tháp chỉ cần ID để ngắm. Vẫn kiểm tra lại tầm và
	# loại mục tiêu ngay trong bước khai hỏa, kể cả giữa loạt đạn.
	if primary>.00001 and (not multi or (rockets>.00001 and (kind!=R.HEXAPOD or coax>.00001))):
		aim = locks.get("ground",spotted)
		if locks.has("air") and (aim<0 or focus==locks.air):
			aim = locks.air
		return
	var ground: State.Body = sim.bodies.get(locks.ground) if locks.has("ground") else null
	var ground_m := _distance(b,ground,"ground") if ground else -1.
	if ground_m<0.:
		ground = null
	var air: State.Body
	var air_m := -1.
	# Súng đơn ưu tiên đích dưới đất trừ khi có lệnh tập trung trên không.
	if locks.has("air") and (multi or not ground or focus==locks.air):
		air = sim.bodies.get(locks.air)
		air_m = _distance(b,air,"air") if air else -1.
		if air_m<0.:
			air = null
	var enemy := air if air and (not ground or focus==air.id) else ground
	aim = enemy.id if enemy else spotted
	if not enemy:
		return
	if not multi:
		var channel := "air" if enemy==air else "ground"
		var distance := air_m if enemy==air else ground_m
		var weapon: Array = b.guns[channel]
		primary += weapon[1]
		match kind:
			R.SIEGE_WALKER:
				var with_missiles := rockets<=.00001
				var action := "fire_"+channel if with_missiles else "fire_plasma"
				_pair(sim,b,enemy,weapon,distance,PLASMA,action)
				if with_missiles:
					_pair(sim,b,enemy,SIEGE_ROCKET,distance,MISSILES,action,true)
					rockets += 3.6
			R.HOVERTANK:
				_pair(sim,b,enemy,weapon,distance,RIFLES,"fire_ground")
			_:
				_shoot(sim,b,enemy,weapon,distance,"GroundMuzzle","fire_"+channel,weapon[2])
				if kind==R.ASSAULT or kind==R.TACTICAL:
					burst_target = enemy.id
					remaining = 2
					interval = .1
		return
	# Các cụm súng độc lập chỉ phải tra thông số của vũ khí đến lượt bắn.
	var missiles := air
	if rockets<=.00001 and ground and (not air or focus==ground.id):
		if kind!=R.GUNNER or ground.structure or ground.titan or ground.kind in [R.TANK,R.SIEGE,R.SIEGE_WALKER,R.HEXAPOD,R.BURROWER,R.COMMANDER]:
			missiles = ground
	var salvo: bool = missiles!=null and rockets<=.00001 and (missiles!=ground or kind!=R.RECON_WALKER or primary<=.00001)
	if ground and primary<=.00001:
		var gun: Array = b.guns.ground
		if kind==R.RECON_WALKER:
			_pair(sim,b,ground,gun,ground_m,RIFLES,"fire_ground" if salvo and missiles==ground else "fire_rifles")
		elif kind==R.GUNNER:
			_pair(sim,b,ground,gun,ground_m,GUNNER_PORTS,"fire_ground")
		else:
			_shoot(sim,b,ground,gun,ground_m,"GroundMuzzle","fire_ground",gun[2])
		primary += gun[1]
	if ground and kind==R.HEXAPOD and coax<=.00001:
		_shoot(sim,b,ground,COAX_GUN,ground_m,"CoaxMuzzle","fire_ground",12.)
		coax += .25
	if salvo:
		_pair(sim,b,missiles,b.guns.air,air_m if missiles==air else ground_m,ROCKETS,"fire_ground" if kind==R.RECON_WALKER and missiles==ground else "fire_air",true)
		rockets += b.guns.air[1]
