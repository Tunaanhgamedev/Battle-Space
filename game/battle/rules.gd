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
# Chỉ thay đổi cách vẽ. HUD và mô hình phải chuyển sang ký hiệu cùng lúc.
static var lite := OS.has_feature("web") or OS.has_feature("mobile") or "--lite" in OS.get_cmdline_user_args()
static var crowd_limit := 80 if lite else 200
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
const BARRACKS := 36
const ROBOT_FACTORY := BARRACKS
const VEHICLE_FACTORY := FACTORY
const BURROWER := 37
const BURROWER_RATE := 3.2
const BURROWER_REACH := 3.4
const BURROWER_GUARD := 24.0
const BURROWER_MAX_PER_VEIN := 2
const BURROWER_SIEGE_MULT := 1.35
const BURROWER_FRONT_ARMOR := 0.72
const BURROWER_HULL_ARMOR := 0.90
# Các mẫu mới nối tiếp ID cũ. Thêm một mục ở cuối, giữ nguyên thứ tự.
# weapons.ground = [tầm (m), chu kỳ (s), sát thương, tốc độ đạn (m/s)].
const SCOUT := 38
const TACTICAL := 39
const ASSAULT := 40
const GUNNER := 41
const RECON_WALKER := 42
const SIEGE_WALKER := 43
const HEXAPOD := 44
const HOVERTANK := 45
const SIEGE := 46
const MISSILE_PAD := 47
const VTOL := 48
const FIGHTER := 49
const GUNSHIP_DRONE := 50
const SUPPORT_FACTORY := 51
const SUPPORT_CAPACITY := 10
const BAY_MODELS := {FACTORY:"ground_factory",DOCK:"ship_factory",SUPPORT_FACTORY:"support_factory"}
# Giữ ID của bốn máy bay cũ và bốn tàu để lệnh, bản đồ và AI dùng chung.
const HEAVY_FIGHTER := HEAVYJET
const SUPERSONIC := INTERCEPTOR
const MISSILE_JET := ROCKETJET
const HEAVY_GUNSHIP := GUNSHIP
const FLIGHT_DECK := [MISSILE_JET,SUPERSONIC,FIGHTER,VTOL,GUNSHIP_DRONE,HEAVY_GUNSHIP,HEAVY_FIGHTER]
# id, tên, vai trò, KL, giây, điện/s, HP, bán kính, độ cao, tốc độ, tầm nhìn,
# tầm đất/không, tốc độ quay, hệ số sát thương nhận vào. Thứ tự ID mới phải tăng dần.
const FLEET := {
	HEAVY_FIGHTER:["heavy_fighter","Chiến cơ nặng","Pháo công thành · 9 súng",460,36,35,2150,4.1,9.,6.,45.,25.,25.,1.3,.70],
	SUPERSONIC:["supersonic_jet","Siêu thanh","Đánh chặn · pháo rail",145,12,13,215,1.7,7.,38.,58.,22.,22.,8.,1.],
	MISSILE_JET:["missile_jet","Tiêm kích TL","4 tên lửa · plasma kép",95,8,10,190,1.55,6.,32.,43.,21.,21.,7.,1.],
	HEAVY_GUNSHIP:["heavy_gunship","Pháo hạm bay","6 vũ khí · rơi nổ cả hai phe",325,26,26,1460,3.15,6.,7.5,43.,24.,24.,1.65,.78],
	CRUISER:["missile_cruiser","Tuần dương TL","Radar · 4 hầm phóng + 4 dự trữ",390,29,24,2350,8.5,2.5,7.5,60.,36.,36.,1.6,.82],
	FERRY:["naval_transport","Tàu đổ bộ","Chở 16 tải trọng · không vũ khí",340,27,20,3800,16.4,4.5,6.,46.,0.,0.,1.,.72],
	CARRIER:["aircraft_carrier","Mẫu hạm","Xưởng bay · chỉ phòng không",495,40,32,6200,22.8,7.,4.,68.,0.,48.,.62,.65],
	SUB:["attack_sub","Tàu ngầm","Ngư lôi · tên lửa · lặn",225,21,16,900,4.5,1.,11.,52.,38.,38.,2.8,.94],
	VTOL:["vtol_strike","VTOL","Không kích · plasma và tên lửa",175,15,16,430,2.,5.5,19.,40.,22.,22.,4.6,1.],
	FIGHTER:["fighter","Tiêm kích","Ưu tiên không chiến · thả bom",160,13,14,285,1.9,7.,29.,56.,25.,29.,6.5,1.],
	GUNSHIP_DRONE:["gunship_drone","Drone vũ trang","Gatling · rốc-két đôi",195,16,15,620,2.,4.5,14.,42.,20.,20.,4.,.9]
}
static var fleet_specs := {}
# Đạn chiến lược của xưởng, bệ phóng và tuần dương. Trả trước đúng một lần.
const MISSILE_METAL := 1000
const MISSILE_POWER := 1000
const MISSILE_SECONDS := 120.
const MISSILE_FLIGHT := 10.
const MISSILE_DAMAGE := 1650.
const MISSILE_STRUCTURE_DAMAGE := 1800.
const DEPLOY_SECONDS := 4.       # clip deploy
const DELIVER_AT := .85          # tên lửa vào kho khi clip deploy đạt 85%
const FOLD_SECONDS := 1.5        # clip fold

