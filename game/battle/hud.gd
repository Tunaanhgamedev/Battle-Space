extends "res://scripts/interface.gd"
const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
const GOLD = Color("ffd16b")
const BLUE = Color("62aaff")
const BG = Color("081728f5")
var state: State
var page := "start"
var level := 1
var speed := 1
var placing := -1
var factory := -1
var inspected := -1
var preview := {}
var show_units := false
var planet := 0
var aiming := false
var aim := Vector3.ZERO
var watching := false
var portraits := {}

func _ready() -> void:
	super._ready()
	for kind in R.NAVAL_LINE:
		portraits[kind] = load("res://assets/portraits/%s.png" % R.spec(kind).id)

func lineup() -> Array:
	var b: State.Body = state.bodies.get(factory)
	return R.NAVAL_LINE+[R.DRONE] if b and b.kind==R.DOCK else R.LAND_LINE

func _start_menu() -> void:
	var o := Vector2((size.x-1440.)*.5+64,(size.y-660.)*.5)
	_panel(Rect2(o,Vector2(485,660)),Color("061423f5"),BORDER,22)
	_badge(o+Vector2(56,40))
	_label("BATTLE SPACE",o+Vector2(100,67),32,PAPER,true)
	draw_line(o+Vector2(35,100),o+Vector2(449,100),BORDER,1.5)
	_label("01     CHỌN HÀNH TINH",o+Vector2(36,143),15,CYAN,true)
	for i in 4:
		_tiny_button("map"+str(i),Rect2(o+Vector2(36+(i%2)*211,164+(i/2)*61),Vector2(201,51)),R.PLANETS[i],planet==i,19)
	_label("02     ĐỘ KHÓ CỦA AI",o+Vector2(36,328),15,CYAN,true)
	for i in 3:
		_tiny_button("level"+str(i),Rect2(o+Vector2(36+i*141,350),Vector2(130,49)),R.LEVELS[i],level==i,18)
	_label("Đợt tiến công đầu tiên sau khoảng %d giây." % R.FIRST_WAVE[level],o+Vector2(36,433),16,SUB)
	_tiny_button("start",Rect2(o+Vector2(36,471),Vector2(412,66)),"BẮT ĐẦU TRẬN ĐẤU",true,21)
	_tiny_button("guide",Rect2(o+Vector2(36,555),Vector2(142,48)),"Hướng dẫn")
	_tiny_button("watch",Rect2(o+Vector2(188,555),Vector2(134,48)),"Xem AI đấu")
	_tiny_button("range",Rect2(o+Vector2(332,555),Vector2(116,48)),"Sân tập")
	_label("1 ĐẤU 1      /      NGOẠI TUYẾN      /      480 VỈA QUẶNG",o+Vector2(242,634),13,SUB,true,1)
	var t := Vector2(size.x*.5+262,size.y*.5+280)
	_label("0%d    /    %s" % [planet+1,R.PLANETS[planet].to_upper()],t,34,PAPER,true,1)
	_label(R.BIOMES[planet]+"     ·     %d%% nước     ·     R %d m" % [R.WATER_PCT[planet],R.Sphere.R],t+Vector2(0,37),19,CYAN,true,1)
	buttons["outside"] = Rect2(Vector2.ZERO,size)


func _tiny_button(id: String,rect: Rect2,text: String,active:=false,px:=16) -> void:
	_button(id,rect,active)
	_label(text,rect.get_center()+Vector2(0,px*.33),px,INK if active else PAPER,true,1)

func _draw() -> void:
	if not state:
		return
	buttons.clear()
	if page=="":
		_field()
		_top()
		_bottom()
	elif page=="start":
		_start_menu()
	elif page=="help":
		_reference()
	else:
		_menu()

func _badge(at: Vector2) -> void:
	for j in 2:
		var p := at+Vector2(0,15*j)
		draw_polyline(PackedVector2Array([p+Vector2(-21,10),p,p+Vector2(21,10)]),CYAN if j else BLUE,8,true)

