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

func _target(sim: State,b: State.Body,channel: String) -> State.Body:
	var enemy: State.Body = sim.bodies.get(b.locks[channel])
	if not b.can_target(enemy) or enemy.channel()!=channel or b.up.angle_to(enemy.up)*R.Sphere.R>b.guns[channel][0]:
		return null
	return enemy

func _shoot(sim: State,b: State.Body,target: State.Body,gun: Array,muzzle: String,animation: String,damage: float,missile:=false) -> void:
	var span := maxf(.05,b.up.angle_to(target.up)*R.Sphere.R/float(gun[3]))
	var power := damage*(1.1 if b.tactical_buff else 1.)*(1.2 if b.rally>sim.time else 1.)
	sim.projectile(b,target,power,span,not missile and damage<=30.)
	if sim.combat_log:
		var key := "%s %s %s %s" % [R.spec(kind).id,muzzle,animation,target.channel()]
		if not sim.logged_weapons.has(key):
			sim.logged_weapons[key] = 0
		if sim.logged_weapons[key]<3:
			print("SHOT t=%.2f id=%d %s target=%d kind=%d distance=%.2f dmg=%.1f aura=%s" % [
				sim.time,b.id,key,target.id,target.kind,R.dist(b.up,target.up),power,b.tactical_buff])
			sim.logged_weapons[key] += 1
	port = muzzle
	actions["coax" if muzzle=="CoaxMuzzle" else animation] = sim.time
	if b.shot_visible or b.lock_until>sim.time:
		sim.fired.emit(b.id,target.channel(),target.id,span)

func _pair(sim: State,b: State.Body,target: State.Body,gun: Array,ports: Array,animation: String,missile:=false) -> void:
	for muzzle in ports:
		_shoot(sim,b,target,gun,muzzle,animation,gun[2],missile)

func fire(sim: State,b: State.Body,dt: float) -> void:
	# Giữ phần lẻ của tick khi bắn liên tục để +15% tác dụng cả với súng 0,2 s.
	# Không tích lũy lượt bắn trong thời gian mất mục tiêu.
	primary = primary-dt if primary>.00001 else 0.
	rockets = rockets-dt if rockets>.00001 else 0.
	coax = coax-dt if coax>.00001 else 0.
	if b.locks.is_empty() and remaining==0:
		aim = b.spotted
		return
	interval -= dt
	if remaining>0:
		var locked: State.Body = sim.bodies.get(burst_target)
		if (b.focus>=0 and b.focus!=burst_target) or not b.can_target(locked) or R.dist(b.up,locked.up)>b.guns[locked.channel()][0]:
			remaining = 0
			burst_target = -1
		else:
			aim = burst_target
			if interval<=.00001:
				var gun: Array = b.guns[locked.channel()]
				_shoot(sim,b,locked,gun,"GroundMuzzle","fire_"+locked.channel(),gun[2])
				remaining -= 1
				interval += .1
				if remaining==0:
					burst_target = -1
			return
	# Khi đang nạp, tháp chỉ cần ID để ngắm. Vẫn kiểm tra lại tầm và
	# loại mục tiêu ngay trong bước khai hỏa, kể cả giữa loạt đạn.
	var multi := kind==R.GUNNER or kind==R.RECON_WALKER or kind==R.HEXAPOD
	if primary>.00001 and (not multi or (rockets>.00001 and (kind!=R.HEXAPOD or coax>.00001))):
		aim = b.locks.get("ground",b.spotted)
		if b.locks.has("air") and (aim<0 or b.focus==b.locks.air):
			aim = b.locks.air
		return
	var ground := _target(sim,b,"ground") if b.locks.has("ground") else null
	var air := _target(sim,b,"air") if b.locks.has("air") else null
	var enemy := air if air and (not ground or b.focus==air.id) else ground
	aim = enemy.id if enemy else b.spotted
	if not enemy:
		return
	var channel: String = enemy.channel()
	var weapon: Array = b.guns[channel]
	match kind:
		R.SIEGE_WALKER:
			if primary<=.00001:
				var salvo := rockets<=.00001
				var action := "fire_"+channel if salvo else "fire_plasma"
				_pair(sim,b,enemy,weapon,PLASMA,action)
				if salvo:
					_pair(sim,b,enemy,SIEGE_ROCKET,MISSILES,action,true)
					rockets += 3.6
				primary += weapon[1]
		R.GUNNER,R.RECON_WALKER,R.HEXAPOD:
			var missiles = air
			if ground and (not air or b.focus==ground.id):
				if kind!=R.GUNNER or ground.structure or ground.titan or ground.kind in [R.TANK,R.SIEGE,R.SIEGE_WALKER,R.HEXAPOD,R.BURROWER,R.COMMANDER]:
					missiles = ground
			var salvo: bool = missiles!=null and rockets<=.00001 and (missiles!=ground or kind!=R.RECON_WALKER or primary<=.00001)
			if ground and primary<=.00001:
				var gun: Array = b.guns.ground
				if kind==R.RECON_WALKER:
					_pair(sim,b,ground,gun,RIFLES,"fire_ground" if salvo and missiles==ground else "fire_rifles")
				elif kind==R.GUNNER:
					_pair(sim,b,ground,gun,GUNNER_PORTS,"fire_ground")
				else:
					_shoot(sim,b,ground,gun,"GroundMuzzle","fire_ground",gun[2])
				primary += gun[1]
			if ground and kind==R.HEXAPOD and coax<=.00001:
				_shoot(sim,b,ground,COAX_GUN,"CoaxMuzzle","fire_ground",12.)
				coax += .25
			if salvo:
				_pair(sim,b,missiles,b.guns.air,ROCKETS,"fire_ground" if kind==R.RECON_WALKER and missiles==ground else "fire_air",true)
				rockets += b.guns.air[1]
		_:
			if primary>.00001:
				return
			primary += weapon[1]
			if kind==R.HOVERTANK:
				_pair(sim,b,enemy,weapon,RIFLES,"fire_ground")
				return
			_shoot(sim,b,enemy,weapon,"GroundMuzzle","fire_"+channel,weapon[2])
			if kind in [R.ASSAULT,R.TACTICAL]:
				burst_target = enemy.id
				remaining = 2
				interval = .1
