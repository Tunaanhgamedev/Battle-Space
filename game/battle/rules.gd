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
const SILO = 15
const MISSILEWORKS = 16
const AIRBASE = 17
const MORTAR = 18
const ARTILLERY = 19
const FLAK = 20
const BATTERY = 21
const DEPOT = 22
const SHIELD = 23
const REPAIR = 24
const TRUCK = 25
const TANK = 26
const HEAVYJET = 27
const INTERCEPTOR = 28
const ROCKETJET = 29
const GUNSHIP = 30
const CRUISER = 31
const FERRY = 32
const CARRIER = 33
const SUB = 34
const VANGUARD = Roster.VANGUARD
const INFANTRY = [VANGUARD]
const MELEE_REACH = Roster.MELEE_REACH
const MELEE_ENGAGE := 32.
const RECON = 35
const RECON_VISION = 68.
const DEFAULT_VISION = 42.
const ASSETS = ["silo","missileworks","airbase","mortar","artillery","flak","battery","depot","shield","repair","truck","tank","heavyjet","interceptor","rocketjet","gunship","cruiser","ferry","carrier","sub","achilles","anubis","hades","poseidon","vigilante","thor","wukong","zeus"]
const BUILTIN_SKILLS = {
	"Achilles": preload("res://assets/titans/achilles/skill.gd"),
	"Anubis": preload("res://assets/titans/anubis/skill.gd"),
	"Hades": preload("res://assets/titans/hades/skill.gd"),
	"Poseidon": preload("res://assets/titans/poseidon/skill.gd"),
	"Vigilante": preload("res://assets/titans/vigilante/skill.gd"),
	"Thor": preload("res://assets/titans/thor/skill.gd"),
	"Wukong": preload("res://assets/titans/wukong/skill.gd"),
	"Zeus": preload("res://assets/titans/zeus/skill.gd"),
	"Titan gốc": preload("res://assets/titans/classic/skill.gd"),
}
const TITAN_ROOT := "res://assets/titans/"
static var TITAN_SKILLS := BUILTIN_SKILLS.duplicate()
static var TITANS := BUILTIN_SKILLS.keys()
static var titan_folders := {}

static func _static_init() -> void:
	for name: String in TITANS:
		var folder := "classic" if name == "Titan gốc" else name.to_lower()
		titan_folders[name] = TITAN_ROOT + folder + "/"
	# ResourceLoader also lists remapped scripts inside exported packs.
	var entries := ResourceLoader.list_directory(TITAN_ROOT)
	entries.sort()
	var known := {}
	for name: String in TITANS:
		known[name.to_lower()] = true
	for entry in entries:
		if not entry.ends_with("/") or entry.begins_with("_") or entry.begins_with("."):
			continue
		var folder := entry.trim_suffix("/")
		var key := folder.to_lower()
		if key in ["classic","titan_template"] or known.has(key):
			continue
		var path := TITAN_ROOT + entry + "skill.gd"
		if not ResourceLoader.exists(path):
			continue
		var script := load(path) as GDScript
		if not script or not script.can_instantiate() or script.get_base_script() != Skill:
			push_warning("Kỹ năng Titan không hợp lệ: " + path)
			continue
		var title := folder.left(1).to_upper() + folder.substr(1)
		known[key] = true
		TITANS.append(title)
		TITAN_SKILLS[title] = script
		titan_folders[title] = TITAN_ROOT + entry