func _menu() -> void:
	var origin := Vector2((size.x-1440.)*.5+60,(size.y-594.)*.5)
	var o := origin
	draw_rect(Rect2(Vector2.ZERO,size),Color("020b1677"))
	_panel(Rect2(o,Vector2(502,594)),Color("071625f7"),BORDER,23)
	_badge(o+Vector2(59,41))
	_label("BATTLE SPACE",o+Vector2(102,66),27,PAPER,true)
	draw_line(o+Vector2(36,99),o+Vector2(465,99),BORDER,1.4)
	var title := "Đấu với AI"
	var sub := "Phá Commander đỏ và bảo vệ Commander xanh."
	if page=="end":
		title = "Chiến thắng" if state.winner==0 else "Thất bại"
		sub = "Commander đỏ đã bị hạ." if state.winner==0 else "Quân đỏ đã phá hủy Commander của bạn."
	elif page=="pause":
		title = "Tạm dừng"
		sub = "Mở hướng dẫn để xem các lệnh xây dựng và chiến đấu."
	_label(title,o+Vector2(36,167),44,RED if page=="end" and state.winner==1 else PAPER,true)
	_label(sub,o+Vector2(38,208),17,SUB)
	if page!="start":
		var base := state.sides[0]
		for i in 3:
			var pos := o+Vector2(38+i*147,269)
			_label(["THỜI GIAN","ĐÃ TẠO","ĐÃ HẠ"][i],pos,15,CYAN,true)
			_label([_clock(),str(base.produced),str(base.kills)][i],pos+Vector2(0,48),31,PAPER,true)
		_label("Độ khó %s    /    Đợt tấn công %d" % [R.LEVELS[level],state.bot.wave],o+Vector2(38,360),16,SUB)
	_tiny_button("start",Rect2(o+Vector2(37,397),Vector2(428,64)),
		"TIẾP TỤC" if page=="pause" else "ĐẤU LẠI",true,22)
	_tiny_button("menu",Rect2(o+Vector2(37,476),Vector2(209,47)),"Chọn hành tinh")
	_tiny_button("range",Rect2(o+Vector2(256,476),Vector2(209,47)),"Sân tập")
	if page=="pause":
		_tiny_button("guide",Rect2(o+Vector2(37,533),Vector2(208,39)),"Hướng dẫn   [H]")
		_tiny_button("sound",Rect2(o+Vector2(256,533),Vector2(209,39)),"Âm thanh  "+("Bật" if sound else "Tắt"))
	else:
		_label("1 đấu 1    /    Ngoại tuyến    /    "+R.PLANETS[planet],o+Vector2(251,560),15,SUB,false,1)
	buttons["outside"] = Rect2(Vector2.ZERO,size)

func _clock() -> String:
	return "%02d:%02d" % [int(state.time)/60,int(state.time)%60]

func _top() -> void:
	var side := state.sides[0]
	var ox := (size.x-WIDTH)*.5
	var o := Vector2(ox,16)
	_panel(Rect2(o,Vector2(1368,69)),BG,BORDER,12)
	_badge(o+Vector2(40,21))
	_label("BATTLE SPACE",o+Vector2(80,33),18,PAPER,true)
	_label(R.PLANETS[planet].to_upper()+"    /    "+R.LEVELS[level].to_upper(),o+Vector2(80,54),13,SUB,true)
	for i in 3:
		var p := o+Vector2(247+165*i,27)
		var tint := [GOLD,CYAN,BLUE][i] as Color
		_label(["KIM LOẠI","NĂNG LƯỢNG","QUÂN SỐ"][i],p,13,tint,true)
		var v := [str(int(side.metal)),str(int(side.power)),"%d/%d" % [side.units.size(),R.LIMIT]][i] as String
		_label(v,p+Vector2(0,29),23,PAPER,true)
		var detail := ["%+.1f/s" % (side.income-side.charging),"%+.0f/s" % (side.generation-side.drain),"+%d chờ" % side.queued][i] as String
		_label(detail,p+Vector2(77,27),14,RED if i==1 and side.drain>side.generation else SUB,true)
	for i in 2:
		var cmd: State.Body = state.bodies[state.sides[i].commander]
		var ratio: float = cmd.hp/cmd.maximum
		var p := o+Vector2(742,17+i*26)
		_label("Ta" if i==0 else "AI",p+Vector2(0,9),13,PAPER,true)
		draw_rect(Rect2(p+Vector2(27,0),Vector2(140,8)),BORDER)
		draw_rect(Rect2(p+Vector2(27,0),Vector2(140*ratio,8)),BLUE if i==0 else RED)
		_label("%d%%" % ceili(100*ratio),p+Vector2(177,9),14,PAPER,true)
		buttons["player_hp" if i==0 else "ai_hp"] = Rect2(p-Vector2(0,7),Vector2(220,24))
	_label(_clock(),o+Vector2(1013,44),22,PAPER,true)
	_tiny_button("speed",Rect2(o+Vector2(1100,12),Vector2(59,45)),str(speed)+"×")
	_tiny_button("guide",Rect2(o+Vector2(1168,12),Vector2(44,45)),"?",false,19)
	_tiny_button("pause",Rect2(o+Vector2(1221,12),Vector2(133,45)),"Tạm dừng")
	buttons["bar"] = Rect2(o,Vector2(WIDTH,69))

	_commander(o+Vector2(0,78))

