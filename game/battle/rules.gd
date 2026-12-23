extends RefCounted

const Sphere = preload("res://scripts/simulation.gd")
const Roster = preload("res://scripts/roster.gd")
const COMMANDER = 5
const MINE = 6
const POWER = 7
const FACTORY = 8
const DRONE = 9
const DOCK = 10
const BARRACUDA = 11
const MANTA = 12
const LEVIATHAN = 13
const KRAKEN = 14
const LAND = 0
const WATER = 1
const AIR = 2
const LIMIT = 500
const Maps = preload("res://battle/planets.gd")
const PLANETS = Maps.NAMES
const WATER_PCT = Maps.WATER_PCT
const BIOMES = Maps.BIOMES
const LAND_LINE = [0,1,2,3,4,DRONE]
const NAVAL_LINE = [BARRACUDA,MANTA,LEVIATHAN,KRAKEN]
# [giây, kim loại, điện] để lên cấp 2, 3, 4, 5. Tài nguyên mỗi cấp x1.5 cấp trước.
const LEVEL_COSTS = [[120.,200.,200.],[180.,300.,300.],[300.,450.,450.],[480.,675.,675.]]
const STRIKE_RANGE = Sphere.R*TAU/3.
const STRIKE_METERS := roundi(STRIKE_RANGE)
const STRIKE_TEXT := "%d.%03d m" % [floori(STRIKE_METERS/1000.0), STRIKE_METERS%1000]
const STRIKE_MIN = 100.
const BLAST = 40.
const VEHICLES = [
	{"id":"barracuda","role":"Tuần tra","speed":14.,"width":1.85,"alt":0.,"weapons":{"ground":[29.,.5,33,40.]}},
	{"id":"manta","role":"Phòng không","speed":11.,"width":2.1,"alt":0.,"weapons":{"air":[37.,.8,54,40.]}},
	{"id":"leviathan","role":"Pháo hạm","speed":7.9,"width":2.8,"alt":0.,"weapons":{"ground":[57.,1.5,119,35.]}},
	{"id":"kraken","role":"Đa năng","speed":10.,"width":2.35,"alt":0.,"weapons":{"ground":[31.,.7,49,35.],"air":[30.,1.0,54,32.]}}
]
const QUEUE = 8
const SNAP = 4.3
const RED = 1
const BLUE = 0
const NAMES = ["Vanguard","Skyguard","Earthbreaker","Gemini","Falcon","Commander","Mỏ kim loại","Máy phát điện","Nhà máy","Drone","Xưởng tàu","Barracuda","Manta","Leviathan","Kraken"]
# The price in metal is reserved when the order is placed. Power is drawn while working.
const PRICE = [70,80,145,125,100,0,70,75,155,60,180,85,95,175,150]
const SECONDS = [8,9,15,13,11,0,6,6,10,8,12,9,10,17,14]
const DRAIN = [10,11,17,15,15,0,8,9,13,9,14,11,12,19,16]
const HEALTH = [310,270,275,350,195,7000,650,720,1350,180,1450,340,305,460,405]
const RADIUS = [1.5,1.5,2.02,1.72,2.05,3.5,2.2,2.15,3.55,1.28,4.35,1.88,2.02,2.65,2.38]
const HEIGHT = [1.65,1.32,1.42,1.15,4.65,3.0,1.4,2.0,1.85,5.2,1.75,1.05,1.4,1.15,1.3]
const COLORS = ["2382ff","ef493d"]
const METAL_BASE = 1.6
const METAL_PER_LEVEL = 1.0
const TRAINING_REDUCTION = 2
const METAL_MINE = 4.6
const POWER_BASE = 3.0
const POWER_PER_LEVEL = 2.0
const POWER_PLANT = 13.0
const DEFENSE = {"ground":[35.0, .8, 90, 45.0], "air":[45.0, 1.0, 70, 35.0]}
const LEVELS = ["Dễ","Vừa","Khó"]
const AI_INCOME = [.82,1.0,1.16]
const FIRST_WAVE = [136.,100.,74.]
const INTERVAL = [118.,88.,67.]
const HOMES = Maps.HOMES
const ORES = Maps.STARTER_ORE
const DEPOSITS = Maps.INLAND+Maps.COAST+Maps.OFFSHORE
const SPACING = Maps.SPACING
const MARCH = 1
const TRAVEL = 2
const FOCUS = 3
const HOLD = 0

static func local(team: int,offset: Vector2) -> Vector3:
	var origin: Vector3 = HOMES[team]
	var forward := Sphere.tangent(origin,HOMES[1-team])
	return Sphere.point_on_sphere(origin,forward.cross(origin)*offset.x-forward*offset.y)

static func dist(a: Vector3,b: Vector3) -> float:
	return a.angle_to(b)*Sphere.R

static func building(kind: int) -> bool:
	return kind in [MINE,POWER,FACTORY,DOCK]

static func layer(kind: int) -> int:
	if kind==4 or kind==DRONE:
		return AIR
	return WATER if kind in NAVAL_LINE else LAND

static func spec(kind: int) -> Dictionary:
	return VEHICLES[kind-BARRACUDA] if kind in NAVAL_LINE else Roster.UNITS[kind]

static func speed(kind: int) -> float:
	if kind==COMMANDER:
		return 7
	if kind==DRONE:
		return 24.
	return spec(kind).speed*(1.48 if kind<COMMANDER else 1.)

static func weapon_set(kind: int,level:=1,titan:=false) -> Dictionary:
	if kind==COMMANDER:
		var guns := DEFENSE.duplicate(true)
		for gun in guns.values():
			if level>=4:
				gun[0] *= 1.50
			if titan:
				gun[0] *= 0.75
				gun[2] *= 1.5
		return guns
	return {} if building(kind) or kind==DRONE else spec(kind).weapons