const Skill = preload("res://battle/skills/skill.gd")
const CLASSIC = 8
const HQ = ["hq_achilles","hq_anubis","hq_hades","hq_poseidon","hq_vigilante","hq_thor","hq_wukong","commander","classic"]
const SERVICE_RANGE = 38.
const SHIELD_RANGE = 40.
const ROLES = ["Phóng từ kho chung","Chế tạo đạn chiến lược","Sản xuất máy bay","Đạn nổ lan 9 m","Chống thiết giáp","Chặn máy bay","+100 sức chứa điện","+100 sức chứa kim loại","Giảm sát thương không kích","Sửa chữa và hỗ trợ xây","Chở 6 lính","Giáp nặng","Đa nhiệm","Đánh chặn","Phóng tên lửa","Pháo bay","Phóng tên lửa","Chở 10 lính","Xưởng bay nổi","Ngư lôi"]
const BUILD = [MINE,POWER,FACTORY,DOCK,AIRBASE,BATTERY,DEPOT,REPAIR,ARTILLERY,FLAK,MORTAR,SHIELD,MISSILEWORKS,SILO]
const LAUNCHERS = [SILO,ROCKETJET,CRUISER]
const LAND_LINE = [VANGUARD,1,2,3,4,DRONE,RECON,TRUCK,TANK]
const AIR_LINE = [4,HEAVYJET,INTERCEPTOR,ROCKETJET,GUNSHIP]
const PLANTS = [FACTORY,DOCK,AIRBASE,CARRIER]
const NAVAL_LINE = [BARRACUDA,MANTA,LEVIATHAN,KRAKEN,CRUISER,FERRY,CARRIER,SUB]
# [giây, kim loại, điện] để lên cấp 2, 3, 4, 5. Tài nguyên mỗi cấp x1.5 cấp trước.
const LEVEL_COSTS = [[80.,200.,200.],[120.,300.,300.],[200.,450.,450.],[320.,675.,675.]]
const STRIKE_RANGE = Sphere.R*TAU/3.
const STRIKE_METERS := roundi(STRIKE_RANGE)
const STRIKE_TEXT := "%d.%03d m" % [floori(STRIKE_METERS/1000.0), STRIKE_METERS%1000]
const STRIKE_MIN = 100.
const BLAST = 50.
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
const NAMES = ["Vanguard","Skyguard","Earthbreaker","Gemini","Falcon","Commander","Mỏ kim loại","Máy phát điện","Nhà máy","Drone","Xưởng tàu","Barracuda","Manta","Leviathan","Kraken","Bệ tên lửa", "Xưởng tên lửa", "Xưởng bay", "Pháo cối", "Pháo đất", "Phòng không", "Kho điện", "Kho quặng", "Trạm chắn", "Trạm sửa", "Xe chở quân", "Tăng nặng", "Chiến cơ nặng", "Siêu thanh", "Máy bay TL", "Tàu bay", "Tuần dương TL", "Tàu vận tải", "Tàu sân bay", "Tàu ngầm", "Xe trinh sát"]
# The price in metal is reserved when the order is placed. Power is drawn while working.
const PRICE = [70,80,145,125,100,0,70,75,155,60,180,85,95,175,150,220, 240, 200, 165, 120, 130, 85, 85, 180, 165, 120, 190, 180, 110, 170, 245, 290, 160, 380, 190, 95]
const SECONDS = [8,9,15,13,11,0,6,6,10,8,12,9,10,17,14,16, 18, 14, 11, 9, 9, 7, 7, 12, 12, 10, 15, 13, 9, 12, 19, 18, 13, 24, 15, 9]
const DRAIN = [10,11,17,15,15,0,8,9,13,9,14,11,12,19,16,14, 15, 14, 10, 9, 9, 6, 6, 12, 11, 11, 16, 16, 12, 15, 21, 20, 13, 25, 16, 11]
const COMMANDER_BASE_HP := 15000
const COMMANDER_HP_PER_LEVEL := 1700
const TITAN_HP := 25000
const HEALTH = [430,270,275,350,195,COMMANDER_BASE_HP,650,720,1350,180,1450,340,305,460,405,980, 1350, 1350, 720, 800, 680, 680, 680, 850, 800, 480, 950, 450, 190, 270, 690, 820, 790, 1550, 510, 360]
const RADIUS = [1.5,1.5,2.02,1.72,2.05,3.5,2.2,2.15,3.55,1.28,4.35,1.88,2.02,2.65,2.38,3, 3.6, 4, 2.4, 2, 2, 2, 2, 2.7, 2.4, 2, 2.2, 2, 1.6, 1.8, 2.6, 3.2, 3, 4.4, 2.1, 1.75]
const HEIGHT = [1.65,1.32,1.42,1.15,4.65,3.0,1.4,2.0,1.85,5.2,1.75,1.05,1.4,1.15,1.3,4, 4, 4, 3, 2, 2, 3, 2, 3, 3, 2, 2, 6, 6, 6, 6, 3, 3, 4, 1, 1.75]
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
	return local_at(HOMES[team],HOMES[1-team],offset)