func _commander(o: Vector2) -> void:
	var cmd := state.commander(0)
	var title := "TITAN" if cmd.titan else "COMMANDER"
	_panel(Rect2(o,Vector2(270,73)),BG,BORDER)
	_label("%s · C%d" % [title,cmd.level],o+Vector2(14,23),15,PAPER,true)
	_label("+%.1f KL  +%d điện/s" % [cmd.commander_metal(),cmd.commander_power()],o+Vector2(255,23),12,CYAN,true,2)
	var ratio := 1. if cmd.level==5 else cmd.charge
	draw_rect(Rect2(o+Vector2(14,34),Vector2(242,6)),BORDER)
	draw_rect(Rect2(o+Vector2(14,34),Vector2(242*ratio,6)),CYAN)
	var text := "Đã đạt cấp tối đa"
	if cmd.level<5:
		var cost: Array = R.LEVEL_COSTS[cmd.level-1]
		var left := ceili((1.-cmd.charge)*cost[0])
		if cmd.paused:
			text = "Đã dừng   ·   %d%%" % int(ratio*100)
		elif left>0 and cmd.charge<.9999999:
			text = "Còn %d:%02d · %d KL · %d điện" % [left/60,left%60,cost[1],cost[2]]
		else:
			text = "Chờ đủ %d KL · %d điện" % [cost[1],cost[2]]
	_label(text,o+Vector2(14,61),14,SUB,true)
	buttons["leader"] = Rect2(o,Vector2(270,73))
	if watching:
		_tiny_button("harbor",Rect2(o+Vector2(0,127),Vector2(270,36)),"[N]   Xem xưởng tàu")
		_tiny_button("control",Rect2(o+Vector2(0,79),Vector2(270,42)),"Tiếp quản quân xanh",true)
		return
	if cmd.level<5:
		_tiny_button("charge",Rect2(o+Vector2(0,79),Vector2(129,37)),"Nạp tiếp" if cmd.paused else "Dừng nạp",cmd.paused,14)
	else:
		var t := ceili(cmd.cooldown-state.time)
		var action := ("Hạ trụ" if cmd.titan else "Biến Titan") if t<=0 else "Đổi dạng %ds" % t
		_tiny_button("morph",Rect2(o+Vector2(0,79),Vector2(129,37)),action,t<=0,14)
	var timer := ceili(cmd.missile-state.time)
	if cmd.level>=3 and not cmd.titan and timer<=0 and cmd.transition==0:
		_tiny_button("missile",Rect2(o+Vector2(136,79),Vector2(134,37)),"Hủy ngắm" if aiming else "Tên lửa",aiming,15)
	else:
		_panel(Rect2(o+Vector2(136,79),Vector2(134,37)),BG,BORDER)
		_label("Cần dạng trụ" if cmd.titan else ("Tên lửa %ds" % maxi(0,timer) if cmd.level>=3 else "Tên lửa · C3"),o+Vector2(203,103),14,SUB,true,1)
	_tiny_button("harbor",Rect2(o+Vector2(0,164),Vector2(270,34)),"[N]   Tìm bến xây xưởng" if state.building_ids(0,R.DOCK).is_empty() else "[N]   Xem xưởng tàu",false,14)
	var total := state.drones(0).size()
	if state.can_rescue(0):
		_tiny_button("rescue",Rect2(o+Vector2(0,122),Vector2(270,36)),"Cứu trợ drone · 60 KL" if cmd.jobs.is_empty() else "Đang tạo drone %d%%" % int(cmd.progress*100),true,15)
	else:
		_tiny_button("workers",Rect2(o+Vector2(0,122),Vector2(270,36)),"[D]  Drone     %d/%d rảnh" % [state.drones(0,true).size(),total],false,15)

func _zone(up: Vector3,radius: float,tint: Color) -> void:
	var offset := Sim.tangent(up,view.axes.x)*radius
	var last := Vector2.ZERO
	var previous := false
	for i in 97:
		var p := state.terrain.surface(Sim.point_on_sphere(up,offset.rotated(up,i*TAU/96)),.55)
		var here := view.visible(p)
		if here:
			var q := view.screen(p)
			if previous:
				draw_line(last,q,tint,2.3,true)
			last = q
		previous = here