static func factory_missile_seconds(level: int) -> float:
	return 100.-10.*clampi(level-1,0,2)

static func factory_missile_power(level: int) -> int:
	return MISSILE_POWER-100*clampi(level-1,0,2)

static func launcher_bonus(level: int) -> float:
	return [0.,200.,500.][clampi(level-1,0,2)]

static func missile_seconds(level: int) -> float:
	return MISSILE_SECONDS-10.*clampi(level-1,0,2)

# Mọi nguồn phóng chiến lược dùng chung luật này trước khi trừ đạn.
# Kỹ năng Classic có giới hạn riêng. Khoảng cách đo theo cung mặt cầu.
const MISSILE_MIN := 50.
const MISSILE_TOO_CLOSE := "Quá gần nơi phóng. Chọn mục tiêu cách hơn %d m." % MISSILE_MIN

static func missile_target_error(origin: Vector3,point: Vector3) -> String:
	if not point.is_finite() or point.is_zero_approx() or not origin.is_finite() or origin.is_zero_approx():
		return "Hãy chọn mục tiêu trên hành tinh."
	# Bù sai số Vector3 đơn chính xác khi chọn đúng đường biên.
	return MISSILE_TOO_CLOSE if dist(origin,point)<=MISSILE_MIN+.0001 else ""

static func missile_damage(target) -> float:
	return MISSILE_STRUCTURE_DAMAGE if target.structure or (target.kind==COMMANDER and not target.titan) else MISSILE_DAMAGE

static func can_fund_missile(base,power:=MISSILE_POWER) -> bool:
	return base.metal>=MISSILE_METAL and base.power>=power

static func pay_missile(base,power:=MISSILE_POWER) -> bool:
	if not can_fund_missile(base,power):
		return false
	base.metal -= MISSILE_METAL
	base.power -= power
	return true

static func missile_shortage(base,power:=MISSILE_POWER) -> String:
	if base.metal_cap<MISSILE_METAL or base.power_cap<power:
		return "Cần sức chứa %d KL và %d điện. Nâng Commander hoặc xây thêm kho." % [MISSILE_METAL,power]
	return "Cần %d KL và %d điện để chế tạo tên lửa." % [MISSILE_METAL,power]

