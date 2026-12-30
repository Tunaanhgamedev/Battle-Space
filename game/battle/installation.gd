extends RefCounted
## Đồng hồ mô phỏng độc lập với LOD và camera.
const R = preload("res://battle/rules.gd")
const TYPES = {R.MINE:"mineral_extractor",R.POWER:"power_plant",
	R.MORTAR:"heavy_mortar",R.ARTILLERY:"ground_artillery",R.FLAK:"anti_air",
	R.BATTERY:"energy_storage",R.DEPOT:"mineral_storage",R.SHIELD:"shield_station",R.REPAIR:"repair_station"}
const DEAD_ZONE := 8.
const DIAGONALS := [["TL","BR"],["TR","BL"]]
enum { DOWN, OPENING, UP, CLOSING, CHARGE, READY, WARN, ACTIVE, OFF }
var phase := DOWN
var since := 0.
var event := -100.
var action := ""
var focus := -1
var last_contact := -100.
var missile := false
var index := 0
var rounds := 0
var deadline := 0.
var next := 0.
var ports := []
var charge := 0.
var powered := false
var impact := -100.
var contact := Vector3.ZERO
var overflow := false
var receiving := false
var previous := -1.

static func path(kind: int,lod: int) -> String:
	var slug: String = TYPES[kind]
	return "res://assets/robots/%s/%s_lod%d.glb" % [slug,slug,lod]

func enter(value: int,now: float) -> void:
	phase = value
	since = now

func play(key: String,now: float) -> void:
	event = now
	action = key

func tick(sim,b,dt: float) -> void:
	var now: float = sim.time
	var base = sim.sides[b.team]
	if b.kind==R.DEPOT:
		var ratio: float = base.metal/maxf(1.,base.metal_cap)
		overflow = ratio>=.995 or (overflow and ratio>=.98)
		receiving = base.metal>previous and previous>=0.
		previous = base.metal
	elif b.kind==R.REPAIR:
		if b.service_active and base.power>0. and sim._can_service(b,sim.bodies.get(b.service_target)):
			if phase in [DOWN,CLOSING]:
				enter(OPENING,now)
			elif phase==OPENING and now-since>=1.5-1.e-6:
				enter(UP,now)
		elif phase in [OPENING,UP]:
			enter(CLOSING,now)
		elif phase==CLOSING and now-since>=1.5:
			enter(DOWN,now)
	elif b.kind==R.SHIELD:
		powered = false
		match phase:
			DOWN,CHARGE:
				phase = CHARGE
				var draw := minf(minf(dt*20.,base.power),(1.-charge)*300.)
				powered = draw>0.
				base.power -= draw
				charge += draw/300.
				if charge>=1.-1.e-7:
					charge = 1.
					enter(READY,now)
			WARN:
				if now-since>=.5-1.e-6:
					enter(ACTIVE,now)
			ACTIVE:
				charge = maxf(0.,1.-(now-since)/20.)
				if charge<1.e-7:
					charge = 0.
					enter(OFF,now)
			OFF:
				if now-since>=1.5-1.e-6:
					enter(CHARGE,now)

# Quét cả đoạn đường trong tick để đạn nhanh không xuyên qua vòm.
func intercept(b,from: Vector3,to: Vector3,now: float) -> bool:
	if phase!=READY and phase!=ACTIVE:
		return false
	var center: Vector3 = b.up*(R.Sphere.R+b.altitude+1.38)
	var offset := from-center
	var delta := to-from
	var radius := R.SHIELD_RANGE+(6. if phase==READY else 0.)
	var a := maxf(.000001,delta.length_squared())
	var q := offset.dot(delta)
	var c := offset.length_squared()-radius*radius
	var disc := q*q-a*c
	if disc<0. or (c>0. and (q>=0. or -q-sqrt(disc)>a)):
		return false
	if phase==READY:
		enter(WARN,now)
		return false
	impact = now
	contact = center+(offset+delta*maxf(0.,(-q-sqrt(disc))/a)).normalized()*radius
	return true

# Xấp xỉ RadarOrigin độc lập với camera. Hai tầng nâng 1,32 + 0,24 m.
func detects(b,plane,now: float) -> bool:
	var rise := clampf((now-since)/1.5,0.,1.)
	var lift := 1. if phase==UP else (rise if phase==OPENING else (1.-rise if phase==CLOSING else 0.))
	var origin: Vector3 = b.up*(R.Sphere.R+b.altitude+3.8+1.56*lift)
	return origin.distance_squared_to(plane.center())<=pow(b.guns.air[0]+2.,2.)

func anti_air(sim,b,dt: float) -> void:
	var now: float = sim.time
	var enemy = sim.bodies.get(b.locks.get("air",-1))
	var gun: Array = b.guns.air
	var valid: bool = b.can_target(enemy) and enemy.layer==R.AIR and R.dist(b.up,enemy.up)<=gun[0]
	if valid:
		focus = enemy.id
		last_contact = now
		if phase==DOWN:
			enter(OPENING,now)
	if phase==CLOSING:
		if now-since>=1.5-1.e-6:
			enter(DOWN,now)
		return
	if phase==OPENING and now-since>=1.5-1.e-6:
		enter(UP,now)
	if phase!=UP:
		return
	if not valid:
		if rounds>0:
			play("reload_missiles" if missile else "reload_plasma",now)
			deadline = maxf(deadline,now+(2.8 if missile else 2.5))
			rounds = 0
		if now-last_contact>=2.5 and now>=deadline:
			enter(CLOSING,now)
		return
	if rounds==0:
		if now<deadline-1.e-6:
			return
		# Bắt đầu bằng plasma trong khi giá tên lửa đang nạp.
		missile = not missile if deadline>0. else false
		rounds = 10 if missile else 6
		index = 0
		deadline = now+(2.5 if missile else 2.8)
		next = 0.
	if now>=deadline-1.e-6:
		rounds = 0
		return
	next -= dt
	if next>1.e-6:
		return
	ports = ["MissileMuzzle"+("L" if index%2==0 or index==9 else "R")] if missile else ["PlasmaMuzzle"+DIAGONALS[index%2][0],"PlasmaMuzzle"+DIAGONALS[index%2][1]]
	play("fire_missiles_reload_plasma" if missile else "fire_plasma_reload_missiles",now)
	var span := maxf(.08,R.dist(b.up,enemy.up)/(72. if missile else 140.))
	for port in ports:
		sim.projectile(b,enemy,float(gun[2])*(.5 if missile else .42)*(1.1 if b.tactical_buff else 1.),span,not missile)
	sim.fired.emit(b.id,"air",enemy.id,span)
	next += .23 if missile else .44
	index += 1
	rounds -= 1