func _zones() -> void:
	if aiming:
		var cmd := state.commander(0)
		_zone(cmd.up,R.STRIKE_RANGE,CYAN)
		if not aim.is_zero_approx():
			var d := R.dist(cmd.up,aim)
			_zone(aim,R.BLAST,RED if d<R.STRIKE_MIN or d>R.STRIKE_RANGE+.05 else GOLD)
			_label("%d m / %s" % [roundi(d),R.STRIKE_TEXT],pointer+Vector2(12,-16),16,PAPER,true)
	for f in state.strikes:
		var tint := RED if f.team else GOLD
		_zone(f.up,R.BLAST,tint)
		var pos := state.terrain.surface(f.up,1.)
		if view.visible(pos):
			var p := view.screen(pos)
			_reticle(p,19.,tint)
			_label("%.1f s" % (f.due-state.time),p-Vector2(0,25),18,tint,true,1)
	if placing==R.DOCK:
		var drawn := {}
		for index in state.terrain.ports:
			var up := state.terrain.points[index]
			if view.distance<320. and up.dot(view.axes.y)<.78:
				continue
			var position := state.terrain.surface(up,.35)
			if view.visible(position):
				var p := view.screen(position)
				if not Rect2(Vector2.ZERO,size).grow(12.).has_point(p):
					continue
				var key := Vector2i(p/39.)
				if drawn.has(key):
					continue
				drawn[key] = true
				draw_circle(p,9.,INK)
				draw_arc(p,6.,.22,2.92,10,CYAN,2.)
				draw_line(p-Vector2(0,5),p+Vector2(0,6),CYAN,2.)
				draw_circle(p-Vector2(0,4),2.,CYAN)

func _field() -> void:
	_zones()
	var viewport := Rect2(Vector2.ZERO,size).grow(120.)
	for i in state.deposits.size():
		if state.owners.has(i):
			continue
		var up := state.deposits[i]
		if view.distance<230. and up.dot(view.axes.y)<.80:
			continue
		var point := state.terrain.surface(up,1.9)
		if not view.visible(point):
			continue
		var p := view.screen(point)
		if not viewport.has_point(p):
			continue
		var allowed: bool = placing==R.MINE and state.sides[0].metal>=R.PRICE[R.MINE]
		if view.distance<68:
			p.y -= 16
		var color := PAPER if allowed else (CYAN if R.Maps.offshore(i) else GOLD)
		_diamond(p,(6 if allowed else 4) if view.distance>220 else (11 if allowed else 7),color)
		_diamond(p,2 if view.distance>220 else 4,INK)
		if allowed and view.distance<68:
			_panel(Rect2(p.x-37,p.y-38,74,24),INK)
			_label("Đặt mỏ",p+Vector2(0,-21),15,CYAN,true,1)
	for id in state.bodies:
		var b: State.Body = state.bodies[id]
		var pos := b.center()
		if not view.visible(pos):
			continue
		var p := view.screen(pos)
		if not viewport.has_point(p):
			continue
		var active: bool = selected.has(id) or id==inspected
		var color := RED if b.team else (CYAN if active else BLUE)
		var cmd := b.kind==R.COMMANDER
		if view.distance>72:
			if cmd or R.building(b.kind):
				_diamond(p,11 if cmd else 6,color)
				if cmd:
					_diamond(p,6,INK)
			else:
				draw_circle(p,6 if active else 4,color)
			continue
		var rad := view.pixels(b.radius*1.15,pos)
		if active and b.mobile() and b.mode in [R.TRAVEL,R.MARCH] and b.moving:
			var last := b.up
			for j in range(b.waypoint,mini(b.waypoint+4,b.path.size())):
				var count := clampi(ceili(R.dist(last,b.path[j])/1.7),1,32)
				for k in count:
					var point := state.terrain.surface(last.slerp(b.path[j],float(k+1)/count),.24)
					if view.visible(point):
						draw_circle(view.screen(point),1.8,Color(CYAN,.78))
				last = b.path[j]
		if not active and b.mobile() and not cmd and b.team==0 and b.hp>=b.maximum and b.under_fire<state.time:
			continue
		var w := 110 if cmd else (64 if R.building(b.kind) else 39)
		var bar := Vector2(p.x-w*.5,p.y-maxf(13.,rad)-10)
		draw_rect(Rect2(bar-Vector2(2,2),Vector2(w+4,9)),INK)
		draw_rect(Rect2(bar,Vector2(w*b.hp/b.maximum,5)),color)
		var label := ""
		if cmd:
			label = ("TITAN" if b.titan else "COMMANDER")+"  ·  "+str(b.level)
		elif not b.complete():
			label = "%s  %d%%" % [R.NAMES[b.kind],int(100*b.built)]
		elif b.kind in [R.FACTORY,R.DOCK] and not b.jobs.is_empty():
			label = "%s  %d%%" % [R.NAMES[b.jobs.front()],int(100*b.progress)]
		elif b.kind in [R.MINE,R.POWER,R.FACTORY,R.DOCK] and (active or b.level>1):
			label = "%s · C%d" % [R.NAMES[b.kind],b.level]
		elif R.building(b.kind) and active:
			label = R.NAMES[b.kind]
		if label!="":
			var length := bold.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x+15
			_panel(Rect2(p.x-length*.5,bar.y-26,length,23),INK,Color.TRANSPARENT,4)
			_label(label,Vector2(p.x,bar.y-9),14,color if cmd else PAPER,true,1)
	if ping>0 and view.visible(marker) and viewport.has_point(view.screen(marker)):
		_reticle(view.screen(marker),9+ping*21.,RED if enemy_ping else CYAN)
	if marquee.has_area():
		draw_rect(marquee,Color(CYAN,.13))
		draw_rect(marquee,CYAN,false,1.7)
	if state.sides[0].rate<.99:
		_panel(Rect2(size.x*.5-211,95,422,32),INK)
		_label("Thiếu điện   •   Hiệu suất %d%%   •   Xây máy phát [W]" % roundi(state.sides[0].rate*100),Vector2(size.x*.5,117),16,GOLD,true,1)

