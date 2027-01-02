extends RefCounted
## Fixed-step, two-sided battle. Rendering and input hold only the IDs of entities.
const Sphere = preload("res://scripts/simulation.gd")
const Vanguard = preload("res://battle/vanguard.gd")
const Burrower = preload("res://battle/burrower.gd")
const MissilePad = preload("res://battle/missile_pad.gd")
const Platform = preload("res://battle/platform.gd")
const FleetOps = preload("res://battle/fleet_ops.gd")
const Radar = preload("res://battle/battle_radar.gd")
@warning_ignore("unused_signal")
signal crashed(up: Vector3)
var fleet := FleetOps.new()
var _radar := Radar.new()
signal melee_hit(point: Vector3)
@warning_ignore("unused_signal")
signal titan_strike(id: int, direction: Vector3)
@warning_ignore("unused_signal")
signal drill_hit(id: int, point: Vector3, siege: bool)
@warning_ignore("unused_signal")
signal icbm_spawned(flight: Dictionary)
@warning_ignore("unused_signal")
signal icbm_exploded(flight: Dictionary)
var melee_log := "--melee-log" in OS.get_cmdline_user_args()
# Nhật ký tùy chọn cho việc chỉnh nòng súng, kiểm tra mục tiêu và tái hiện trận đấu.
var combat_log := "--combat-log" in OS.get_cmdline_user_args()
var logged_weapons := {}
# Chỉ bật đồng hồ từng pha khi chạy --perf-detail.
var measure := "--perf-detail" in OS.get_cmdline_user_args()
var costs := {}
var _mark := 0

func _lap(label: StringName) -> void:
	var now := Time.get_ticks_usec()
	costs[label] = costs.get(label,0) + now - _mark
	_mark = now

const TankAim = preload("res://battle/tank_aim.gd")
const Rules = preload("res://battle/rules.gd")
const Roster = preload("res://scripts/roster.gd")
const Bot = preload("res://battle/opponent.gd")
const Atlas = preload("res://battle/atlas.gd")
const Harbor = preload("res://battle/harbor.gd")
const RobotFactory = preload("res://battle/robot_factory_rig.gd")
const Navigation = preload("res://battle/navigation.gd")
signal changed(id: int)
const Forms = preload("res://battle/skills/forms.gd")
const Ground = preload("res://battle/skills/ground_target.gd")
const Secondary = preload("res://battle/skills/secondary.gd")
@warning_ignore("unused_signal")
signal secondary_fx(event: Dictionary)
var powers := preload("res://battle/skills/powers.gd").new()
signal skill_used(id: int)
const HistoricalEffects = preload("res://battle/skills/historical_effects.gd")
var historical_effects := HistoricalEffects.new()
signal strike(start: Vector3, point: Vector3, team: int, seconds: float)
signal launched(id: int)
signal embarked(id: int)
@warning_ignore("unused_signal")
signal fired(id: int, channel: String, target: int, seconds: float)
signal hit(pos: Vector3, destroyed: bool, light_hit: bool)
signal message(text: String)
signal created(id: int)
signal removed(id: int)
var takeoffs: Array = []   # [id, độ cao TakeoffExit] chờ lớp hiển thị dựng cảnh cất cánh

const Spatial = preload("res://battle/spatial.gd")
const Mecha = preload("res://battle/mecha.gd")

const Installation = preload("res://battle/installation.gd")
class Body:
	var installation: Installation
	var cloaked := false
	var radar_revealed := false
	var mech: Mecha
	var tactical_buff := false
	var platform: Platform
	var hidden := false:
		get:
			return historical_stealth or ((hidden or cloaked) and not radar_revealed)

	func target_layer() -> int:
		if melee or burrow:
			return Spatial.LAND
		if kind==Rules.SCOUT or kind==Rules.ASSAULT:
			return Spatial.LOW_ONLY
		return Spatial.ANY

	func can_target(enemy: Body,required_channel: String = "") -> bool:
		if not enemy or enemy.team==team or enemy.riding>=0 or enemy.hp<=0. or enemy.hidden:
			return false
		var key := "air" if enemy.layer==Rules.AIR else "ground"
		if (required_channel!="" and key!=required_channel) or not guns.has(key):
			return false
		var allowed := target_layer()
		if allowed==Spatial.LOW_ONLY:
			return enemy.kind not in Rules.HIGH_FLIGHT
		return allowed==Spatial.ANY or (enemy.layer==allowed and (allowed!=Spatial.SHIP or enemy.mobile()))

	var id: int
	var team: int
	var kind: int
	var up: Vector3
	var forward: Vector3
	var goal: Vector3
	var approach := 0.
	var hp: float
	var built := 1.0
	var jobs: Array[int] = []
	var progress := 0.0
	var mode := Rules.HOLD
	var focus := -1
	var moving := false
	var motion_speed := 0.
	var work_active := false
	var cargo_started := -10.

	func walking() -> bool:
		return moving and motion_speed>preload("res://scripts/action_anim.gd").MIN_SPEED

	func pace() -> float:
		return motion_speed/maxf(.1,travel_speed) if walking() else 1.
	var locks := {}
	# Hai kênh dùng số thực trực tiếp, tránh tạo và xóa khóa Dictionary
	# từng bước. Khung giờ Mecha và cận chiến vẫn nằm trong bộ điều khiển riêng.
	var ground_wait := 0.
	var air_wait := 0.
	# Xe và Walker vẫn tiến khi đã khóa mục tiêu.
	var stops_to_fire := true
	var march_slot := -1
	var stamp := PackedFloat32Array()
	var guns: Dictionary:
		set(value):
			guns = value
			stamp.clear()
	var turret: TankAim
	var melee: Vanguard
	var burrow: Burrower
	var pad: MissilePad
	var ore := -1
	var under_fire := 0.
	var shot_visible := true
	# Chia sẻ phép chiếu camera với HUD trong đúng khung vừa vẽ.
	var projected_frame := -1
	var projected := Vector3.ZERO
	var next_pulse := 0.
	var service_target := -1
	var service_active := false
	var next_search := 0.

	func service_speed() -> float:
		return pow(1.1,level-1)

	func service_assist() -> float:
		return .4*service_speed()

	func service_task() -> String:
		if demolishing:
			return "phụ tháo dỡ"
		if not complete():
			return "phụ xây"
		return "phụ nâng cấp" if upgrading else "sửa"

	func pulse_hp() -> float:
		return 25.*pow(1.2,level-1)

	var layer := Rules.LAND
	var altitude := 0.
	var radius := 0.
	var travel_speed := 0.
	var vision_range := 42.
	var spotted := -1
	var structure := false
	var maximum := 0.
	var path := PackedVector3Array()
	var waypoint := 0
	var retarget := 0.
	var site := -1
	var upgrading := false
	var upgrade_progress := 0.
	var upgrade_speed := 1.
	var demolishing := false
	var demolish_progress := 0.
	var mend := -1   # đơn vị mà drone đang sửa
	var queue: Array[int] = []   # các việc drone sẽ chuyển sang sau việc hiện tại
	var builders: Array[int] = []
	var waiting := false
	var staging := -1 # xưởng đã cấp ô đậu cho tàu đang ra bến
	var launch_retry := 0.
	var bay_phase := 0 # 0: idle/produce, 1: deploy (mở cửa), 2: exiting (đang bước ra), 3: fold (đóng cửa)
	var bay_timer := 0.
	var bay_unit := -1
	var hold_output := false
	var stored: Array[int] = []
	var rollout_start := -100.
	var rollout_unit := -1
	var launch_yard := -1
	var exit_up := Vector3.ZERO   # nhà máy máy bay: hướng và độ cao của TakeoffExit,
	var exit_height := 0.         # lớp hiển thị đọc từ model; ZERO = dùng AIR_EXIT
	var ai_difficulty := -1
	var level := 1:
		set(value):
			if kind==Rules.COMMANDER and value!=level:
				# Tăng cả máu hiện tại và trần máu, giữ nguyên số HP đã mất.
				# Dùng chung khi nạp cấp trong trận và đặt thẳng C5 ở bãi tập.
				var total := Rules.commander_hp(value,titan,ai_difficulty)
				if hp>0.:
					hp = clampf(hp+total-maximum,1.,total)
				maximum = total
			level = value
	var charge := 0.
	var short_warned := false
	var paused := false
	var titan := false
	var cooldown := 0.
	var missile := 0.
	var transition := 0.
	var blocked := 0.
	var jam_time := 0.0
	var jam_distance := 0.0
	var near_wall := false
	var slope := 0.
	var replans := 0
	var cargo: Array[int] = []
	var riding := -1
	var fabricating := false
	# Giữ giá đã trả để hoàn đúng điện khi hủy sau khi nâng cấp xưởng.
	var missile_paid := 0
	var queued_power: Array[int] = []
	var orders: int:
		get: return queued_power.size()
	var auto_missile := false
	var rollout := -1.       # giây đã chạy của cử chỉ ra lò, -1 = không
	var delivered := false
	var folding := 0.        # giây còn lại để đóng lò
	var rooted := 0.
	var wounded_until := 0.
	var missile_wound_until := 0.
	var shredded := 0.
	var pierced := 0.
	var skill_time := 0.
	var stunned := 0.
	var slow := 0.
	var historical_modifiers: Dictionary = {}
	var historical_companion := false
	var historical_form_hp := 0.0
	var historical_bonus_hp := 0.0
	var historical_bonus_max := 0.0
	var historical_bonus_end := 0.0
	var historical_shield := 0.0
	var historical_shield_end := 0.0
	var historical_shield_break: Dictionary = {}
	var historical_next_shot := 1.0
	var historical_stealth := false
	var fragile := 0.
	var marked := 0.
	var cursed := 0.
	var rally := 0.
	var emp_until := 0.
	var salvo := 0.
	var lock_until := 0.
	var disarmed_until := 0.
	var surge_until := 0.

	func fire_rate_factor(now: float) -> float:
		var historical_rate := (1.0+historical_modifier("fire_rate",now))*(1.0-clampf(historical_modifier("fire_penalty",now),0,1))
		if surge_until>now:
			return .5*historical_rate
		if disarmed_until>now:
			return .6*historical_rate
		return (.65 if emp_until>now else 1.)*historical_rate

	func set_historical_modifier(key: String,value: float,until: float) -> void:
		if value <= 0:
			return
		var entries: Dictionary = historical_modifiers.get(key,{})
		entries[value] = maxf(entries.get(value,0.0),until)
		historical_modifiers[key] = entries

	func historical_modifier(key: String,now: float) -> float:
		if not historical_modifiers.has(key):
			return 0.0
		var entries: Dictionary = historical_modifiers[key]
		var best := 0.0
		for value: float in entries.keys():
			if entries[value] > now:
				best = maxf(best,value)
			else:
				entries.erase(value)
		if entries.is_empty():
			historical_modifiers.erase(key)
		return best
	var decoy := false
	var guard_until := 0.
	var illusion := false
	var expiry := 0.

	func seats() -> int:
		return 6 if kind==Rules.TRUCK else (16 if kind==Rules.FERRY else 0)

	func commander_metal() -> float:
		return Rules.METAL_BASE + (level-1)*Rules.METAL_PER_LEVEL

	func training_seconds(unit: int) -> int:
		var bonus := Rules.TRAINING_REDUCTION*(level-1) if kind in Rules.PLANTS else 0
		return maxi(1,Rules.SECONDS[unit]-bonus)

	# Đổi dạng hoặc chuyển quyền điều khiển luôn giữ tỉ lệ HP đang có.
	func refresh_commander_hp() -> void:
		var ratio := hp/maximum
		maximum = Rules.commander_hp(level,titan,ai_difficulty)
		hp = maximum*ratio

	func commander_power() -> float:
		return Rules.POWER_BASE + (level-1)*Rules.POWER_PER_LEVEL

	# Bỏ sai số tích lũy của bước 0,05 giây trước khi làm tròn số giây chờ.
	func morph_wait(now: float) -> int:
		return maxi(0,ceili(cooldown-now-.000001))

	# Mẫu dữ liệu bất biến của lính thường. Khi đổi bộ súng, mẫu bị vô hiệu.
	# Công trình, Commander và lính đào có thể đổi lớp hoặc neo nên cập nhật riêng.
	func _scan_record() -> PackedFloat32Array:
		var row := PackedFloat32Array()
		row.resize(Spatial.STRIDE)
		row[3] = radius
		row[4] = layer
		row[5] = team
		row[6] = id
		if mobile() and not (burrow and burrow.anchored()):
			row[7] = 2. if titan else 1.
		@warning_ignore("incompatible_ternary")
		row[8] = Spatial.HIGH_FLIGHT if kind in Rules.HIGH_FLIGHT else float(structure)
		if guns.has("ground"):
			row[9] = Rules.MELEE_ENGAGE if melee else (Rules.BURROWER_GUARD if burrow else guns.ground[0])
			if kind==Rules.RECON or mech:
				row[12] = vision_range
		if guns.has("air"):
			row[10] = guns.air[0]
		row[13] = target_layer()
		return row

	func pack_scan(now: float,units: Array[Body],rows: PackedFloat32Array,poses: PackedVector3Array,k: int) -> int:
		spotted = -1
		tactical_buff = false
		locks.clear()
		if riding>=0 or hp<=0.:
			return k
		var concealed := hidden
		if concealed and (layer!=Rules.AIR or stunned>now or guns.is_empty()):
			return k
		if not poses.is_empty():
			var index := units.size()*2
			poses[index] = up
			var free_to_push := not concealed and staging<0 and mobile() and transition<=0 and lock_until<=now and rooted<=now and not (burrow and burrow.anchored())
			poses[index+1] = Vector3(float(free_to_push),float(kind==Rules.TACTICAL),float(not concealed and not guns.is_empty()))
		units.append(self)
		if stamp.is_empty() or kind==Rules.COMMANDER or burrow or structure:
			stamp = _scan_record()
		rows.append_array(stamp)
		if concealed:
			rows[k+8] = Spatial.CONCEALED
		var p := up*Sphere.R
		rows[k] = p.x
		rows[k+1] = p.y
		rows[k+2] = p.z
		if not historical_modifiers.is_empty():
			var range_scale := maxf(0.0,1.0+historical_modifier("range",now)-historical_modifier("range_penalty",now))
			rows[k+9] *= range_scale
			rows[k+10] *= range_scale
		if built<1. or demolishing or transition>0 or stunned>now:
			rows[k+9] = 0.
			rows[k+10] = 0.
			rows[k+12] = 0.
		rows[k+11] = focus
		return k+Spatial.STRIDE

	func speed_at(sim,now: float,charging: bool) -> float:
		var speed := travel_speed
		if platform:
			if platform.dive:
				speed *= .78
			elif platform.radar:
				speed *= .75
		if titan and sim.is_player(team):
			speed *= sim.sides[team].skill.speed_factor
			speed *= sim.historical_form_config(team).get("speed_multiplier",1.0)
		if charging:
			speed *= melee.boost if melee else (burrow.boost if burrow else 1.)
		if layer==Rules.LAND:
			speed /= 1.+slope*(.45 if kind==Rules.SIEGE_WALKER or kind==Rules.HEXAPOD else 1.)
		if slow>now:
			speed *= .55
		elif emp_until>now:
			speed *= .75
		if rally>now:
			speed *= 1.25
		if not historical_modifiers.is_empty():
			speed *= (1.0+historical_modifier("speed",now))*(1.0-clampf(historical_modifier("slow",now),0,1))
		return speed

	func engaged(bodies: Dictionary) -> bool:
		if locks.is_empty():
			return false
		if not platform or platform.close_range==0.:
			return true
		var reach := platform.close_range
		var reach_squared := reach*reach
		for key in locks:
			var victim: Body = bodies.get(locks[key])
			if victim and up.distance_squared_to(victim.up)*Sphere.R*Sphere.R<=reach_squared and Rules.dist(up,victim.up)<=reach:
				return true
		return false

	# Đọc trạng thái ngay trên Body để tránh tra lại từng thuộc tính qua đối tượng
	# cho cả nghìn quân. Không ghi vị trí thật trong bước chuẩn bị.
	func pack_march(sim,now: float,dt: float,obstacles: Dictionary,paths: PackedVector3Array,k: int,wasm: bool) -> int:
		march_slot = -1
		if mode!=Rules.MARCH and mode!=Rules.TRAVEL:
			return k
		var path_size := path.size()
		if waypoint>=path_size or site>=0 or melee or burrow or titan or staging>=0 or riding>=0 or structure or (platform and layer!=Rules.AIR):
			return k
		if mode==Rules.MARCH:
			if stops_to_fire and not locks.is_empty() and (not platform or engaged(sim.bodies)):
				return k
		if layer!=Rules.AIR:
			var cell := Vector3i((up*(Sphere.R/WALL_CELL)).floor())
			if obstacles.has(cell):
				# Chỉ dùng đường né chi tiết nếu có vật cản trong tầm _steer.
				for wall: Body in obstacles[cell]:
					var reach := (radius+wall.radius)*.91+2.41
					if up.distance_squared_to(wall.up)*Sphere.R*Sphere.R<=reach*reach:
						return k
		march_slot = k
		paths[k] = up
		paths[k+1] = forward
		paths[k+2] = path[waypoint]
		# Dấu dương cho điểm trung gian, âm cho đích cuối. Một lượt cho cả đất lẫn không.
		var turn := platform.turn if platform else 5.4
		if wasm:
			turn *= dt
		paths[k+3] = Vector3(dt*speed_at(sim,now,false),layer,turn if waypoint+1<path_size else -turn)
		return k+4

	# Trả về true nếu đã xử lý xong đơn vị, kể cả khi đòn cận chiến kết thúc trận.
	func _special_step(sim,now: float,dt: float,units: Array) -> bool:
		# Ghi mốc bật/tắt ngay cả ngoài camera để đổi LOD không phát lại lúc khởi động.
		if kind==Rules.MINE or kind==Rules.POWER:
			var online := complete() and not demolishing and stunned<=now
			if kind==Rules.MINE and sim.sides[team].power<=0.:
				online = false
			if installation.powered!=online:
				installation.powered = online
				installation.enter(Installation.OPENING if online else Installation.CLOSING,now)
		if hp<=0. or riding>=0 or built<1. or demolishing or transition>0:
			if melee:
				melee.cancel()
			if burrow:
				burrow.cancel_combat()
			locks.clear()
			return true
		if stunned>now or (team==0 and titan and sim.powers.dash_end>now):
			if platform:
				platform.interrupt()
			if mech and mech.remaining>0:
				mech.interrupt()
			if melee:
				melee.cancel()
			if burrow:
				burrow.cancel_combat()
			moving = false
			locks.clear()
			return true
		if melee:
			if guns.is_empty():
				return true
			melee.step(sim,self,dt)
			motion_speed = melee.step_length/maxf(.001,dt)
			return true
		if burrow:
			burrow.step(sim,self,dt)
			motion_speed = burrow.step_length/maxf(.001,dt)
			return true
		if installation and (kind==Rules.REPAIR or kind==Rules.DEPOT):
			installation.tick(sim,self,dt)
		if kind==Rules.MORTAR and locks.has("ground"):
			var locked: Body = sim.bodies.get(locks.ground)
			if locked and Rules.dist(up,locked.up)<Installation.DEAD_ZONE:
				locks.erase("ground")
				var best: float = guns.ground[0]
				for candidate: Body in units:
					if candidate.layer!=Rules.AIR and can_target(candidate):
						var dist := Rules.dist(up,candidate.up)
						if dist>=Installation.DEAD_ZONE and dist<=best:
							best = dist
							locks.ground = candidate.id
		return false

	func advance(sim,dt: float,charging:=false,checked_march:=false) -> void:
		var victim: Body
		if not charging and mode==Rules.FOCUS:
			victim = sim.bodies.get(focus)
			if not can_target(victim):
				mode = Rules.HOLD
				focus = -1
			elif sim.time>=retarget and Rules.dist(goal,victim.up)>5.:
				goal = victim.up
				path = sim.nav.path(layer,up,goal,approach)
				waypoint = 0
				retarget = sim.time+1.5
		if not charging and waypoint>=path.size() and mode!=Rules.FOCUS:
			mode = Rules.HOLD
		var closing := (charging or mode!=Rules.HOLD) and waypoint<path.size()
		if not checked_march and mode==Rules.MARCH and stops_to_fire and not melee and not burrow and engaged(sim.bodies):
			closing = false
		if not charging and mode==Rules.FOCUS and victim and Rules.dist(up,victim.up)<=(platform.close_range if platform and platform.close_range>0. else guns[victim.channel()][0])*(1. if turret else .93):
			closing = false
		if site>=0 and Rules.dist(up,goal)<sim.bodies[site].radius+WORK_RANGE*.7:
			closing = false
		moving = closing
		if not closing:
			if mode==Rules.HOLD:
				staging = -1
			jam_time = 0.0
			return
		var target := path[waypoint]
		var d := up.angle_to(target)*Sphere.R
		if d<.12 or (staging<0 and d<2.6 and waypoint+1<path.size() and sim.nav.clear(layer,up,path[waypoint+1])):
			waypoint += 1
			if staging>=0 and layer==Rules.LAND and waypoint>=1:
				staging = -1
			jam_time = 0.0
			return
		# Ở R=1.000 m, còn dưới 32 cm dễ kích hoạt hướng dự phòng của tangent.
		# Dùng độ lệch theo mét để thân xe không đảo hướng khi sắp dừng.
		var route_dir := Sphere.tangent(up,(target-up)*Sphere.R)
		var dir := route_dir
		if layer!=Rules.AIR:
			near_wall = false
			dir = sim._steer(self,dir)
			# Titan còn có thể bị lính vây, hoặc bật qua lại ở mép vùng né công trình.
			# Đo tiến độ liên tục, chỉ tìm vật cản khi đã chậm đủ lâu.
			if (not near_wall and not titan) or waypoint>=path.size() or path[waypoint]!=target:
				jam_time = 0.0
			else:
				# Đi vòng hoặc rung tại chỗ vẫn là kẹt nếu không tiến gần điểm kế tiếp.
				if jam_time == 0.0 or d <= jam_distance - 1.0:
					jam_distance = d
					jam_time = 0.0
				jam_time += dt
				if jam_time >= JAM_DELAY:
					if sim._escape_buildings(self,target):
						return
					jam_time = JAM_DELAY - 1.0
		var angle := forward.signed_angle_to(dir,up)
		var turn_rate := (13. if melee else (8.2 if burrow else 5.4))*(Rules.TITAN_PACE if titan else 1.0)
		if platform:
			turn_rate = platform.turn
		forward = forward.rotated(up,clampf(angle,-turn_rate*dt,turn_rate*dt))
		if melee and absf(angle)>turn_rate*dt:
			return # Xoay tại chỗ trước khi chạy, tránh trượt chân ngang.
		var stride := minf(d,dt*speed_at(sim,sim.time,charging))
		var p := Sphere.point_on_sphere(up,dir*stride)
		var surface: Vector3 = sim.terrain.sample(p)
		if not sim.nav.valid_surface(layer,surface):
			if dir!=route_dir:
				p = Sphere.point_on_sphere(up,route_dir*stride)
				surface = sim.terrain.sample(p)
			if not sim.nav.valid_surface(layer,surface):
				blocked += dt
				if blocked>.35 and (not near_wall or jam_time == 0.0):
					replans += 1
					blocked = 0.
					if replans<=2:
						var chase_dest: Vector3 = melee.destination if melee else (burrow.destination if burrow else goal)
						path = sim.nav.path(layer,up,chase_dest if charging else goal,0. if charging else approach)
						waypoint = 0
					else:
						mode = Rules.HOLD
						moving = false
				return
		# Sau khi né nhiều góc liên tiếp, hướng cuối có thể xuyên vào vật cản đầu.
		# Cho phép đi ra nếu công trình mới được đặt chồng lên đơn vị.
		if layer != Rules.AIR and near_wall:
			var cell := Vector3i((up*(Sphere.R/WALL_CELL)).floor())
			for wall: Body in sim.obstacles[cell]:
				if wall.id==staging:
					continue
				if wall.kind==Rules.BARRACKS:
					if RobotFactory.hull_blocked(wall.up,wall.forward,p,radius*.91) and not RobotFactory.hull_blocked(wall.up,wall.forward,up,radius*.91):
						return
					continue
				var gap := p.distance_to(wall.up)*Sphere.R
				if gap < (radius+wall.radius)*.91 and gap < up.distance_to(wall.up)*Sphere.R:
					return
		blocked = 0.
		up = p
		forward = Sphere.tangent(up,forward)
		altitude = surface.y
		slope = surface.z

	func step(sim,now: float,dt: float,moves: PackedVector3Array,units: Array,ghosts: Array[int],web_moves: bool,plans: PackedVector3Array,plan_limit: int) -> bool:
		motion_speed = 0.
		if structure or melee or burrow or titan or hp<=0. or riding>=0 or built<1. or demolishing or transition>0. or stunned>now:
			if _special_step(sim,now,dt,units):
				return sim.winner>=0
		var before_move := up
		var chord := -1.
		if (lock_until>now or rooted>now or (titan and team==0 and sim.sides[0].second and sim.sides[0].second.moving)
				or (kind==Rules.FERRY and platform.ramp==FleetOps.CLOSING) or (kind==Rules.TRUCK and now-cargo_started<3.)
				or (layer==Rules.WATER and launch_yard>=0 and now-sim.bodies[launch_yard].rollout_start<Harbor.DEPLOY_SECONDS)):
			moving = false
			if not turret and rooted>now:
				for channel in locks:
					var aim_target: Body = sim.bodies.get(locks[channel])
					if aim_target:
						forward = Sphere.tangent(up,aim_target.up)
					break
		elif mode==Rules.MARCH and stops_to_fire and not locks.is_empty() and waypoint<path.size() and (not platform or engaged(sim.bodies)):
			moving = false
			jam_time = 0.
		elif march_slot>=0 and not moves.is_empty() and not sim.obstacles_dirty and moves[march_slot]!=Vector3.ZERO:
			var slot := march_slot
			moving = true
			up = moves[slot]
			var capped := false
			if plan_limit>=0:
				var stride := moves[slot+3]
				chord = stride.x
				capped = stride.y!=0.
			if web_moves and not capped:
				# JS và góc quay nhỏ vẫn dùng signed_angle_to của Godot.
				var cap := (platform.turn if platform else 5.4)*dt
				var angle := forward.signed_angle_to(moves[slot+1],before_move)
				forward = Sphere.tangent(up,forward.rotated(before_move,clampf(angle,-cap,cap)))
			else:
				forward = moves[slot+1]
			var sample := moves[slot+2]
			altitude = sample.y
			slope = sample.z
			blocked = 0.
			if layer!=Rules.AIR:
				near_wall = false
				jam_time = 0.
			if sim.measure:
				sim.native_steps += 1
		elif mobile():
			if mode==Rules.HOLD:
				moving = false
				staging = -1
				jam_time = 0.
			else:
				advance(sim,dt,false,true)
		if moving:
			var velocity := (chord if chord>=0. else before_move.distance_to(up))*Sphere.R/maxf(.001,dt)
			# Không tính lần dịch chuyển thoát kẹt vào chu kỳ chân.
			if velocity<maxf(60.,travel_speed*3.):
				motion_speed = velocity
		if mech:
			# Đứng yên không cần lấy mẫu bước chân. Scout vẫn cập nhật quỳ/ngắm.
			if mech.step!=0. or before_move!=up or mech.kneel>0. or (mode==Rules.FOCUS and mech.has_stance()):
				mech.walk(sim,self,before_move,dt)
		# Quân chờ vẫn phải xoay tháp, nạp đạn và phản ứng với phân thân.
		if guns.is_empty():
			return false
		if locks.is_empty() and ground_wait<=0. and air_wait<=0. and not (installation or platform or mech or turret or (team==1 and not ghosts.is_empty())):
			return false
		if team==1 and not ghosts.is_empty() and guns.has("ground"):
			for uid in ghosts:
				var ghost: Body = sim.bodies.get(uid)
				if can_target(ghost) and Rules.dist(up,ghost.up)<=guns.ground[0]:
					locks.ground = uid
					break
		# Góc tháp pháo cập nhật cả khi nạp đạn. Hiệu ứng chậm bắn chỉ làm chậm bộ đếm.
		var aligned := true
		if turret:
			var track_id: int = locks.get("ground",spotted)
			aligned = turret.update(self,sim.bodies.get(track_id) if track_id>=0 else null,now,dt)
		var tick_dt := dt
		if lock_until>now:
			dt *= 1.8 if titan else 1.6
		if surge_until>now or disarmed_until>now or emp_until>now or not historical_modifiers.is_empty():
			dt *= fire_rate_factor(now)
		if tactical_buff:
			dt *= 1.15
		if kind==Rules.FLAK and installation:
			installation.anti_air(sim,self,dt)
			return false
		if platform:
			# Khi tốc độ bắn thay đổi, so mốc nạp với thời gian thực của đơn vị.
			if id<plan_limit and platform.plan_slot>=0 and dt==tick_dt:
				platform.fire(sim,self,dt,plans[platform.plan_slot])
			else:
				platform.fire(sim,self,dt)
			return false
		if mech:
			mech.fire(sim,self,dt,locks,focus,spotted)
			return false
		# Giữ nguyên phần dư ở tick bắn. Chỉ duyệt các súng khi có thể khai hỏa.
		var threshold := dt+.00001
		if not aligned or locks.is_empty() or ((ground_wait>threshold or not locks.has("ground")) and (air_wait>threshold or not locks.has("air"))):
			if ground_wait>0. and guns.has("ground"):
				ground_wait = ground_wait-dt if ground_wait>threshold else 0.
			if air_wait>0. and guns.has("air"):
				air_wait = air_wait-dt if air_wait>threshold else 0.
		else:
			_fire(sim,now,dt)
			return titan and sim.winner>=0
		return false

	# Đồng hồ và khóa mục tiêu thuộc về từng đơn vị. Chỉ truy cập trận khi cần tra đích hoặc bắn.
	func _fire(sim,now: float,dt: float) -> void:
		for key in guns:
			var ground: bool = key=="ground"
			var wait := ground_wait if ground else air_wait
			if wait>0.:
				var left := wait-dt if wait>dt+.00001 else 0.
				if ground:
					ground_wait = left
				else:
					air_wait = left
				if left>0.:
					continue
			if not locks.has(key):
				continue
			var target: Body = sim.bodies.get(locks[key])
			if not can_target(target,key):
				continue
			var gun: Array = guns[key]
			var distance := turret.target_distance if turret and ground else up.angle_to(target.up)*Sphere.R
			var range_scale := 1.0+historical_modifier("range",now)-historical_modifier("range_penalty",now)
			if distance>gun[0]*maxf(0.0,range_scale):
				continue
			if kind==Rules.MORTAR and distance<Installation.DEAD_ZONE:
				continue
			var is_recon := kind==Rules.RECON
			var duration := maxf(.045 if is_recon else .12,distance/gun[3])
			@warning_ignore("shadowed_variable")
			var cooldown: float = gun[1]+(wait-dt if wait>0. and tactical_buff else 0.)
			if ground:
				ground_wait = cooldown
			else:
				air_wait = cooldown
			if turret:
				turret.last_shot = now
				turret.last_muzzle = turret.muzzle_index
				turret.muzzle_index = 1-turret.muzzle_index
			var shot_dmg: float = gun[2]*(1.1 if tactical_buff else 1.)*(.12 if decoy else (1.2 if rally>now else 1.0))
			if titan and lock_until>now:
				shot_dmg *= 1.3
			if titan and ground and sim.sides[team].skill.uses_melee(distance):
				var contact := target.center() + Sphere.tangent(target.up,up)*target.radius
				sim.titan_strike.emit(id,Sphere.tangent(up,target.up))
				sim._impact(target,shot_dmg,false,false,contact,up)
				if sim.winner>=0:
					return
				continue
			if is_recon:
				if target.titan or target.kind in [Rules.TANK,Rules.COMMANDER]:
					shot_dmg *= .65
				elif not target.structure and (Rules.robot(target.kind) or target.kind in [Rules.DRONE,Rules.RECON,Rules.INTERCEPTOR]):
					shot_dmg *= 1.15
			if installation and kind in [Rules.MORTAR,Rules.ARTILLERY]:
				installation.play("fire_ground",now)
				installation.focus = target.id
				if kind==Rules.ARTILLERY:
					duration = maxf(.06,distance/115.)
					sim.projectile(self,target,shot_dmg,duration,false)
					sim.projectile(self,target,shot_dmg,duration,false)
					sim.fired.emit(id,key,target.id,duration)
					continue
			# Pháo đất bắn 2 viên mỗi loạt, viên sau tới chậm hơn một chút.
			sim.projectile(self,target,shot_dmg,duration,is_recon)
			sim.fired.emit(id,key,target.id,duration)
			if kind==Rules.ARTILLERY:
				sim.projectile(self,target,shot_dmg,duration+.12,is_recon)
				sim.fired.emit(id,key,target.id,duration+.12)

	func healing_scale(now: float) -> float:
		var scale := 1.0-clampf(historical_modifier("anti_heal",now),0,1)
		if missile_wound_until>now:
			return .2*scale
		return (.5 if wounded_until>now else 1.)*scale

	func mobile() -> bool:
		return titan or (kind!=Rules.COMMANDER and not structure)

	func center() -> Vector3:
		return up*(Sphere.R+altitude+(6.1 if titan else Rules.HEIGHT[kind]))

	func channel() -> String:
		return "air" if layer==Rules.AIR else "ground"

	func storage_full() -> bool:
		return kind==Rules.SUPPORT_FACTORY and stored.size()>=Rules.SUPPORT_CAPACITY

	func producing_unit() -> bool:
		return not upgrading and not jobs.is_empty() and progress<1. and bay_phase==0 and not storage_full()

	func complete() -> bool:
		return built>=1.0

