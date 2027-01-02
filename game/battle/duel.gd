extends "res://scripts/controls.gd"

const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
const HUD = preload("res://battle/hud.gd")
const Art = preload("res://battle/presentation_ext.gd")
const StrikeZone = preload("res://battle/strike_zone.gd")
const RangeRings = preload("res://battle/range_rings.gd")
const UpgradeTimers = preload("res://battle/upgrade_timers.gd")
const Landing = preload("res://battle/landing.gd")
const DROP_SECONDS := 3.2
const STEP := .05
var globe: Planet
var sun: DirectionalLight3D
var timers := UpgradeTimers.new()
var rings := RangeRings.new()
var zone := StrikeZone.new()
var state: State
var board: HUD
var art: Art
var previous := ""
var elapsed := 0.0
var showcase := false
var filmed_unit := -1
var observer: RefCounted
var tour := false
var parade := false
var cast_stage := 0
# Quân số của chế độ trình diễn --frontline. Trận thường luôn dùng R.LIMIT.
var front_size := Vector2i(R.LIMIT,R.LIMIT)
var reinforcements := [[],[]]
var serial := [0,0]
var cpu_sim := 0
var cpu_art := 0
var prof_sim := 0
var prof_art := 0
var frame_samples := PackedStringArray()
var frontline := false
var defense_front := false
const NavalFront = preload("res://battle/naval_front.gd")
var naval_front: NavalFront
var mixed := false
var center := Vector3.ZERO
var frame_times := PackedFloat64Array()
var last_frame := 0
var warm_frames := 0
var start_tick := 0
var turns := 0
var launches := [0,0]
var zoom_bounds := Vector2(2000.,0.)
var preview_hold := 0.0
var homes: Array = []      # điểm hạ cánh đã chọn: [ta, địch]. Rỗng = vị trí mặc định
var pad_cache := {}        # điểm hạ cánh đã tính cho từng hành tinh
var drop_time := 0.0
var touched := false

func _preview_orbit() -> bool:
	return board!=null and board.page in ["start","story","landing"]

func _input(event: InputEvent) -> void:
	if board and board.page=="" and event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN] and board.buttons.get("strip",Rect2()).has_point(event.position):
		board.scroll_cards(-1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1)
		return
	super._input(event)
	if _preview_orbit():
		if event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN] and hud.action_at(event.position).is_empty():
			view.desired = clampf(view.desired,_closest(),Orbit.FAR)
			preview_hold = 2.5
		elif dragged and (event is InputEventMouseMotion or event is InputEventScreenDrag):
			preview_hold = 2.5
			
func _closest() -> float:
	return 700. if board.page=="landing" else 1850.

# Đặt camera nhìn căn cứ xanh, hướng về phía địch ở trên màn hình.
func _view_base() -> void:
	var here: Vector3 = state.homes[0]
	view.axes = Sim.frame(here,-Sim.tangent(here,state.homes[1]))
	view.framing = Vector3.ZERO

func _open_landing() -> void:
	if not pad_cache.has(board.planet):
		pad_cache[board.planet] = Landing.pads(state)
	board.pads = pad_cache[board.planet]
	board.pad = -1
	_page("landing")
	view.focus(board.pads[0][0],true)
	view.desired = 1500.

func _pick_pad(i: int) -> void:
	if i<0 or i>=board.pads.size():
		return
	board.pad = i
	view.focus(board.pads[i][0],true)
	view.desired = 1100.
	audio.cue("select")

func _start_drop() -> void:
	drop_time = 0.0
	touched = false
	view.camera.h_offset = 0.
	_view_base()
	view.distance = 240.
	view.desired = 240.
	view.update(0.)
	audio.cue("artillery")

func _drop(dt: float) -> void:
	drop_time += dt
	var t := clampf(drop_time/DROP_SECONDS,0.,1.)
	view.distance = lerpf(240.,Orbit.HOME,smoothstep(0.,1.,t))
	view.desired = view.distance
	view.update(dt)
	art.update(dt,selected,-1,1.)
	var leader: int = state.sides[0].commander
	# Quân và drone chỉ xuất hiện sau khi Commander chạm đất.
	if t<1.:
		for id in state.sides[0].units:
			art.models[id].node.visible = false
			if art.models[id].has("beam"):
				art.models[id].beam.visible = false
		var up: Vector3 = state.homes[0]
		var node: Node3D = art.models[leader].node
		if node.visible:
			node.position += up*110.*(1.-t)*(1.-t)
			art._flash(node.position-up*.6,art.amber,1.3*(1.-t)+.4,.3,-up*14.)
			art._flash(node.position-up*1.4,art.exhaust,1.8*(1.-t)+.5,.7,-up*6.)
	elif not touched:
		touched = true
		audio.cue("burst")
		var ground: Vector3 = art.models[leader].node.position
		var side := Sim.tangent(state.homes[0],Vector3.RIGHT)
		for i in 18:
			var out := side.rotated(state.homes[0],i*TAU/18)
			art._flash(ground+out*3.5,art.exhaust,1.3,.8,out*9.)
	if drop_time>=DROP_SECONDS+.7:
		_end_drop()

func _end_drop() -> void:
	view.distance = Orbit.HOME
	view.desired = Orbit.HOME
	_view_base()
	view.update(0.)
	_page("")
	board.notify("Commander đã hạ cánh. Căn cứ đã được thiết lập.",3.0)

func _ready() -> void:
	if R.lite:
		Engine.max_fps = 60
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
		get_viewport().size_changed.connect(_scale_world)
		_scale_world()
	view = Orbit.new($TacticalCamera)
	audio = Sound.new(self)
	board = HUD.new()
	hud = board
	board.view = view
	board.selected = selected
	$HUD.add_child(board)
	add_child(zone)
	add_child(rings)
	add_child(timers)
	var options := OS.get_cmdline_user_args()
	var skip := 0
	for option in options:
		if option.begins_with("--titan="):
			board.variant = clampi(int(option.get_slice("=",1)),0,R.TITANS.size()-1)
		if option.begins_with("--planet="):
			board.planet = clampi(int(option.get_slice("=",1)),0,3)
		if option.begins_with("--army="):
			var counts := option.get_slice("=",1).split(",")
			if counts.size()==2 and counts[0].is_valid_int() and counts[1].is_valid_int():
				front_size = Vector2i(clampi(int(counts[0]),12,R.LIMIT),clampi(int(counts[1]),12,R.LIMIT))
		if option.begins_with("--at="):
			skip = clampi(int(option.get_slice("=",1)),0,1200)
	tour = "--orbit-tour" in options
	frontline = "--frontline" in options
	if frontline and "--warm-bench" in options:
		warm_frames = 12
	defense_front = frontline and "--defense" in options and "--skill-showcase" not in options
	parade = frontline and "--skill-showcase" in options
	if frontline and "--naval" in options and not parade and not defense_front:
		front_size = Vector2i(R.LIMIT,R.LIMIT)
		naval_front = NavalFront.new()
	var watch := "--spectate" in options or tour or (frontline and not parade)
	var direct := watch or "--play" in options or "--arsenal" in options or "--shipyard" in options or "--infantry" in options or "--tank-range" in options or "--vanguard-range" in options or "--skill-showcase" in options
	var initial_map: State.Atlas
	if direct and not ResourceLoader.exists("res://battle/planet%d.res" % board.planet):
		set_process(false)
		set_physics_process(false)
		set_process_input(false)
		board.hide()
		var loading := CenterContainer.new()
		$HUD.add_child(loading)
		loading.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var retry := Button.new()
		loading.add_child(retry)
		var request := HTTPRequest.new()
		loading.add_child(request)
		while not initial_map:
			retry.text = "Đang tải %s…" % R.PLANETS[board.planet]
			retry.disabled = true
			initial_map = await _fetch_planet(board.planet,request)
			if not initial_map:
				retry.text = "Không tải được %s. Nhấn để thử lại." % R.PLANETS[board.planet]
				retry.disabled = false
				await retry.pressed
		loading.queue_free()
		board.show()
		set_process_input(true)
		set_physics_process(true)
		set_process(true)
	for option in options:
		if option.begins_with("--seed="):
			seed(int(option.get_slice("=",1)))
	if not direct:
		_show_menu()
		return
	_new_game("",watch,skip,initial_map)
	if ("--tank-range" in options or "--vanguard-range" in options) and not watch and not frontline:
		_training_range("--vanguard-range" in options)
	elif "--infantry" in options and not watch and not frontline:
		_infantry()
	elif "--shipyard" in options and not watch and not frontline:
		_shipyard(skip)
	elif "--arsenal" in options:
		_arsenal()
	elif "--skill-showcase" in options and not frontline and not watch and state.sides[0].titan_skill:
		_page("")
		view.camera.h_offset = 0.
		view.home()
		showcase = true
		var cmd := state.commander(0)
		cmd.level = 5
		cmd.guns = R.weapon_set(R.COMMANDER,5,false)
		state._income(0)
		for i in 5:
			state._spawn(1,R.TANK,R.local(0,Vector2(16,i*4-8)))
		state._spawn(0,R.POWER,R.local(0,Vector2(-10,0)))
		state.use_skill(0,R.local(0,Vector2(160 if board.variant==R.CLASSIC else 16,0)))
	if watch and "--takeover" in options:
		_action("control")
	if watch and "--harbor" in options:
		_harbor(true)
	elif watch and "--factory=support" in options:
		var workshops := state.building_ids(0,R.SUPPORT_FACTORY)
		if not workshops.is_empty():
			board.factory = workshops.front()
			_production()
			var shop: State.Body = state.bodies[board.factory]
			view.axes = Sim.frame(shop.up,shop.forward.rotated(shop.up,.42))
			view.manual_elevation = 47.
			view.distance = 27.
			view.desired = view.distance
			view.update(0.)
	elif watch and "--factory" in options:
		_production()