func _diamond(p: Vector2,r: float,color: Color) -> void:
	if not p.is_finite() or not is_finite(r) or r<=0. or not Rect2(Vector2.ZERO,size).grow(r).has_point(p):
		return
	# A rotated rectangle needs no polygon triangulation, even at orbital zoom.
	var half_side := Vector2.ONE*(r*sqrt(0.5))
	draw_set_transform(p,PI/4.)
	draw_rect(Rect2(-half_side,half_side*2.),color)
	draw_set_transform(Vector2.ZERO)

func _icon(kind: int,p: Vector2,color: Color) -> void:
	if kind==R.MINE:
		for k in 3:
			var offset := Vector2((k-1)*16,10 if k!=1 else -4)
			var c := p+offset
			_diamond(c,16,color)
			_diamond(c,8,INK)
	elif kind==R.POWER:
		var points := PackedVector2Array()
		for xy in [Vector2(3,-28),Vector2(-19,3),Vector2(-3,3),Vector2(-9,28),Vector2(20,-5),Vector2(5,-5),Vector2(13,-28)]:
			points.append(p+xy)
		draw_colored_polygon(points,color)
	else:
		for j in 3:
			var x := p.x-27+j*18
			draw_colored_polygon(PackedVector2Array([Vector2(x,p.y-1),Vector2(x+18,p.y-16),Vector2(x+18,p.y+19),Vector2(x,p.y+19)]),color)
			draw_rect(Rect2(x+5,p.y+5,9,7),INK)
		draw_rect(Rect2(p.x-27,p.y-25,9,31),color)

func _hint() -> String:
	if status_left>0:
		return status
	if watching:
		return "Đang xem AI đấu    •    N xem xưởng tàu    •    Chọn Tiếp quản quân xanh để ra lệnh"
	if aiming:
		return "Chọn điểm phóng trong tầm " + R.STRIKE_TEXT + "    •    Chuột phải hoặc Esc để hủy"
	if placing>=0:
		if not preview.is_empty() and preview.error!="":
			return preview.error+"    •    Esc để hủy"
		return ("Chọn quặng trên đất hoặc ngoài biển" if placing==R.MINE else ("Chọn ký hiệu neo sát bờ" if placing==R.DOCK else "Nhấp vùng đất bằng phẳng"))+"    •    Chuột phải hoặc Esc để hủy"
	if state.can_rescue(0):
		return "Mất đội xây dựng    •    Chọn Cứu trợ drone dưới thông tin Commander"
	if state.drones(0).is_empty():
		return "Chọn nhà máy hoặc xưởng tàu để bổ sung drone, hoặc hạ Titan về dạng trụ"
	if state.building_ids(0,R.MINE,false).is_empty():
		return "Bước 1   /   Chọn Mỏ kim loại [Q] rồi nhấp một vỉa quặng vàng"
	if state.building_ids(0,R.POWER,false).is_empty():
		return "Bước 2   /   Chọn Máy phát điện [W] rồi đặt gần căn cứ"
	if state.building_ids(0,R.FACTORY,false).is_empty():
		return "Bước 3   /   Đặt Nhà máy [E] gần căn cứ để sản xuất robot"
	if state.building_ids(0,R.FACTORY).is_empty():
		return "Drone đang thi công    •    Chọn công trình để kiểm tra hoặc hủy"
	var dock: State.Body = state.bodies.get(factory)
	if show_units and dock and dock.kind==R.DOCK:
		return "1 tuần tra    •    2 phòng không    •    3 pháo hạm    •    4 đa năng    •    5 drone"
	if state.sides[0].produced==0:
		return "Nhấn 1–6 hoặc chọn Sản xuất để thêm robot vào hàng đợi"
	return "Nhấp phải để di chuyển    •    0 chọn quân chiến đấu    •    F đánh căn cứ địch    •    Tab xem hành tinh"