class Base:
	var ai := false
	var metal_cap := 500
	var power_cap := 500
	var ammo := 0
	var slots := 0
	var shields: Array[int] = []
	var second := Secondary.new("Titan gốc")
	var commander_skill: Forms
	var titan_skill := Forms.new("Titan gốc",true)
	var historical_top: Forms
	var historical_ground: Array[Forms] = []
	var historical_alternate: Array[Forms] = []
	var historical_form := ""
	var historical_form_time := 0.0
	var historical_clip := ""
	var skill := Rules.new_skill(Rules.CLASSIC)
	var variant := Rules.CLASSIC:
		set(value):
			variant = value
			skill = Rules.new_skill(value)
			var hero: String = Rules.TITANS[value]
			second = Secondary.new(hero) if Secondary.DATA.has(hero) else null
			commander_skill = Forms.new(hero,false) if Forms.commander_skills.has(hero) else null
			titan_skill = Forms.new(hero,true) if Forms.titan_skills.has(hero) else null
			historical_top = null
			historical_ground.clear()
			historical_alternate.clear()
			historical_form = ""
			historical_form_time = 0.0
			historical_clip = ""
			var slug: String = Rules.historical_slugs.get(value,"")
			if not slug.is_empty():
				var package := Rules.historical.packages[slug]
				commander_skill = package.create_skill("commander")
				historical_top = package.create_skill("titan",1)
				titan_skill = package.create_skill("titan",2)
				historical_ground.assign([historical_top,titan_skill])
				var alternate := "flight" if Rules.historical.titans[slug].get("has_flight_form",false) else "mounted"
				for slot in [1,2]:
					var alternate_skill := package.create_skill(alternate,slot)
					if alternate_skill:
						historical_alternate.append(alternate_skill)
	var metal := 500.0:
		set(value): metal = clampf(value,0.,metal_cap)
	var power := 500.0:
		set(value): power = clampf(value,0.,power_cap)
	var income := 0.0
	var generation := 0.0
	var drain := 0.0
	var build_drain := 0.0
	var rate := 1.0
	var commander: int
	var sites: Array[int] = []
	var units: Array[int] = []
	var workers: Array[int] = []
	var carriers: Array[int] = []
	var buildings: Array[int] = []
	var charging := 0.
	var produced := 0
	var kills := 0
	var queued := 0

var sides: Array[Base] = [Base.new(),Base.new()]
var bodies := {}
var builders: Array[Body] = []
var deposits: Array[Vector3] = []
var ore_positions := PackedVector3Array()
var owners := {}
var time := 0.0
var winner := -1
var difficulty := 1
var bot := Bot.new()
var terrain: Atlas
var nav: Navigation
var harbor: Harbor
var planet: int
var homes: Array = []   # [căn cứ phe xanh, căn cứ phe đỏ] của trận này
var strikes: Array[Dictionary] = []
var icbms: Array[Dictionary] = []
@warning_ignore("unused_private_class_variable")
var _icbm_serial := 0
var _serial := 0
class Flight:
	var target: int
	var source: int
	var origin: Vector3
	var left: float
	var damage: float
	var air: bool
	var bypass: bool
	var launched: float
	var team: int
	var point: Vector3
	var splash: bool
	var blast_radius: float
	var pierce: bool
	var rifle: bool
	var missile: bool

	func launch(shooter: Body,victim: Body,power: float,span: float,light: bool,blast: float,piercing: bool,now: float,rocket: bool) -> void:
		source = shooter.id
		origin = shooter.up
		target = victim.id
		damage = power
		left = span
		rifle = light
		missile = rocket
		team = shooter.team
		splash = shooter.kind==Rules.MORTAR
		blast_radius = blast
		pierce = piercing
		air = shooter.layer==Rules.AIR
		# Chỉ đạn từ máy bay cần theo dõi đường cắt vòm khiên.
		bypass = air and (shooter.cloaked or shooter.hidden or shooter.radar_revealed)
		point = shooter.center() if air else Vector3.ZERO
		launched = now

	# Cùng bố cục với Shot trong web_motion.c.
	func read(data: PackedFloat64Array,i: int) -> void:
		target = int(data[i])
		source = int(data[i+1])
		var flags := int(data[i+2])
		air = (flags&1)!=0
		bypass = (flags&2)!=0
		team = (flags>>2)&1
		rifle = (flags&8)!=0
		pierce = (flags&16)!=0
		splash = (flags&32)!=0
		missile = (flags&64)!=0
		damage = data[i+3]
		left = data[i+4]
		blast_radius = data[i+5]
		launched = data[i+6]
		origin = Vector3(data[i+7],data[i+8],data[i+9])
		point = Vector3(data[i+10],data[i+11],data[i+12])

const SHOT_SIZE := 13
var _web_shots := PackedFloat64Array()
var _batch_shots := false
var _shot_store
var _live_shots := 0
var _hit_record := Flight.new()

var projectiles_fired := 0
var radar_contacts := 0
var interceptions := 0
var cloak_hits := 0
var cloak_crossings := 0
var hidden_shots := 0
var cloak_damage := 0.
var _flights: Array[Flight] = []
var _arrived: Array[Flight] = []
var _spent: Array[Flight] = []
var _scan := 0.0
var _warning_until := 0.0
var debuff_until := 0.0