# Bãi tập tùy chọn. Dùng đường đi, khóa mục tiêu và vũ khí của trận thường.
func _training_range(melee: bool) -> void:
	if "--write-movie" in OS.get_cmdline_args():
		set_process_input(false) # Giữ khung hình khi xuất video bãi tập.
	var origin: Vector3 = state.homes[0]
	var positions: Array[Vector3] = []
	var hills := "--hills" in OS.get_cmdline_user_args()
	var best := -INF
	for i in range(1,241):
		var center_up := state.local(0,Vector2.from_angle(i*2.4)*(85.+3.*i))
		if not state.nav.valid(R.LAND,center_up):
			continue
		var spots: Array[Vector3] = []
		var frame := Sim.frame(center_up,Vector3.BACK)
		var terrain_span := 0.
		var level := state.terrain.sample(center_up).y
		for offset in [Vector2(0,12),Vector2(0,19),Vector2(24,0),Vector2(0,-26),Vector2(-29,0)]:
			var up := Sim.point_on_sphere(center_up,frame.x*offset.x+frame.z*offset.y)
			if not state.nav.clear(R.LAND,center_up,up):
				break
			spots.append(up)
			terrain_span += absf(state.terrain.sample(up).y-level)
		if spots.size()==5 and terrain_span>best:
			best = terrain_span
			origin = center_up
			positions = spots
			if not hills:
				break
	if positions.size()!=5:
		_message("Không tìm được bãi tập trên hành tinh này.")
		return
	if melee:
		_vanguard_range(origin)
		return
	var tank: State.Body = state.bodies[state._spawn(0,R.TANK,positions[0])]
	tank.forward = Sim.tangent(tank.up,origin)
	var rear := -1
	for i in range(1,positions.size()):
		var target: State.Body = state.bodies[state._spawn(1,R.TRUCK,positions[i])]
		target.hp = 100.
		if i==1:
			rear = target.id
	state.order(0,[tank.id],R.TRAVEL if hills else R.MARCH,origin)
	state.order(0,[tank.id],R.FOCUS,Vector3.ZERO,rear)
	_select([tank.id])
	var close_up := "--close-up" in OS.get_cmdline_user_args()
	var pivot := origin.slerp(tank.up,.55 if close_up else .1)
	view.axes = Sim.frame(pivot,Vector3.BACK)
	view.distance = 24. if close_up else 71.
	view.desired = view.distance
	view.update(0.)
	_message("Bãi tập xe tăng  •  Nhấp phải để lái xe trong khi tháp pháo tự ngắm.")

# Bãi tập kiếm. Hai Vanguard đỏ làm bia đứng cạnh nhau, một xe chở quân, một máy phát
# và một tiêm kích trên không. Hai bia giữ nguyên máu nhưng không phản công.
func _vanguard_range(origin: Vector3) -> void:
	var axes := Sim.frame(origin,Vector3.BACK)
	var trooper := state._spawn(0,R.VANGUARD,Sim.point_on_sphere(origin,-axes.x*11.))
	var front := state._spawn(1,R.VANGUARD,Sim.point_on_sphere(origin,axes.x*1.5))
	var flank := state._spawn(1,R.VANGUARD,Sim.point_on_sphere(origin,axes.x*.58-axes.z*2.66))
	for id in [front,flank]:
		state.bodies[id].guns = {}
		state.bodies[id].lock_until = INF
		state.bodies[id].forward = Sim.tangent(state.bodies[id].up,-axes.x)
	state._spawn(1,R.TRUCK,Sim.point_on_sphere(origin,axes.x*6.3-axes.z*2.))
	state._spawn(1,R.POWER,Sim.point_on_sphere(origin,axes.x*12.5))
	state._spawn(1,R.INTERCEPTOR,Sim.point_on_sphere(origin,-axes.x*5.-axes.z*3.))
	state.order(0,[trooper],R.FOCUS,Vector3.ZERO,front)
	_select([trooper])
	view.axes = Sim.frame(origin,axes.z-.4*axes.x)
	if "--write-movie" in OS.get_cmdline_args():
		filmed_unit = trooper
		view.axes = Sim.frame(Sim.point_on_sphere(origin,-axes.x*8.),view.axes.z)
	view.manual_elevation = 29.
	view.distance = 10. if "--close-up" in OS.get_cmdline_user_args() else 22.
	view.desired = view.distance
	view.update(0.)
	_message("Vanguard  •  Nhấp phải vào mục tiêu mặt đất để đột kích.")

# Kho mẫu dùng cùng xưởng, điều khiển và dữ liệu với trận thường.
var arsenal_mode := false

func _arsenal() -> void:
	arsenal_mode = true
	var o: Vector3 = state.homes[0]
	for i in 10:
		var p := Sim.point_on_sphere(o,Vector3((i%5-2)*8.3,0.,9.+floori(i/5.)*9.))
		state._spawn(0,R.SILO+i,p)
	if "--defense" in OS.get_cmdline_user_args():
		# Bãi tập phòng thủ với trạm đã nạp sẵn, tách biệt trận thường.
		state._income(0)
		var hub: State.Body = state.bodies[state.building_ids(0,R.SHIELD).front()]
		hub.installation.charge = 1.
		hub.installation.enter(State.Installation.READY,state.time)
		state.bodies[state.building_ids(0,R.DEPOT).front()].hp *= .35
		state._spawn(1,R.FIGHTER,Sim.point_on_sphere(hub.up,Vector3(-6.,0.,22.)))
		state._spawn(1,R.TRUCK,Sim.point_on_sphere(o,Vector3(15.,0.,29.)))
		view.pan(Vector2(0.,14.))
		view.distance = 40. if "--close-up" in OS.get_cmdline_user_args() else (160. if "--far" in OS.get_cmdline_user_args() else 75.)
		view.desired = view.distance
		view.update(0.)
		return
	for i in R.FLIGHT_DECK.size():
		var p := R.local_at(o,Vector3.BACK,Vector2((i-3)*8.,16.+absf(i-3)*1.6))
		state._spawn(0,R.FLIGHT_DECK[i],p)
	for i in 4:
		state._spawn(0,[R.RECON,R.TRUCK,R.TANK,R.BURROWER][i],Sim.point_on_sphere(o,Vector3((i-1.5)*9.,0.,-30.)))
	state._spawn(0,R.MISSILE_PAD,Sim.point_on_sphere(o,Vector3(26.,0.,14.)))
	var coast := state.harbor.suggest(state,o)
	if not coast.is_empty():
		var yard: State.Body = state.bodies[state._spawn(0,R.DOCK,coast.point,false,false,coast.forward)]
		for kind in [R.CARRIER,R.FERRY,R.CRUISER,R.SUB]:
			if not state.harbor.restriction(yard,kind).is_empty():
				continue
			var p := state._rally_point(yard,kind)
			if not p.is_zero_approx():
				state._spawn(0,kind,p,false,false,yard.forward)
	state.commander(0).level = 5
	state._income(0)
	state.transform_commander(0)
	if "--workshop" in OS.get_cmdline_user_args():
		# A playable repair demonstration, isolated from normal matches.
		board.inspected = state.building_ids(0,R.REPAIR).front()
		for kind in [R.SHIELD,R.DEPOT,R.AIRBASE]:
			var damaged: State.Body = state.bodies[state.building_ids(0,kind).front()]
			damaged.hp *= .4
		state._spawn(0,R.POWER,Sim.point_on_sphere(o,Vector3(8.,0.,26.)),true)
		state.upgrade(0,state.building_ids(0,R.BATTERY).front())
		view.pan(Vector2(8.,10.))
	else:
		state.commander(0).transition = .001
	view.pan(Vector2(0,1.))
	view.distance = 94.
	view.desired = view.distance
	view.update(0.)
	board.offsets[0] = 1
	if "--workshop" in OS.get_cmdline_user_args():
		board.notify("Nhấp phải để đổi việc  •  Trạm chắn bị hỏng  /  Máy phát đang xây  /  Kho điện đang nâng cấp",6.)
	else:
		board.factory = state.building_ids(0,R.AIRBASE).front()
		_production()
		board.notify("Kho mẫu  •  N xem hạm đội  •  Chọn một đơn vị để xem lệnh riêng",5.)
	if "--harbor" in OS.get_cmdline_user_args():
		_harbor(true)

# Bãi tập xây ven bờ, dùng đúng mô hình, hàng đợi và luật đặt của trận thường.
func _infantry() -> void:
	var origin := state.local(0,Vector2(0.,15.))
	var id := state._spawn(0,R.BARRACKS,origin)
	var forward: Vector3 = state.bodies[id].forward
	for i in R.ROBOT_LINE.size():
		var at := R.local_at(origin,-forward,Vector2((i%4-1.5)*6.4,8.+floori(i/4.)*7.))
		state._spawn(0,R.ROBOT_LINE[i],at)
	board.factory = id
	_production()
	if "--walkers" in OS.get_cmdline_user_args():
		board.scroll_cards(1)
	view.axes = Sim.frame(R.local_at(origin,-forward,Vector2(0.,7.)), -forward.rotated(origin,.18))
	view.distance = 31.
	view.desired = view.distance
	view.manual_elevation = 35.
	view.update(0.)