func _bottom() -> void:
	var side := state.sides[0]
	var o := Vector2((size.x-WIDTH)*.5,size.y-148.)
	var s := _hint()
	var w := regular.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x+38
	_panel(Rect2(size.x*.5-w*.5,o.y-54,w,32),BG)
	_label(s,Vector2(size.x*.5,o.y-32),17,PAPER,false,1)
	var sites := side.sites.size()
	_tiny_button("build",Rect2(o,Vector2(172,55)),"Xây dựng  "+("· "+str(sites) if sites>0 else "[B]"),not show_units)
	_tiny_button("produce",Rect2(o+Vector2(0,62),Vector2(172,55)),"Sản xuất  [T]",show_units)
	var plants := state.factories(0)
	var line := o+Vector2(183,0)
	var bar := Rect2(line,Vector2(839,117))
	var item: State.Body = state.bodies.get(inspected)
	if show_units:
		var plant: State.Body = state.bodies.get(factory)
		if plant and plant.complete():
			item = plant
		var roster := lineup()
		var width := 840./roster.size()
		for i in roster.size():
			var kind: int = roster[i]
			var rect := Rect2(line+Vector2(i*width,0),Vector2(width-6,85))
			_button("unit"+str(kind),rect)
			var p := rect.position
			if kind==R.DRONE:
				for k in 3:
					draw_circle(p+Vector2(26,29)+Vector2.from_angle(k*TAU/3-PI*.5)*14.,6.,BLUE)
				draw_circle(p+Vector2(26,29),9.,CYAN)
			else:
				var texture: Texture2D = portraits[kind] if kind in R.NAVAL_LINE else cards[kind]
				draw_texture_rect(texture,Rect2(p+Vector2(2,5),Vector2(45,45)),false)
			_label(R.NAMES[kind],p+Vector2(47,24),13,PAPER,true)
			_label("Xây dựng" if kind==R.DRONE else R.spec(kind).role,p+Vector2(47,44),12,SUB)
			_label("[%d]" % (i+1),p+Vector2(9,71),13,BLUE,true)
			_label(str(R.PRICE[kind])+" KL",p+Vector2(38,71),13,GOLD if side.metal>=R.PRICE[kind] else RED,true)
			_label(str(plant.training_seconds(kind) if plant else R.SECONDS[kind])+"s",p+Vector2(width-14,71),13,SUB,true,2)
	else:
		for i in 4:
			var kind: int = [R.MINE,R.POWER,R.FACTORY,R.DOCK][i]
			var p := line+Vector2(i*210,0)
			var color: Color = [GOLD,CYAN,BLUE,CYAN][i]
			var r := Rect2(p,Vector2(204,85))
			buttons["site"+str(kind)] = r
			var chosen := placing==kind
			_panel(r,Color("15394b") if chosen or r.has_point(pointer) else BG,CYAN if chosen else BORDER)
			if kind==R.DOCK:
				draw_arc(p+Vector2(32,36),19,.05,PI-.05,20,color,4.,true)
				draw_line(p+Vector2(32,15),p+Vector2(32,55),color,4.)
				draw_arc(p+Vector2(32,16),6,0,TAU,12,color,3.,true)
			else:
				_icon(kind,p+Vector2(33,37),color)
			_label(R.NAMES[kind],p+Vector2(67,25),15,PAPER,true)
			_label(["+4,6 KL/s","+13 điện/s","Robot và drone","Tàu và drone"][i],p+Vector2(67,46),14,color)
			_label("%d KL  ·  %ds  ·  %d điện/s" % [R.PRICE[kind],R.SECONDS[kind],R.DRAIN[kind]],p+Vector2(102,74),13,GOLD if side.metal>=R.PRICE[kind] else RED,true,1)
			_label(["Q","W","E","R"][i],p+Vector2(189,24),13,CYAN,true,1)
	var bottom := line+Vector2(0,89)
	_panel(Rect2(bottom,Vector2(833,34)),BG)
	var label := "Drone đang chờ lệnh"
	var can_cancel := false
	var can_demolish := false
	if show_units:
		label = "Cần nhà máy đã hoàn thành"
		if plant_ready(item):
			if item.demolishing:
				var left := ceili((1.-item.demolish_progress)*state.demolish_seconds(item))
				label = "%s · tháo dỡ %d%% (%ds · +%d KL)" % [R.NAMES[item.kind],int(item.demolish_progress*100),left,roundi(state.demolish_refund(item))]
				can_cancel = true
				if plants.size()>1:
					_tiny_button("next",Rect2(bottom+Vector2(574,0),Vector2(108,34)),"Đổi xưởng",false,14)
			else:
				can_demolish = not watching and item.team==0
				label = "%s %d/%d · C%d    " % [R.NAMES[item.kind],plants.find(item.id)+1,plants.size(),item.level]
				if item.jobs.is_empty():
					label += "Hàng đợi trống"
				else:
					label += "%s %d%% · %d/8" % [R.NAMES[item.jobs[0]],int(item.progress*100),item.jobs.size()]
					can_cancel = true
				var spot := Rect2(bottom+Vector2(345 if can_demolish else 438,0),Vector2(158 if can_demolish else 163,34))
				var cost := state.upgrade_cost(item)
				if item.upgrading:
					can_cancel = true
					_label("Tạm dừng · lên C%d" % (item.level+1),spot.position+Vector2(8,23),14,CYAN,true)
				elif cost>0:
					_tiny_button("upgrade",spot,"[U] Nâng · %d KL" % cost,side.metal>=cost,14)
				if plants.size()>1:
					_tiny_button("next",Rect2(bottom+Vector2(509 if can_demolish else 607,0),Vector2(96 if can_demolish else 108,34)),"Đổi xưởng",false,14)
	elif placing>=0:
		label = "Đang đặt "+R.NAMES[placing]
		can_cancel = true
	elif item and item.demolishing:
		var left := ceili((1.-item.demolish_progress)*state.demolish_seconds(item))
		label = "%s · tháo dỡ %d%% (%ds · +%d KL)" % [R.NAMES[item.kind],int(item.demolish_progress*100),left,roundi(state.demolish_refund(item))]
		can_cancel = true
	elif item and not item.complete():
		label = "%s  %d%%    •    %d drone    •    Chọn drone rồi nhấp phải để hỗ trợ" % [R.NAMES[item.kind],int(item.built*100),item.builders.size()]
		can_cancel = true
	elif item and item.upgrading:
		can_demolish = not watching and item.team==0 and R.building(item.kind)
		label = "%s · đang lên cấp %d · nhấp phải drone hỗ trợ" % [R.NAMES[item.kind],item.level+1]
		can_cancel = true
	elif item and item.kind in [R.FACTORY,R.DOCK]:
		can_demolish = not watching and item.team==0
		label = "%s  ·  Cấp %d/3  ·  giảm %d giây/đơn vị" % [R.NAMES[item.kind],item.level,R.TRAINING_REDUCTION*(item.level-1)]
		var cost := state.upgrade_cost(item)
		if cost>0:
			_tiny_button("upgrade",Rect2(bottom+Vector2(505 if can_demolish else 582,0),Vector2(220 if can_demolish else 251,34)),"[U]  Nâng cấp  ·  %d KL" % cost,side.metal>=cost,15)
		else:
			label += "    •    Tối đa"
	elif item and item.kind in [R.MINE,R.POWER]:
		can_demolish = not watching and item.team==0
		var mine := item.kind==R.MINE
		var output := R.METAL_MINE if mine else R.POWER_PLANT
		var unit := "KL/s" if mine else "điện/s"
		label = "%s  ·  Cấp %d/3  ·  %.1f %s  (+%d%%)" % [R.NAMES[item.kind],item.level,output*item.level,unit,100*(item.level-1)]
		var cost := state.upgrade_cost(item)
		if cost>0:
			label += "   →   %.1f %s" % [output*(item.level+1),unit]
			_tiny_button("upgrade",Rect2(bottom+Vector2(505 if can_demolish else 582,0),Vector2(220 if can_demolish else 251,34)),"[U]  Nâng cấp  ·  %d KL" % cost,side.metal>=cost,15)
		else:
			label += "    •    Tối đa"
	elif sites>0:
		var first: State.Body = state.bodies[side.sites[0]]
		label = "Đang xây  %s  %d%%    •    %d chờ" % [R.NAMES[first.kind],int(first.built*100),sites-1]
	else:
		label = "%d mỏ    •    %d máy phát    •    %d nhà máy" % [state.building_ids(0,R.MINE).size(),state.building_ids(0,R.POWER).size(),plants.size()]
	_label(label,bottom+Vector2(15,23),15,SUB,true)
	if can_cancel:
		var wide := show_units and plant_ready(item)
		var text := "Hủy tháo dỡ" if item and item.demolishing else ("Hủy nâng cấp" if item and item.upgrading else ("Hủy lệnh cuối" if show_units else "Hủy"))
		var cancel_x := 611 if (wide and can_demolish) else (594 if can_demolish else (721 if wide else 688))
		var cancel_w := 114 if (wide and can_demolish) else (131 if can_demolish else (112 if wide else 145))
		_tiny_button("cancel",Rect2(bottom+Vector2(cancel_x,0),Vector2(cancel_w,34)),text,false,14)
	if can_demolish:
		var demo_rect := Rect2(bottom+Vector2(731,0),Vector2(102,34))
		_button("demolish",demo_rect)
		_label("Tháo dỡ",demo_rect.get_center()+Vector2(0,14*.33),14,RED,true,1)
	buttons["strip"] = bar.grow(4)
	var c := o+Vector2(1028,0)
	var workers := state.drones(0).size()
	_tiny_button("workers",Rect2(c,Vector2(108,43)),"[D] Drone %d" % workers,false,14)
	_tiny_button("all",Rect2(c+Vector2(113,0),Vector2(118,43)),"[0] Lính chiến %d" % (side.units.size()-workers),false,13)
	_tiny_button("attack",Rect2(c+Vector2(236,0),Vector2(104,43)),"Đánh [F]",true,15)
	_tiny_button("home",Rect2(c+Vector2(0,50),Vector2(108,34)),"Căn cứ",false,15)
	_tiny_button("enemy",Rect2(c+Vector2(115,50),Vector2(109,34)),"Xem AI",false,15)
	_tiny_button("stop",Rect2(c+Vector2(231,50),Vector2(109,34)),"Dừng",false,15)
	_tiny_button("focus",Rect2(c+Vector2(0,91),Vector2(165,32)),"Tìm quân",false,15)
	_tiny_button("planet",Rect2(c+Vector2(172,91),Vector2(168,32)),"Hành tinh",false,15)