func _init(level:=1,map_id:=0,world: Atlas=null,landing: Array=[]) -> void:
	difficulty = level
	homes = landing.duplicate() if landing.size()==2 else Rules.HOMES.duplicate()
	planet = map_id
	terrain = world if world else load("res://battle/planet%d.res" % planet)
	nav = Navigation.new(terrain)
	harbor = Harbor.new(terrain)
	for team in 2:
		for offset in Rules.ORES:
			deposits.append(local(team,offset))
		var base := sides[team]
		base.commander = _spawn(team,Rules.COMMANDER,homes[team])
		set_ai(team,team==1)
		for j in 3:
			_spawn(team,Rules.DRONE,local(team,Vector2((j-1)*7+(2.5 if j==1 else 0.),-7.6 if j!=1 else -10.)))
		_spawn(team,0,local(team,Vector2(-5,5.4)))
		_spawn(team,3,local(team,Vector2(5.6,5.4)))
		_income(team)
	_scatter()
	for up in deposits:
		ore_positions.append(terrain.surface(up,1.9))
	bot.start(level)

func _scatter() -> void:
	# Pools are pre-spaced across categories, including a 61 m home exclusion.
	for g in Rules.Maps.POOLS.size():
		var group: Array = Rules.Maps.POOLS[g]
		var pool := range(group[0],group[1])
		pool.shuffle()
		var picked := 0
		for j in pool:
			if picked>=group[2]:
				break
			var point := terrain.points[terrain.veins[j]]
			if _near_home(point):
				continue
			deposits.append(point)
			picked += 1
		# Căn cứ mới có thể đè lên vài vỉa dựng sẵn: bù vỉa ở chỗ khác.
		while picked<group[2]:
			deposits.append(_spare_vein(g))
			picked += 1
	# Shift a seam-safe, pre-spaced layout between matches, keeping the three
	# coastal categories and never rejecting the final deposits on dense maps.
	for i in range(Rules.Maps.FIRST_COAST,deposits.size()):
		var up := deposits[i]
		var room := 16.
		for other in deposits:
			if other==up:
				continue
			room = minf(room,up.distance_to(other)*Sphere.R-Rules.SPACING-.01)
		if room<.4:
			continue
		var direction := Sphere.tangent(up,Vector3.RIGHT).rotated(up,randf()*TAU)
		var p := Sphere.point_on_sphere(up,direction*randf_range(.2,minf(5.,room)))
		if (Rules.Maps.offshore(i) and terrain.sample(p).x<Rules.Maps.SEA_LEVEL) or (not Rules.Maps.offshore(i) and flat(p,2.)):
			deposits[i] = p

func local(team: int,offset: Vector2) -> Vector3:
	return Rules.local_at(homes[team],homes[1-team],offset)

func _near_home(p: Vector3) -> bool:
	return Rules.dist(p,homes[0])<60. or Rules.dist(p,homes[1])<60.

# group: 0 ven bờ, 1 ngoài khơi, 2 đất liền (cùng thứ tự với Maps.POOLS).
func _spare_vein(group: int) -> Vector3:
	for spacing: float in [Rules.SPACING,20.,8.]:
		for attempt in 3000:
			var p := terrain.points[randi()%terrain.points.size()]
			if _near_home(p):
				continue
			var fits := terrain.sample(p).x<0 if group==1 else flat(p,2.)
			if fits and group==0:
				fits = _beside_water(p)
			if not fits:
				continue
			var crowded := false
			for other in deposits:
				if Rules.dist(p,other)<spacing:
					crowded = true
					break
			if not crowded:
				return p
	return terrain.points[terrain.veins[0]]

func _beside_water(p: Vector3) -> bool:
	var tangent := Sphere.tangent(p,Vector3.RIGHT)*14.
	for i in 8:
		if terrain.sample(Sphere.point_on_sphere(p,tangent.rotated(p,i*TAU/8))).x<0:
			return true
	return false

func deploy_reserves(team: int,count: int) -> void:
	# Optional starting forces for offline AI skirmishes. Normal duels start with five units.
	var total := mini(count,Rules.LIMIT-sides[team].units.size()-sides[team].queued)
	var start := sides[team].units.size()
	for j in 1500:
		if sides[team].units.size()-start>=total:
			break
		var offset := Vector2.from_angle(j*2.39996)*(25.+sqrt(j)*4.)
		var up := local(team,offset)
		var kind := j%5
		if nav.valid(Rules.layer(kind),up):
			_spawn(team,kind,up)


func _spawn(team: int, kind: int, normal: Vector3, site:=false, decoy:=false, facing:=Vector3.ZERO) -> int:
	var b := Body.new()
	b.decoy = decoy
	b.id = _serial
	_serial += 1
	b.up = normal.normalized()
	b.goal = b.up
	b.forward = Sphere.tangent(b.up,homes[1-team])
	if team==0:
		b.forward = Sphere.tangent(b.up,-Sphere.tangent(homes[0],homes[1]))
	if kind==Rules.DOCK:
		harbor.yards.append(b.id)
		b.forward = Sphere.tangent(b.up,facing)
	elif not facing.is_zero_approx():
		b.forward = Sphere.tangent(b.up,facing)
	b.team = team
	b.kind = kind
	if Installation.TYPES.has(kind):
		b.installation = Installation.new()
	if kind in Rules.FLEET:
		b.platform = Platform.new(kind)
		if _step_wasm and web_motion:
			_register_banks(b.platform)
		if kind in Rules.NAVAL_LINE:
			fleet.ships[b.id] = b
	if kind==Rules.VANGUARD:
		b.melee = Vanguard.new()
	elif kind==Rules.BURROWER:
		b.burrow = Burrower.new()
	elif kind==Rules.MISSILE_PAD:
		b.pad = MissilePad.new()
	if kind in [Rules.TANK,Rules.RECON]:
		b.turret = TankAim.new(kind==Rules.RECON)
	if kind>=Rules.SCOUT and kind<=Rules.SIEGE:
		b.mech = Mecha.new(kind)
	b.stops_to_fire = not b.turret and kind not in Rules.WALKERS
	b.vision_range = Rules.vision_range(kind)
	b.structure = Rules.building(kind)
	b.guns = Rules.weapon_set(kind)
	b.built = 0.0 if site else 1.0
	b.layer = Rules.layer(kind)
	b.maximum = Rules.HEALTH[kind]
	b.radius = Rules.RADIUS[kind]
	if b.mobile() or kind==Rules.COMMANDER:
		b.travel_speed = Rules.speed(kind)
	var floor_data := terrain.sample(normal)
	b.altitude = floor_data.y
	b.slope = floor_data.z
	if kind==Rules.MINE and floor_data.x<0:
		b.layer = Rules.WATER
	b.hp = Rules.HEALTH[kind]*(.20 if site else 1.0)
	bodies[b.id] = b
	if b.mobile():
		sides[team].units.append(b.id)
		if kind==Rules.DRONE:
			sides[team].workers.append(b.id)
			builders.append(b)
		elif kind==Rules.CARRIER:
			sides[team].carriers.append(b.id)
	elif Rules.building(kind):
		obstacles_dirty = true
		sides[team].buildings.append(b.id)
		if site:
			sides[team].sites.append(b.id)
	created.emit(b.id)
	return b.id

func building_ids(team: int,kind: int,finished:=true) -> Array[int]:
	var result: Array[int] = []
	for id in sides[team].buildings:
		var b: Body = bodies[id]
		if b.kind==kind and (not finished or b.complete()):
			result.append(id)
	return result

func spawn_historical_companion(team: int,point: Vector3,hp: float) -> int:
	var body := Body.new()
	body.id = _serial
	_serial += 1
	body.kind = Rules.DRONE
	body.team = team
	body.layer = Rules.AIR
	body.up = point
	body.goal = point
	body.forward = Sphere.tangent(point,Vector3.RIGHT)
	body.radius = 1.0
	body.hp = hp
	body.maximum = hp
	body.built = 1.0
	body.historical_companion = true
	bodies[body.id] = body
	created.emit(body.id)
	return body.id

func nearest_ore(point: Vector3) -> int:
	var best := -1
	var distance := Rules.SNAP
	for j in deposits.size():
		var d := Rules.dist(point,deposits[j])
		if d < distance:
			best = j
			distance = d
	return best

func commander(team: int) -> Body:
	return bodies.get(sides[team].commander)

func drones(team: int,idle:=false) -> Array[int]:
	var result: Array[int] = []
	for id in sides[team].workers:
		var unit: Body = bodies[id]
		if not idle or (unit.site<0 and unit.mend<0 and unit.mode==Rules.HOLD):
			result.append(id)
	return result

func flat(p: Vector3,r: float) -> bool:
	var floor_data := terrain.sample(p)
	if floor_data.x<0 or floor_data.z>.38:
		return false
	var tangent := Sphere.tangent(p,Vector3.RIGHT)*r
	for i in 8:
		var q := terrain.sample(Sphere.point_on_sphere(p,tangent.rotated(p,i*TAU/8)))
		if q.x<0 or absf(q.y-floor_data.y)>.86:
			return false
	return true

func occupied(p: Vector3,r: float,ignore:=-1) -> bool:
	for base in sides:
		var cmd: Body = bodies.get(base.commander)
		if cmd and cmd.id!=ignore and Rules.dist(p,cmd.up)<r+cmd.radius+.75:
			return true
		for id in base.buildings:
			var wall: Body = bodies[id]
			if id!=ignore and Rules.dist(p,wall.up)<r+wall.radius+.75:
				return true
	return false

func placement(team: int,kind: int,point: Vector3) -> Dictionary:
	var info := {"point":point,"ore":-1,"error":""}
	var base := sides[team]
	if not Rules.building(kind) or point.is_zero_approx():
		info.error = "Hãy chọn một điểm trên hành tinh."
		return info
	if kind==Rules.MINE:
		info.ore = nearest_ore(point)
		if info.ore<0:
			info.error = "Chọn vỉa vàng trên đất hoặc vỉa xanh ngoài khơi."
			return info
		info.point = deposits[info.ore]
		if owners.has(info.ore):
			info.error = "Vỉa này đã có mỏ."
			return info
	elif kind==Rules.DOCK:
		info = harbor.site(self,point)
		if info.error!="":
			return info
	elif not flat(point,Rules.RADIUS[kind]):
		info.error = "Cần vùng đất bằng phẳng, đủ rộng."
		return info
	if kind in [Rules.MISSILE_PAD,Rules.MISSILEWORKS,Rules.AIRBASE,Rules.SUPPORT_FACTORY,Rules.FACTORY]:
		info.forward = Sphere.tangent(info.point,-Sphere.tangent(homes[0],homes[1]) if team==0 else homes[1-team])
	if kind==Rules.BARRACKS:
		var base_dir := Sphere.tangent(info.point,-Sphere.tangent(homes[0],homes[1]) if team==0 else homes[1-team])
		var chosen := Vector3.ZERO
		for step in 8:
			var ang := (0. if step==0 else ceilf(step*.5)*TAU/8.*(-1. if step%2 else 1.))
			var dir := base_dir.rotated(info.point,ang)
			var ex := RobotFactory.exit_world(info.point,dir)
			var width: float = Rules.RADIUS[Rules.HEXAPOD]
			var apron := RobotFactory.apron_world(info.point,dir,width)
			if _exit_clear(ex,apron,width,-1) and not _ramp_reserved(apron,width):
				chosen = dir
				break
		info.forward = base_dir if chosen.is_zero_approx() else chosen
		if chosen.is_zero_approx():
			info.error = "Cần vùng trống phía trước cầu đổ bộ để xuất quân."
			return info
	if kind!=Rules.MINE and nearest_ore(info.point)>=0:
		info.error = "Giữ vỉa quặng cho mỏ kim loại."
	elif kind!=Rules.DOCK and harbor.reserved(self,info.point,Rules.RADIUS[kind],-1,Harbor.BUILD_GAP):
		info.error = Harbor.BLOCKED
	elif _ramp_reserved(info.point,Rules.RADIUS[kind]):
		info.error = "Cần để trống vùng cầu đổ bộ phía trước Nhà máy Robot."
	elif occupied(info.point,Rules.RADIUS[kind]):
		info.error = "Vị trí quá sát công trình khác."
	elif base.workers.is_empty() and (kind!=Rules.SUPPORT_FACTORY or not can_rescue(team)):
		info.error = "Cần drone từ Xưởng hỗ trợ hoặc Commander dạng trụ để dựng xưởng khẩn cấp."
	elif base.sites.size()>=Rules.QUEUE and not (kind==Rules.SUPPORT_FACTORY and can_rescue(team)):
		info.error = "Đã có 8 công trình chờ hoàn thành."
	elif base.metal<Rules.PRICE[kind]:
		info.error = "Thiếu %d kim loại." % ceili(Rules.PRICE[kind]-base.metal)
	return info

func _ramp_reserved(p: Vector3,radius: float,ignore:=-1) -> bool:
	for base in sides:
		for id in base.buildings:
			if id==ignore:
				continue
			var b: Body = bodies[id]
			if b.kind!=Rules.BARRACKS:
				continue
			var ex := RobotFactory.exit_world(b.up,b.forward)
			var width: float = Rules.RADIUS[Rules.HEXAPOD]
			var apron := RobotFactory.apron_world(b.up,b.forward,width)
			var nearest := Geometry3D.get_closest_point_to_segment(p,ex,apron)
			if p.distance_to(nearest)*Sphere.R<radius+width+.8:
				return true
	return false

func _detach(worker: Body) -> void:
	if bodies.has(worker.site):
		bodies[worker.site].builders.erase(worker.id)
	worker.site = -1
	worker.mend = -1
	worker.mode = Rules.HOLD
	worker.moving = false

func assist(team: int,ids: Array,id: int) -> int:
	var task: Body = bodies.get(id)
	if not task or task.team!=team or task.complete():
		return 0
	var count := 0
	for uid in ids:
		var worker: Body = bodies.get(uid)
		if not worker or worker.team!=team or worker.kind!=Rules.DRONE:
			continue
		count += _assign(worker,task,true)
	return count

# Drone đang bận thì xếp việc mới vào hàng đợi, rảnh thì nhận việc ngay.
func _assign(worker: Body,task: Body,build: bool) -> int:
	if worker.site==task.id or worker.mend==task.id or worker.queue.has(task.id):
		return 0
	if worker.site>=0 or worker.mend>=0:
		worker.queue.append(task.id)
		return 1
	_begin(worker,task,build)
	return 1

func _begin(worker: Body,task: Body,build: bool) -> void:
	_detach(worker)
	if build:
		worker.site = task.id
		task.builders.append(worker.id)
		task.waiting = false
	else:
		worker.mend = task.id
	worker.mode = Rules.TRAVEL
	worker.goal = task.up
	worker.path = PackedVector3Array([task.up])
	worker.waypoint = 0

# Hết việc hiện tại thì chuyển sang việc đã bấm trước đó, bỏ qua mục tiêu vô dụng.
func _next_task(b: Body) -> void:
	_detach(b)
	while not b.queue.is_empty():
		var id: int = b.queue.pop_front()
		var task: Body = bodies.get(id)
		if not task or task.team!=b.team or task.riding>=0:
			continue
		if task.complete():
			if task.hp<task.maximum or task.upgrading:
				_begin(b,task,false)
				return
		else:
			_begin(b,task,true)
			return

const REPAIR := 2.0            # HP mỗi giây cho mỗi drone
const WORK_RANGE := 6.0        # drone phải ở trong tầm này (tính từ mép mục tiêu)
# Số giây nâng lên [cấp 2, cấp 3] khi không có drone. Công trình càng quan trọng càng lâu.
const UPGRADE_SECONDS := {
	Rules.MINE: [60.0, 120.0],
	Rules.POWER: [75.0, 150.0],
	Rules.DOCK: [105.0, 210.0],
	Rules.FACTORY: [120.0, 240.0],
	Rules.SUPPORT_FACTORY: [120.0, 240.0],
	Rules.BARRACKS: [120.0, 240.0],
	Rules.MISSILE_PAD: [120.0, 240.0],
	15: [60.,120.],
	16: [120.,240.],
	17: [120.,240.],
	18: [60.,120.],
	19: [60.,120.],
	20: [60.,120.],
	21: [60.,120.],
	22: [60.,120.],
	23: [60.,120.],
	24: [60.,120.],
}
const DRONE_BONUS := 2.0       # mỗi drone làm đồng hồ trôi thêm 2 giây mỗi giây


func repair(team: int,ids: Array,id: int) -> int:
	var target: Body = bodies.get(id)
	if winner>=0 or not target or target.team!=team or target.riding>=0 or not target.complete() or (target.hp>=target.maximum and not target.upgrading):
		return 0
	var count := 0
	for uid in ids:
		var worker: Body = bodies.get(uid)
		if not worker or uid==id or worker.team!=team or worker.kind!=Rules.DRONE:
			continue
		count += _assign(worker,target,false)
	return count

func _mend(dt: float) -> void:
	for b in builders:
		if b.mend<0:
			continue
		var target: Body = bodies.get(b.mend)
		if not target or target.riding>=0 or (target.hp>=target.maximum and not target.upgrading):
			_next_task(b)
			continue
		var distance := Rules.dist(b.up,target.up)
		# Trong tầm làm việc thì hồi máu. Nhiều drone thì cộng dồn.
		if distance<=target.radius+WORK_RANGE:
			target.hp = minf(target.maximum,target.hp+REPAIR*dt*target.healing_scale(time))
		if distance<=target.radius+WORK_RANGE*.7:
			b.mode = Rules.HOLD
			b.moving = false
		else:
			b.mode = Rules.TRAVEL
			b.goal = target.up
			b.path = PackedVector3Array([target.up])
			b.waypoint = 0

func _dispatch(team: int) -> void:
	var idle := drones(team,true)
	for id in sides[team].sites:
		if idle.is_empty():
			return
		var task: Body = bodies[id]
		if not task.waiting:
			continue
		var closest := idle[0]
		for uid in idle:
			if task.up.distance_squared_to(bodies[uid].up)<task.up.distance_squared_to(bodies[closest].up):
				closest = uid
		assist(team,[closest],id)
		idle.erase(closest)

func construct(team: int,kind: int,point: Vector3,workers: Array=[]) -> String:
	if winner>=0:
		return "Trận đấu đã kết thúc."
	var check := placement(team,kind,point)
	if check.error!="":
		return check.error
	var emergency := kind==Rules.SUPPORT_FACTORY and can_rescue(team)
	if not emergency and kind not in [Rules.MINE,Rules.POWER,Rules.BATTERY,Rules.DEPOT] and _saving(team,Rules.PRICE[kind]):
		return "Đang để dành kim loại cho Commander."
	sides[team].metal -= Rules.PRICE[kind]
	var id := _spawn(team,kind,check.point,true,false,check.get("forward",Vector3.ZERO))
	var task: Body = bodies[id]
	if check.ore>=0:
		task.ore = check.ore
		owners[check.ore] = id
		for side_i in 2:
			_income(side_i)
	if not emergency and assist(team,workers,id)==0:
		task.waiting = true
		_dispatch(team)
	return ""

func factories(team: int) -> Array[int]:
	var result := building_ids(team,Rules.FACTORY)
	result.append_array(building_ids(team,Rules.DOCK))
	result.append_array(building_ids(team,Rules.AIRBASE))
	result.append_array(building_ids(team,Rules.BARRACKS))
	result.append_array(building_ids(team,Rules.SUPPORT_FACTORY))
	result.append_array(sides[team].carriers)
	return result

func can_rescue(team: int) -> bool:
	if not sides[team].workers.is_empty() or winner>=0:
		return false
	var cmd := commander(team)
	return cmd!=null and not cmd.titan and cmd.transition<=0. and building_ids(team,Rules.SUPPORT_FACTORY,false).is_empty()