func _shipyard(skip: int) -> void:
	var coast := state.harbor.suggest(state,state.homes[0])
	if coast.is_empty():
		_message("Chưa tìm thấy bờ phù hợp.")
		return
	var id := state._spawn(0,R.DOCK,coast.point,false,false,coast.forward)
	state.train(0,id,R.BARRACUDA)
	state.train(0,id,R.MANTA)
	var second := state.harbor.suggest(state,coast.point)
	# Chế độ xem hai dây chuyền cùng ra tàu, dùng trực tiếp lịch sản xuất của trận.
	if "--paired" in OS.get_cmdline_user_args() and not second.is_empty():
		var next := state._spawn(0,R.DOCK,second.point,false,false,second.forward)
		state.train(0,next,R.BARRACUDA)
		state.train(0,next,R.MANTA)
		for i in skip*20:
			_step_match()
			if state.winner>=0:
				break
		var left := State.Harbor.center(coast.point,coast.forward)
		var right := State.Harbor.center(second.point,second.forward)
		var mid := left.slerp(right,.5)
		var front := (right-left).cross(mid).normalized()
		if front.dot(coast.forward)<0.:
			front = -front
		view.axes = Sim.frame(mid,front)
		view.distance = maxf(176.,R.dist(left,right)+80.)
		view.desired = view.distance
		view.manual_elevation = 57.
		view.update(0.)
		return
	var center: Vector3 = coast.point if second.is_empty() else second.point
	if "--close-up" in OS.get_cmdline_user_args():
		center = coast.point.slerp(center,.48)
	view.axes = Sim.frame(Art.Bay.dock_up(center,coast.forward),coast.forward)
	view.distance = 148.
	view.desired = view.distance
	view.manual_elevation = 63.
	view.update(0.)
	_place(R.DOCK)
	board.pointer = view.screen(state.terrain.surface(center))

func _harbor(instant:=false) -> void:
	var docks := state.building_ids(0,R.DOCK)
	if docks.is_empty():
		if not observer:
			_place(R.DOCK)
		var coast := state.harbor.suggest(state,state.commander(0).up)
		if not coast.is_empty():
			view.focus(coast.point,true,coast.forward)
			view.desired = 146.
		_message("Rê chuột dọc bờ để tìm cửa ra màu xanh." if not observer else "Phe xanh chưa có xưởng tàu.")
		return
	var pos := (docks.find(board.factory)+1)%docks.size()
	board.factory = docks[pos]
	var dock: State.Body = state.bodies[board.factory]
	_production()
	if arsenal_mode:
		board.offsets[1] = 1
		var sea := Sim.point_on_sphere(dock.up,dock.forward*59.)
		view.axes = Sim.frame(sea,-dock.forward)
		view.distance = 182.
		view.desired = view.distance
		view.update(0.)
		board.notify("Chọn tàu ngầm [D]  •  Tuần dương [R] và [1–4]  •  Đổ bộ [U]",4.)
		return
	# Bao trọn cầu trục và luồng ra của mẫu tàu 1:1 khi nhấn N.
	var point := Art.Bay.dock_up(dock.up,dock.forward)
	view.focus(point,true,dock.forward)
	view.desired = 146.
	if instant:
		view.axes = Sim.frame(point,dock.forward)
		view.distance = view.desired
		view.update(0.)

# Trình diễn kỹ năng trong chế độ giao tranh đông quân. Chỉ phe người chơi thi triển.
func _front_skills() -> void:
	var cmd := state.commander(0)
	var kit := state.tactical(0) if cmd.titan else state.primary(0)
	if cast_stage==1 and state.time>=1.45:
		if state.transform_commander(0)=="":
			cast_stage = 2
	if (cast_stage==0 and state.time>=.65) or (cast_stage==2 and cmd.titan and state.time>=3.25):
		var aim := Sim.point_on_sphere(cmd.up,Sim.tangent(cmd.up,center)*160.) if board.variant==R.CLASSIC and not cmd.titan else center
		if kit is State.Forms and kit.code=="mark":
			aim = state.commander(1).up
		elif kit is State.Forms and kit.code=="vault":
			for i in 16:
				var point := Sim.point_on_sphere(cmd.up,Sim.tangent(cmd.up,center).rotated(cmd.up,i*TAU/16)*12.)
				if state.nav.clear(cmd.layer,cmd.up,point) and not state.occupied(point,cmd.radius,cmd.id):
					aim = point
					break
		_refill_front()
		var before := Vector2i(state.sides[0].units.size(),state.sides[1].units.size())
		var issue := state.use_tactical(0,aim) if cmd.titan else state.use_skill(0,aim)
		if issue=="":
			print("CAST ",kit.title," before=",before," t=",state.time," shots=",state.projectiles_fired," units=",state.sides[0].units.size(),"/",state.sides[1].units.size())
			cast_stage += 1
		elif Engine.get_physics_frames()%60==0:
			print("WAIT ",kit.title," ",issue)
	_refill_front()

func _refill_front() -> void:
	for team in 2:
		var cap := front_size[team]
		if naval_front:
			cap -= state.sides[team].queued
		if parade and team==0 and board.variant==6:
			if cast_stage==0:
				cap -= 5
			elif cast_stage<3:
				cap -= 1
		while state.sides[team].units.size()<cap:
			var slot: Array = reinforcements[team][serial[team]%reinforcements[team].size()]
			serial[team] += 1
			var unit: State.Body = state.bodies[state._spawn(team,slot[0],slot[1])]
			unit.cloaked = defense_front and unit.kind==R.HEAVYJET
			unit.goal = slot[3] if naval_front else center
			unit.path = slot[2]
			unit.mode = R.MARCH

func _step_match() -> void:
	var begin := Time.get_ticks_usec() if frontline else 0
	if observer:
		observer.think(state)
	# The mixed benchmark puts both leaders in the firing line. Keep combat
	# running for the whole sample instead of measuring the end screen.
	if frontline and (mixed or naval_front):
		for team in 2:
			var cmd := state.commander(team)
			cmd.hp = cmd.maximum
	if showcase and state.time>=2.0 and state.time<2.0+STEP:
		state.transform_commander(0)
	if showcase and state.time>=3.7:
		showcase = false
		var point := R.local(0,Vector2(16,0))
		state._spawn(1,R.TANK,point)
		_select([state.sides[0].commander])
		_action("tactical")
		if board.tactical_aim and "--aim" not in OS.get_cmdline_user_args():
			var issue := state.use_tactical(0,point)
			board.aiming = false
			if issue!="":
				_message(issue)
	state.tick(STEP)
	if parade and state.winner<0:
		_front_skills()
	elif naval_front and state.winner<0:
		naval_front.tick(STEP)
		_refill_front()
		for team in 2:
			naval_front.min_live[team] = mini(naval_front.min_live[team],state.sides[team].units.size())
	elif defense_front and state.winner<0:
		_refill_front()
	if frontline:
		cpu_sim += Time.get_ticks_usec()-begin

var map_request: HTTPRequest

# Menu chỉ giữ lưới quỹ đạo. Đổi hành tinh giữ nguyên góc xoay và mức thu phóng.
func _select_planet(index: int) -> void:
	board.map_status = ""
	if index==board.planet:
		return
	board.planet = index
	globe.select_preview(index)
	board.queue_redraw()

func _enter_planet(action: String) -> void:
	if action=="choose" and state:
		_open_landing()
		return
	var index := board.planet
	var request := HTTPRequest.new()
	add_child(request)
	map_request = request
	board.map_status = "Đang tải %s…" % R.PLANETS[index]
	board.queue_redraw()
	await RenderingServer.frame_post_draw
	if request!=map_request:
		return
	var resource := "res://battle/planet%d.res" % index
	var atlas: State.Atlas
	if ResourceLoader.exists(resource):
		atlas = load(resource)
	else:
		atlas = await _fetch_planet(index,request)
	if request!=map_request:
		return
	map_request = null
	request.queue_free()
	if not atlas:
		board.map_status = "Lỗi tải bản đồ. Nhấn lại để thử."
		board.queue_redraw()
		return
	board.map_status = ""
	_new_game("landing" if action=="choose" else "",action=="watch",0,atlas)
	if action=="arsenal":
		_arsenal()

func _fetch_planet(index: int,request: HTTPRequest) -> State.Atlas:
	var digest: String = ProjectSettings.get_setting("battle/planet%d" % index,"")
	if digest.length()!=64:
		return null
	var filename := "planet%d-%s.res" % [index,digest]
	var path := "user://"+filename
	if not FileAccess.file_exists(path) or FileAccess.get_sha256(path)!=digest:
		if not OS.has_feature("web"):
			return null
		var location = JavaScriptBridge.get_interface("window").location
		var base := str(location.origin)+str(location.pathname).get_base_dir()
		request.timeout = 120.
		request.download_chunk_size = 1024*1024
		request.download_file = path
		request.body_size_limit = 48*1024*1024
		if request.request(base.path_join(filename))!=OK:
			return null
		var response: Array = await request.request_completed
		if response[0]!=HTTPRequest.RESULT_SUCCESS or response[1]!=200 or FileAccess.get_sha256(path)!=digest:
			return null
	return ResourceLoader.load(path) as State.Atlas