# Nhà máy máy bay (AIRBASE): chuỗi cất cánh sau khi chế tạo xong một đơn vị.
const AIR_DEPLOY_SECONDS := 3.    # clip deploy
const AIR_SPAWN_AT := .9          # đơn vị thật xuất hiện khi clip deploy đạt 90%
const AIR_FOLD_SECONDS := 1.      # clip fold
const AIR_EXIT := Vector2(4.6,2.85)  # TakeoffExit của air_factory khi chạy không có renderer
const AIR_RALLY := 24.            # điểm tập kết trên không, mét phía trước nhà máy
const INFANTRY := [SCOUT,ASSAULT,VANGUARD,GUNNER,TACTICAL]
const WALKERS := [RECON_WALKER,SIEGE_WALKER,HEXAPOD]
const ROBOT_LINE := [SCOUT,ASSAULT,VANGUARD,GUNNER,TACTICAL,RECON_WALKER,SIEGE_WALKER,HEXAPOD]
const AURA_RADIUS := 14.
# Giữ nguyên ID Scout/Tactical. Thứ tự thẻ sản xuất độc lập với ID.
const TROOP_SPECS = [
	{"id":"scout","name":"Light Scout","role":"Trinh sát · tỉa đất và bay thấp · quỳ ngắm",
	 "price":65,"seconds":7,"drain":9,"hp":220,"radius":1.28,"height":1.55,
	 "speed":13.5,"vision":72.,"width":1.6,"alt":0.,"weapons":{"ground":[48.,1.55,98,112.],"air":[37.,1.55,76,112.]}},
	{"id":"tactical","name":"Tactical Commander","role":"Radar 14 m · +15% tốc bắn, +10% sát thương",
	 "price":160,"seconds":14,"drain":14,"hp":385,"radius":1.48,"height":1.7,
	 "speed":9.4,"vision":62.,"width":1.85,"alt":0.,"weapons":{"ground":[32.,1.05,28,90.],"air":[28.,1.05,24,90.]}},
	{"id":"assault","name":"Assault Trooper","role":"Xung kích · loạt 3 viên · đất và bay thấp",
	 "price":75,"seconds":6,"drain":10,"hp":315,"radius":1.4,"height":1.6,
	 "speed":10.2,"vision":43.,"width":1.75,"alt":0.,"weapons":{"ground":[28.,1.,22,88.],"air":[23.,1.,17,88.]}},
	{"id":"gunner","name":"Heavy Gunner","role":"Đại liên kép · tên lửa phòng không, chống tăng",
	 "price":145,"seconds":13,"drain":16,"hp":560,"radius":1.75,"height":1.8,
	 "speed":6.7,"vision":46.,"width":2.25,"alt":0.,"weapons":{"ground":[30.,.2,9,105.],"air":[39.,2.8,56,54.]}},
	{"id":"recon_walker","name":"Bipedal Recon Walker","role":"Trinh sát 2 chân · súng kép và tên lửa",
	 "price":170,"seconds":15,"drain":16,"hp":610,"radius":1.95,"height":2.1,
	 "speed":12.4,"vision":78.,"width":2.6,"alt":0.,"weapons":{"ground":[34.,.2,9,115.],"air":[41.,2.6,53,60.]}},
	{"id":"siege_walker","name":"Quadruped Siege Walker","role":"Công thành 4 chân · plasma và tên lửa đa miền",
	 "price":280,"seconds":23,"drain":23,"hp":1250,"radius":2.85,"height":2.4,
	 "speed":6.2,"vision":64.,"width":4.5,"alt":0.,"weapons":{"ground":[49.,1.25,64,78.],"air":[49.,1.25,64,78.]}},
	{"id":"hexapod","name":"Hexapod Walking Tank","role":"Tăng nhện 6 chân · pháo, súng nóc và tên lửa",
	 "price":360,"seconds":28,"drain":27,"hp":1850,"radius":3.15,"height":2.5,
	 "speed":5.4,"vision":80.,"width":5.1,"alt":0.,"weapons":{"ground":[52.,1.7,152,80.],"air":[52.,3.2,72,62.]}},
	{"id":"hovertank","name":"Hover Tank","role":"Đệm khí · pháo đôi",
	 "price":185,"seconds":15,"drain":15,"hp":740,"radius":2.3,"height":1.8,
	 "speed":11.,"vision":49.,"width":3.5,"alt":0.,"weapons":{"ground":[36.,1.2,92,88.]}},
	{"id":"siege","name":"Siege Tank","role":"Xe công thành · pháo tầm xa",
	 "price":255,"seconds":21,"drain":20,"hp":1150,"radius":2.7,"height":2.2,
	 "speed":5.5,"vision":60.,"width":4.4,"alt":0.,"weapons":{"ground":[55.,2.,169,65.]}},
]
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
const HistoricalConfig = preload("res://battle/skills/titan_skill_config.gd")
static var historical := HistoricalConfig.new()
static var historical_slugs: Dictionary = {}
static var TITAN_SKILLS := BUILTIN_SKILLS.duplicate()
static var TITANS := BUILTIN_SKILLS.keys()
static var titan_folders := {}