func plant_ready(item: State.Body) -> bool:
	return item!=null and item.kind in [R.FACTORY,R.DOCK] and item.complete()

func _reference() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color("061321aa"))
	var o := (size-Vector2(900,630))*.5
	_panel(Rect2(o,Vector2(900,630)),BG,BORDER,18.)
	_label("Hướng dẫn đấu với AI",o+Vector2(38,59),29,PAPER,true)
	var rows := [
		["Chiến thắng","Hạ Commander hoặc Titan đối phương. Cả hai dạng dùng chung một mạng."],
		["Q / W / E / R","Xây mỏ, điện, nhà máy, xưởng tàu. Chọn công trình và nhấn U để nâng cấp."],
		["Drone  [D]","D chọn đội xây dựng. 0 chọn lính chiến. Bỏ chọn để tự phân công drone."],
		["Hỗ trợ","Chọn drone rồi nhấp phải: xây, nâng cấp hoặc sửa đơn vị mất máu."],
		["Sản xuất  [T]","Nhà máy [1–6], xưởng tàu [1–5]. Phím cuối tạo drone. N tìm xưởng tàu."],
		["Commander  [C]","Lên cấp khi đủ giờ, kim loại, điện. Cấp 2 tự hồi máu, cấp 4 tăng 50% tầm."],
		["Tên lửa cấp 3","Chọn Tên lửa rồi nhấp mục tiêu. Tầm " + R.STRIKE_TEXT + ", cảnh báo 6 giây, hồi 60 giây."],
		["Titan cấp 5","Biến hình để hành quân. Hạ trụ trên đất bằng để phóng tên lửa. Hồi 30 giây."],
		["Chọn quân","Nhấp trái hoặc kéo khung. Shift để thêm bớt. 0 chọn quân chiến đấu."],
		["Điều quân","Nhấp phải hoặc chạm để đi. Nhấp địch để bắn. F tiến đánh Commander. S dừng."],
		["Góc nhìn","Kéo chuột giữa, phải hoặc một ngón. Cuộn hoặc chụm để zoom. Tab xem xa."],
		["Home / End","Xem Commander ta hoặc địch. Space tìm quân. P tạm dừng. M bật tắt âm thanh."]]
	for i in rows.size():
		var pos := o+Vector2(38,108+i*37)
		_label(rows[i][0],pos,16,CYAN,true)
		_label(rows[i][1],pos+Vector2(173,0),16,PAPER)
	_tiny_button("back",Rect2(o+Vector2(38,552),Vector2(824,49)),"Quay lại",true,18)
	buttons["outside"] = Rect2(Vector2.ZERO,size)