func _clear_match() -> void:
	arsenal_mode = false
	showcase = false
	for layer in [$Units,$Effects]:
		for child in layer.get_children():
			layer.remove_child(child)
			child.queue_free()
	selected.clear()
	observer = null
	board.aiming = false
	board.group.clear()
	zone.reset()
	rings.reset()
	timers.reset()
	art = null
	board.state = null
	state = null

func _build_globe(atlas: State.Atlas) -> void:
	view.terrain = atlas
	for child in $Planet.get_children():
		$Planet.remove_child(child)
		child.queue_free()
	globe = Planet.new()
	globe.build($Planet,true,atlas,board.planet)
	sun = $Planet/KeyLight
	sun.shadow_enabled = not (R.lite or dense)

func _show_menu() -> void:
	board.map_status = ""
	_page("start")
	if globe and not state:
		return
	_clear_match()
	homes = []
	board.watching = false
	frontline = false
	tour = false
	_build_globe(null)
	view.home()
	view.camera.h_offset = -315.
	view.distance = 3060.
	view.desired = 3060.
	preview_hold = 0.0
	view.pan(Vector2(680,456))
	view.update(0.)

func _new_game(page: String,watch:=false,skip:=0,atlas: State.Atlas=null) -> void:
	if not atlas:
		atlas = state.terrain if state and state.planet==board.planet else load("res://battle/planet%d.res" % board.planet)
	_clear_match()
	if view.terrain!=atlas:
		_build_globe(atlas)
	state = State.new(board.level,board.planet,atlas,homes)
	if watch:
		state.set_ai(0,true)
	state.sides[0].variant = board.variant
	state.sides[1].variant = (board.variant+board.planet+1)%R.TITANS.size()
	board.state = state
	if page=="landing":
		# No units are visible in orbit. Build their rigs only at the chosen base.
		view.home()
		view.distance = 3060.
		_open_landing()
		return
	state.nav.prepare_routes()
	board.offsets = [0,0]
	board.launcher = -1
	if frontline:
		cast_stage = 0
		serial = [0,0]
		reinforcements = [[],[]]
		var route := state.nav.path(R.LAND,state.homes[0],state.homes[1])
		center = route[route.size() >> 1]
		if naval_front:
			naval_front.setup(state)
			if naval_front.yards.size()!=4:
				get_tree().quit(1)
				return
			center = state.homes[0]
		var right := Sim.tangent(center,state.homes[1])
		var across := center.cross(right)
		mixed = parade or defense_front or "--mixed" in OS.get_cmdline_user_args()
		var roster := [0,1,2,3,4,R.RECON,R.TANK,R.HEAVYJET,R.INTERCEPTOR,R.GUNSHIP]
		if "--mecha" in OS.get_cmdline_user_args():
			roster = R.ROBOT_LINE+[R.RECON,R.TANK,R.HEAVYJET,R.INTERCEPTOR,R.GUNSHIP,4]
			mixed = true
		for team in 2:
			var dir := right if team else -right
			if mixed:
				var cmd := state.commander(team)
				cmd.up = Sim.point_on_sphere(center,dir*14.)
				cmd.altitude = state.terrain.sample(cmd.up).y
				cmd.level = 5
				cmd.forward = Sim.tangent(cmd.up,center)
				if parade and team==0:
					cmd.guns = R.weapon_set(R.COMMANDER,5,false)
					state._spawn(0,R.POWER,Sim.point_on_sphere(center,dir*23.))
				else:
					state.transform_commander(team)
			if defense_front:
				# Hai tuyến phòng thủ, trạm nạp sẵn để có thể đánh chặn trong lượt quay đầu.
				var row := [R.MORTAR,R.BATTERY,R.FLAK,R.SHIELD,R.REPAIR,R.ARTILLERY,R.DEPOT]
				for j in row.size():
					var pos := Sim.point_on_sphere(center,dir*21.+across*(j-3)*8.)
					var tower: State.Body = state.bodies[state._spawn(team,row[j],pos)]
					if tower.kind==R.SHIELD:
						tower.installation.charge = 1.
						tower.installation.enter(State.Installation.READY,state.time)
					elif tower.kind==R.DEPOT:
						tower.hp *= .65
				state._income(team)
			if naval_front:
				roster = [0,1,2,3,R.RECON,R.TANK,R.ASSAULT,R.SCOUT,R.GUNNER,R.TACTICAL]
				for n in 32:
					var slot := naval_front.wing(team,n)
					reinforcements[team].append(slot)
					var unit: State.Body = state.bodies[state._spawn(team,slot[0],slot[1])]
					unit.mode = R.MARCH
					unit.path = slot[2]
					unit.goal = unit.path[-1]
			for i in 6000:
				if state.sides[team].units.size()>=front_size[team]:
					break
				var pos := Sim.point_on_sphere(center,dir*(6.+4.5*floori(i/40.))+across*(i%40-19.5)*4.5)
				var kind: int = roster[i%roster.size()] if mixed or naval_front else i%5
				if state.nav.valid(R.layer(kind),pos):
					var id := state._spawn(team,kind,pos)
					var unit: State.Body = state.bodies[id]
					unit.mode = R.MARCH
					unit.goal = center
					unit.path = state.nav.path(unit.layer,pos,center)
					unit.cloaked = defense_front and kind==R.HEAVYJET
					if parade or defense_front or naval_front:
						reinforcements[team].append([kind,pos,unit.path,center])
		if naval_front:
			center = naval_front.gates[0]
		print("FRONT ",R.PLANETS[state.planet]," native=",state.use_spatial," units=",state.sides[0].units.size(),"/",state.sides[1].units.size())
	if tour:
		state.strike.connect(func(_origin: Vector3, _target: Vector3, team: int, _seconds: float):
			launches[team] += 1)
	if watch:
		observer = State.Bot.new()
		observer.start(board.level,0)
		for i in skip*20:
			_step_match()
			if state.winner>=0:
				page = "end"
				break
	board.watching = watch
	art = Art.new(state,$Units,$Effects,audio,view)
	art.group = board.group
	state.message.connect(_message)
	state.removed.connect(_removed)
	board.speed = 1
	board.placing = -1
	board.factory = -1
	board.inspected = -1
	board.show_units = false
	board.preview = {}
	board.status_left = 0
	board.ping = 0
	elapsed = 0.0
	view.camera.h_offset = 0.
	view.home()
	if not homes.is_empty():
		_view_base()
		view.update(0.)
	_page(page)
	if page=="drop":
		_start_drop()
	elif watch:
		var up := state.commander(0).up
		view.axes = Sim.frame(up,Vector3.BACK)
		view.distance = 46.
		view.desired = 46.
		view.update(0)
	art.update(0.,selected,-1,1.)

func _page(page: String) -> void:
	board.page = page
	board.help = page!=""
	board.marquee = Rect2()
	board.buttons.clear()
	board.queue_redraw()
	button = 0
	pressed = ""

func _message(text: String) -> void:
	board.notify(text,2.4)

func _removed(id: int) -> void:
	selected.erase(id)
	board.group.erase(id)
	if board.landing_ship==id or board.launcher==id or id==state.sides[0].commander:
		board.aiming = false
		board.launcher = -1
	if board.inspected==id:
		board.inspected = -1
	if board.factory==id:
		board.factory = -1

func _physics_process(dt: float) -> void:
	if board.help or tour:
		return
	elapsed += dt*board.speed
	while elapsed>=STEP:
		elapsed -= STEP
		_step_match()
		if board.aiming and board.landing_ship<0 and board.launcher<0 and state.commander(0).transition>0:
			board.aiming = false
			zone.reset()
		if state.winner>=0:
			board.aiming = false
			zone.reset()
			_page("end")
			audio.cue("select" if state.winner==0 else "burst")
			return

var dense := false
var quality_step := 0
var sample_seconds := 0.
var sample_frames := 0

func _scale_world() -> void:
	var viewport := get_viewport()
	# Ngân sách điểm ảnh 3D độc lập với độ phân giải chữ và vùng chạm.
	var size := get_window().size
	var pixels := maxf(1.,float(size.x)*size.y)
	var budget := 1440.*900. if not dense else 960.*540.
	viewport.scaling_3d_scale = clampf(sqrt(budget/pixels)*(1.-.125*quality_step),.25,1.)

func _adapt_quality(dt: float) -> void:
	if dt<=0. or dt>.25 or board.help:
		return
	sample_seconds += dt
	sample_frames += 1
	if sample_seconds<2.:
		return
	var fps := sample_frames/sample_seconds
	sample_seconds = 0.
	sample_frames = 0
	var next := clampi(quality_step+(1 if fps<28. else (-1 if fps>50. else 0)),0,3)
	if next!=quality_step:
		quality_step = next
		_scale_world()

@onready var normal_msaa := get_viewport().msaa_3d
func _process(dt: float) -> void:
	_update_frame(dt)
	if globe:
		globe.update_horizon(view.camera.global_position)