func toggle_storage(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	if winner>=0 or not b or b.team!=team or b.kind!=Rules.SUPPORT_FACTORY or not b.complete() or b.demolishing:
		return "Xưởng hỗ trợ chưa sẵn sàng."
	b.hold_output = not b.hold_output
	return "Giữ quân trong kho." if b.hold_output else "Tự xuất quân từ kho."

const ROLLOUT_SECONDS := 3.

func _rollout(yard: Body,uid: int) -> void:
	yard.rollout_start = time
	yard.rollout_unit = uid
	bodies[uid].launch_yard = yard.id

# Quân cất kho vẫn giữ chỗ trong giới hạn quân số, không trả tiền lần hai.
func release_support(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	if winner>=0 or not b or b.team!=team or b.kind!=Rules.SUPPORT_FACTORY or not b.complete() or b.demolishing or b.upgrading:
		return "Xưởng hỗ trợ chưa sẵn sàng."
	if b.stored.is_empty():
		return "Kho trống."
	if time-b.rollout_start<ROLLOUT_SECONDS:
		return "Đợi cửa xưởng đóng lại."
	var kind := b.stored[0]
	var dest := _rally_point(b,kind)
	if dest.is_zero_approx():
		return "Cửa xưởng đang bị chặn."
	b.stored.pop_front()
	sides[team].queued -= 1
	_rollout(b,_spawn(team,kind,dest,false,false,b.forward))
	return ""

func train(team: int,factory: int,kind: int) -> String:
	var b: Body = bodies.get(factory)
	if winner>=0 or not b or b.team!=team or not b.complete() or b.demolishing:
		return "Chọn nhà máy đã hoàn thành."
	var allowed := b.kind in Rules.PLANTS and kind in Rules.line(b.kind)
	if not allowed:
		return "Chọn đúng loại nhà máy để sản xuất."
	if b.kind==Rules.DOCK:
		var denial := harbor.restriction(b,kind)
		if not denial.is_empty():
			return denial
	var base := sides[team]
	if b.jobs.size()>=Rules.QUEUE:
		return "Hàng đợi đã đủ 8 robot."
	if base.units.size()+base.queued>=Rules.LIMIT:
		return "Đã đạt giới hạn quân số."
	if not (kind==Rules.DRONE and base.workers.is_empty()) and _saving(team,Rules.PRICE[kind]):
		return "Đang để dành kim loại cho Commander."
	if base.metal < Rules.PRICE[kind]:
		return "Thiếu %d kim loại." % ceili(Rules.PRICE[kind]-base.metal)
	base.metal -= Rules.PRICE[kind]
	base.queued += 1
	b.jobs.append(kind)
	return ""

func cancel(team: int,id: int) -> void:
	var b: Body = bodies.get(id)
	if not b or b.team!=team or winner>=0:
		return
	var base := sides[team]
	if b.demolishing:
		b.demolishing = false
		b.demolish_progress = 0.
		_income(team)
	elif b.pad and b.pad.state==MissilePad.PRODUCING and not b.upgrading:
		b.pad.cancel_produce(self,b)
	elif b.orders>0 and not b.upgrading:
		base.metal += Rules.MISSILE_METAL
		base.power += b.queued_power.pop_back()
	elif b.fabricating and not b.upgrading:
		b.auto_missile = false # nếu không, dây chuyền tự đặt lại ngay
		base.metal += Rules.MISSILE_METAL*(1.-b.progress)
		base.power += b.missile_paid*(1.-b.progress)
		b.fabricating = false
		b.work_active = false
		b.progress = 0.
	elif not b.complete():
		base.metal += Rules.PRICE[b.kind]*(1.-b.built)
		_erase(b,false)
	elif b.upgrading:
		base.metal += Rules.PRICE[b.kind]*b.level*(1.-b.upgrade_progress)
		b.upgrading = false
		b.upgrade_progress = 0.
	elif b.kind in [Rules.AIRBASE,Rules.CARRIER] and b.bay_phase==1 and b.jobs.size()==1:
		return # máy bay đã lắp xong và đang lăn trên đường băng
	elif not b.jobs.is_empty():
		var kind: int = b.jobs.pop_back()
		base.queued -= 1
		base.metal += Rules.PRICE[kind]*(1.-b.progress if b.jobs.is_empty() else 1.)
		if b.jobs.is_empty():
			b.progress = 0.
			b.work_active = false
			if b.kind==Rules.BARRACKS and b.bay_phase==1:
				b.bay_phase = 3
				b.bay_timer = time+RobotFactory.FOLD_SECONDS
			
func demolish_seconds(b: Body) -> float:
	return maxf(1.,Rules.SECONDS[b.kind]*maxf(.2,b.built))
	
func demolish_refund(b: Body) -> float:
	var invested: float = Rules.PRICE[b.kind]*b.built
	for lvl in range(1,b.level):
		invested += Rules.PRICE[b.kind]*lvl
	return invested*.25

func demolish(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	if winner>=0 or not b or b.team!=team or not Rules.building(b.kind):
		return "Chọn công trình của bạn để tháo dỡ."
	if b.demolishing:
		return "Công trình này đang được tháo dỡ."
	var base := sides[team]
	if b.upgrading:
		base.metal += Rules.PRICE[b.kind]*b.level*(1.-b.upgrade_progress)
		b.upgrading = false
		b.upgrade_progress = 0.
	if b.pad and b.pad.state==MissilePad.PRODUCING:
		b.pad.cancel_produce(self,b)
	if not b.jobs.is_empty():
		for j in b.jobs.size():
			var kind: int = b.jobs[j]
			base.metal += Rules.PRICE[kind]*(1.-b.progress if j==0 else 1.)
		base.queued -= b.jobs.size()
		b.jobs.clear()
		b.work_active = false
		b.progress = 0.
	if b.kind==Rules.AIRBASE:
		b.bay_phase = 0
	b.demolishing = true
	b.demolish_progress = 0.
	_income(team)
	return ""
	
func upgrade_cost(b: Body) -> int:
	if not b or not b.complete() or b.upgrading or b.demolishing or not Rules.building(b.kind) or b.level>=3:
		return 0
	return Rules.PRICE[b.kind]*b.level

func upgrade(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	if b and b.upgrading:
		return "Công trình này đang được nâng cấp."
	var cost := upgrade_cost(b)
	if winner>=0 or not b or b.team!=team or cost==0:
		return "Chọn công trình đã hoàn thành dưới cấp 3."
	if sides[team].metal<cost:
		return "Cần %d kim loại để nâng cấp." % cost
	sides[team].metal -= cost
	b.upgrading = true
	b.upgrade_progress = 0.
	return ""

const EMP_RESOURCE_PENALTY := 0.35

func _income(team: int) -> void:
	var base := sides[team]
	var mult: float = Rules.AI_INCOME[difficulty] if team==1 else 1.
	capacity(team)
	var cmd := commander(team)
	var cmd_emp := (1.0 - EMP_RESOURCE_PENALTY) if cmd.emp_until > time else 1.0
	base.income = maxf(0.0,cmd.commander_metal()*cmd_emp)
	base.generation = maxf(0.0,cmd.commander_power()*cmd_emp)
	for id in building_ids(team,Rules.MINE):
		if not bodies[id].demolishing:
			var emp_scale := (1.0 - EMP_RESOURCE_PENALTY) if bodies[id].emp_until > time else 1.0
			base.income += Rules.METAL_MINE*bodies[id].level*mult*emp_scale
	for id in building_ids(team,Rules.POWER):
		if not bodies[id].demolishing:
			var emp_scale := (1.0 - EMP_RESOURCE_PENALTY) if bodies[id].emp_until > time else 1.0
			base.generation += Rules.POWER_PLANT*bodies[id].level*mult*emp_scale
	var vein_counts := {}
	for uid in base.units:
		var u: Body = bodies.get(uid)
		if not u or not u.burrow or not u.burrow.is_mining():
			continue
		var vein := u.burrow.ore_id
		if vein<0 or vein>=deposits.size() or owners.has(vein):
			continue
		var used: int = vein_counts.get(vein,0)
		if used>=Rules.BURROWER_MAX_PER_VEIN:
			continue
		vein_counts[vein] = used+1
		var emp_scale := (1.0 - EMP_RESOURCE_PENALTY) if u.emp_until > time else 1.0
		base.income += Rules.BURROWER_RATE*mult*emp_scale

func mine_ore(team: int,ids: Array,ore_id: int) -> Dictionary:
	var assigned := 0
	var overflow := 0
	var last_error := ""
	for uid in ids:
		var b: Body = bodies.get(uid)
		if not b or b.team!=team or b.riding>=0 or b.hp<=0. or not b.burrow:
			continue
		var err := b.burrow.assign_vein(self,b,ore_id)
		if err.is_empty():
			assigned += 1
		else:
			last_error = err
			if b.burrow.auto_mine:
				var alt := b.burrow.find_free_vein(self,b,ore_id)
				if alt>=0 and b.burrow.assign_vein(self,b,alt,true).is_empty():
					overflow += 1
	return {"assigned":assigned,"overflow":overflow,"error":last_error}

func toggle_auto_mine(team: int,ids: Array) -> Dictionary:
	var group: Array[Body] = []
	var enable := false
	for uid in ids:
		var b: Body = bodies.get(uid)
		if b and b.team==team and b.riding<0 and b.hp>0. and b.burrow:
			group.append(b)
			if not b.burrow.auto_mine:
				enable = true
	var assigned := 0
	for b in group:
		b.burrow.auto_mine = enable
		if enable and not b.burrow.is_harvesting() and b.mode==Rules.HOLD and b.under_fire<=time:
			var vein := b.burrow.find_free_vein(self,b)
			if vein>=0 and b.burrow.assign_vein(self,b,vein,true).is_empty():
				assigned += 1
	return {"enabled":enable,"count":group.size(),"assigned":assigned}

const SERVICE_SEARCH_SECONDS := .1

func _needs_service(target: Body) -> bool:
	return target.demolishing or not target.complete() or target.upgrading or target.hp<target.maximum

func _can_service(tower: Body, target: Body) -> bool:
	return target!=null and tower!=target and target.team==tower.team and target.riding<0 and target.hp>0. and _needs_service(target) and Rules.dist(tower.up,target.up)<=Rules.SERVICE_RANGE

func direct_stations(team: int,ids: Array,id: int) -> String:
	var target: Body = bodies.get(id)
	if winner>=0 or not target or target.team!=team or target.riding>=0:
		return "Chọn mục tiêu đồng minh hợp lệ."
	if not _needs_service(target):
		return "Mục tiêu đầy máu. Chọn công trình và nhấn U để nâng cấp." if upgrade_cost(target)>0 else "Mục tiêu đã đầy máu."
	var count := 0
	for uid in ids:
		var tower: Body = bodies.get(uid)
		if not tower or tower.team!=team or tower.kind!=Rules.REPAIR or not tower.complete() or tower.demolishing or not _can_service(tower,target):
			continue
		if tower.service_target!=id:
			tower.service_target = id
			tower.service_active = false
		count += 1
	if count==0:
		return "Trạm không thể tự hỗ trợ." if ids.size()==1 and ids[0]==id else "Ngoài tầm 22 m. Trạm giữ việc hiện tại."
	return "%d/%d trạm %s %s" % [count,ids.size(),target.service_task(),Rules.NAMES[target.kind]]

func _stations(team: int) -> Array[Body]:
	var result: Array[Body] = []
	var base := sides[team]
	# Các trạm cùng quét trong một nhịp dùng chung danh sách việc của phe.
	var candidates: Array[Body] = []
	var scanned := false
	for id in building_ids(team,Rules.REPAIR):
		var tower: Body = bodies[id]
		if base.power<=0. or tower.stunned>time:
			tower.service_active = false
			continue
		if tower.demolishing:
			tower.service_target = -1
			tower.service_active = false
			continue
		var target: Body = bodies.get(tower.service_target)
		if not _can_service(tower,target):
			tower.service_active = false
			if tower.service_target<0 and time+.000001<tower.next_search:
				continue
			tower.service_target = -1
			tower.next_search = time+SERVICE_SEARCH_SECONDS
			if not scanned:
				for body: Body in bodies.values():
					if body.team==team and _needs_service(body):
						candidates.append(body)
				scanned = true
			var best := INF
			for candidate in candidates:
				if not _can_service(tower,candidate):
					continue
				var d := tower.up.distance_squared_to(candidate.up)
				if d<best:
					best = d
					tower.service_target = candidate.id
					target = candidate
			if tower.service_target<0:
				continue
		if target.demolishing or not target.complete() or target.upgrading:
			tower.service_active = true
			result.append(tower)
			continue
		# Nhận mục tiêu ngay, không đặt lại thời gian hồi khi đổi lệnh.
		tower.service_active = base.power>=4.
		if not tower.service_active or time+.000001<tower.next_pulse:
			continue
		var interval := 1./tower.service_speed()
		tower.next_pulse = (tower.next_pulse if tower.next_pulse>time-.1 else time)+interval
		target.hp = minf(target.maximum,target.hp+tower.pulse_hp()*target.healing_scale(time))
		base.power -= 4.
	return result

func _economy(team: int,dt: float) -> void:
	var base := sides[team]
	base.metal += base.income*dt
	base.drain = 0.
	var build_drain := 0.
	if not base.sites.is_empty():
		_dispatch(team)
	var active := {}
	var stations := _stations(team)
	for id in base.sites:
		var site: Body = bodies[id]
		site.work_active = false
		if site.demolishing:
			continue
		var n := 0.
		# Commander hỗ trợ duy nhất xưởng cứu hộ khi mất toàn bộ đội xây dựng.
		if site.kind==Rules.SUPPORT_FACTORY and base.workers.is_empty() and not commander(team).titan and building_ids(team,Rules.SUPPORT_FACTORY).is_empty():
			n = 1.
		for uid in site.builders:
			if Rules.dist(bodies[uid].up,site.up)<=site.radius+WORK_RANGE:
				n += 1
		for station in stations:
			if station.service_target==id:
				n += station.service_assist()
		if n>0:
			active[id] = n
			build_drain += Rules.DRAIN[site.kind]*n
	var plants := factories(team)
	for id in plants:
		var b: Body = bodies[id]
		if b.producing_unit():
			base.drain += Rules.DRAIN[b.jobs.front()]
	# Đồng hồ nâng cấp tự chạy 1 giây/giây, mỗi drone trong tầm cộng thêm DRONE_BONUS.
	var upgrades := {}
	for id in base.buildings:
		var target: Body = bodies[id]
		if not target.upgrading:
			continue
		var helpers := 0.
		for station in stations:
			if station.service_target==id:
				helpers += station.service_assist()/DRONE_BONUS
		for uid in base.workers:
			var worker: Body = bodies[uid]
			if worker.mend==id and Rules.dist(worker.up,target.up)<=target.radius+WORK_RANGE:
				helpers += 1
		upgrades[id] = 1.+DRONE_BONUS*helpers
		base.drain += Rules.DRAIN[target.kind]*(1+helpers)
	var demand := dt*base.drain
	base.power += dt*base.generation
	base.rate = minf(1.,base.power/demand) if demand>0 else 1.
	base.power = maxf(0.,base.power-demand*base.rate)
	# Thi công chỉ dùng phần điện còn lại: cạn kho làm chậm việc xây, không kéo sản xuất.
	base.build_drain = build_drain
	var build := dt*build_drain
	var build_rate := minf(1.,base.power/build) if build>0 else 1.
	base.power = maxf(0.,base.power-build*build_rate)
	_charge(team,dt)
	for id in building_ids(team,Rules.MISSILEWORKS):
		_missile_line(team,bodies[id],dt)
	for id in building_ids(team,Rules.MISSILE_PAD,false):
		var pad_body: Body = bodies.get(id)
		if pad_body and pad_body.pad:
			pad_body.pad.step(self,pad_body,dt)
	var work := dt*base.rate
	var build_work := dt*build_rate
	for tower in stations:
		var job: Body = bodies[tower.service_target]
		tower.service_active = work>0. if job.upgrading or job.demolishing else build_work>0.
	for id in upgrades:
		var target: Body = bodies[id]
		target.upgrade_speed = upgrades[id]*base.rate
		target.upgrade_progress += work*upgrades[id]/UPGRADE_SECONDS[target.kind][target.level-1]
		if target.upgrade_progress>=1.:
			target.upgrading = false
			target.upgrade_progress = 0.
			
			var hp_bonus := target.maximum * (1. if target.kind==Rules.REPAIR else .5)
			target.maximum += hp_bonus
			target.hp += hp_bonus
			target.level += 1
			for gun: Array in target.guns.values():
				gun[2] *= 1.25
			
			_income(team)
			if team==0:
				message.emit("%s đã lên cấp %d." % [Rules.NAMES[target.kind],target.level])
	for id in active:
		var site: Body = bodies[id]
		if site.demolishing:
			continue
		var step := minf(1.-site.built,build_work*active[id]/Rules.SECONDS[site.kind])
		site.work_active = step>0.
		site.built = minf(1.,site.built+step)
		site.hp = minf(site.maximum,site.hp+.80*site.maximum*step)
		if site.complete():
			base.sites.erase(id)
			for uid in site.builders.duplicate():
				_next_task(bodies[uid])
			_income(team)
			if team==0:
				message.emit("Đã hoàn thành %s." % Rules.NAMES[site.kind])
	for id in plants:
		var b: Body = bodies[id]
		b.work_active = false
		if b.rollout_unit>=0 and time-b.rollout_start>=ROLLOUT_SECONDS:
			if bodies.has(b.rollout_unit):
				bodies[b.rollout_unit].launch_yard = -1
			b.rollout_unit = -1
		if b.kind==Rules.SUPPORT_FACTORY and not b.hold_output and not b.stored.is_empty() and time>=b.launch_retry:
			if release_support(team,id)!="":
				b.launch_retry = time+Harbor.RETRY
		if b.kind==Rules.BARRACKS and b.bay_phase>0:
			if b.bay_phase==1:
				if b.jobs.is_empty() or b.demolishing:
					b.bay_phase = 3
					b.bay_timer = time+RobotFactory.FOLD_SECONDS
				elif not upgrades.has(id) and time>=maxf(b.bay_timer,b.launch_retry):
					@warning_ignore("confusable_local_declaration")
					var kind: int = b.jobs.front()
					var rally := _rally_point(b,kind)
					if rally.is_zero_approx():
						b.launch_retry = time+Harbor.RETRY
						continue
					b.progress = 0.
					b.jobs.pop_front()
					base.queued -= 1
					base.produced += 1
					var sp := RobotFactory.spawn_world(b.up,b.forward)
					var ex := RobotFactory.apron_world(b.up,b.forward,Rules.RADIUS[kind])
					var uid := _spawn(team,kind,sp,false,false,b.forward)
					var unit: Body = bodies[uid]
					unit.staging = b.id
					unit.mode = Rules.TRAVEL
					unit.goal = rally
					unit.waypoint = 0
					unit.focus = -1
					unit.forward = Sphere.tangent(unit.up,ex)
					unit.path = PackedVector3Array([ex,rally])
					b.bay_phase = 2
					b.bay_unit = uid
					if team==0:
						message.emit("%s đã sẵn sàng." % Rules.NAMES[kind])
			elif b.bay_phase==2:
				var u: Body = bodies.get(b.bay_unit)
				var cleared := not u or u.hp<=0. or u.staging!=b.id or u.waypoint>=1
				if cleared:
					if u and u.staging==b.id:
						u.staging = -1
					b.bay_unit = -1
					b.bay_phase = 3
					b.bay_timer = time+RobotFactory.FOLD_SECONDS
			elif b.bay_phase==3 and time>=b.bay_timer:
				b.bay_phase = 0
			continue
		if b.kind in [Rules.AIRBASE,Rules.CARRIER] and b.bay_phase>0:
			_air_bay(team,b)
			continue
		if b.jobs.is_empty() or upgrades.has(id) or b.storage_full():
			continue
		var kind: int = b.jobs.front()
		if b.progress<1.:
			b.progress += work*(1.0-clampf(b.historical_modifier("production_penalty",time),0,1))/b.training_seconds(kind)
			b.work_active = work>0. and b.progress<1.-.0000001
			if b.progress>=1.-.0000001:
				b.progress = 1.
				# Tick vừa gia công đã trả điện. Hiển thị tải hiện tại ngay khi chờ lối ra.
				base.drain = maxf(0.,base.drain-Rules.DRAIN[kind])
		if b.progress>=1. and time>=b.launch_retry:
			if b.kind in [Rules.AIRBASE,Rules.CARRIER]:
				b.bay_phase = 1
				b.bay_timer = time+_deploy_seconds(b)
				continue
			if b.kind==Rules.BARRACKS:
				if _rally_point(b,kind).is_zero_approx():
					b.launch_retry = time+Harbor.RETRY
					continue
				b.bay_phase = 1
				b.bay_timer = time+RobotFactory.DEPLOY_SECONDS
				continue
			if b.kind==Rules.SUPPORT_FACTORY and (b.hold_output or not b.stored.is_empty() or time-b.rollout_start<ROLLOUT_SECONDS):
				b.stored.append(b.jobs.pop_front())
				base.produced += 1
				b.progress = 0.
				continue
			var naval := b.kind==Rules.DOCK and Rules.layer(kind)==Rules.WATER
			var route := harbor.departure(self,b,kind) if naval else PackedVector3Array()
			var next := Harbor.pos(b.up,b.forward,Harbor.launch_distance(kind)) if naval else _rally_point(b,kind)
			if (naval and route.is_empty()) or next.is_zero_approx():
				b.launch_retry = time+Harbor.RETRY
				continue
			b.progress = 0.
			b.jobs.pop_front()
			base.queued -= 1
			base.produced += 1
			var uid := _spawn(team,kind,next)
			_rollout(b,uid)
			if naval:
				harbor.stage(bodies[uid],b,route)
			if team==0:
				message.emit("%s đã sẵn sàng." % Rules.NAMES[kind])
	for id in base.buildings.duplicate():
		var target: Body = bodies.get(id)
		if not target or not target.demolishing:
			continue
		var assisted := 0.
		for station in stations:
			if station.service_target==id:
				assisted += station.service_assist()
		target.demolish_progress += (dt+work*assisted)/demolish_seconds(target)
		if target.demolish_progress>=1.:
			var removed_name: String = Rules.NAMES[target.kind]
			var refund := demolish_refund(target)
			if not target.complete():
				refund += Rules.PRICE[target.kind]*(1.-target.built)
			base.metal += refund
			_erase(target,false)
			if team==0:
				message.emit("Đã tháo dỡ %s (+%d KL)." % [removed_name,roundi(refund)])

func _deploy_seconds(plant: Body) -> float:
	return 1.5 if plant.kind==Rules.CARRIER else Rules.AIR_DEPLOY_SECONDS

# Chuỗi cất cánh: 1 = deploy (sinh đơn vị ở 90%), 2 = phần còn lại của deploy, 3 = fold.
func _air_bay(team: int,plant: Body) -> void:
	if plant.bay_phase==1:
		if time>=plant.bay_timer-_deploy_seconds(plant)*(1.-Rules.AIR_SPAWN_AT):
			if not plant.jobs.is_empty():
				_take_off(team,plant,plant.jobs.pop_front())
			plant.bay_phase = 2
	elif time>=plant.bay_timer:
		if plant.bay_phase==2:
			plant.bay_phase = 3
			plant.bay_timer = time+(1.5 if plant.kind==Rules.CARRIER else Rules.AIR_FOLD_SECONDS)
		else:
			plant.bay_phase = 0

func _take_off(team: int,plant: Body,kind: int) -> void:
	var base := sides[team]
	plant.progress = 0.
	base.queued -= 1
	base.produced += 1
	var exit := plant.exit_up
	var height := plant.exit_height
	var origin := plant.up
	if plant.kind==Rules.CARRIER:
		origin = Sphere.point_on_sphere(plant.up,plant.forward*28.8+plant.up.cross(plant.forward)*4.44)
		exit = origin
		height = 16.08
	elif exit.is_zero_approx():
		exit = Sphere.point_on_sphere(plant.up,plant.forward*Rules.AIR_EXIT.x)
		height = Rules.AIR_EXIT.y
	if kind==Rules.HEAVY_FIGHTER:
		height += 1.5
		exit = Sphere.point_on_sphere(exit,plant.forward*2.)
	var uid := _spawn(team,kind,exit,false,false,plant.forward)
	var unit: Body = bodies[uid]
	unit.forward = Sphere.tangent(unit.up,Sphere.point_on_sphere(origin,plant.forward*Rules.AIR_RALLY))
	takeoffs.append([uid,height])
	var side := plant.forward.cross(plant.up).normalized()
	var lane := float(base.produced%5-2)*4.
	var rally_at := Sphere.point_on_sphere(origin,plant.forward*Rules.AIR_RALLY+side*lane)
	order(team,[uid],Rules.TRAVEL,rally_at)
	if team==0:
		message.emit("%s đã sẵn sàng." % Rules.NAMES[kind])

func _rally_point(factory: Body,kind: int) -> Vector3:
	var best := Vector3.ZERO
	var margin := -INF
	var layer := Rules.layer(kind)
	if factory.kind==Rules.DOCK and layer==Rules.WATER:
		var route := harbor.departure(self,factory,kind)
		return Vector3.ZERO if route.is_empty() else route[-1]
	if factory.kind==Rules.BARRACKS:
		return _robot_rally(factory,Rules.RADIUS[kind])
	var center := factory.up
	for i in 25:
		var band := floori(float(i)/12.)
		var lane := ceili((i%12)*.5)*(-1 if i%2 else 1)
		var tangent := Sphere.tangent(center,factory.forward).rotated(center,lane*TAU/12.)
		var p := Sphere.point_on_sphere(center,tangent*(8.+band*4.))
		if not nav.valid(layer,p) or occupied(p,Rules.RADIUS[kind]):
			continue
		if layer!=Rules.AIR and not nav.clear(layer,center,p):
			continue
		var gap := 20.
		for b: Body in bodies.values():
			if b.riding<0 and b.layer==layer and p.distance_squared_to(b.up)*Sphere.R*Sphere.R < (gap+b.radius)*(gap+b.radius):
				gap = minf(gap,Rules.dist(p,b.up)-b.radius)
		if gap>margin:
			best = p
			margin = gap
		if gap>Rules.RADIUS[kind]+1.:
			break
	return best

# Tiếp tục chờ với tiến độ 100% nếu cầu hoặc toàn bộ ô tập kết bị chặn.
func _robot_rally(factory: Body,radius: float) -> Vector3:
	var gate := RobotFactory.exit_world(factory.up,factory.forward)
	var apron := RobotFactory.apron_world(factory.up,factory.forward,radius)
	if not _exit_clear(gate,apron,radius,factory.id):
		return Vector3.ZERO
	var max_r: float = Rules.RADIUS[Rules.HEXAPOD]
	var edge := RobotFactory.apron_world(factory.up,factory.forward,max_r)
	var out := Sphere.tangent(edge,factory.forward)
	var nearby := []
	for b: Body in bodies.values():
		if b.id==factory.id or b.layer!=Rules.LAND or b.riding>=0 or b.hp<=0.:
			continue
		if b.up.distance_squared_to(edge)*Sphere.R*Sphere.R>42.*42.:
			continue
		if b.mobile() and b.up.distance_to(Geometry3D.get_closest_point_to_segment(b.up,gate,apron))*Sphere.R<b.radius+radius+.25:
			return Vector3.ZERO
		nearby.append(b)
	for band in 5:
		var distance := max_r+radius+1.25+band*(radius*2.+1.)
		for step in 13:
			var ang := ceilf(step*.5)*.24*(-1. if step%2 else 1.)
			var p := Sphere.point_on_sphere(edge,out.rotated(edge,ang)*distance)
			var free := true
			for b: Body in nearby:
				var buffer := b.radius+radius+.8
				if b.up.distance_squared_to(p)*Sphere.R*Sphere.R<buffer*buffer or (b.moving and b.goal.distance_squared_to(p)*Sphere.R*Sphere.R<buffer*buffer):
					free = false
					break
			if free and not _ramp_reserved(p,radius,factory.id) and _exit_clear(apron,p,radius,factory.id):
				return p
	return Vector3.ZERO

func _exit_clear(start: Vector3,point: Vector3,radius: float,ignore: int) -> bool:
	var side := point.cross(start).normalized()
	var steps := maxi(1,ceili(Rules.dist(start,point)*.5))
	for i in steps+1:
		var p := start.slerp(point,float(i)/steps)
		if not nav.valid(Rules.LAND,p) or occupied(p,radius,ignore):
			return false
		for sign_x in [-1.,1.]:
			if not nav.valid(Rules.LAND,Sphere.point_on_sphere(p,side*radius*sign_x)):
				return false
	return true

func _refresh_commander_guns(cmd: Body) -> void:
	cmd.guns = Rules.weapon_set(cmd.kind,cmd.level,cmd.titan)
	if cmd.titan:
		sides[cmd.team].skill.configure_attacks(cmd.guns)
		var form_config := historical_form_config(cmd.team)
		if not form_config.is_empty():
			if form_config.get("attack_type") == "melee":
				cmd.guns.erase("air")
				cmd.guns.ground[0] = sides[cmd.team].skill.melee_range
			if form_config.has("attack_range_m"):
				for gun in cmd.guns.values():
					gun[0] = float(form_config.attack_range_m)
			cmd.guns.ground[0] += float(form_config.get("melee_range_bonus",0.0))
			if form_config.has("melee_damage_bonus"):
				var mult := 1.0 + float(form_config.melee_damage_bonus)
				for gun in cmd.guns.values():
					gun[2] *= mult
		if not cmd.guns.has("air"):
			cmd.air_wait = 0.

# Tỉ lệ HP tối đa mỗi giây theo cấp Commander 1–5.
const COMMANDER_REGEN := [0., .002, .003, .005, .008]
const TITAN_REGEN := .005

func _charge(team: int,dt: float) -> void:
	var cmd := commander(team)
	var base := sides[team]
	base.charging = 0.
	if cmd.level>=2:
		var regen_rate: float = TITAN_REGEN if cmd.titan else COMMANDER_REGEN[cmd.level-1]
		if base.ai:
			regen_rate += .003
		cmd.hp = minf(cmd.maximum,cmd.hp+cmd.maximum*regen_rate*dt*cmd.healing_scale(time))
	if cmd.transition>0 and cmd.transition-time<=.000001:
		historical_effects.expire_bonus(cmd,time,true)
		cmd.transition = 0.
		cmd.titan = not cmd.titan
		if not cmd.titan and not base.historical_form.is_empty():
			_set_historical_form(team,"")
		if not cmd.titan and is_player(team):
			powers.leave_titan()
		cmd.salvo = 0.0
		cmd.guard_until = 0.0
		cmd.lock_until = 0.0
		cmd.radius = 4.6 if cmd.titan else 3.5
		cmd.refresh_commander_hp()
		_refresh_commander_guns(cmd)
		cmd.layer = Rules.LAND
		if cmd.titan and is_player(team):
			base.skill.on_transform(self,cmd)
		obstacles_dirty = true
		changed.emit(cmd.id)
	if cmd.paused or cmd.level==5:
		return
	# Lên cấp cần cả hai: đủ thời gian, rồi đủ kim loại và điện để trả một lần.
	var cost := level_cost(team)
	cmd.charge = minf(1.,cmd.charge+dt/cost[0])
	if cmd.charge<.9999999:
		return
	if base.metal<cost[1] or base.power<cost[2]:
		if team==0 and not cmd.short_warned:
			cmd.short_warned = true
			message.emit("Đủ thời gian. Cần %d kim loại và %d điện để lên cấp %d." % [cost[1],cost[2],cmd.level+1])
		return
	base.metal -= cost[1]
	base.power -= cost[2]
	cmd.short_warned = false
	cmd.charge = 0.
	cmd.level += 1
	_income(team)
	_refresh_commander_guns(cmd)
	message.emit("Commander %s đạt cấp %d." % ["xanh" if team==0 else "đỏ",cmd.level])

# AI để dành kim loại khi đã đủ thời gian lên cấp (vẫn được xây mỏ và điện).
func _saving(team: int,price: float) -> bool:
	var cmd := commander(team)
	if team!=1 or cmd.paused or cmd.level==5 or cmd.charge<.9999999:
		return false
	return sides[team].metal-price<level_cost(team)[1]

func transform_commander(team: int) -> String:
	var cmd := commander(team)
	if not cmd or cmd.level<5 or cmd.morph_wait(time)>0 or cmd.transition>0 or winner>=0:
		return "Cần cấp 5 và chờ hết thời gian hồi đổi dạng."
	if cmd.titan and (not nav.valid(Rules.LAND,cmd.up) or not flat(cmd.up,3.5) or occupied(cmd.up,3.5,cmd.id) or nearest_ore(cmd.up)>=0):
		return "Di chuyển Titan tới đất phẳng, trống để hạ trụ."
	if cmd.titan and is_player(team):
		if sides[team].second:
			sides[team].second.cancel()
		powers.leave_titan()
	cmd.cooldown = time+30.
	cmd.transition = time+1.5
	cmd.mode = Rules.HOLD
	cmd.jam_time = 0.0
	cmd.moving = false
	cmd.locks.clear()
	return ""

# [giây, kim loại, điện] để lên cấp kế tiếp. Phe do AI điều khiển chờ ngắn hơn và trả ít hơn.
func level_cost(team: int) -> Array:
	var cost: Array = Rules.LEVEL_COSTS[commander(team).level-1]
	if is_player(team):
		return cost
	var off := Rules.AI_LEVEL_DISCOUNT
	return [cost[0]-Rules.AI_LEVEL_HEADSTART,cost[1]-off,cost[2]-off]

func set_ai(team: int,enabled: bool) -> void:
	sides[team].ai = enabled
	var cmd := commander(team)
	cmd.ai_difficulty = difficulty if enabled else -1
	cmd.refresh_commander_hp()

func is_player(team: int) -> bool:
	return team == 0 and not sides[0].ai

func is_player_controlled(b: Body) -> bool:
	return b != null and is_player(b.team)

func historical_form_config(team: int) -> Dictionary:
	var base := sides[team]
	if base.historical_form.is_empty():
		return {}
	var slug: String = Rules.historical_slugs[base.variant]
	var entry: Dictionary = Rules.historical.titans[slug]
	return entry.get("flight_config" if base.historical_form == "flight" else "mount_config",{})

func _set_historical_form(team: int,form: String) -> void:
	var base := sides[team]
	var cmd := commander(team)
	if cmd.historical_form_hp > 0.0:
		cmd.maximum = maxf(1.0,cmd.maximum - cmd.historical_form_hp)
		if cmd.hp > 0.0:
			cmd.hp = clampf(cmd.hp - cmd.historical_form_hp,1.0,cmd.maximum)
		cmd.historical_form_hp = 0.0
	base.historical_form = form
	var slots := base.historical_ground if form.is_empty() else base.historical_alternate
	base.historical_top = slots[0]
	base.titan_skill = slots[1]
	cmd.layer = Rules.AIR if form == "flight" else Rules.LAND
	cmd.altitude = 8.0 if form == "flight" else 0.0
	cmd.goal = cmd.up
	if not form.is_empty():
		var add_hp := float(historical_form_config(team).get("hp_bonus",0.0))
		if add_hp > 0.0:
			cmd.historical_form_hp = add_hp
			cmd.maximum += add_hp
			if cmd.hp > 0.0:
				cmd.hp = minf(cmd.maximum,cmd.hp + add_hp)

func transform_historical(team: int) -> String:
	var cmd := commander(team)
	var base := sides[team]
	if not is_player_controlled(cmd) or not cmd.titan or cmd.hp <= 0 or winner >= 0 or cmd.transition > 0:
		return "Dạng phụ chưa sẵn sàng."
	if base.historical_alternate.size() != 2 or base.historical_form_time > time:
		return "Dạng phụ chưa sẵn sàng."
	var slug: String = Rules.historical_slugs[base.variant]
	var entry: Dictionary = Rules.historical.titans[slug]
	var config := Rules.historical.packages[slug].transformation()
	if config.get("disable_toggle_while_stunned",true) and cmd.stunned > time:
		return "Đang bị choáng."
	var form := "" if not base.historical_form.is_empty() else ("flight" if entry.get("has_flight_form",false) else "mounted")
	if form != "flight" and not nav.valid(Rules.LAND,cmd.up):
		return "Cần vị trí đất liền."
	_set_historical_form(team,form)
	base.historical_form_time = time + float(config.cooldown)
	_refresh_commander_guns(cmd)
	obstacles_dirty = true
	changed.emit(cmd.id)
	historical_effects.burst.emit(config.vfx_preset,cmd.up,cmd.up,8.0,0.8,Color(config.vfx_color),-1,cmd.id)
	return ""

func primary(team: int) -> Rules.Skill:
	var base := sides[team]
	if base.historical_top and commander(team).titan:
		return base.historical_top
	if base.commander_skill:
		return base.titan_skill if commander(team).titan else base.commander_skill
	return base.skill

func secondary(team: int) -> Secondary:
	if not is_player(team) or winner>=0:
		return null
	var c := commander(team)
	if not is_instance_valid(c) or not c.titan or c.hp<=0 or c.level<5 or c.transition>0:
		return null
	return sides[team].second

func use_secondary(team: int,point:=Vector3.ZERO,id:=-1) -> String:
	var k := secondary(team)
	if not k:
		return "Chỉ Titan của người chơi được dùng chiêu này."
	return k.cast(self,commander(team),point,id)

func tactical(team: int) -> Forms:
	var unit := commander(team)
	if not is_player_controlled(unit) or winner>=0:
		return null
	if not unit.titan or unit.transition>0 or unit.hp<=0 or unit.level<5:
		return null
	var k := sides[team].titan_skill
	return k if k and k.unlocked(unit) else null

func use_tactical(team: int,point := Vector3.ZERO) -> String:
	var unit := commander(team)
	if not is_player_controlled(unit):
		return "Kỹ năng độc quyền chỉ dành cho người chơi."
	var k := tactical(team)
	if not k or time<k.ready_at:
		return "Kỹ năng phụ chưa sẵn sàng."
	if k.mode==Rules.Skill.Mode.POINT:
		point = Ground.constrain(k,unit.up,point,Rules)
		var problem := Ground.check(k,unit.up,point,Rules)
		if problem!="":
			return problem
	var result := k.cast(self,unit,point)
	if result.is_empty():
		k.ready_at = time+k.cooldown
		sides[team].historical_clip = k.animation
		skill_used.emit(unit.id)
	return result

func can_use_titan_skill(team: int) -> bool:
	if not is_player(team) or winner >= 0:
		return false
	var cmd := commander(team)
	return cmd.hp>0 and (cmd.titan or not sides[team].commander_skill) and sides[team].skill.unlocked(cmd) and cmd.skill_time <= time

func launch(team: int,p: Vector3) -> String:
	if not is_player(team) or sides[team].variant != Rules.CLASSIC:
		return "Tên lửa riêng chỉ dành cho Titan gốc của người chơi."
	return use_skill(team,p)

func use_skill(team: int,point := Vector3.ZERO) -> String:
	if not is_player(team):
		return "Kỹ năng độc quyền chỉ dành cho người chơi."
	var cmd := commander(team)
	var skill := primary(team)
	if skill is Forms:
		if cmd.titan and not sides[team].historical_top:
			return use_tactical(team,point)
		if winner>=0 or not skill.unlocked(cmd) or skill.ready_at>time:
			return "Kỹ năng chưa sẵn sàng."
		if skill.mode == Rules.Skill.Mode.POINT:
			point = Ground.constrain(skill,cmd.up,point,Rules)
			var error := Ground.check(skill,cmd.up,point,Rules)
			if error!="":
				return error
			point = point.normalized()
		var result := skill.cast(self,cmd,point)
		if result.is_empty():
			skill.ready_at = time + skill.cooldown
			sides[team].historical_clip = skill.animation
			skill_used.emit(cmd.id)
		return result
	# Classic và thư mục mẫu giữ nguyên cách kích hoạt cũ.
	if (cmd.titan and sides[team].second) or not skill.active() or not can_use_titan_skill(team):
		return "Kỹ năng chưa sẵn sàng."
	if skill.mode == Rules.Skill.Mode.POINT:
		if not point.is_finite() or point.is_zero_approx():
			return "Hãy chọn một điểm trên hành tinh."
		point = point.normalized()
		var distance := Rules.dist(cmd.up,point)
		if skill.reach > 0 and distance > skill.reach + .05:
			return "Ngoài tầm %d m." % roundi(skill.reach)
		if distance < skill.minimum:
			return "Quá gần! Khoảng cách tối thiểu %d m." % roundi(skill.minimum)
	var issue := skill.cast(self,cmd,point)
	if issue.is_empty():
		cmd.skill_time = time + skill.cooldown
		skill_used.emit(cmd.id)
	return issue

func _impact(b: Body,damage: float,pierce:=false,light_hit:=false,blade_point:=Vector3.ZERO,attacker_up:=Vector3.ZERO,missile_hit:=false) -> void:
	if b.riding>=0 or b.hp<=0 or not bodies.has(b.id) or winner>=0:
		return
	if b.historical_modifier("invulnerable",time)>0:
		return
	if attacker_up.is_zero_approx() and not blade_point.is_zero_approx():
		attacker_up = blade_point.normalized()
	if b.rooted>time:
		damage *= 1.15
	if b.marked>time:
		damage *= 1.6
	if b.cursed>time:
		damage *= 1.2
	if not pierce:
		if b.platform:
			damage *= lerpf(b.platform.armor,1.0,clampf(b.historical_modifier("armor_shred",time),0,1))
		if b.kind==Rules.BURROWER:
			damage *= Burrower.armor_scale(b,attacker_up)
		elif b.kind==Rules.VANGUARD and not attacker_up.is_zero_approx() and b.forward.dot(Sphere.tangent(b.up,attacker_up))>=.5:
			damage *= .78 # Khiên năng lượng, góc trước 120°.
		if b.pierced>time:
			damage *= 1.3
		elif b.shredded>time:
			damage *= 1.2
		if b.fragile>time:
			damage *= 1.25
		if b.rally>time:
			damage *= .8
		if b.salvo>time:
			damage *= .4
	if b.titan and not pierce:
		var guard := is_player(b.team) and b.guard_until>time
		damage *= .35 if guard else (sides[b.team].skill.damage_taken if is_player(b.team) else 1.0)
	if b.team==0 and b.titan and powers.shield>0:
		damage = powers.soak(self,b,damage)
	if not b.historical_modifiers.is_empty():
		damage *= 1.0+b.historical_modifier("vulnerability",time)
		if not pierce:
			damage *= 1.0-clampf(b.historical_modifier("damage_reduction",time),0,1)
			if not attacker_up.is_zero_approx() and b.forward.dot(Sphere.tangent(b.up,attacker_up))>=0:
				damage *= 1.0-clampf(b.historical_modifier("frontal_guard",time),0,1)
	if b.historical_shield > 0 and b.historical_shield_end > time:
		damage = historical_effects.soak(self,b,damage)
	b.historical_bonus_hp = maxf(0.0,b.historical_bonus_hp-damage)
	if missile_hit and b.team!=0:
		b.missile_wound_until = time+10.
		debuff_until = maxf(debuff_until,b.missile_wound_until)
	b.hp = maxf(0.,b.hp-damage)
	b.under_fire = time+2.
	if not blade_point.is_zero_approx():
		melee_hit.emit(blade_point)
	if (blade_point.is_zero_approx() or b.hp<=0.) and not (b.kind==Rules.HEAVY_GUNSHIP and b.hp<=0.):
		hit.emit(b.center(),b.hp<=0.,light_hit and b.hp>0.)
	if b.kind==Rules.COMMANDER and b.team==0 and time>_warning_until:
		message.emit("Commander đang bị tấn công! Nhấn Home để xem.")
		_warning_until = time+7.
	if b.hp<=0:
		if b.kind==Rules.COMMANDER and is_player(b.team):
			if sides[b.team].second:
				sides[b.team].second.cancel()
			powers.leave_titan()
		powers.death(self,b)
		if b.kind==Rules.COMMANDER:
			winner = 1-b.team
		else:
			_erase(b,true)

# Đổi cung 9 m sang bình phương dây cung, tránh gọi angle_to cho từng cặp.
var splash_distance_sq := pow(2. * Sphere.R * sin(4.5 / Sphere.R), 2.)

func projectile(source: Body,target: Body,damage: float,span: float,rifle: bool,blast_radius:=0.,pierce:=false,missile:=false) -> void:
	damage *= 1.0+source.historical_modifier("damage",time)
	if source.historical_next_shot>1.0:
		damage *= source.historical_next_shot
		source.historical_next_shot = 1.0
	if _batch_shots:
		var air := source.layer==Rules.AIR
		var bypass := air and (source.cloaked or source.hidden or source.radar_revealed)
		var flags := int(air) | (int(bypass)<<1) | (source.team<<2) | (int(rifle)<<3) | (int(pierce)<<4) | (int(source.kind==Rules.MORTAR)<<5) | (int(missile)<<6)
		var point := source.center() if air else Vector3.ZERO
		var i := _web_shots.size()
		_web_shots.resize(i+SHOT_SIZE)
		_web_shots[i] = target.id
		_web_shots[i+1] = source.id
		_web_shots[i+2] = flags
		_web_shots[i+3] = damage
		_web_shots[i+4] = span
		_web_shots[i+5] = blast_radius
		_web_shots[i+6] = time
		_web_shots[i+7] = source.up.x
		_web_shots[i+8] = source.up.y
		_web_shots[i+9] = source.up.z
		_web_shots[i+10] = point.x
		_web_shots[i+11] = point.y
		_web_shots[i+12] = point.z
		if air and source.hidden:
			hidden_shots += 1
		projectiles_fired += 1
		return
	# Flight chỉ giữ ID và số liệu. Ghi lại toàn bộ trước khi tái sử dụng.
	var f: Flight = Flight.new() if _spent.is_empty() else _spent.pop_back()
	f.launch(source,target,damage,span,rifle,blast_radius,pierce,time,missile)
	if f.air and source.hidden:
		hidden_shots += 1
	_flights.append(f)
	projectiles_fired += 1

# Các mục tiêu đứng yên trong pha đạn đến. Chia ô trong không gian 3D
# để đạn nổ ở bờ, ở cực hay qua mép bản đồ đều tra được cùng một cách.
const BLAST_CELL := 12.
func _blast_neighbors(center: Body,radius: float,cells: Dictionary) -> Array:
	if bodies.size()<=200:
		return bodies.values()
	if cells.is_empty():
		for b: Body in bodies.values():
			var key := Vector3i((b.up*(Sphere.R/BLAST_CELL)).floor())
			if not cells.has(key):
				cells[key] = []
			cells[key].append(b)
	var pos := center.up*Sphere.R
	var margin := Vector3.ONE*(radius+.001)
	var a := Vector3i(((pos-margin)/BLAST_CELL).floor())
	var z := Vector3i(((pos+margin)/BLAST_CELL).floor())
	var result: Array[Body] = []
	var limit := radius*radius
	for i in range(a.x,z.x+1):
		for j in range(a.y,z.y+1):
			for k in range(a.z,z.z+1):
				var key := Vector3i(i,j,k)
				if not cells.has(key):
					continue
				for other: Body in cells[key]:
					if other.team==center.team and other.up.distance_squared_to(center.up)*Sphere.R*Sphere.R<limit:
						result.append(other)
	# ID tăng theo thứ tự thêm vào bodies. Giữ thứ tự sát thương và hạ gục.
	result.sort_custom(func(a_body: Body,b_body: Body): return a_body.id<b_body.id)
	return result

# Pack one snapshot for all arriving explosions. A spawn invalidates it.
func _web_blasts(units: Array) -> PackedInt32Array:
	var data := PackedVector3Array()
	var count := units.size()
	data.resize(count+2*_arrived.size())
	for i in count:
		var unit: Body = units[i]
		data[i] = unit.up
	for i in _arrived.size():
		var shot := _arrived[i]
		if shot.blast_radius<=0.:
			continue
		var target: Body = bodies.get(shot.target)
		if target:
			data[count+2*i] = target.up
			data[count+2*i+1] = Vector3(shot.blast_radius,0.,0.)
	var buffer = web_motion.blasts(Marshalls.raw_to_base64(data.to_byte_array()),count)
	if buffer and JavaScriptBridge.is_js_buffer(buffer):
		var hits := JavaScriptBridge.js_buffer_to_packed_byte_array(buffer).to_int32_array()
		if hits.size()>_arrived.size() and hits[0]==_arrived.size()+1 and hits[_arrived.size()]==hits.size():
			return hits
	return PackedInt32Array()

# Chỉ cập nhật khiên và hàng đợi sau khi nhận đủ kết quả. Khi thiếu
# bộ nhớ, dùng lại dữ liệu đầu vào để xử lý đúng tick này trong Godot.
var _shot_positions := PackedVector3Array()

func _shot_batch(units: Array,towers: Array,dt: float) -> PackedFloat64Array:
	if not web_motion or _serial>=16777216:
		return PackedFloat64Array()
	var count := units.size()
	var data := _shot_positions
	data.resize((count+towers.size())*2)
	var at := 0
	for b: Body in units:
		data[at] = b.up
		data[at+1] = Vector3(b.id,Sphere.R+b.altitude+(6.1 if b.titan else Rules.HEIGHT[b.kind]),b.team+(2 if b.layer==Rules.AIR else 0))
		at += 2
	for i in towers.size():
		var b: Body = bodies[towers[i]]
		var phase := -1
		if b.installation and not b.demolishing and b.stunned<=time:
			if b.installation.phase==Installation.READY:
				phase = 0
			elif b.installation.phase==Installation.ACTIVE:
				phase = 1
		data[at] = b.up*(Sphere.R+b.altitude+1.38)
		data[at+1] = Vector3(b.team,phase,0)
		at += 2
	# Đạn đang bay vẫn cần cập nhật ở bước không có phát bắn mới.
	var added := "" if _web_shots.is_empty() else Marshalls.raw_to_base64(_web_shots.to_byte_array())
	var buffer = _shot_store.flights(added,
		Marshalls.raw_to_base64(data.to_byte_array()),count,dt,Rules.SHIELD_RANGE,splash_distance_sq)
	if not buffer or not JavaScriptBridge.is_js_buffer(buffer):
		return PackedFloat64Array()
	var result := JavaScriptBridge.js_buffer_to_packed_byte_array(buffer).to_float64_array()
	var header := 3+4*towers.size()
	if result.size()<header+1:
		return PackedFloat64Array()
	var live := int(result[0])
	var arrived := int(result[1])
	var blocked := int(result[2])
	var table := header+arrived*SHOT_SIZE
	if (live<0 or arrived<0 or blocked<0 or (live+arrived+blocked-_live_shots)*SHOT_SIZE!=_web_shots.size()
			or table+arrived>=result.size() or result[table+arrived]!=result.size()):
		return PackedFloat64Array()
	interceptions += blocked
	_live_shots = live
	_web_shots.clear()
	for i in towers.size():
		var k := 3+4*i
		var tower: Body = bodies[towers[i]]
		if result[k]==1.:
			tower.installation.enter(Installation.WARN,time)
		elif result[k]==2.:
			tower.installation.impact = time
			tower.installation.contact = Vector3(result[k+1],result[k+2],result[k+3])
	return result

func _collect_shots() -> void:
	if _live_shots==0:
		return
	var active := JavaScriptBridge.js_buffer_to_packed_byte_array(_shot_store.drain()).to_float64_array()
	active.append_array(_web_shots)
	_web_shots = active
	_live_shots = 0

func _restore_shots() -> void:
	_collect_shots()
	_batch_shots = false
	_shot_store = null
	for i in range(0,_web_shots.size(),SHOT_SIZE):
		var shot := Flight.new()
		shot.read(_web_shots,i)
		_flights.append(shot)
	_web_shots.clear()

# Trận có thể vượt ngưỡng xử lý theo lô khi vẫn còn đạn đang bay.
func _start_shots() -> void:
	_batch_shots = true
	_shot_store = web_motion
	for f in _flights:
		var flags := int(f.air) | (int(f.bypass)<<1) | (f.team<<2) | (int(f.rifle)<<3) | (int(f.pierce)<<4) | (int(f.splash)<<5) | (int(f.missile)<<6)
		_web_shots.append_array(PackedFloat64Array([f.target,f.source,flags,f.damage,f.left,f.blast_radius,f.launched,
			f.origin.x,f.origin.y,f.origin.z,f.point.x,f.point.y,f.point.z]))
	_flights.clear()
	_spent.clear()
	_arrived.clear()

func _damage(dt: float) -> void:
	MissilePad.step_flights(self)
	if winner>=0:
		return
	# Các vụ nổ cùng bước dùng chung danh sách. _impact bỏ qua quân đã chết.
	var splash_targets: Array[Body] = []
	for f in strikes.duplicate():
		if f.due>time+1.e-6:
			continue
		strikes.erase(f)
		hit.emit(terrain.surface(f.up,.6),true,false)
		for b: Body in bodies.values():
			if b.team==f.team or b.riding>=0 or b.hp<=0 or not bodies.has(b.id):
				continue
			var distance := Rules.dist(b.up,f.up)
			if distance<f.radius:
				var damage: float = f.damage if f.damage>0. else Rules.missile_damage(b)+f.launch_bonus
				_impact(b,damage*(1.-distance/f.radius),false,false,Vector3.ZERO,Vector3.ZERO,f.team==0)
				if winner>=0:
					return
	var batch := PackedFloat64Array()
	var blast_units: Array
	var header := 0
	if _batch_shots:
		if _live_shots==0 and _web_shots.is_empty():
			return
		blast_units = bodies.values()
		var towers: Array = sides[0].shields+sides[1].shields
		batch = _shot_batch(blast_units,towers,dt)
		if batch.is_empty():
			_restore_shots()
		else:
			header = 3+4*towers.size()
	if batch.is_empty():
		_step_flights(dt)
	var arrived := int(batch[1]) if header else _arrived.size()
	var table := header+arrived*SHOT_SIZE
	var blast_cells := {}
	var indexed_serial := _serial
	var batch_serial := _serial
	var hits := PackedInt32Array()
	var batch_blasts := web_motion!=null and bodies.size()>200 and _arrived.size()>=4
	for i in range(arrived-1,-1,-1):
		var f := _hit_record if header else _arrived[i]
		if header:
			f.read(batch,header+i*SHOT_SIZE)
		var victim: Body = bodies.get(f.target)
		if victim and not victim.hidden:
			if victim.riding>=0 or victim.hp<=0.:
				continue
			if victim.team==0 and victim.titan and powers.dash_end>time:
				continue
			var damage: float = f.damage
			var missile_hit := f.missile and f.team==0
			if f.air and not f.bypass and not sides[victim.team].shields.is_empty():
				for id in sides[victim.team].shields:
					var shield: Body = bodies[id]
					if not shield.installation and not shield.demolishing and sides[victim.team].power>=3. and Rules.dist(shield.up,victim.up)<=Rules.SHIELD_RANGE:
						damage *= 1.-.2*shield.level
						sides[victim.team].power -= 3.
						break
			if victim.guard_until>time and is_player(victim.team) and bodies.has(f.source):
				_impact(bodies[f.source],damage*.3)
				if winner>=0:
					return
			# Tính theo thứ tự cũ. Nếu sinh quân hoặc khiên đổi sát thương,
			# quét lại để tránh áp dụng kết quả từ ảnh chụp không còn đúng.
			var use_batch := header>0 and batch_serial==_serial and f.damage==damage and not (f.splash and f.blast_radius>0.)
			if use_batch and (f.splash or f.blast_radius>0.):
				for j in range(int(batch[table+i]),int(batch[table+i+1]),2):
					var other: Body = blast_units[int(batch[j])]
					if not f.splash and other.hidden:
						continue
					_impact(other,batch[j+1],false,false,Vector3.ZERO,Vector3.ZERO,missile_hit)
					if winner>=0:
						return
			elif f.splash:
				if splash_targets.is_empty():
					for unit: Body in bodies.values():
						if unit.layer!=Rules.AIR:
							splash_targets.append(unit)
				for other in splash_targets:
					if other.team==victim.team and other!=victim and other.up.distance_squared_to(victim.up)<splash_distance_sq:
						_impact(other,damage*.45)
						if winner>=0:
							return
			var src_up: Vector3 = f.origin
			if not use_batch and f.blast_radius>0.:
				var limit := f.blast_radius*f.blast_radius
				if indexed_serial!=_serial:
					blast_cells.clear()
					indexed_serial = _serial
					hits.clear()
					batch_blasts = false
				if batch_blasts:
					batch_blasts = false
					blast_units = bodies.values()
					hits = _web_blasts(blast_units)
				var neighbors: Array
				if hits.is_empty():
					neighbors = _blast_neighbors(victim,f.blast_radius,blast_cells)
				else:
					for j in range(hits[i],hits[i+1]):
						neighbors.append(blast_units[hits[j]])
				for other: Body in neighbors:
					if other==victim or other.team!=victim.team or other.riding>=0 or other.hidden or other.hp<=0.:
						continue
					var d2 := other.up.distance_squared_to(victim.up)*Sphere.R*Sphere.R
					if d2<limit:
						_impact(other,damage*.65*(1.-sqrt(d2)/f.blast_radius),false,false,Vector3.ZERO,Vector3.ZERO,missile_hit)
						if winner>=0:
							return
			var before_hit := victim.hp
			_impact(victim,damage,f.pierce,f.rifle,Vector3.ZERO,src_up,missile_hit)
			if f.air and f.bypass and victim.hp<before_hit:
				for uid in sides[victim.team].shields:
					var dome: Body = bodies.get(uid)
					if dome and dome.installation and dome.installation.phase==Installation.ACTIVE and dome.stunned<=time and not dome.demolishing:
						if victim.center().distance_to(dome.up*(Sphere.R+dome.altitude+1.38))<=Rules.SHIELD_RANGE:
							cloak_hits += 1
							if f.point.distance_to(dome.up*(Sphere.R+dome.altitude+1.38))>Rules.SHIELD_RANGE and dome.installation.since<=f.launched:
								cloak_crossings += 1
							cloak_damage += before_hit-maxf(0.,victim.hp)
							break
			if winner>=0:
				return

func _step_flights(dt: float) -> void:
	# Nén một lượt, giữ thứ tự va chạm từ mới tới cũ. Không dồn mảng sau từng viên.
	# Thứ tự xử lý đạn trúng đích giữ nguyên, chỉ tái sử dụng sau khi xử lý xong.
	if not _arrived.is_empty():
		if _spent.size()+_arrived.size()<=2048:
			_spent.append_array(_arrived)
		_arrived.clear()
	var live := 0
	var has_shields: bool = not sides[0].shields.is_empty() or not sides[1].shields.is_empty()
	for i in _flights.size():
		var shot := _flights[i]
		if has_shields and shot.air and not shot.bypass and not sides[1-shot.team].shields.is_empty():
			var target: Body = bodies.get(shot.target)
			if target:
				var dest := shot.point.lerp(target.center(),minf(1.,dt/maxf(.00001,shot.left)))
				var blocked := false
				for uid in sides[1-shot.team].shields:
					var tower: Body = bodies.get(uid)
					if tower and tower.installation and not tower.demolishing and tower.stunned<=time and tower.installation.intercept(tower,shot.point,dest,time):
						blocked = true
						break
				if blocked:
					interceptions += 1
					_spent.append(shot)
					continue
				shot.point = dest
		var left := shot.left-dt
		if left<=0.:
			_arrived.append(shot)
		else:
			shot.left = left
			if i!=live:
				_flights[live] = shot
			live += 1
	_flights.resize(live)

func order(team: int,ids: Array,mode: int,goal:=Vector3.ZERO,target:=-1,axis:=Vector3.RIGHT) -> int:
	if winner>=0:
		return 0
	var enemy: Body = bodies.get(target)
	if mode==Rules.FOCUS:
		if not enemy or enemy.hidden or enemy.team==team or enemy.riding>=0 or enemy.hp<=0.:
			return 0
		goal = enemy.up
	if goal.is_zero_approx() and mode!=Rules.HOLD:
		return 0
	var valid := []
	var fixed := 0
	for id in ids:
		var b: Body = bodies.get(id)
		# Commander dạng trụ không di chuyển được nhưng vẫn nhận mục tiêu ưu tiên.
		if b and b.team==team and b.kind==Rules.COMMANDER and not b.mobile() and b.transition==0:
			if mode==Rules.HOLD:
				b.focus = -1
			elif mode==Rules.FOCUS and b.can_target(enemy):
				b.focus = target
				fixed += 1
		if b and b.riding<0 and b.team==team and b.mobile() and b.transition==0:
			if b.staging>=0 and b.mode==Rules.TRAVEL and (b.layer==Rules.LAND or sides[team].ai):
				continue
			# Chỉ định địch đang trong tầm không thay đường xe đang chạy.
			if mode==Rules.FOCUS and b.turret and b.mode in [Rules.TRAVEL,Rules.MARCH] and enemy.channel()=="ground" and Rules.dist(b.up,enemy.up)<=b.guns.ground[0]:
				b.focus = target
				b.locks.ground = target
				fixed += 1
				continue
			if mode==Rules.FOCUS and not b.can_target(enemy):
				continue
			if b.kind==Rules.DRONE and mode==Rules.MARCH:
				continue
			valid.append(id)
	var side := Sphere.tangent(goal,axis) if mode!=Rules.HOLD else Vector3.RIGHT
	valid.sort_custom(func(a,c):return bodies[a].up.dot(side)<bodies[c].up.dot(side))
	var formation_width := 4.25
	for uid in valid:
		var member: Body = bodies[uid]
		if member.layer==Rules.WATER or member.kind in Rules.WALKERS:
			formation_width = maxf(formation_width,member.radius*2.+Harbor.HULL_GAP)
	var cols := maxi(1,ceili(sqrt(valid.size()*1.45)))
	var rows := ceili(float(valid.size())/cols)
	var accepted := 0
	for k in valid.size():
		var b: Body = bodies[valid[k]]
		b.staging = -1
		if b.kind==Rules.FERRY:
			fleet.cancel(b,time)
		if b.kind==Rules.DRONE:
			_detach(b)
			b.queue.clear()
		if mode == Rules.HOLD or mode != b.mode or target != b.focus or (mode != Rules.FOCUS and Rules.dist(b.goal,goal)>5.):
			b.jam_time = 0.0
		if b.melee:
			b.melee.chasing = -1
			if mode==Rules.TRAVEL:
				b.melee.cancel()
		if b.burrow:
			b.burrow.interrupt_for_order(self,b)
		b.mode = mode
		if b.platform and b.layer==Rules.AIR:
			b.platform.landing_order = mode==Rules.TRAVEL
		b.focus = target if mode==Rules.FOCUS else -1
		b.moving = false
		b.goal = b.up
		b.locks.clear()
		if mode==Rules.TRAVEL or mode==Rules.MARCH:
			@warning_ignore("integer_division")
			var row := k/cols
			var width := mini(cols,valid.size()-row*cols)
			var x := k%cols-(width-1)*.5
			var z := row-(rows-1)*.5
			b.goal = Sphere.point_on_sphere(goal,(side*x+side.cross(goal)*z)*formation_width)
		if mode==Rules.FOCUS:
			b.goal = goal
		b.approach = 0.
		if mode!=Rules.HOLD:
			if mode==Rules.FOCUS:
				b.approach = b.guns[enemy.channel()][0]
				if b.platform and b.platform.close_range>0.:
					b.approach = b.platform.close_range*.9
			elif not nav.valid(b.layer,b.goal):
				b.approach = 24. if b.layer!=Rules.WATER or mode!=Rules.MARCH else 80.
			b.path = nav.path(b.layer,b.up,b.goal,b.approach)
			if mode==Rules.FOCUS and b.path.is_empty() and Rules.dist(b.up,goal)<=b.approach:
				b.path.append(b.up)
			b.waypoint = 0
			b.retarget = time+1.5
			b.blocked = 0.
			b.replans = 0
			if b.path.is_empty():
				b.mode = Rules.HOLD
				b.focus = -1
				continue
			if mode!=Rules.FOCUS and Navigation.arrival(b.path,b.goal)==Navigation.Arrival.APPROACH:
				b.goal = b.path[-1]
		accepted += 1
	_scan = 0.
	return accepted+fixed

# Tính trước các bước trên đường thoáng, chưa thay đổi đơn vị.
# Thứ tự di chuyển, lấy mục tiêu và bắn vẫn giữ nguyên dưới tick().
func _upload_atlas(is_field: bool,data: PackedByteArray) -> bool:
	const CHUNK := 98304
	for start in range(0,data.size(),CHUNK):
		var part := data.slice(start,mini(start+CHUNK,data.size()))
		if web_motion.upload(is_field,start,Marshalls.raw_to_base64(part))!=part.size():
			return false
	return true

# Never consume a partial batch. The current tick can still use Body.advance.
func _web_vectors(buffer,count: int) -> PackedVector3Array:
	if buffer and JavaScriptBridge.is_js_buffer(buffer):
		var bytes := JavaScriptBridge.js_buffer_to_packed_byte_array(buffer)
		if bytes.size()==count*12:
			return bytes.to_vector3_array()
	web_motion = null
	return PackedVector3Array()

var _step_wasm := false
var _bank_clocks := PackedFloat64Array()
var _bank_plans := PackedVector3Array()
var _plan_limit := 0
var _plan_steps := 0
var _bank_count := 0
var _free_banks := {}

# Reuse a slot only for a record of the same size. A death mid-tick must
# never shift the plan indexes of units still waiting to fire.
func _register_banks(platform: Platform) -> void:
	var n := platform.banks.size()
	if n==0 or n>16:
		return
	if not _free_banks.has(n):
		_free_banks[n] = []
	var free: Array = _free_banks[n]
	if free.is_empty():
		var offset := _bank_clocks.size()
		_bank_clocks.resize(offset+2+n)
		platform.bind_clocks(_bank_clocks,_bank_count,offset)
		_bank_count += 1
	else:
		var slot: Vector2i = free.pop_back()
		platform.bind_clocks(_bank_clocks,slot.x,slot.y)

func _march_batch(units: Array,dt: float) -> PackedVector3Array:
	if obstacles_dirty:
		_index_obstacles()
	var paths := PackedVector3Array()
	paths.resize(units.size()*4)
	var k := 0
	for b: Body in units:
		k = b.pack_march(self,time,dt,obstacles,paths,k,_step_wasm)
	paths.resize(k)
	# Cache only an upper bound on readiness. A new ID can reuse a dead
	# platform's slot, so it never reads plans from before its own spawn.
	var refresh := _step_wasm and _bank_count>0 and _plan_steps<=0
	if _plan_steps>0:
		_plan_steps -= 1
	if k==0 and not refresh:
		return paths
	var result
	if web_motion:
		var buffer
		if _step_wasm:
			var routes := "" if k==0 else Marshalls.raw_to_base64(paths.to_byte_array())
			var clocks := Marshalls.raw_to_base64(_bank_clocks.to_byte_array()) if refresh else ""
			buffer = web_motion.step(routes,clocks,dt,_bank_count if refresh else 0)
		else:
			buffer = web_motion.march(Marshalls.raw_to_base64(paths.to_byte_array()))
		result = _web_vectors(buffer,k+(_bank_count if refresh else 0))
		if result.is_empty():
			return result
		if refresh:
			_bank_plans = result.slice(k)
			_plan_limit = _serial
			_plan_steps = 3
	else:
		result = ClassDB.class_call_static(&"BattleSpatial",&"march_v2",paths,terrain.cells,terrain.fields,dt)
	if result is PackedVector3Array and result.size()==k+(_bank_count if refresh else 0):
		if measure:
			travel_steps += paths.size()>>2
		return result
	use_motion = false
	push_warning("Không nhận được dữ liệu di chuyển. Chuyển sang GDScript.")
	return PackedVector3Array()


func _advance(b: Body,dt: float,charging:=false) -> void:
	b.advance(self,dt,charging)

const JAM_DELAY := 3.5
const ESCAPE_RADIUS := 48
const EXIT_RUNWAY := 4.0

# Thử các vòng đồng tâm, ưu tiên lối ra gần nhất về hướng đang đi.
func _escape_buildings(b: Body,target: Vector3) -> bool:
	# Chỉ duyệt quân một lần cho cả lần tìm chỗ đáp, kể cả khi có 1.000 quân.
	var nearby: Array[Body] = []
	var obstructed := b.near_wall
	for other: Body in bodies.values():
		if other==b or other.riding>=0 or other.hp<=0. or other.layer!=b.layer:
			continue
		var gap := b.up.distance_to(other.up)*Sphere.R-b.radius-other.radius
		if gap<=1.0:
			obstructed = true
		if gap<=ESCAPE_RADIUS+EXIT_RUNWAY:
			nearby.append(other)
	if not obstructed:
		return false
	var forward := Sphere.tangent(b.up,(target-b.up)*Sphere.R)
	# Không cho Titan nhảy ngược vào khoảng trống giữa các nhà máy rồi kẹt lại.
	var directions := 7 if b.titan else 16
	for distance in range(4,ESCAPE_RADIUS+1,2):
		for i in directions:
			var angle := ceilf(i*.5)*TAU/16.0 * (-1.0 if i%2 else 1.0)
			var point := Sphere.point_on_sphere(b.up,forward.rotated(b.up,angle)*distance)
			if not _free_exit(b,point,nearby) or not nav.clear(b.layer,b.up,point):
				continue
			var ahead := Sphere.point_on_sphere(point,Sphere.tangent(point,target)*minf(EXIT_RUNWAY,Rules.dist(point,target)))
			if not _free_exit(b,ahead,nearby if b.titan else []) or not nav.clear(b.layer,point,ahead):
				continue
			var route := nav.path(b.layer,point,b.goal,b.approach)
			if route.is_empty():
				continue
			var surface := terrain.sample(point)
			b.up = point
			b.altitude = surface.y
			b.slope = surface.z
			b.forward = Sphere.tangent(point,route[0])
			b.path = route
			b.waypoint = 0
			b.jam_time = 0.0
			b.blocked = 0.0
			b.replans = 0
			b.locks.clear()
			_scan = 0.0
			return true
	return false

func _free_exit(b: Body,point: Vector3,nearby: Array) -> bool:
	var key := Vector3i((point*(Sphere.R/WALL_CELL)).floor())
	if obstacles.has(key):
		for wall: Body in obstacles[key]:
			if point.distance_to(wall.up)*Sphere.R < b.radius+wall.radius+1.0:
				return false
			if b.titan and wall.kind==Rules.BARRACKS and RobotFactory.hull_blocked(wall.up,wall.forward,point,b.radius):
				return false
	for other: Body in nearby:
		if point.distance_to(other.up)*Sphere.R < b.radius+other.radius:
			return false
	return true

# Expand each stationary obstacle into neighbouring cells at indexing time.
# A unit then checks just its own cell instead of scanning both bases.
const WALL_CELL := 12.
var obstacles := {}
var obstacles_dirty := true

func _index_obstacles() -> void:
	obstacles.clear()
	for side in sides:
		for id in [side.commander]+side.buildings:
			var other: Body = bodies[id]
			if other.titan:
				continue
			var pos := other.up*Sphere.R
			var pad := Vector3.ONE*12.
			var lo := Vector3i(((pos-pad)/WALL_CELL).floor())
			var hi := Vector3i(((pos+pad)/WALL_CELL).floor())
			for x in range(lo.x,hi.x+1):
				for y in range(lo.y,hi.y+1):
					for z in range(lo.z,hi.z+1):
						var key := Vector3i(x,y,z)
						if not obstacles.has(key):
							obstacles[key] = []
						obstacles[key].append(other)
	obstacles_dirty = false

func _steer(b: Body,dir: Vector3) -> Vector3:
	if obstacles_dirty:
		_index_obstacles()
	var key := Vector3i((b.up*(Sphere.R/WALL_CELL)).floor())
	if not obstacles.has(key):
		return dir
	for other: Body in obstacles[key]:
		if other.id==b.staging:
			continue
		var radius := (b.radius+other.radius)*.91
		var distance := b.up.distance_to(other.up)*Sphere.R
		if distance>radius+2.4:
			continue
		if other.kind==Rules.BARRACKS and not RobotFactory.hull_blocked(other.up,other.forward,b.up,b.radius+2.1):
			continue
		b.near_wall = true
		if Rules.dist(b.path[b.waypoint],other.up)<radius+.3:
			if (b.melee and b.melee.chasing==other.id) or (b.burrow and b.burrow.chasing==other.id):
				continue
			b.waypoint += 1
			return dir
		if distance<.01:
			continue
		var to_wall := Sphere.tangent(b.up,other.up)
		if dir.dot(to_wall)<.04:
			continue
		var along := b.up.cross(to_wall)
		if dir.dot(along)<0.:
			along = -along
		# Keep tangential motion until clear of the footprint.
		var ratio := clampf((radius+.35)/maxf(.1,distance),0.,1.)
		if absf(dir.dot(along))<ratio:
			dir = (along*ratio+to_wall*sqrt(1.-ratio*ratio)).normalized()
	return dir

func _push(b: Body,delta: Vector3) -> void:
	if not b.mobile() or b.transition>0 or b.lock_until>time or b.rooted>time or (b.burrow and b.burrow.anchored()):
		return
	var p := (b.up+delta).normalized()
	var surface := terrain.sample(p)
	if nav.valid_surface(b.layer,surface):
		b.up = p
		b.altitude = surface.y
		b.slope = surface.z

# Chỉ mục vùng radar cùng nhịp quét. Cờ bool ngăn cộng dồn khi chồng nhiều vùng.
func _update_radar() -> void:
	var grid := {}
	var reach := Rules.AURA_RADIUS
	var cell_size := 2.*reach
	var half := Vector3.ONE*.5
	for b: Body in bodies.values():
		b.tactical_buff = false
		if b.kind!=Rules.TACTICAL or b.riding>=0 or b.hp<=0.:
			continue
		# Ô có cạnh bằng đường kính, mỗi nguồn chỉ phủ tối đa 8 ô.
		var center := b.up*Sphere.R/cell_size
		var lo := Vector3i((center-half).floor())
		var hi := Vector3i((center+half).floor())
		for x in range(lo.x,hi.x+1):
			for y in range(lo.y,hi.y+1):
				for z in range(lo.z,hi.z+1):
					var cell := Vector3i(x,y,z)
					if not grid.has(cell):
						grid[cell] = []
					grid[cell].append(b)
	if grid.is_empty():
		return
	for b: Body in bodies.values():
		if b.riding>=0 or b.guns.is_empty():
			continue
		var key := Vector3i((b.up*Sphere.R/cell_size).floor())
		if grid.has(key):
			for ally: Body in grid[key]:
				if b!=ally and b.team==ally.team and b.up.angle_to(ally.up)*Sphere.R<=reach:
					b.tactical_buff = true
					break

func _erase(b: Body,combat: bool) -> void:
	if not b or not bodies.has(b.id):
		return
	var base := sides[b.team]
	if b.platform:
		if b.platform.plan_slot>=0:
			_free_banks[b.platform.banks.size()].append(b.platform.unbind_clocks())
		fleet.ships.erase(b.id)
		if combat and b.kind==Rules.HEAVY_GUNSHIP:
			var core := Sphere.point_on_sphere(b.up,b.forward*.05)
			fleet.crashes[b.id] = {"up":core,"at":time+Platform.CRASH_TIME}
	if b.site>=0:
		var task: Body = bodies[b.site]
		_detach(b)
		task.waiting = task.builders.is_empty()
	for worker in b.builders.duplicate():
		_next_task(bodies[worker])
	for uid in b.cargo.duplicate():
		if bodies.has(uid):
			_erase(bodies[uid],combat)
	base.units.erase(b.id)
	if b.kind==Rules.DRONE:
		base.workers.erase(b.id)
		builders.erase(b)
	elif b.kind==Rules.CARRIER:
		base.carriers.erase(b.id)
	if b.kind==Rules.DOCK:
		harbor.yards.erase(b.id)
		harbor.clearance.erase(b.id)
	if Rules.building(b.kind):
		obstacles_dirty = true
	base.buildings.erase(b.id)
	base.sites.erase(b.id)
	if b.rollout_unit>=0 and bodies.has(b.rollout_unit):
		bodies[b.rollout_unit].launch_yard = -1
	base.queued -= b.jobs.size()+b.stored.size()
	var was_burrow_mining := b.burrow!=null and b.burrow.is_mining()
	if b.ore>=0:
		owners.erase(b.ore)
	bodies.erase(b.id)
	if Rules.building(b.kind) or was_burrow_mining:
		_income(b.team)
	if combat:
		sides[1-b.team].kills += 1
		if b.team==0 and Rules.building(b.kind):
			message.emit("%s đã bị phá hủy." % Rules.NAMES[b.kind])
	removed.emit(b.id)
	if bodies.size()<=200:
		_scan = 0.

var support_timer := 0.
var clones: Array[int] = []

func capacity(team: int) -> void:
	var base := sides[team]
	# Sức chứa gốc luôn đủ để trả cho lần lên cấp kế tiếp, không cần xây kho.
	var cmd := commander(team)
	var need: Array = Rules.LEVEL_COSTS[clampi(cmd.level if cmd else 1,1,Rules.LEVEL_COSTS.size())-1]
	var metal := maxi(500,int(need[1]))
	var power := maxi(500,int(need[2]))
	var slots := 0
	for id in base.buildings:
		var b: Body = bodies[id]
		if b.demolishing or not b.complete():
			continue
		var bonus: int = [100,150,225][b.level-1]
		if b.kind==Rules.DEPOT:
			metal += bonus
		if b.kind==Rules.BATTERY:
			power += bonus
		if b.kind==Rules.MISSILEWORKS:
			slots += 3
	base.shields = building_ids(team,Rules.SHIELD)
	base.metal_cap = metal
	base.power_cap = power
	base.metal = minf(metal,base.metal)
	base.power = minf(power,base.power)
	base.slots = slots
	base.ammo = mini(base.ammo,slots)

func fabricate(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	var base := sides[team]
	if winner>=0 or not b or b.team!=team or b.kind!=Rules.MISSILEWORKS or not b.complete() or b.demolishing or b.upgrading:
		return "Nhà máy tên lửa chưa sẵn sàng."
	var busy := b.fabricating or b.rollout>=0. or b.folding>0.
	if busy and not is_player(team):
		return "Dây chuyền đang bận."
	if _missiles_reserved(team)>=base.slots:
		return "Kho tên lửa đã đầy."
	var power := Rules.factory_missile_power(b.level)
	if not Rules.pay_missile(base,power):
		return Rules.missile_shortage(base,power)
	if busy:
		b.queued_power.append(power)
		return "Đã xếp hàng tên lửa (%d đang chờ)." % b.orders
	b.missile_paid = power
	b.fabricating = true
	b.progress = 0.
	return "Đang chế tạo tên lửa."

# Số chỗ kho đã bị chiếm: có sẵn, đang làm, đang ra lò và đang chờ.
func _missiles_reserved(team: int) -> int:
	var total := sides[team].ammo
	for uid in building_ids(team,Rules.MISSILEWORKS):
		var shop: Body = bodies[uid]
		total += shop.orders
		if shop.fabricating or (shop.rollout>=0. and not shop.delivered):
			total += 1
	return total

# Một dây chuyền: chế tạo -> ra lò (deploy) -> đóng lò (fold) -> quả kế tiếp.
func _missile_line(team: int,shop: Body,dt: float) -> void:
	shop.work_active = false
	if not shop.complete() or shop.demolishing:
		return
	var base := sides[team]
	if shop.rollout>=0.:
		shop.rollout += dt
		var handover := Rules.DEPLOY_SECONDS*Rules.DELIVER_AT
		if not shop.delivered and shop.rollout>=handover-1.e-6:
			if base.ammo<base.slots:
				base.ammo += 1
				shop.delivered = true
				if is_player(team):
					message.emit("Tên lửa mới đã ra lò — Sẵn sàng khai hỏa!")
			else:
				shop.rollout = handover # kho đầy: giữ tên lửa trên bệ ray
		if shop.delivered and shop.rollout>=Rules.DEPLOY_SECONDS:
			shop.rollout = -1.
			shop.folding = Rules.FOLD_SECONDS
	elif shop.folding>0.:
		shop.folding = maxf(0.,shop.folding-dt)
	elif shop.fabricating:
		if shop.upgrading:
			return
		# Đưa đạn ra ray cũng tính vào thời gian chế tạo cho đến lúc vào kho.
		var machining := Rules.factory_missile_seconds(shop.level)-Rules.DEPLOY_SECONDS*Rules.DELIVER_AT
		var work := dt*base.rate
		shop.progress = minf(1.,shop.progress+work/machining)
		shop.work_active = work>0. and shop.progress<1.-1.e-8
		if shop.progress>=1.-1.e-8:
			shop.fabricating = false
			shop.progress = 0.
			shop.rollout = 0.
			shop.delivered = false
	elif shop.orders>0:
		shop.missile_paid = shop.queued_power.pop_front()
		shop.fabricating = true
	elif shop.auto_missile and not shop.upgrading and Rules.can_fund_missile(base,Rules.factory_missile_power(shop.level)) and _missiles_reserved(team)<base.slots:
		fabricate(team,shop.id)

func toggle_auto_missile(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	if winner>=0 or not b or b.team!=team or b.kind!=Rules.MISSILEWORKS or not b.complete() or b.demolishing:
		return "Nhà máy tên lửa chưa sẵn sàng."
	b.auto_missile = not b.auto_missile
	return "Tự động chế tạo: %s." % ("Bật" if b.auto_missile else "Tắt")

# Classic và bệ dùng đạn trong kho có cùng kiểu hiển thị, nhưng thông số riêng từng quả.
func schedule_strike(source: Body,point: Vector3,seconds: float,damage:=0.,radius:=Rules.BLAST) -> void:
	var bonus := Rules.launcher_bonus(source.level) if source.kind in Rules.LAUNCHERS else 0.
	strikes.append({"team":source.team,"up":point,"due":time+seconds,"damage":damage,"launch_bonus":bonus,"radius":radius})
	strike.emit(source.center(),terrain.surface(point),source.team,seconds)
	message.emit("Tên lửa đang bay • %d giây tới mục tiêu." % seconds)

func fire_ammo(team: int,id: int,p: Vector3,slot:=-1) -> String:
	var b: Body = bodies.get(id)
	if b and b.team==team and b.kind==Rules.CRUISER and winner<0 and b.hp>0.:
		return b.platform.launch(self,b,slot,p)
	if not b or b.team!=team or b.kind not in Rules.LAUNCHERS or not b.complete() or b.demolishing or b.upgrading or b.missile>time or winner>=0:
		return "Bệ phóng chưa sẵn sàng."
	if sides[team].ammo<=0:
		return "Hết đạn. Hãy chế tạo ở xưởng tên lửa."
	var issue := Rules.missile_target_error(b.up,p)
	if not issue.is_empty():
		return issue
	var target := p.normalized()
	sides[team].ammo -= 1
	b.missile = time+45.
	launched.emit(b.id)
	schedule_strike(b,target,Rules.MISSILE_FLIGHT)
	return ""

func produce_icbm(team: int,id: int) -> String:
	var b: Body = bodies.get(id)
	if winner>=0 or not b or b.team!=team or b.kind!=Rules.MISSILE_PAD or not b.pad:
		return "Chọn Bệ phóng tên lửa hợp lệ."
	var err := b.pad.start_produce(self,b,true)
	if not err.is_empty():
		return err
	if b.pad.state==MissilePad.READY:
		return "Đã nạp một tên lửa từ kho."
	return "Đang chế tạo tên lửa chiến lược."

func toggle_pad_auto(team: int,id: int) -> bool:
	var b: Body = bodies.get(id)
	if not b or b.team!=team or b.kind!=Rules.MISSILE_PAD or not b.pad:
		return false
	b.pad.auto_produce = not b.pad.auto_produce
	if b.pad.auto_produce and b.pad.state==MissilePad.STANDBY:
		b.pad.start_produce(self,b,false)
	return b.pad.auto_produce

func set_pad_aiming(team: int,id: int,active: bool) -> void:
	var b: Body = bodies.get(id)
	if b and b.team==team and b.kind==Rules.MISSILE_PAD and b.pad:
		b.pad.set_aiming(time,active)

func launch_icbm(team: int,id: int,p: Vector3) -> String:
	var b: Body = bodies.get(id)
	if winner>=0 or not b or b.team!=team or b.kind!=Rules.MISSILE_PAD or not b.pad:
		return "Bệ phóng tên lửa chưa sẵn sàng."
	return b.pad.begin_launch(self,b,p)

func upgrade_group(team: int,ids: Array) -> String:
	var count := 0
	var skipped := 0
	for id in ids:
		var b: Body = bodies.get(id)
		if b and b.team==team and upgrade_cost(b)>0:
			if upgrade(team,id)=="":
				count += 1
			else:
				skipped += 1
	return "Đang nâng %d công trình • %d chưa đủ KL" % [count,skipped]

func load_troops(team: int,id: int,ids: Array,at_ramp:=false) -> int:
	var car: Body = bodies.get(id)
	if winner>=0 or not car or car.team!=team or car.seats()==0 or car.hp<=0.:
		return 0
	if car.kind==Rules.FERRY and not at_ramp:
		return fleet.embark(self,car,ids)
	var n := 0
	for uid in ids:
		var b: Body = bodies.get(uid)
		if car.cargo.size()>=car.seats():
			break
		if not b or b.team!=team or b.layer!=Rules.LAND or not b.mobile() or b.kind in [Rules.TRUCK,Rules.COMMANDER] or b.riding>=0 or b.staging>=0 or b.illusion or b.decoy or Rules.dist(b.up,car.up)>(27. if at_ramp else 16.):
			continue
		if car.kind==Rules.FERRY:
			var cost := FleetOps.weight(b.kind)
			if car.platform.loaded_weight+cost>car.seats():
				continue
			car.platform.loaded_weight += cost
		if b.burrow:
			b.burrow.cancel_mining(self,b)
		if b.melee:
			b.melee.cancel()
			b.melee.chasing = -1
		if b.mech:
			b.mech.interrupt()
		b.riding = id
		embarked.emit(b.id)
		b.tactical_buff = false
		b.spotted = -1
		b.focus = -1
		b.locks.clear()
		b.mode = Rules.HOLD
		b.moving = false
		b.path.clear()
		car.cargo.append(uid)
		n += 1
	if n>0:
		if car.kind==Rules.TRUCK:
			car.cargo_started = time
		# Hủy khóa trước khi xử lý khiên, phản đòn hay nổ lan, kể cả lên/xuống cùng tick.
		if _batch_shots:
			_collect_shots()
			var keep := 0
			for i in range(0,_web_shots.size(),SHOT_SIZE):
				if not car.cargo.has(int(_web_shots[i])):
					if i!=keep:
						for j in SHOT_SIZE:
							_web_shots[keep+j] = _web_shots[i+j]
					keep += SHOT_SIZE
			_web_shots.resize(keep)
		_flights = _flights.filter(func(f):return not car.cargo.has(f.target))
		powers.missiles = powers.missiles.filter(func(m):return not car.cargo.has(m.id))
		for unit: Body in bodies.values():
			if car.cargo.has(unit.focus):
				unit.focus = -1
				if unit.mode==Rules.FOCUS:
					unit.mode = Rules.HOLD
					unit.path.clear()
					unit.moving = false
			if car.cargo.has(unit.spotted):
				unit.spotted = -1
			for channel in unit.locks.keys():
				if car.cargo.has(unit.locks[channel]):
					unit.locks.erase(channel)
			if unit.melee and car.cargo.has(unit.melee.victim):
				unit.melee.cancel()
			if unit.burrow and car.cargo.has(unit.burrow.victim):
				unit.burrow.cancel_combat()
			if unit.mech and car.cargo.has(unit.mech.burst_target):
				unit.mech.interrupt()
			if car.cargo.has(unit.service_target):
				unit.service_target = -1
				unit.service_active = false
			if car.cargo.has(unit.mend):
				_next_task(unit)
		_scan = 0.
	return n

func unload(team: int,id: int,beach:=Vector3.ZERO,at_ramp:=false) -> int:
	var car: Body = bodies.get(id)
	if winner>=0 or not car or car.team!=team or car.seats()==0 or car.hp<=0.:
		return 0
	if car.kind==Rules.FERRY and not at_ramp:
		return fleet.disembark(self,car,beach)
	var n := 0
	var passengers := car.cargo.duplicate()
	if at_ramp and passengers.size()>1:
		passengers = passengers.slice(-1)
	for uid in passengers:
		var b: Body = bodies.get(uid)
		if not b:
			car.cargo.erase(uid)
			continue
		for j in 96:
			var offset := Sphere.tangent(car.up,car.forward).rotated(car.up,TAU*j/16.)*(5.+floori(j/16.)*2.)
			var p := Sphere.point_on_sphere(car.up,offset)
			if at_ramp:
				p = Sphere.point_on_sphere(beach,offset*(0. if j==0 else .65))
			if not nav.valid(Rules.LAND,p) or occupied(p,b.radius):
				continue
			var clear := true
			for other: Body in bodies.values():
				if other.riding<0 and other.layer==Rules.LAND and Rules.dist(p,other.up)<other.radius+b.radius:
					clear = false
					break
			if clear:
				b.riding = -1
				b.up = p
				b.goal = p
				b.forward = Sphere.tangent(p,car.forward)
				b.jam_time = 0.
				_scan = 0.
				var surface := terrain.sample(p)
				b.altitude = surface.y
				b.slope = surface.z
				car.cargo.erase(uid)
				if at_ramp:
					car.platform.loaded_weight -= FleetOps.weight(b.kind)
				n += 1
				break
	if n>0 and car.kind==Rules.TRUCK:
		car.cargo_started = time
	return n

func _support() -> void:
	for team in 2:
		if not is_player(team):
			continue
		var base := sides[team]
		var cmd := commander(team)
		var skill := base.skill
		if base.second or skill.mode != Rules.Skill.Mode.AUTO or not can_use_titan_skill(team):
			continue
		var result := skill.cast(self,cmd,Vector3.ZERO)
		cmd.skill_time = time + (skill.cooldown if result.is_empty() else 1.0)
		if result.is_empty():
			skill_used.emit(cmd.id)
		if winner>=0:
			return
	for uid in clones.duplicate():
		if not bodies.has(uid):
			clones.erase(uid)
		elif bodies[uid].expiry<=time:
			_erase(bodies[uid],false)
			clones.erase(uid)

# Cả hai bộ quét dùng cùng thời điểm, dữ liệu đầu vào và cách xử lý kết quả.
var use_spatial := ClassDB.class_exists(&"BattleSpatial") and ClassDB.class_has_method(&"BattleSpatial",&"scan_v3") and Sphere.R==1000. and "--script-grid" not in OS.get_cmdline_user_args()
var use_motion := use_spatial and Atlas.N==288 and ClassDB.class_has_method(&"BattleSpatial",&"march_v2") and ClassDB.class_has_method(&"BattleSpatial",&"settle_v1") and "--script-motion" not in OS.get_cmdline_user_args()
var _native_tick := false
var web_grid = JavaScriptBridge.get_interface("BattleGrid") if OS.has_feature("web") and "--script-grid" not in OS.get_cmdline_user_args() else null
var web_motion
var _web_pending := "--script-motion" not in OS.get_cmdline_user_args()
var native_steps := 0
var travel_steps := 0
var native_scans := 0
var _settled := false

func _spatial_tick() -> void:
	_settled = false
	var poses := PackedVector3Array()
	if _native_tick or web_motion:
		poses.resize(bodies.size()*2)
	var units: Array[Body] = []
	var rows := PackedFloat32Array()
	var k := 0
	for id in bodies:
		var body: Body = bodies[id]
		k = body.pack_scan(time,units,rows,poses,k)
	if k==0:
		return
	# GDScript ghi kết quả trực tiếp vào mảng, DLL có thể trả về bản sao.
	var input_digest := hash(rows) if combat_log else 0
	var result: PackedFloat32Array
	if measure:
		_lap(&"pack")
	if web_grid and units.size()>80:
		# Keep the scan and its separation pass in the same per-match buffer.
		var scanner = web_motion if web_motion else web_grid
		var buffer = scanner.scan(Marshalls.raw_to_base64(rows.to_byte_array()),Sphere.R)
		if buffer and JavaScriptBridge.is_js_buffer(buffer):
			result = JavaScriptBridge.js_buffer_to_packed_byte_array(buffer).to_float32_array()
		if result.size()!=k:
			web_grid = null
			web_motion = null
			result = Spatial.scan(rows,Sphere.R)
		elif web_motion:
			poses.resize(units.size()*2)
			var settled = web_motion.settle(Marshalls.raw_to_base64(poses.to_byte_array()),buffer,Rules.AURA_RADIUS)
			poses = _web_vectors(settled,poses.size())
			_settled = not poses.is_empty()
			if measure and _settled:
				native_scans += 1
	elif use_spatial and units.size()>200:
		result = ClassDB.class_call_static(&"BattleSpatial",&"scan_v3",rows)
		if result.size()!=k or not is_finite(result[0]):
			use_spatial = false
			push_warning("Dữ liệu BattleSpatial không hợp lệ. Đã chuyển sang GDScript.")
			result = Spatial.scan(rows,Sphere.R)
	else:
		result = Spatial.scan(rows,Sphere.R)
	if measure:
		_lap(&"query")
	if combat_log:
		print("SCAN t=%.2f units=%d input=%d output=%d" % [time,units.size(),input_digest,hash(result)])
	if _native_tick and use_spatial:
		poses.resize(units.size()*2)
		var resolved = ClassDB.class_call_static(&"BattleSpatial",&"settle_v1",poses,result,terrain.cells,terrain.fields,Rules.AURA_RADIUS)
		if resolved is PackedVector3Array and resolved.size()==poses.size():
			poses = resolved
			_settled = true
			if measure:
				native_scans += 1
		else:
			use_motion = false
			_native_tick = false
			push_warning("Không nhận được kết quả tách quân. Chuyển sang GDScript.")
	k = 0
	var at := 0
	for b in units:
		if _settled:
			var sample := poses[at+1]
			if sample.z>=2.:
				b.up = poses[at]
				b.altitude = sample.x
				b.slope = sample.y
			b.tactical_buff = (int(sample.z)&1)!=0
			at += 2
		else:
			var shift := Vector3(result[k+14],result[k+15],result[k+16])
			if not shift.is_zero_approx() and b.staging<0:
				_push(b,shift.limit_length(b.radius)/Sphere.R)
		var ground := int(result[k+Spatial.GROUND_LOCK])
		var air := int(result[k+Spatial.AIR_LOCK])
		var seen := int(result[k+Spatial.SPOTTED])
		# Bản quét đồng bộ chỉ trả về ID từ danh sách này, không xóa đơn vị giữa hai vòng.
		if ground>=0:
			b.locks.ground = ground
		if air>=0:
			b.locks.air = air
		if seen>=0:
			b.spotted = seen
		if combat_log and b.kind==Rules.RECON:
			var d := -1.
			if seen>=0:
				var spot: Body = bodies[seen]
				d = Rules.dist(b.up,spot.up)
			print("RECON t=%.2f id=%d seen=%d ground=%d after_push_m=%.2f" % [time,b.id,seen,ground,d])
		k += Spatial.STRIDE

func tick(dt: float) -> void:
	if winner>=0:
		return
	if measure:
		_mark = Time.get_ticks_usec()
	time += dt
	powers.tick(self)
	historical_effects.tick(self)
	if sides[0].second and is_player(0):
		sides[0].second.tick(self)
	if winner>=0:
		return
	for base in sides:
		for uid in base.shields:
			var tower: Body = bodies.get(uid)
			if tower and tower.installation and not tower.demolishing and tower.stunned<=time:
				tower.installation.tick(self,tower,dt)
	_damage(dt)
	if measure:
		_lap(&"damage")
	if winner>=0:
		return
	for team in 2:
		_economy(team,dt)
	support_timer -= dt
	if support_timer<=0:
		support_timer = 1.
		_support()
	if winner>=0:
		return
	fleet.step(self,dt)
	if winner>=0:
		return
	bot.think(self)
	harbor.clear_gates(self)
	_mend(dt)
	if measure:
		_lap(&"orders")
	_native_tick = use_motion and use_spatial and bodies.size()>200
	if web_grid and _web_pending and bodies.size()>200:
		_web_pending = false
		if web_grid.createMotion:
			web_motion = web_grid.createMotion(terrain.cells.size(),terrain.fields.size(),Atlas.N,Sphere.R)
			if web_motion and (not _upload_atlas(false,terrain.cells.to_byte_array()) or not _upload_atlas(true,terrain.fields.to_byte_array())):
				web_motion = null
			if web_motion and web_motion.flights!=null:
				_start_shots()
			_step_wasm = web_motion!=null and web_motion.step!=null
			if _step_wasm:
				for b: Body in bodies.values():
					if b.platform:
						_register_banks(b.platform)
	_scan -= dt
	if _scan<=0:
		fleet.detect(self)
		_radar.sweep(self)
		_spatial_tick()
		fleet.scan(self)
		_scan = .15
		if measure:
			_lap(&"push")
		if not _settled:
			_update_radar()
		if measure:
			_lap(&"aura")
	var units := bodies.values()
	var moves := _march_batch(units,dt) if _native_tick or (web_motion and units.size()>200) else PackedVector3Array()
	if measure:
		_lap(&"march")
	# Một lượt trên cùng danh sách. Đòn cận chiến có thể kết thúc trận ngay giữa lượt.
	var ghosts: Array[int] = powers.ghosts
	var web_moves := web_motion!=null and not moves.is_empty()
	var plan_limit := _plan_limit if _step_wasm and web_motion!=null else -1
	for b: Body in units:
		if b.historical_companion:
			continue
		if b.step(self,time,dt,moves,units,ghosts,web_moves,_bank_plans,plan_limit):
			return
	if measure:
		_lap(&"units")