static func _static_init() -> void:
	# Dùng chung dữ liệu của xưởng cho mô phỏng, HUD, AI và hiển thị GLB.
	for troop in TROOP_SPECS:
		NAMES.append(troop.name)
		PRICE.append(troop.price)
		SECONDS.append(troop.seconds)
		DRAIN.append(troop.drain)
		HEALTH.append(troop.hp)
		RADIUS.append(troop.radius)
		HEIGHT.append(troop.height)
	NAMES.append("Bệ phóng tên lửa")
	PRICE.append(320)
	SECONDS.append(22)
	DRAIN.append(16)
	HEALTH.append(1650)
	RADIUS.append(3.8)
	HEIGHT.append(5.2)
	RADIUS[MISSILEWORKS] = 3.7
	RADIUS[AIRBASE] = 3.95
	for kind in FLEET:
		var row: Array = FLEET[kind]
		for field in [NAMES,PRICE,SECONDS,DRAIN,HEALTH,RADIUS,HEIGHT]:
			if field.size()==kind:
				field.append(null)
		NAMES[kind] = row[1]
		PRICE[kind] = row[3]
		SECONDS[kind] = row[4]
		DRAIN[kind] = row[5]
		HEALTH[kind] = row[6]
		RADIUS[kind] = row[7]
		HEIGHT[kind] = row[8]
		var guns := {}
		if row[11]>0:
			guns.ground = [row[11],1.,0.,60.]
		if row[12]>0:
			guns.air = [row[12],1.,0.,60.]
		fleet_specs[kind] = {"id":row[0],"role":row[2],"speed":row[9],"vision":row[10],
			"turn":row[13],"armor":row[14],"weapons":guns,"alt":row[8],"width":row[7]*2.}
	# Xưởng hỗ trợ dùng cùng chi phí, thời gian và điện thi công với Nhà máy Xe.
	NAMES.append("Xưởng hỗ trợ")
	for field in [PRICE,SECONDS,DRAIN]:
		field.append(field[FACTORY])
	HEALTH.append(10000)
	RADIUS.append(5.8)
	HEIGHT.append(4.8)
	for name: String in TITANS:
		var folder := "classic" if name == "Titan gốc" else name.to_lower()
		titan_folders[name] = TITAN_ROOT + folder + "/"
	# ResourceLoader also lists remapped scripts inside exported packs.
	var entries := ResourceLoader.list_directory(TITAN_ROOT)
	entries.sort()
	var known := {}
	for name: String in TITANS:
		known[name.to_lower()] = true
	# Thư mục của các gói mới đã có nguồn đăng ký riêng bên dưới.
	for slug: String in historical.titans:
		known[slug] = true
		known[String(historical.titans[slug].name).to_lower()] = true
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

	for slug: String in historical.titans:
		var title: String = historical.titans[slug].name
		historical_slugs[TITANS.size()] = slug
		TITANS.append(title)