func _update_frame(dt: float) -> void:
	var count := state.bodies.size() if state else 0
	if (dense and count<300) or (not dense and count>400):
		dense = not dense
		if R.lite:
			_scale_world()
		else:
			get_viewport().scaling_3d_scale = .7 if dense else 1.
			get_viewport().msaa_3d = Viewport.MSAA_DISABLED if dense else normal_msaa
			if sun:
				sun.shadow_enabled = not dense
	if R.lite:
		_adapt_quality(dt)
	if frontline:
		var now := Time.get_ticks_usec()
		if warm_frames>0:
			warm_frames -= 1
			if warm_frames==0:
				print("BENCH_START planet=",state.planet," teams=",state.sides[0].units.size(),"/",state.sides[1].units.size()," sim=",state.time)
				cpu_sim = 0
				cpu_art = 0
				state.costs.clear()
			else:
				# Rotate and zoom through all LOD bands before timing shader reuse.
				view.distance = [13.,45.,85.,300.,1500.,3700.][warm_frames%6]
				view.desired = view.distance
				view.update(dt)
				art.update(dt,selected,-1,board.speed)
				return
		if last_frame:
			frame_times.append((now-last_frame)*.001)
			if state.measure:
				# Xuất log sau lượt đo để việc ghi console không chặn từng khung.
				frame_samples.append("SAMPLE %.1f %d %d %d %d %d" % [view.distance,now-last_frame,
					cpu_sim-prof_sim,cpu_art-prof_art,Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
					Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
				prof_sim = cpu_sim
				prof_art = cpu_art
		else:
			start_tick = now
			prof_sim = cpu_sim
			prof_art = cpu_art
		last_frame = now
		var seconds := (now-start_tick)*.000001
		var phase := (state.time*.25 if parade else seconds/6.)*TAU
		view.axes = Sim.frame(center,Sim.tangent(center,Vector3.RIGHT).rotated(center,phase))
		view.distance = 13.*pow(3700./13.,.5-.5*cos(phase))
		view.desired = view.distance
		zoom_bounds.x = minf(zoom_bounds.x,view.distance)
		zoom_bounds.y = maxf(zoom_bounds.y,view.distance)
		var finished := state.time>=8.5 if parade else seconds>=18.
		if naval_front:
			finished = naval_front.finished()
		if finished or state.winner>=0:
			if naval_front:
				naval_front.report()
			if state.measure:
				print("\n".join(frame_samples))
				frame_samples.clear()
				print("BREAKDOWN us=",state.costs)
				print("MOTION travel=",state.native_steps,"/",state.travel_steps," scans=",state.native_scans)
			if defense_front:
				print("DEFENSE teams=",state.sides[0].units.size(),"/",state.sides[1].units.size()," radar_contacts=",state.radar_contacts," blocked=",state.interceptions," cloak_hits_inside=",state.cloak_hits," cloak_damage=",state.cloak_damage," crossings=",state.cloak_crossings," hidden_shots=",state.hidden_shots)
			frame_times.sort()
			var n := frame_times.size()
			print("STATS zoom=",zoom_bounds," fps=",snappedf(n/seconds,.1)," p95_ms=",frame_times[int(n*.95)]," max_ms=",frame_times[-1]," winner=",state.winner," sim_s=",state.time," shots=",state.projectiles_fired," units=",state.sides[0].units.size()+state.sides[1].units.size())
			print("PROFILE planet=",board.planet," variant=",board.variant," casts=",cast_stage," p99=",frame_times[int(n*.99)]," sim_ms=",cpu_sim*.001/n," art_ms=",cpu_art*.001/n," frames=",n)
			if parade and "--cycle" in OS.get_cmdline_user_args() and board.variant<8:
				board.variant += 1
				frame_times.clear()
				last_frame = 0
				cpu_sim = 0
				cpu_art = 0
				prof_sim = 0
				prof_art = 0
				zoom_bounds = Vector2(2000.,0.)
				_new_game("")
				return
			set_process(false)
			set_physics_process(false)
			audio.stop_all()
			# Movie Maker trộn âm theo khung hình. Cho bộ trộn xử lý lệnh dừng
			# trước khi thoát, sau khi đã chốt thời gian và số khung hình.
			if "--write-movie" in OS.get_cmdline_args():
				await get_tree().process_frame
				await get_tree().process_frame
			get_tree().quit()
			return
	if tour:
		if state.winner>=0:
			set_process(false)
			var levels := {}
			for b: State.Body in state.bodies.values():
				if b.kind in [R.MINE,R.POWER] and b.complete():
					var key: String = R.NAMES[b.kind]+str(b.level)
					levels[key] = levels.get(key,0)+1
			print("FINISH ",R.PLANETS[state.planet]," seconds=",state.time," winner=",state.winner," frames=",turns," zoom=",zoom_bounds," launches=",launches," in_flight=",state.strikes.size()," levels=",levels)
			get_tree().quit()
			return
		for step in 20:
			_step_match()
			if state.winner>=0:
				break
		var phase := turns%60
		view.pan(Vector2(7.+view.distance*.08,11.*sin(turns*.12)))
		view.zoom(1.48 if phase<30 else .675)
		view.update(.4)
		var cmd := state.commander(0)
		# Preview the targeting overlay during the last seconds of cooldown.
		board.aiming = state.is_player(0) and state.sides[0].variant==R.CLASSIC and cmd.level>=3 and cmd.skill_time<=state.time+8.
		board.pointer = board.size*.5
		board.aim = board.cursor_target(view.pick(board.pointer)) if board.aiming else Vector3.ZERO
		zone.refresh(cmd,state.terrain,board.aiming_classic_missile())
		zoom_bounds.x = minf(zoom_bounds.x,view.distance)
		zoom_bounds.y = maxf(zoom_bounds.y,view.distance)
		turns += 1
		if turns%120==0:
			print("ORBIT ",R.PLANETS[state.planet]," seconds=",state.time," zoom=",zoom_bounds)
		art.update(1.,selected,-1,1.)
		return
	if board.page=="drop":
		_drop(dt)
		return
	if board.help:
		if _preview_orbit():
			if (dragged and button!=0) or not fingers.is_empty():
				preview_hold = 2.5
			elif preview_hold>0.0:
				preview_hold = maxf(0.0,preview_hold-dt)
			elif board.page!="landing":
				view.pan(Vector2(19.*dt,0))
			view.desired = clampf(view.desired,_closest(),Orbit.FAR)
			view.update(dt)
			view.camera.h_offset = (-315. if board.page=="start" else -1190.)*((Sim.R+view.distance)/(Sim.R+3060.))
		if art:
			art.update(0.,selected,-1,0.)
		return
	var arrows := Input.get_vector("ui_left","ui_right","ui_up","ui_down")
	if not arrows.is_zero_approx():
		view.pan(arrows*dt*view.distance*.77)
	if filmed_unit>=0 and state.bodies.has(filmed_unit):
		var subject: State.Body = state.bodies[filmed_unit]
		var pivot := Sim.point_on_sphere(subject.up,view.axes.x*1.8)
		view.axes = Sim.frame(view.axes.y.slerp(pivot,1.-exp(-dt*9.)),view.axes.z)
	view.update(dt)
	if board.secondary_aim:
		var k := state.secondary(0)
		if not k:
			board.aiming = false
		elif k.hero=="Anubis":
			var enemy := _pick_body(board.pointer)
			if enemy and enemy.team==1:
				board.lock_id = enemy.id
			else:
				board.lock_id = k.find_lock_target(state,state.commander(0),view.pick(board.pointer))
	if board.tactical_aim and not board.selected_power():
		board.aiming = false
	board.preview = {}
	if board.placing>=0 and board.action_at(board.pointer)=="":
		board.preview = state.placement(0,board.placing,_site_point(board.pointer))
	board.aim = board.cursor_target(view.pick(board.pointer)) if board.aiming else Vector3.ZERO
	zone.refresh(state.commander(0),state.terrain,board.aiming_classic_missile())
	var dock_point: Vector3 = board.preview.get("point",Vector3.ZERO) if board.placing==R.DOCK else Vector3.ZERO
	if not dock_point.is_zero_approx():
		dock_point = State.Harbor.center(dock_point,board.preview.forward)
	rings.refresh(state,selected,board.inspected,board.group,dock_point)
	timers.refresh(state)
	art.preview(board.placing,board.preview)
	var art_start := Time.get_ticks_usec() if frontline else 0
	# Nội suy hiệu ứng giữa các bước mô phỏng 50 ms, không thay đổi mốc sát thương.
	var fraction := Engine.get_physics_interpolation_fraction()/Engine.physics_ticks_per_second
	art.update(dt*board.speed,selected,board.inspected,board.speed,minf(STEP,elapsed+fraction*board.speed))
	if frontline:
		cpu_art += Time.get_ticks_usec()-art_start

func _site_point(pixel: Vector2) -> Vector3:
	if board.placing==R.MINE:
		# Also accept the elevated icon, even if the ray misses its footprint.
		var best := 12. if view.distance>220 else 33.
		var snap := Vector3.ZERO
		# Dùng đúng vị trí 3D và độ lệch biểu tượng của HUD, kể cả ở bờ biển.
		var offset := Vector2(0,16 if view.distance<68 else 0)
		for i in state.ore_positions.size():
			var pt := state.ore_positions[i]
			if view.visible(pt):
				var d := pixel.distance_to(view.screen(pt)-offset)
				if d<best:
					snap = state.deposits[i]
					best = d
		if not snap.is_zero_approx():
			return snap
	return view.pick(pixel)

func _pick_ore(pixel: Vector2) -> int:
	var best := 14. if view.distance>220 else 33.
	var picked := -1
	var offset := Vector2(0,16 if view.distance<68 else 0)
	for i in state.ore_positions.size():
		if state.owners.has(i):
			continue
		var pt := state.ore_positions[i]
		if view.visible(pt):
			var d := pixel.distance_to(view.screen(pt)-offset)
			if d<best:
				picked = i
				best = d
	if picked>=0:
		return picked
	var world_pt := view.pick(pixel)
	if not world_pt.is_zero_approx():
		var near := state.nearest_ore(world_pt)
		if near>=0 and not state.owners.has(near):
			return near
	return -1

func _select(ids: Array,shift:=false) -> void:
	board.group.clear()
	if not shift:
		selected.clear()
	for id in ids:
		if selected.has(id):
			selected.erase(id)
		else:
			selected.append(id)
	board.inspected = -1
	board.placing = -1
	if not selected.is_empty():
		audio.cue("select")

func _locate() -> void:
	if selected.is_empty():
		view.focus(state.commander(0).up,true)
		return
	var average := Vector3.ZERO
	for id in selected:
		average += state.bodies[id].up
	if average.length_squared()<.0001:
		average = state.bodies[selected[0]].up
	view.focus(average.normalized(),selected.size()>1)
	for id in selected:
		view.desired = maxf(view.desired,minf(Orbit.FAR,average.angle_to(state.bodies[id].up)*Sim.R*3.))

func _place(kind: int) -> void:
	board.group.clear()
	board.show_units = false
	board.aiming = false
	board.placing = -1 if board.placing==kind else kind
	board.status_left = 0
	audio.cue("select")

func _build(p: Vector2) -> void:
	var kind := board.placing
	var pos := _site_point(p)
	var error := state.construct(0,kind,pos,selected)
	if error!="":
		audio.cue("deny")
		_message(error)
		return
	board.inspected = state.sides[0].sites.back()
	board.placing = -1
	var site: State.Body = state.bodies[board.inspected]
	board.designate(site.center(),false)
	if kind==R.SUPPORT_FACTORY and state.sides[0].workers.is_empty():
		board.notify("Commander đang xây Xưởng hỗ trợ khẩn cấp.")
	else:
		board.notify("Đã xếp hàng xây dựng." if site.waiting else "%d drone nhận lệnh xây %s." % [site.builders.size(),R.NAMES[kind]],1.7)
	audio.cue("order")

func _production(cycle:=false) -> void:
	board.group.clear()
	if cycle:
		board.offsets[1] = 0
	board.aiming = false
	board.show_units = true
	board.placing = -1
	var plants := state.factories(0)
	if plants.is_empty():
		board.factory = -1
		if not state.can_rescue(0):
			board.notify("Xây xưởng trên đất, trên bờ biển hoặc chọn Xưởng hỗ trợ ở trang 2.")
		return
	var idx := plants.find(board.factory)
	if idx<0:
		board.factory = plants[0]
	elif cycle:
		board.factory = plants[(idx+1)%plants.size()]
	board.inspected = board.factory
	if cycle:
		view.focus(state.bodies[board.factory].up,true)

func _train(kind: int) -> void:
	_production()
	var target := board.factory
	# Chỉ chuyển sang xưởng có đúng dây chuyền.
	if target>=0 and kind not in R.line(state.bodies[target].kind):
		for id in state.factories(0):
			if kind in R.line(state.bodies[id].kind):
				target = id
				board.factory = id
				board.inspected = id
				break
	var error := state.train(0,target,kind)
	if error!="":
		audio.cue("deny")
		_message(error)
		return
	audio.cue("order")
	board.notify("%s đã vào hàng đợi    •    Cần %d điện/s khi sản xuất" % [R.NAMES[kind],R.DRAIN[kind]],1.8)

func _cancel() -> void:
	if board.placing>=0:
		board.placing = -1
	else:
		var id := board.factory if board.show_units and board.factory>=0 else board.inspected
		if id<0:
			return
		var target: State.Body = state.bodies.get(id)
		var was_demolishing := target!=null and target.demolishing
		state.cancel(0,id)
		board.notify("Đã hủy tháo dỡ %s." % R.NAMES[target.kind] if was_demolishing else "Đã hủy lệnh và hoàn kim loại chưa dùng.")
	audio.cue("select")

func _demolish() -> void:
	var id := board.factory if board.show_units and board.factory>=0 else board.inspected
	if id<0:
		return
	var target: State.Body = state.bodies.get(id)
	if not target:
		return
	var building_name: String = R.NAMES[target.kind]
	var error := state.demolish(0,id)
	if error!="":
		audio.cue("deny")
		_message(error)
		return
	board.notify("Đang tháo dỡ %s (%ds)." % [building_name,ceili(state.demolish_seconds(target))])
	audio.cue("select")
	
func _combatants() -> Array:
	var active := state.sides[0].units.filter(func(id):
		var u: State.Body = state.bodies[id]
		return u.kind!=R.DRONE and u.riding<0 and not (u.burrow and u.burrow.is_harvesting()))
	if not active.is_empty():
		return active
	return state.sides[0].units.filter(func(id):return state.bodies[id].kind!=R.DRONE and state.bodies[id].riding<0)

func _march() -> void:
	if selected.is_empty():
		_select(_combatants())
	if selected.is_empty():
		_message("Chưa có quân. Hãy sản xuất robot ở nhà máy.")
		return
	board.placing = -1
	var n := state.order(0,selected,R.MARCH,state.commander(1).up)
	board.notify("%d robot tiến đánh Commander đỏ. Nhấn End để quan sát." % n if n else "Chọn quân chiến đấu có đường tới địch.")
	audio.cue("order")

func _selected_ship() -> State.Body:
	var ship: State.Body = state.bodies.get(selected[0]) if selected.size()==1 else null
	return ship if ship and ship.platform and ship.layer==R.WATER and ship.team==0 else null

func _action(id: String) -> void:
	if map_request:
		if id!="menu" and not id.begins_with("map"):
			return
		var request := map_request
		map_request = null
		request.cancel_request()
		request.queue_free()
	if not state:
		board.queue_redraw()
	if observer and id not in ["start","menu","range","guide","back","pause","speed","sound","home","enemy","player_hp","ai_hp","focus","planet","control","all","harbor","produce","next","build"]:
		return
	if id in ["dive","radar"] or id.begins_with("tube"):
		var ship := _selected_ship()
		if not ship:
			return
		if id in ["dive","radar"]:
			state.fleet.toggle(state,ship)
			return
		var slot := int(id.right(1))
		var cancel_aim := board.launcher==ship.id and board.launch_slot==slot
		board.aiming = false
		if cancel_aim or ship.kind!=R.CRUISER:
			return
		if not ship.platform.slots[slot] or ship.platform.slot>=0 or ship.platform.reload_slot>=0:
			_message("Hầm chưa sẵn sàng phóng.")
			return
		board.placing = -1
		board.launcher = ship.id
		board.launch_slot = slot
		board.aiming = true
		return
	if id=="togglepair":
		board.reference = not board.reference
		return
	if id in ["prevhero","nexthero"]:
		board.variant = posmod(board.variant+(1 if id=="nexthero" else -1),R.TITANS.size())
		return
	if id in ["prevlist","nextlist"]:
		board.scroll_cards(1 if id=="nextlist" else -1)
		return
	if id.begins_with("map"):
		_select_planet(int(id.trim_prefix("map")))
		return
	if id.begins_with("level"):
		board.level = int(id.right(1))
		audio.cue("select")
		return
	if id.begins_with("site"):
		_place(int(id.trim_prefix("site")))
		return
	if id.begins_with("unit"):
		_train(int(id.trim_prefix("unit")))
		return
	if (id.begins_with("pad") or id.begins_with("pin")) and id.substr(3).is_valid_int():
		_pick_pad(int(id.substr(3)))
		return
	match id:
		"start":
			if board.page=="pause":
				_page("")
			elif board.page=="start":
				board.map_status = ""
				_page("story")
			else:
				_new_game("")
			audio.cue("order")
		"choose":
			_enter_planet(id)
			audio.cue("order")
		"tostory": _page("story")
		"land":
			if board.pad>=0:
				homes = board.pads[board.pad].duplicate()
				_new_game("drop")
		"skip": _end_drop()
		"watch","arsenal":
			_enter_planet(id)
		"control":
			observer = null
			state.set_ai(0,false)
			if state.commander(0).titan:
				state.sides[0].skill.on_transform(state,state.commander(0))
			board.watching = false
			board.notify("Bạn đang chỉ huy phe xanh.")
		"menu": _show_menu()
		"range": get_tree().change_scene_to_file("res://range.tscn")
		"guide":
			previous = board.page
			_page("help")
		"back": _page(previous)
		"pause": _page("pause")
		"speed": board.speed = board.speed%3+1
		"sound":
			audio.enabled = not audio.enabled
			board.sound = audio.enabled
			audio.cue("select")
		"build":
			board.aiming = false
			board.placing = -1
			board.show_units = false
		"produce": _production()
		"next": _production(true)
		"harbor": _harbor()
		"cancel": _cancel()
		"demolish": _demolish()
		"home","player_hp":
			var commander = state.commander(0)
			view.focus(commander.up,true,commander.forward)
		"enemy","ai_hp": view.focus(state.commander(1).up,true)
		"fabricate": _message(state.fabricate(0,board.inspected))
		"autofab": _message(state.toggle_auto_missile(0,board.inspected))
		"pad_produce":
			var msg := state.produce_icbm(0,board.inspected)
			audio.cue("order" if msg.begins_with("Đang") or msg.begins_with("Đã nạp") else "deny")
			_message(msg)
		"pad_auto":
			var on := state.toggle_pad_auto(0,board.inspected)
			audio.cue("select")
			board.notify("Tự động nạp tên lửa chiến lược: " + ("BẬT." if on else "TẮT."))
		"pad_busy":
			audio.cue("deny")
			_message("Bệ phóng đang trong chu kỳ khai hỏa / đóng bệ.")
		"pad_launch":
			var source := board.inspected
			var pad_body: State.Body = state.bodies.get(source)
			if not pad_body or pad_body.team!=0 or pad_body.kind!=R.MISSILE_PAD or not pad_body.pad:
				_message("Hãy chọn Bệ phóng tên lửa của bạn.")
				return
			if pad_body.pad.state!=State.MissilePad.READY:
				audio.cue("deny")
				_message("Tên lửa chưa sẵn sàng phóng.")
				return
			var was_aiming := board.aiming and board.launcher == source
			board.aiming = false
			board.placing = -1
			if was_aiming:
				zone.reset()
				audio.cue("select")
				return
			board.launcher = source
			board.aiming = true
			state.set_pad_aiming(0,source,true)
			audio.cue("select")
			board.notify("Bệ phóng đã mở chốt • Chọn mục tiêu cách hơn %d m." % R.MISSILE_MIN)
		"salvo":
			# Công trình hoặc tàu có thể bị phá giữa lúc nhấn và thả chuột.
			var source := board.inspected
			if source<0 and selected.size()==1:
				source = selected[0]
			var launcher: State.Body = state.bodies.get(source)
			if not launcher or launcher.team!=0 or launcher.kind not in R.LAUNCHERS:
				_message("Hãy chọn lại bệ phóng hoặc đơn vị tên lửa.")
				return
			var cancel := board.aiming and board.launcher==source
			board.aiming = false
			if cancel:
				return
			board.launcher = source
			board.aiming = true
			board.placing = -1
		"unload":
			if selected.size()==1:
				var ship := _selected_ship()
				if ship and ship.kind==R.FERRY:
					if ship.cargo.is_empty() or ship.platform.ramp!=0:
						_message("Tàu trống hoặc đang cập bến.")
						return
					var cancel_aim := board.landing_ship==ship.id
					board.aiming = false
					if not cancel_aim:
						board.placing = -1
						board.landing_ship = ship.id
						board.aiming = true
					return
				var n := state.unload(0,selected[0])
				_message("Đã thả %d đơn vị" % n if n else "Cần đất trống gần phương tiện.")
		"automine":
			var res := state.toggle_auto_mine(0,selected)
			if int(res.get("count",0))>0:
				audio.cue("order")
				var on := bool(res.get("enabled",false))
				board.notify("Tự tìm vỉa quặng rảnh: BẬT (%d robot khoan)." % int(res.count) if on else "Tự tìm vỉa quặng rảnh: TẮT.")
		"upgrade":
			if not board.group.is_empty():
				_message(state.upgrade_group(0,board.group))
				return
			if board.show_units and state.bodies.has(board.factory):
				board.inspected = board.factory
			var error := state.upgrade(0,board.inspected)
			if error.is_empty():
				audio.cue("order")
				_message("Đang nâng cấp. Chọn drone rồi nhấp phải để làm nhanh hơn.")
			else:
				_message(error)
		"workers":
			var group := state.drones(0)
			_select(group)
			board.show_units = false
			if not group.is_empty():
				_locate()
		"rescue":
			if state.can_rescue(0):
				_place(R.SUPPORT_FACTORY)
		"store_support","release_support":
			var shop: State.Body = state.bodies.get(board.factory if board.show_units else board.inspected)
			if not shop or shop.team!=0 or shop.kind!=R.SUPPORT_FACTORY or board.watching:
				return
			if id=="store_support":
				board.notify(state.toggle_storage(0,shop.id))
			else:
				var issue := state.release_support(0,shop.id)
				if not issue.is_empty():
					_message(issue)
		"charge":
			var cmd := state.commander(0)
			cmd.paused = not cmd.paused
		"secondary":
			if board.watching:
				return
			if state.commander(0).titan and state.sides[0].historical_top:
				_action("skill")
				return
			var k := state.secondary(0)
			if not k or k.ready_at>state.time:
				var raw_k := state.sides[0].second
				if raw_k and state.commander(0).titan and raw_k.ready_at>state.time:
					audio.cue("deny")
					_message("%s còn %ds hồi chiêu." % [raw_k.title,ceili(raw_k.ready_at-state.time)])
				return
			var cancel := board.secondary_aim
			board.aiming = false
			board.launcher = -1
			board.placing = -1
			zone.reset()
			if cancel:
				audio.cue("select")
				return
			if k.hero=="Vigilante":
				var cursor_pt := view.pick(board.pointer) if board.action_at(board.pointer)=="" else Vector3.ZERO
				var problem := state.use_secondary(0,cursor_pt)
				if problem!="":
					audio.cue("deny")
					_message(problem)
				else:
					audio.cue("order")
			else:
				board.aiming = true
				board.secondary_aim = true
				audio.cue("select")
		"tactical":
			var k := board.selected_power()
			if not k or k.ready_at>state.time:
				return
			var cancel := board.tactical_aim
			board.aiming = false
			board.launcher = -1
			board.placing = -1
			zone.reset()
			if cancel:
				return
			if k.mode==R.Skill.Mode.POINT:
				board.aiming = true
				board.tactical_aim = true
			else:
				var problem := state.use_tactical(0)
				if problem!="":
					audio.cue("deny")
					_message(problem)
				else:
					audio.cue("order")
		"skill":
			if state.commander(0).titan and state.sides[0].commander_skill and not state.sides[0].historical_top:
				return
			if board.tactical_aim or board.secondary_aim or board.launcher>=0 or board.landing_ship>=0:
				board.aiming = false
			board.placing = -1
			board.status_left = 0.
			board.aiming = not board.aiming
			board.launcher = -1
			if state.primary(0).mode == R.Skill.Mode.INSTANT:
				board.aiming = false
				var issue := state.use_skill(0)
				if not issue.is_empty():
					_message(issue)
		"historical_form":
			var error := state.transform_historical(0)
			if error.is_empty():
				board.aiming = false
				zone.reset()
			else:
				_message(error)
		"morph":
			board.aiming = false
			zone.reset()
			var err := state.transform_commander(0)
			if err!="":
				_message(err)
			else:
				board.aiming = false
				_select([state.sides[0].commander])
				view.focus(state.commander(0).up,true)
		"leader":
			_select([state.sides[0].commander])
			view.focus(state.commander(0).up,true)
		"planet":
			if view.desired>90.:
				_locate()
			else:
				view.desired = Orbit.FAR
		"focus": _locate()
		"all": _select(_combatants())
		"attack": _march()
		"stop":
			state.order(0,selected,R.HOLD)
			board.notify("Đã dừng di chuyển. Robot vẫn tự vệ trong tầm.")
			audio.cue("order")

func _key(event: InputEventKey) -> void:
	var key := event.keycode
	if key==KEY_M:
		_action("sound")
		return
	if board.page=="help":
		if key in [KEY_ESCAPE,KEY_H,KEY_F1]:
			_action("back")
		return
	if board.page=="story":
		if key in [KEY_ENTER,KEY_KP_ENTER]:
			_action("choose")
		elif key==KEY_ESCAPE:
			_action("menu")
		return
	if board.page=="landing":
		if key>=KEY_0 and key<=KEY_9:
			_pick_pad(posmod(key-KEY_1,10))
		elif key in [KEY_ENTER,KEY_KP_ENTER]:
			_action("land")
		elif key==KEY_ESCAPE:
			_action("tostory")
		return
	if board.page=="drop":
		if key in [KEY_ENTER,KEY_KP_ENTER,KEY_ESCAPE,KEY_SPACE]:
			_action("skip")
		return
	if board.page!="end" and key in [KEY_H,KEY_F1]:
		_action("guide")
		return
	if board.help:
		if key in [KEY_ENTER,KEY_KP_ENTER] or (board.page=="pause" and key in [KEY_ESCAPE,KEY_P]):
			_action("start")
		elif key==KEY_ESCAPE and board.page=="end":
			_action("menu")
		return
	var ship := _selected_ship() if not observer and not board.show_units else null
	if ship:
		if key==KEY_D and ship.kind==R.SUB:
			_action("dive")
			return
		if key==KEY_U and ship.kind==R.FERRY:
			_action("unload")
			return
		if ship.kind==R.CRUISER:
			if key==KEY_R:
				_action("radar")
				return
			if key>=KEY_1 and key<=KEY_4:
				_action("tube"+str(key-KEY_1))
				return
	if key==KEY_ESCAPE:
		if board.aiming:
			board.aiming = false
		elif board.placing>=0:
			board.placing = -1
		elif not selected.is_empty() or board.inspected>=0 or not board.group.is_empty():
			_select([])
		else:
			_action("pause")
	elif key>=KEY_1 and key<=KEY_6 and not observer:
		var line := board.lineup()
		if board.show_units:
			line = line.slice(board.offsets[1]*6,board.offsets[1]*6+6)
		if key-KEY_1<line.size():
			_train(line[key-KEY_1])

	else:
		var shortcuts := {KEY_V:"secondary",KEY_G:"tactical",KEY_K:"historical_form",KEY_J:"automine",KEY_U:"upgrade",KEY_N:"harbor",KEY_R:"site10",KEY_D:"workers",KEY_C:"leader",KEY_Q:"site6",KEY_W:"site7",KEY_E:"site8",KEY_I:"site"+str(R.BARRACKS),KEY_B:"build",KEY_T:"produce",
			KEY_F:"attack",KEY_S:"stop",KEY_HOME:"home",KEY_END:"enemy",KEY_TAB:"planet",
			KEY_SPACE:"focus",KEY_0:"all",KEY_P:"pause"}
		if shortcuts.has(key):
			_action(shortcuts[key])

func _release(p: Vector2,shift: bool,_double: bool,touch: bool) -> void:
	var b := button
	button = 0
	if board.aiming and b==MOUSE_BUTTON_RIGHT and not dragged:
		board.aiming = false
		zone.reset()
		return
	if not pressed.is_empty():
		if board.action_at(p)==pressed and b==MOUSE_BUTTON_LEFT:
			_action(pressed)
		return
	if dragged:
		if board.marquee.has_area():
			var workers := []
			var army := []
			var structures := []
			for id in state.sides[0].units+state.sides[0].buildings:
				var obj: State.Body = state.bodies[id]
				var pt := Art.Bay.dock_up(obj.up,obj.forward)*Sim.R if obj.kind==R.DOCK else obj.center()
				if obj.riding>=0 or not view.visible(pt) or not board.marquee.has_point(view.screen(pt)):
					continue
				if R.building(obj.kind):
					structures.append(id)
				elif obj.kind==R.DRONE:
					workers.append(id)
				else:
					army.append(id)
			if Input.is_key_pressed(KEY_ALT) or (workers.is_empty() and army.is_empty()):
				selected.clear()
				board.inspected = -1
				board.show_units = false
				board.placing = -1
				if not shift:
					board.group.clear()
				for id in structures:
					if not board.group.has(id):
						board.group.append(id)
			else:
				_select(workers if not workers.is_empty() else army,shift)
				board.show_units = false
		board.marquee = Rect2()
		return
	if board.help or b==MOUSE_BUTTON_MIDDLE:
		return
	if board.aiming:
		if b==MOUSE_BUTTON_RIGHT:
			board.aiming = false
			return
		if b!=MOUSE_BUTTON_LEFT:
			return
		var target := view.pick(p)
		var aimed := _pick_body(p)
		if aimed and aimed.team==1:
			target = aimed.up
		var issue := ""
		if board.landing_ship>=0:
			if state.unload(0,board.landing_ship,view.pick(p))==0:
				issue = "Không có bãi đổ bộ phù hợp. Chọn bờ thoáng và đủ sâu."
		elif board.launch_slot>=0 and state.bodies.has(board.launcher):
			issue = state.fire_ammo(0,board.launcher,target,board.launch_slot)
		elif board.secondary_aim:
			var lock_target := aimed.id if aimed and aimed.team==1 else board.lock_id
			issue = state.use_secondary(0,target,lock_target)
		elif board.tactical_aim:
			if not board.selected_power():
				board.aiming = false
				return
			var tac := state.tactical(0)
			if tac.code!="mark" and String(tac.historical.get("targeting",""))!="single_target":
				target = view.pick(p)
			issue = state.use_tactical(0,board.cursor_target(target))
		elif board.launcher<0:
			issue = state.use_skill(0,target)
		elif state.bodies.has(board.launcher) and state.bodies[board.launcher].kind==R.MISSILE_PAD:
			issue = state.launch_icbm(0,board.launcher,target)
		else:
			issue = state.fire_ammo(0,board.launcher,target)
		if issue=="":
			board.aiming = false
			audio.cue("order")
		else:
			audio.cue("deny")
			_message(issue)
		return
	if board.placing>=0:
		if b==MOUSE_BUTTON_RIGHT:
			board.placing = -1
		else:
			_build(p)
		return
	var item := _pick_body(p)
	if observer:
		return
	if item and item.team==0 and b==MOUSE_BUTTON_RIGHT:
		var stations := board.station_selection()
		if not stations.is_empty():
			_message(state.direct_stations(0,stations,item.id))
			return
	if item and not item.complete() and item.team==0 and (touch or b==MOUSE_BUTTON_RIGHT):
		var count := state.assist(0,selected,item.id)
		if count>0:
			board.inspected = item.id
			board.notify("%d drone hỗ trợ thi công." % count)
			return
	if item and item.team==0 and item.complete() and (touch or b==MOUSE_BUTTON_RIGHT):
		if item.seats()>0 and not selected.is_empty() and item.id not in selected:
			var loaded := state.load_troops(0,item.id,selected)
			if item.kind==R.FERRY:
				_message("Đã điều %d đơn vị đến cầu tàu." % loaded if loaded else "Cần chỗ trống và lính gần bờ đủ rộng.")
			else:
				_message("Đã đón %d đơn vị." % loaded if loaded else "Cần lính bộ trong phạm vi 16 m và chỗ trống.")
			if loaded:
				_select([item.id])
			return
		var fixers := state.repair(0,selected,item.id)
		if fixers>0:
			if item.upgrading:
				board.notify("%d drone đang hỗ trợ nâng cấp" % fixers)
			else:
				board.notify("%d drone đang sửa chữa • +%d HP/giây" % [fixers,fixers*int(State.REPAIR)])
			audio.cue("order")
			return
	if item and item.team==1:
		var hit := state.order(0,selected,R.FOCUS,Vector3.ZERO,item.id)
		if hit==0:
			audio.cue("deny")
			_message("Chọn quân trước khi tấn công." if selected.is_empty() else "Không có vũ khí phù hợp trong nhóm.")
		else:
			board.designate(item.center(),true)
			audio.cue("order")
	elif item and b==MOUSE_BUTTON_LEFT:
		board.group.clear()
		if item.kind==R.CARRIER:
			_select([item.id],shift)
			board.factory = item.id
			_production()
		elif item.mobile() or item.kind==R.COMMANDER:
			_select([item.id],shift)
			if item.kind!=R.DRONE:
				board.show_units = false
			else:
				board.show_units = false
				board.notify("Đặt công trình hoặc nhấp phải vào một công trình đang xây để hỗ trợ.")
		else:
			if item.kind==R.REPAIR:
				selected.clear()
				board.status_left = 0.
			board.inspected = item.id
			if item.kind in R.PLANTS and item.complete():
				board.factory = item.id
				_production()
				var drone_key := " • [1] Drone · [2] Khoan" if item.kind==R.SUPPORT_FACTORY else ""
				board.notify("Đã chọn %s, sản xuất tại đây%s" % [R.NAMES[item.kind],drone_key],2.0)
			else:
				board.show_units = false
			audio.cue("select")
	elif b==MOUSE_BUTTON_RIGHT or touch:
		if not board.selected_burrowers().is_empty():
			var ore := _pick_ore(p)
			if ore>=0:
				var res := state.mine_ore(0,selected,ore)
				var escorts := selected.filter(func(uid):
					var u: State.Body = state.bodies.get(uid)
					return u!=null and u.team==0 and u.kind!=R.BURROWER)
				if not escorts.is_empty():
					state.order(0,escorts,R.TRAVEL,state.deposits[ore],-1,view.axes.x)
				var assigned := int(res.get("assigned",0))+int(res.get("overflow",0))
				if assigned>0:
					board.designate(state.ore_positions[ore],false)
					board.notify("%d robot khoan tiến tới khai thác vỉa quặng (+%.1f KL/s)." % [assigned,R.BURROWER_RATE])
					audio.cue("order")
				else:
					audio.cue("deny")
					_message(String(res.get("error","Vỉa quặng không thể khai thác.")))
				return
		var point := view.pick(p)
		if point.is_zero_approx():
			return
		if selected.is_empty():
			board.notify("Chọn quân hoặc nhấn 0 trước khi di chuyển.")
			return
		if state.order(0,selected,R.TRAVEL,point,-1,view.axes.x)>0:
			board.designate(state.terrain.surface(point),false)
		else:
			board.notify("Không có đường đi phù hợp cho nhóm đã chọn.")
		audio.cue("order")
	elif not shift:
		_select([])

func _pick_body(pixel: Vector2) -> State.Body:
	var best: State.Body
	var distance := INF
	for b: State.Body in state.bodies.values():
		if (b.hidden and b.team!=0) or b.riding>=0:
			continue
		var p := Art.Bay.dock_up(b.up,b.forward)*Sim.R if b.kind==R.DOCK else b.center()
		if not view.visible(p) or not view.camera.is_position_in_frustum(p):
			continue
		var d := view.screen(p).distance_to(pixel)
		var radius := view.pixels(b.radius*1.18,p)
		if d<maxf(radius,17) and d<distance:
			best = b
			distance = d
	# Ưu tiên tàu trong lòng ụ. Nhấp thân cầu cảng cũng chọn được xưởng.
	if not best and view.distance<420. and not state.harbor.yards.is_empty():
		var hit := view.pick(pixel)*Sim.R
		for id in state.harbor.yards:
			var yard: State.Body = state.bodies[id]
			if yard.hidden and yard.team!=0:
				continue
			var pos := Art.Bay.dock_pose(yard.up,yard.forward).affine_inverse()*hit
			var local := pos-State.Harbor.SLIP_CENTER
			if absf(local.x)<=Art.Bay.SLIP.x and absf(local.z)<=Art.Bay.SLIP.z and absf(pos.y)<10. and (absf(pos.x)>=State.Harbor.EXIT_CLEARANCE_RADIUS or pos.z< -18.):
				return yard
	return best