# Toạ độ (ngang, lùi) quanh một căn cứ, quay mặt về phía căn cứ đối phương.
static func local_at(origin: Vector3,toward: Vector3,offset: Vector2) -> Vector3:
	var forward := Sphere.tangent(origin,toward)
	return Sphere.point_on_sphere(origin,forward.cross(origin)*offset.x-forward*offset.y)

static func dist(a: Vector3,b: Vector3) -> float:
	return a.angle_to(b)*Sphere.R

static func building(kind: int) -> bool:
	return kind in BUILD

static func layer(kind: int) -> int:
	if kind in AIR_LINE or kind==DRONE:
		return AIR
	return WATER if kind in NAVAL_LINE else LAND

static func line(kind: int) -> Array:
	if kind==DOCK:
		return [BARRACUDA,MANTA,LEVIATHAN,KRAKEN,DRONE,CRUISER,FERRY,CARRIER,SUB]
	if kind in [AIRBASE,CARRIER]:
		return AIR_LINE
	return LAND_LINE

const EXTRA_GUNS = {
	MORTAR:{"ground":[66.,2.7,120,32.]}, ARTILLERY:{"ground":[46.,1.2,85,55.]},
	FLAK:{"air":[48.,.55,59,72.]}, TANK:{"ground":[37.,1.6,123,42.]},
	RECON:{"ground":[35.,.20,19.,115.]},
	HEAVYJET:{"ground":[29.,.85,55,55.],"air":[31.,.8,47,55.]},
	INTERCEPTOR:{"air":[33.,.5,38,80.]}, GUNSHIP:{"ground":[39.,1.1,89,46.]},
	CRUISER:{"ground":[34.,1.,46,42.]}, CARRIER:{"air":[29.,.8,46,42.]},
	SUB:{"ground":[38.,1.6,118,36.]}
}
static func spec(kind: int) -> Dictionary:
	if kind==RECON:
		return {"id":"recon","role":"Trinh sát liên thanh","speed":16.5,"vision":RECON_VISION,"weapons":EXTRA_GUNS[RECON]}
	if kind>=TRUCK:
		return {"id":ASSETS[kind-15],"role":ROLES[kind-15],"speed":[12.,6.,19.,29.,22.,14.,9.,10.,7.,12.][kind-TRUCK],"weapons":EXTRA_GUNS.get(kind,{})}
	return VEHICLES[kind-BARRACUDA] if kind in NAVAL_LINE else Roster.UNITS[kind]

static func vision_range(kind: int) -> float:
	if kind==RECON:
		return RECON_VISION
	var r := DEFAULT_VISION
	if not building(kind) and kind!=DRONE:
		var guns: Dictionary = EXTRA_GUNS.get(kind,{}) if kind>=SILO else (DEFENSE if kind==COMMANDER else spec(kind).weapons)
		for g in guns.values():
			r = maxf(r,float(g[0])+5.)
	return r

const TITAN_BASE_SPEED = 7.0
const TITAN_PACE = 0.67

static func speed(kind: int) -> float:
	if kind==COMMANDER:
		return TITAN_BASE_SPEED*TITAN_PACE
	if kind==DRONE:
		return 24.
	return spec(kind).speed*(1.48 if kind<COMMANDER else 1.)

static func commander_hp(level: int,titan: bool) -> float:
	return TITAN_HP if titan else COMMANDER_BASE_HP+(level-1)*COMMANDER_HP_PER_LEVEL

static func weapon_set(kind: int,level:=1,titan:=false) -> Dictionary:
	if kind>=SILO:
		return EXTRA_GUNS.get(kind,{}).duplicate(true)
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


static func new_skill(variant: int) -> Skill:
	var skill: Skill = TITAN_SKILLS[TITANS[variant]].new()
	if variant == CLASSIC:
		skill.reach = STRIKE_RANGE
		skill.minimum = STRIKE_MIN
		skill.radius = BLAST
	return skill