const Skill = preload("res://battle/skills/skill.gd")
const CLASSIC = 8
const HQ = ["hq_achilles","hq_anubis","hq_hades","hq_poseidon","hq_vigilante","hq_thor","hq_wukong","commander","classic"]
const SERVICE_RANGE = 22.
const SHIELD_RANGE = 16.
const ROLES = ["Phóng từ kho chung","Chế tạo đạn chiến lược","Sản xuất máy bay","Đạn nổ lan 9 m","Chống thiết giáp","Chặn máy bay","+100 sức chứa điện","+100 sức chứa kim loại","Vòm 16 m · 20 giây · 300 điện","Sửa chữa và hỗ trợ xây","Chở 6 lính","Giáp nặng","Đa nhiệm","Đánh chặn","Phóng tên lửa","Pháo bay","Phóng tên lửa","Chở 10 lính","Xưởng bay nổi","Ngư lôi"]
const BUILD = [MINE,POWER,FACTORY,DOCK,BARRACKS,AIRBASE,SUPPORT_FACTORY,BATTERY,DEPOT,REPAIR,ARTILLERY,FLAK,MORTAR,SHIELD,MISSILEWORKS,SILO,MISSILE_PAD]
const LAUNCHERS = [SILO]
const LAND_LINE = [RECON,TRUCK,TANK,HOVERTANK,SIEGE]
const AIR_LINE = FLIGHT_DECK + [4]
# Độ cao chiến đấu theo lớp máy bay, độc lập độ nhấp nhô của model.
const HIGH_FLIGHT := [HEAVYJET,INTERCEPTOR,ROCKETJET,FIGHTER]
const PLANTS = [FACTORY,DOCK,AIRBASE,BARRACKS,CARRIER,SUPPORT_FACTORY]
const NAVAL_LINE = [BARRACUDA,MANTA,LEVIATHAN,KRAKEN,CRUISER,FERRY,CARRIER,SUB]
# [giây, kim loại, điện] để lên cấp 2, 3, 4, 5. Đây là giá của người chơi; AI được giảm theo hai hằng số bên dưới.
const LEVEL_COSTS = [[80.,500.,500.],[110.,750.,750.],[140.,1125.,1125.],[170.,1688.,1688.]]
const AI_LEVEL_HEADSTART := 20.
const AI_LEVEL_DISCOUNT := 100.
# Giới hạn riêng của kỹ năng Commander Classic.
const CLASSIC_STRIKE_RANGE = Sphere.R*TAU/3.
const CLASSIC_STRIKE_METERS := roundi(CLASSIC_STRIKE_RANGE)
const CLASSIC_STRIKE_MIN = 100.
const CLASSIC_STRIKE_TEXT := "%d–%d.%03d m" % [CLASSIC_STRIKE_MIN, floori(CLASSIC_STRIKE_METERS/1000.0), CLASSIC_STRIKE_METERS%1000]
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
static var NAMES = ["Vanguard Trooper","Skyguard","Earthbreaker","Gemini","Falcon","Commander","Mỏ kim loại","Máy phát điện","Nhà máy Xe","Drone","Xưởng tàu","Barracuda","Manta","Leviathan","Kraken","Bệ tên lửa", "Xưởng tên lửa", "Nhà máy máy bay", "Pháo cối", "Pháo đất", "Phòng không", "Kho điện", "Kho quặng", "Trạm chắn", "Trạm sửa", "Xe chở quân", "Tăng nặng", "Chiến cơ nặng", "Siêu thanh", "Máy bay TL", "Tàu bay", "Tuần dương TL", "Tàu vận tải", "Tàu sân bay", "Tàu ngầm", "Xe trinh sát", "Nhà máy Robot", "Robot khoan ngầm"]
# The price in metal is reserved when the order is placed. Power is drawn while working.
static var PRICE = [70,80,145,125,100,0,70,75,155,60,180,85,95,175,150,220, 240, 200, 165, 120, 130, 85, 85, 180, 165, 120, 190, 180, 110, 170, 245, 290, 160, 380, 190, 95, 165, 135]
static var SECONDS = [8,9,15,13,11,0,6,6,10,8,12,9,10,17,14,16, 18, 14, 11, 9, 9, 7, 7, 12, 12, 10, 15, 13, 9, 12, 19, 18, 13, 24, 15, 9, 11, 12]
static var DRAIN = [10,11,17,15,15,0,8,9,13,9,14,11,12,19,16,14, 15, 14, 10, 9, 9, 6, 6, 12, 11, 11, 16, 16, 12, 15, 21, 20, 13, 25, 16, 11, 13, 13]
const COMMANDER_BASE_HP := 20000
const TITAN_BASE_HP := 30000
const COMMANDER_HP_PER_LEVEL := 2000
const AI_HP_PER_LEVEL := 2500
const AI_HP_DIFFICULTY_FACTOR := 1.5
static var HEALTH = [430,270,275,350,195,COMMANDER_BASE_HP,650,720,1350,180,1450,340,305,460,405,980, 1350, 1350, 720, 800, 680, 680, 680, 850, 800, 480, 950, 450, 190, 270, 690, 820, 790, 1550, 510, 360, 1350, 820]
static var RADIUS = [1.5,1.5,2.02,1.72,2.05,3.5,2.2,2.15,3.55,1.28,4.35,1.88,2.02,2.65,2.38,3, 3.6, 4, 2.4, 2, 2, 2, 2, 2.7, 2.4, 2, 2.2, 2, 1.6, 1.8, 2.6, 3.2, 3, 4.4, 2.1, 1.75, 4.25, 1.95]
static var HEIGHT = [1.65,1.32,1.42,1.15,4.65,3.0,1.4,2.0,1.85,5.2,1.75,1.05,1.4,1.15,1.3,4, 4, 4, 3, 2, 2, 3, 2, 3, 3, 2, 2, 6, 6, 6, 6, 3, 3, 4, 1, 1.75, 2.75, 1.65]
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
	if kind==BARRACKS:
		return ROBOT_LINE
	if kind==DOCK:
		return NAVAL_LINE
	if kind==SUPPORT_FACTORY:
		return [DRONE,BURROWER]
	if kind==AIRBASE:
		return AIR_LINE
	if kind==CARRIER:
		return FLIGHT_DECK
	return LAND_LINE if kind==FACTORY else []

const EXTRA_GUNS = {
	MORTAR:{"ground":[66.,4.0,120,32.]}, ARTILLERY:{"ground":[33.,1.0,60,55.]},
	FLAK:{"air":[48.,.55,59,72.]}, TANK:{"ground":[37.,1.6,123,42.]},
	RECON:{"ground":[35.,.20,19.,115.]},
	BURROWER:{"ground":[BURROWER_REACH,.85,110.,0.]},
}
static func robot(kind: int) -> bool:
	return kind<COMMANDER or (kind>BURROWER and kind<=HEXAPOD)

static func spec(kind: int) -> Dictionary:
	if kind==SUPPORT_FACTORY:
		return {"id":"support_factory","role":"Drone và robot khoan","speed":0.,"vision":DEFAULT_VISION,"weapons":{}}
	if fleet_specs.has(kind):
		return fleet_specs[kind]
	if kind==MISSILE_PAD:
		return {"id":"missile_pad","role":"Chế tạo & phóng ICBM","speed":0.,"weapons":{}}
	if kind>BURROWER:
		return TROOP_SPECS[kind-BURROWER-1]
	if kind==TRUCK:
		return {"id":"transport","role":"Chở 6 lính","speed":12.,"vision":42.,"width":3.4,"alt":0.,"weapons":{}}
	if kind==BURROWER:
		return {"id":"burrower","role":"Khoan quặng · Cận chiến","speed":7.6,"vision":44.,"weapons":EXTRA_GUNS[BURROWER]}
	if kind==RECON:
		return {"id":"recon","role":"Trinh sát liên thanh","speed":16.5,"vision":RECON_VISION,"weapons":EXTRA_GUNS[RECON]}
	if kind>=TRUCK:
		return {"id":ASSETS[kind-15],"role":ROLES[kind-15],"speed":[12.,6.,19.,29.,22.,14.,9.,10.,7.,12.][kind-TRUCK],"weapons":EXTRA_GUNS.get(kind,{})}
	return VEHICLES[kind-BARRACUDA] if kind in NAVAL_LINE else Roster.UNITS[kind]

static func vision_range(kind: int) -> float:
	if fleet_specs.has(kind):
		return fleet_specs[kind].vision
	if kind==MISSILE_PAD:
		return DEFAULT_VISION
	if kind>BURROWER:
		return spec(kind).vision
	if kind==BURROWER:
		return 44.
	if kind==RECON:
		return RECON_VISION
	var r := DEFAULT_VISION
	if not building(kind) and kind!=DRONE:
		var guns: Dictionary = EXTRA_GUNS.get(kind,{}) if kind>=SILO else (DEFENSE if kind==COMMANDER else spec(kind).weapons)
		for g in guns.values():
			r = maxf(r,float(g[0])+5.)
	return r

const TITAN_BASE_SPEED = 5.0
const TITAN_PACE = 0.67

static func speed(kind: int) -> float:
	if kind==COMMANDER:
		return TITAN_BASE_SPEED*TITAN_PACE
	if kind==DRONE:
		return 24.
	return spec(kind).speed*(1.48 if kind<COMMANDER else 1.)

static func commander_hp(level: int,titan: bool,ai_difficulty := -1) -> float:
	# -1 là người chơi. AI Dễ/Vừa/Khó chỉ nhân phần tăng mỗi cấp.
	var growth := float(COMMANDER_HP_PER_LEVEL)
	if ai_difficulty >= 0:
		growth = AI_HP_PER_LEVEL*pow(AI_HP_DIFFICULTY_FACTOR,ai_difficulty)
	return (TITAN_BASE_HP if titan else COMMANDER_BASE_HP)+(level-1)*growth

static func weapon_set(kind: int,level:=1,titan:=false) -> Dictionary:
	if fleet_specs.has(kind):
		return fleet_specs[kind].weapons.duplicate(true)
	if kind==MISSILE_PAD:
		return {}
	if kind>BURROWER:
		return spec(kind).weapons
	if kind>=SILO:
		return EXTRA_GUNS.get(kind,{}).duplicate(true)
	if kind==COMMANDER:
		var guns := DEFENSE.duplicate(true)
		for gun in guns.values():
			if level>=4:
				gun[0] *= 1.50
			if titan:
				gun[0] *= 0.75
		if titan:
			guns.ground[2] = 165.
			guns.air[2] = 180.
		return guns
	return {} if building(kind) or kind==DRONE else spec(kind).weapons


static func new_skill(variant: int) -> Skill:
	if historical_slugs.has(variant):
		return Skill.new()
	var skill: Skill = TITAN_SKILLS[TITANS[variant]].new()
	if variant == CLASSIC:
		skill.reach = CLASSIC_STRIKE_RANGE
		skill.minimum = CLASSIC_STRIKE_MIN
	return skill
