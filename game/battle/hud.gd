extends "res://scripts/interface.gd"
const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
const Story = preload("res://battle/story.gd")
const Bay = preload("res://battle/factory_bay.gd")
const GOLD = Color("ffd16b")
const BLUE = Color("62aaff")
const BG = Color("081728f5")
const CommanderDisplay = preload("res://battle/commander_display.gd")
const CardIcons = preload("res://battle/card_icons.gd")
const TitanArt = preload("res://battle/titan_art.gd")
var _display: CommanderDisplay
var _icons: CardIcons
var state: State:
	set(value):
		state = value
		if not state:
			_icons = null
var page := "start"
var level := 1
var speed := 1
var placing := -1
var factory := -1:
	set(value):
		if factory!=value:
			offsets[1] = 0
		factory = value
var inspected := -1
var preview := {}
var show_units := false
var planet := 0
var secondary_aim := false
var lock_id := -1
var tactical_aim := false
var launch_slot := -1
var landing_ship := -1
var aiming := false:
	set(value):
		if not value and aiming and launcher >= 0 and state != null:
			state.set_pad_aiming(0,launcher,false)
			launcher = -1
		aiming = value
		if not value:
			launch_slot = -1
			landing_ship = -1
			tactical_aim = false
			secondary_aim = false
			lock_id = -1

func selected_power() -> State.Forms:
	if watching or not state:
		return null
	if state.sides[0].variant == R.CLASSIC or selected.has(state.sides[0].commander):
		return state.tactical(0)
	return null

func cursor_target(point: Vector3) -> Vector3:
	var k := selected_power() if tactical_aim else null
	return State.Ground.constrain(k,state.commander(0).up,point,R) if k else point

var aim := Vector3.ZERO
var watching := false
var pads: Array = []
var pad := -1
var harbor_pad := Vector3.ZERO
var harbor_distance := ""
var offsets := [0,0]
var variant := R.CLASSIC
var map_status := ""
var reference := true
var launcher := -1
var group: Array = []

func scroll_cards(step: int) -> void:
	var pages := ceili(lineup().size()/6.) if show_units else ceili(R.BUILD.size()/4.)
	offsets[int(show_units)] = posmod(offsets[int(show_units)]+step,pages)

func aiming_classic_missile() -> bool:
	return aiming and launcher<0 and landing_ship<0 and not secondary_aim and not tactical_aim and state.sides[0].variant==R.CLASSIC

func aiming_body() -> State.Body:
	return state.bodies.get(launcher,state.commander(0))

func _commander_display(index: int) -> CommanderDisplay:
	if not _display or _display.index!=index:
		_display = CommanderDisplay.new(index)
	return _display

func selected_burrowers() -> Array[State.Body]:
	var list: Array[State.Body] = []
	if not state:
		return list
	for uid in selected:
		var b: State.Body = state.bodies.get(uid)
		if b and b.team==0 and b.kind==R.BURROWER and b.riding<0 and b.hp>0.:
			list.append(b)
	return list

func action_at(p: Vector2) -> String:
	var hit := super.action_at(p)
	return "" if page in ["start","story","landing","drop"] and hit=="dismiss" else hit
	
func lineup() -> Array:
	var b: State.Body = state.bodies.get(factory)
	return R.line(b.kind) if b else R.LAND_LINE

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
	var hint := map_status if not map_status.is_empty() else "Đợt tiến công đầu tiên sau khoảng %d giây." % R.FIRST_WAVE[level]
	_label(hint,o+Vector2(36,433),16,SUB)
	_tiny_button("start",Rect2(o+Vector2(36,471),Vector2(412,66)),"BẮT ĐẦU CỐT TRUYỆN",true,21)
	_tiny_button("guide",Rect2(o+Vector2(36,555),Vector2(102,48)),"Hướng dẫn",false,14)
	_tiny_button("watch",Rect2(o+Vector2(144,555),Vector2(102,48)),"Xem AI đấu",false,14)
	_tiny_button("range",Rect2(o+Vector2(252,555),Vector2(90,48)),"Sân tập",false,14)
	_tiny_button("arsenal",Rect2(o+Vector2(348,555),Vector2(100,48)),"Kho mẫu",false,14)
	_label("1 ĐẤU 1      /      NGOẠI TUYẾN      /      480 VỈA QUẶNG",o+Vector2(242,634),13,SUB,true,1)
	var panel := Vector2(size.x-401,35)
	var display := _commander_display(variant)
	var pair := display.pair()
	_panel(Rect2(panel,Vector2(375,356 if pair else 312)),BG,BORDER,16)
	_label("COMMANDER",panel+Vector2(96,28),14,CYAN,true,1)
	_label("TITAN  /  CẤP 5",panel+Vector2(278,28),14,CYAN,true,1)
	if reference and pair:
		draw_texture_rect(pair,Rect2(panel+Vector2(11,39),Vector2(352,198)),false)
	else:
		draw_texture_rect(display.commander(),Rect2(panel+Vector2(8,51),Vector2(172,172)),false)
		_label("›",panel+Vector2(187,145),24,CYAN,true,1)
		draw_texture_rect(display.titan(),Rect2(panel+Vector2(195,51),Vector2(172,172)),false)
	_tiny_button("prevhero",Rect2(panel+Vector2(11,249),Vector2(44,43)),"‹",false,24)
	_tiny_button("nexthero",Rect2(panel+Vector2(320,249),Vector2(44,43)),"›",false,24)
	_label(R.TITANS[variant],panel+Vector2(187,265),19,PAPER,true,1)
	if State.Forms.commander_skills.has(R.TITANS[variant]):
		_label("%s  /  %s" % [State.Forms.commander_skills[R.TITANS[variant]][0],State.Forms.titan_skills[R.TITANS[variant]][0]],panel+Vector2(187,291),12,SUB,true,1)
	elif R.historical_slugs.has(variant):
		var h_slug: String = R.historical_slugs[variant]
		var h_t1: String = String(R.historical.skill(h_slug,"titan",1).get("name",""))
		var h_pair := "%s  /  %s" % [display.skill().title,h_t1]
		var h_px := 11 if bold.get_string_size(h_pair,HORIZONTAL_ALIGNMENT_LEFT,-1,12).x>346. else 12
		_label(h_pair,panel+Vector2(187,291),h_px,SUB,true,1)
	elif State.Forms.titan_skills.has(R.TITANS[variant]):
		var t_code: String = State.Forms.titan_skills[R.TITANS[variant]][1]
		_label("%s  /  %s" % [display.skill().title,State.Forms.tips[t_code][0]],panel+Vector2(187,291),12,SUB,true,1)
	else:
		_label(display.skill().title,panel+Vector2(187,291),14,SUB,true,1)
	if pair:
		_tiny_button("togglepair",Rect2(panel+Vector2(65,307),Vector2(245,36)),"Xem ảnh mô hình Blender" if reference else "Xem ảnh gốc",false,15)
	var t := Vector2(size.x*.5+75,size.y*.5+280)
	_label("0%d    /    %s" % [planet+1,R.PLANETS[planet].to_upper()],t,34,PAPER,true,1)
	_label(R.BIOMES[planet]+"     ·     %d%% nước     ·     R %d m" % [R.WATER_PCT[planet],R.Sphere.R],t+Vector2(0,37),19,CYAN,true,1)
	_label("Kéo để xoay hành tinh   ·   Cuộn để phóng to / thu nhỏ",t+Vector2(0,66),14,SUB,false,1)
	buttons["outside"] = Rect2(o,Vector2(485,660))


func _tiny_button(id: String,rect: Rect2,text: String,active:=false,px:=16,shortage:=false) -> void:
	_button(id,rect,active and not shortage)
	_label(text,rect.get_center()+Vector2(0,px*.33),px,RED if shortage else (INK if active else PAPER),true,1)

func _missile_price(center: Vector2,power:=R.MISSILE_POWER) -> void:
	var side := state.sides[0]
	_label("%d KL" % R.MISSILE_METAL,center+Vector2(-41,5),14,RED if side.metal<R.MISSILE_METAL else GOLD,true,1)
	_label("·",center+Vector2(0,5),14,SUB,true,1)
	_label("%d Đ" % power,center+Vector2(41,5),14,RED if side.power<power else CYAN,true,1)

# Menu tĩnh chỉ cần vẽ lại khi đổi lựa chọn, trang hoặc nút dưới con trỏ.
func _process(delta: float) -> void:
	if state:
		super._process(delta)
		return
	var button := action_at(pointer)
	if hovered!=button:
		hovered = button
		queue_redraw()

func _draw() -> void:
	if not state and page not in ["start","story","help"]:
		return
	buttons.clear()
	if page=="":
		_field()
		_top()
		_bottom()
	elif page=="start":
		_start_menu()
	elif page=="story":
		_story_page()
	elif page=="landing":
		_landing_page()
	elif page=="drop":
		_drop_page()
	elif page=="help":
		_reference()
	else:
		_menu()

func _paragraph(text: String,at: Vector2,width: float,px: int,color: Color) -> float:
	draw_multiline_string(regular,at,text,HORIZONTAL_ALIGNMENT_LEFT,width,px,-1,color)
	return regular.get_multiline_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,width,px).y

func _side_panel() -> Vector2:
	var o := Vector2((size.x-1440.)*.5+64,(size.y-660.)*.5)
	_panel(Rect2(o,Vector2(485,660)),Color("061423f5"),BORDER,22)
	_badge(o+Vector2(56,40))
	_label("BATTLE SPACE",o+Vector2(100,67),32,PAPER,true)
	draw_line(o+Vector2(35,100),o+Vector2(449,100),BORDER,1.5)
	return o

func _story_page() -> void:
	var o := _side_panel()
	var chapter: Dictionary = Story.CHAPTERS[planet]
	_label("%s   /   %s" % [R.PLANETS[planet].to_upper(),R.LEVELS[level].to_upper()],o+Vector2(36,134),15,CYAN,true)
	_label(chapter.title,o+Vector2(36,173),28,PAPER,true)
	var y := 214.
	for text in chapter.intro:
		y += _paragraph(text,o+Vector2(36,y),413,17,PAPER)+10.
	_label("NHIỆM VỤ",o+Vector2(36,y+12),15,GOLD,true)
	_paragraph(chapter.goal,o+Vector2(36,y+38),413,16,SUB)
	var label := "CHỌN ĐIỂM HẠ CÁNH" if map_status.is_empty() else map_status
	_tiny_button("choose",Rect2(o+Vector2(36,516),Vector2(412,62)),label,true,21)
	_tiny_button("menu",Rect2(o+Vector2(36,590),Vector2(412,44)),"Chọn hành tinh khác")
	buttons["outside"] = Rect2(o,Vector2(485,660))

func _landing_page() -> void:
	for i in pads.size():
		var point := state.terrain.surface(pads[i][0],10.)
		if not view.visible(point):
			continue
		var p := view.screen(point)
		var tint := GOLD if i==pad else CYAN
		draw_circle(p,17. if i==pad else 13.,INK)
		draw_arc(p,17. if i==pad else 13.,0,TAU,32,tint,2.5,true)
		_label(str(i+1),p+Vector2(0,5),14,tint,true,1)
		buttons["pin%d" % i] = Rect2(p-Vector2(17,17),Vector2(34,34))
	var o := _side_panel()
	_label("CHỌN ĐIỂM HẠ CÁNH   /   %s" % R.PLANETS[planet].to_upper(),o+Vector2(36,139),15,CYAN,true)
	_paragraph("Commander và trụ sở ban đầu sẽ nằm tại đây. Quân đỏ đóng ở phía bên kia hành tinh.",o+Vector2(36,170),413,16,SUB)
	for i in pads.size():
		_tiny_button("pad%d" % i,Rect2(o+Vector2(36+(i%2)*211,222+(i/2)*54),Vector2(201,45)),"Điểm %d" % (i+1),pad==i,18)
	if pad>=0:
		var here: Vector3 = pads[pad][0]
		if here!=harbor_pad:
			harbor_pad = here
			var coast := state.harbor.suggest(state,here)
			harbor_distance = "Chưa có bến" if coast.is_empty() else "Bến gợi ý cách %d m" % roundi(R.dist(here,coast.point))
		_label("Độ cao %d m   ·   %s" % [roundi(state.terrain.sample(here).y),harbor_distance],o+Vector2(36,516),15,PAPER)
		_label("Cách căn cứ địch %d m" % roundi(R.dist(here,pads[pad][1])),o+Vector2(36,540),15,PAPER)
		_tiny_button("land",Rect2(o+Vector2(36,558),Vector2(412,52)),"HẠ CÁNH",true,21)
	else:
		_label("Chọn một điểm trên danh sách hoặc trên hành tinh.",o+Vector2(36,528),15,PAPER)
	_tiny_button("tostory",Rect2(o+Vector2(36,618),Vector2(412,32)),"Quay lại cốt truyện",false,14)
	buttons["outside"] = Rect2(o,Vector2(485,660))

func _drop_page() -> void:
	_label("COMMANDER ĐANG HẠ CÁNH XUỐNG %s" % R.PLANETS[planet].to_upper(),Vector2(size.x*.5,70),24,PAPER,true,1)
	_tiny_button("skip",Rect2(size.x*.5-80,size.y-80,160,46),"Bỏ qua")
	buttons["outside"] = Rect2(Vector2.ZERO,size)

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
	var chapter: Dictionary = Story.CHAPTERS[planet]
	var title: String = R.PLANETS[planet]
	var sub: String = chapter.goal
	if page=="end":
		title = "Chiến thắng" if state.winner==0 else "Thất bại"
		sub = chapter.win if state.winner==0 else chapter.lose
	elif page=="pause":
		title = "Tạm dừng"
		sub = "Mở hướng dẫn để xem các lệnh xây dựng và chiến đấu."
	_label(title,o+Vector2(36,167),44,RED if page=="end" and state.winner==1 else PAPER,true)
	_paragraph(sub,o+Vector2(38,200),428,15,SUB)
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
		var v := ["%d/%d" % [int(side.metal),side.metal_cap],"%d/%d" % [int(side.power),side.power_cap],"%d/%d" % [side.units.size(),R.LIMIT]][i] as String
		_label(v,p+Vector2(0,29),17,PAPER,true)
		var detail := ["%+.1f/s" % (side.income-side.charging),"%+.0f/s" % (side.generation-side.drain-side.build_drain),"+%d chờ" % side.queued][i] as String
		_label(detail,p+Vector2(94,27),13,RED if i==1 and side.drain+side.build_drain>side.generation else SUB,true)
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
	if side.slots>0:
		var stock := Rect2(o+Vector2(WIDTH-190,78),Vector2(190,32))
		_panel(stock,BG,BORDER)
		_label("TÊN LỬA SẴN SÀNG  %d/%d" % [side.ammo,side.slots],stock.get_center()+Vector2(0,5),13,GOLD if side.ammo>0 else SUB,true,1)

func _commander(o: Vector2) -> void:
	var cmd := state.commander(0)
	var title: String = R.TITANS[state.sides[0].variant] if cmd.titan else "COMMANDER"
	_panel(Rect2(o,Vector2(270,73)),BG,BORDER)
	_label("%s · C%d" % [title,cmd.level],o+Vector2(12,23),13,PAPER,true)
	_label("+%.1f KL  +%d điện/s" % [cmd.commander_metal(),cmd.commander_power()],o+Vector2(258,23),12,CYAN,true,2)
	var ratio := 1. if cmd.level==5 else cmd.charge
	draw_rect(Rect2(o+Vector2(14,34),Vector2(242,6)),BORDER)
	draw_rect(Rect2(o+Vector2(14,34),Vector2(242*ratio,6)),CYAN)
	var text := "Đã đạt cấp tối đa"
	var waiting := false
	if cmd.level<5:
		var cost: Array = state.level_cost(0)
		var left := ceili((1.-cmd.charge)*cost[0])
		if cmd.paused:
			text = "Đã dừng   ·   %d%%" % int(ratio*100)
		elif left>0 and cmd.charge<.9999999:
			text = "Còn %d:%02d · %d KL · %d điện" % [left/60,left%60,cost[1],cost[2]]
		else:
			waiting = true
			text = "Chờ đủ %d KL · %d điện" % [cost[1],cost[2]]
	_label(text,o+Vector2(14,61),14,RED if waiting else SUB,true)
	buttons["leader"] = Rect2(o,Vector2(270,73))
	if watching:
		_tiny_button("harbor",Rect2(o+Vector2(0,127),Vector2(270,36)),"[N]   Xem xưởng tàu")
		_tiny_button("control",Rect2(o+Vector2(0,79),Vector2(270,42)),"Tiếp quản quân xanh",true)
		return
	if cmd.level<5:
		_tiny_button("charge",Rect2(o+Vector2(0,79),Vector2(129,37)),"Nạp tiếp" if cmd.paused else "Dừng nạp",cmd.paused,14)
	else:
		var t := cmd.morph_wait(state.time)
		var action := ("Hạ trụ" if cmd.titan else "Biến Titan") if t<=0 else "Đổi dạng %ds" % t
		_tiny_button("morph",Rect2(o+Vector2(0,79),Vector2(129,37)),action,t<=0,14)
	var skill := state.primary(0)
	if cmd.titan and state.sides[0].second:
		var k := state.sides[0].second
		var left := ceili(k.ready_at-state.time)
		var ready := state.secondary(0)!=null and left<=0 and not watching
		var box := Rect2(o+Vector2(136,79),Vector2(134,37))
		var hover := box.has_point(pointer)
		buttons["secondary"] = box
		var tint := CYAN if secondary_aim else (k.tint if ready else BORDER)
		var sub_tint := CYAN if secondary_aim else (k.tint if ready else SUB)
		_panel(box,Color("163d52") if secondary_aim else (Color("123343") if ready and hover else BG),tint,5)
		var caption := "Hủy ngắm" if secondary_aim else ("Đang đổi dạng" if cmd.transition>0 else ("Sẵn sàng" if ready else ("Hồi %ds" % left if left>0 else "Đang khóa")))
		var title_px := 10 if bold.get_string_size(k.title,HORIZONTAL_ALIGNMENT_LEFT,-1,11).x>122. else 11
		_label(k.title,box.position+Vector2(67,15),title_px,PAPER if ready or secondary_aim else SUB,true,1)
		_label("[V]  "+caption,box.position+Vector2(67,30),11,sub_tint,true,1)
		if hover:
			var at := o+Vector2(280,79)
			var header := "%s (%s)\nHồi %ds   ·   Tầm %d m" % [k.title,k.english,roundi(k.cooldown),roundi(k.reach)]
			var body_h := regular.get_multiline_string_size(k.tip,HORIZONTAL_ALIGNMENT_LEFT,348,14).y
			_panel(Rect2(at,Vector2(376,maxf(116.,64.+body_h))),BG,k.tint,8)
			_paragraph(header,at+Vector2(14,20),348,14,k.tint)
			_paragraph(k.tip,at+Vector2(14,58),348,14,PAPER)
	elif skill is State.Forms:
		var fskill := skill as State.Forms
		var targeting := aiming and not tactical_aim and launcher < 0
		var left := ceili(fskill.ready_at-state.time)
		var box := Rect2(o+Vector2(136,79),Vector2(134,37))
		var info: String = fskill.tips[fskill.code][0] if fskill.tips.has(fskill.code) else fskill.title
		var ready: bool = fskill.unlocked(cmd) and left<=0 and cmd.transition<=0
		if cmd.titan and state.sides[0].historical_top:
			var hover_top := box.has_point(pointer)
			buttons["skill"] = box
			var top_tint: Color = CYAN if targeting else (fskill.tint if ready else BORDER)
			var sub_col: Color = CYAN if targeting else (fskill.tint if ready else SUB)
			_panel(box,Color("163d52") if targeting else (Color("123343") if ready and hover_top else BG),top_tint,5)
			var cap := "Hủy ngắm" if targeting else ("Đang đổi dạng" if cmd.transition>0 else ("Sẵn sàng" if ready else ("Hồi %ds" % left if left>0 else "Đang khóa")))
			var t_px := 10 if bold.get_string_size(info,HORIZONTAL_ALIGNMENT_LEFT,-1,11).x>122. else 11
			_label(info,box.position+Vector2(67,15),t_px,PAPER if ready or targeting else SUB,true,1)
			_label("[V]  "+cap,box.position+Vector2(67,30),11,sub_col,true,1)
		else:
			if cmd.transition>0:
				info = "Đang đổi dạng"
			elif cmd.level<fskill.level:
				info += " · C%d" % fskill.level
			elif left>0:
				info += " · %ds" % left
			var c_px := 10 if bold.get_string_size(info,HORIZONTAL_ALIGNMENT_LEFT,-1,11).x>120. else 11
			if ready:
				_tiny_button("skill",box,"Hủy ngắm" if targeting else info,targeting,c_px)
			else:
				_panel(box,BG,BORDER)
				_label(info,o+Vector2(203,102),10,SUB,true,1)
		if box.has_point(pointer) and (fskill.tips.has(fskill.code) or not fskill.historical.is_empty()):
			var origin := o+Vector2(280,79)
			var has_vi: bool = fskill.tips.has(fskill.code)
			var details: Array = fskill.tips.get(fskill.code,[fskill.title,fskill.historical.get("description","")])
			var hdr := ("%s (%s)" % [details[0],fskill.title] if has_vi else fskill.title) + ("   ·   Hồi %ds" % roundi(fskill.cooldown))
			if fskill.reach > 0:
				hdr += "   ·   Tầm %d m" % roundi(fskill.reach)
			var body_h := regular.get_multiline_string_size(String(details[1]),HORIZONTAL_ALIGNMENT_LEFT,348,14).y
			_panel(Rect2(origin,Vector2(376,maxf(116.,58.+body_h))),BG,fskill.tint,8)
			_paragraph(hdr,origin+Vector2(14,20),348,14,fskill.tint)
			_paragraph(String(details[1]),origin+Vector2(14,48),348,14,PAPER)

	else:
		var timer := ceili(cmd.skill_time-state.time)
		var box := Rect2(o+Vector2(136,79),Vector2(134,37))
		var label := skill.title
		var targeting := aiming and not tactical_aim and launcher < 0
		if skill.active() and skill.unlocked(cmd) and timer <= 0:
			_tiny_button("skill",box,"Hủy ngắm" if targeting else label,targeting,13)
		else:
			_panel(box,BG,BORDER)
			if cmd.level < skill.level:
				label += " · C%d" % skill.level
			elif not skill.unlocked(cmd):
				label = "Đang đổi dạng" if cmd.transition > 0 else "Cần dạng Titan"
			elif timer > 0:
				label = "Hồi %ds" % timer
			_label(label,o+Vector2(203,103),12,SUB,true,1)
	_tiny_button("harbor",Rect2(o+Vector2(0,164),Vector2(270,34)),"[N]   Tìm bến xây xưởng" if state.building_ids(0,R.DOCK).is_empty() else "[N]   Xem xưởng tàu",false,14)
	var total := state.drones(0).size()
	if state.can_rescue(0):
		_tiny_button("rescue",Rect2(o+Vector2(0,122),Vector2(270,36)),"Dựng Xưởng hỗ trợ · %d KL" % R.PRICE[R.SUPPORT_FACTORY],true,15)
	else:
		_tiny_button("workers",Rect2(o+Vector2(0,122),Vector2(270,36)),"[D]  Drone     %d/%d rảnh" % [state.drones(0,true).size(),total],false,15)

	var power := selected_power()
	var power_y := 205
	var base := state.sides[0]
	if cmd.titan and base.historical_alternate.size() == 2:
		var left := ceili(base.historical_form_time-state.time)
		var caption := "Đổi dạng Titan" if base.historical_form.is_empty() else "Trở về dạng Titan"
		if left > 0:
			caption += " · %ds" % left
		_tiny_button("historical_form",Rect2(o+Vector2(0,205),Vector2(270,34)),"[K]  "+caption,left<=0,14)
		power_y += 41
	if power:
		_power_card(power,o+Vector2(0,power_y))

func _power_card(k: State.Forms,pos: Vector2) -> void:
	var rect := Rect2(pos,Vector2(270,59))
	var hover := rect.has_point(pointer)
	var seconds := maxf(0.,k.ready_at-state.time)
	var color := k.tint if seconds<=0 else SUB
	var has_vi := k.tips.has(k.code)
	var details: Array = k.tips.get(k.code,[k.title,k.historical.get("description","")])
	buttons["tactical"] = rect
	_panel(rect,Color("123343") if hover or tactical_aim else BG,color,8)
	var center := pos+Vector2(31,29)
	draw_circle(center,22,INK)
	var base := state.sides[0]
	var icon := _commander_display(base.variant).titan()
	if not base.historical_form.is_empty():
		icon = TitanArt.portrait(base.variant,base.historical_form,icon)
	draw_texture_rect(icon,Rect2(center-Vector2.ONE*16,Vector2.ONE*32),false,Color.WHITE if seconds<=0 else Color(.35,.35,.35))
	draw_arc(center,23,-PI*.5,TAU*(1.-seconds/k.cooldown)-PI*.5,54,color,3,true)
	if seconds>0:
		_label(str(ceili(seconds)),center+Vector2(0,6),18,PAPER,true,1)
	_label("[G]  "+("Hủy ngắm" if tactical_aim else String(details[0])),pos+Vector2(64,24),14,color,true)
	var sub_line := k.title if has_vi else ("Sẵn sàng · Hồi %ds" % roundi(k.cooldown) if seconds<=0 else "Hồi %ds / %ds" % [ceili(seconds),roundi(k.cooldown)])
	_label(sub_line,pos+Vector2(64,44),13,PAPER if has_vi or seconds<=0 else SUB,true)
	if hover:
		var origin := pos+Vector2(280,0)
		var hdr := "%s   ·   Hồi %ds" % [String(details[0]),roundi(k.cooldown)]
		if k.reach > 0:
			hdr += "   ·   Tầm %d m" % roundi(k.reach)
		var body_h := regular.get_multiline_string_size(String(details[1]),HORIZONTAL_ALIGNMENT_LEFT,332,14).y
		_panel(Rect2(origin,Vector2(360,maxf(96.,56.+body_h))),BG,k.tint,8)
		_paragraph(hdr,origin+Vector2(12,20),332,14,k.tint)
		_paragraph(String(details[1]),origin+Vector2(12,46),332,14,PAPER)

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
	if secondary_aim:
		var k := state.secondary(0)
		if k:
			State.Ground.secondary_preview(self,k,state.commander(0),aim,state.bodies.get(lock_id))
		return
	if landing_ship>=0:
		if not aim.is_zero_approx():
			_zone(aim,4.,CYAN)
	elif aiming:
		var cmd := aiming_body()
		var skill := state.tactical(0) if tactical_aim else state.primary(0)
		if not cmd or (launcher<0 and not skill):
			return
		if launcher<0 and skill is State.Forms:
			State.Ground.preview(self,skill,cmd.up,aim,R)
		else:
			var reach := skill.reach if launcher < 0 else 0.
			var minimum := skill.minimum if launcher < 0 else R.MISSILE_MIN
			var radius := skill.radius if launcher < 0 else (State.MissilePad.ICBM_RADIUS if cmd.kind in [R.MISSILE_PAD,R.CRUISER] else float(R.BLAST))
			if reach > 0:
				_zone(cmd.up,reach,CYAN)
			if minimum > 0 and not aiming_classic_missile():
				_zone(cmd.up,minimum,RED)
			if not aim.is_zero_approx():
				var d := R.dist(cmd.up,aim)
				var invalid := not R.missile_target_error(cmd.up,aim).is_empty() if launcher>=0 else (d < minimum or (reach > 0 and d > reach+.05))
				if radius > 0:
					_zone(aim,radius,RED if invalid else GOLD)
				var limit := " / %d m" % roundi(reach) if reach > 0 else ""
				_label("%d m" % roundi(d)+limit,pointer+Vector2(12,-16),16,RED if invalid else PAPER,true)
	for f in state.strikes:
		var tint := RED if f.team else GOLD
		_zone(f.up,f.radius,tint)
		var pos := state.terrain.surface(f.up,1.)
		if view.visible(pos):
			var p := view.screen(pos)
			_reticle(p,19.,tint)
			_label("%.1f s" % (f.due-state.time),p-Vector2(0,25),18,tint,true,1)
	for icbm in state.icbms:
		var tint := RED if int(icbm.team) else GOLD
		var dest_up: Vector3 = icbm.target_up
		_zone(dest_up,State.MissilePad.ICBM_RADIUS,tint)
		var pos := state.terrain.surface(dest_up,1.)
		if view.visible(pos):
			var p := view.screen(pos)
			_reticle(p,22.,tint)
			var left := maxf(0.,float(icbm.span)-float(icbm.elapsed))
			_label("ICBM · %.1f s" % left,p-Vector2(0,27),17,tint,true,1)

# Một lần vẽ cho toàn bộ chấm quân ở góc nhìn chiến thuật.
var _army_dots: MultiMesh
# Mỗi bước mô phỏng kéo dài 50 ms. Giữa hai bước, góc nhìn chiến thuật
# có thể vẽ lại cùng bộ điểm, kể cả khi bảng điều khiển vẫn đang cập nhật.
var _map_time := -1.
var _map_state := 0
var _map_eye := Transform3D()
var _map_size := Vector2.ZERO
var _map_fov := 0.
var _map_distance := 0.
var _map_units := 0
var _map_inspected := -1
var _map_selection: Array = []
var _map_group: Array = []
var _map_leaders: Array = []

func _same_map(camera: Camera3D) -> bool:
	return (_map_time==state.time and _map_state==state.get_instance_id()
		and _map_eye==camera.global_transform and _map_size==size
		and _map_fov==camera.fov and _map_distance==view.distance
		and _map_units==state.bodies.size() and _map_inspected==inspected
		and _map_selection==selected and _map_group==group)

func _remember_map(camera: Camera3D) -> void:
	_map_time = state.time
	_map_state = state.get_instance_id()
	_map_eye = camera.global_transform
	_map_size = size
	_map_fov = camera.fov
	_map_distance = view.distance
	_map_units = state.bodies.size()
	_map_inspected = inspected
	_map_selection.assign(selected)
	_map_group.assign(group)


func _reserve_dots(capacity: int) -> void:
	if not _army_dots:
		_army_dots = MultiMesh.new()
		_army_dots.transform_format = MultiMesh.TRANSFORM_2D
		_army_dots.use_colors = true
		var shape := ArrayMesh.new()
		var parts := []
		parts.resize(Mesh.ARRAY_MAX)
		var vertices := PackedVector2Array()
		var indices := PackedInt32Array()
		for i in 12:
			vertices.append(Vector2.from_angle(TAU*i/12.))
			if i>1:
				indices.append_array(PackedInt32Array([0,i-1,i]))
		parts[Mesh.ARRAY_VERTEX] = vertices
		parts[Mesh.ARRAY_INDEX] = indices
		shape.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,parts)
		_army_dots.mesh = shape
	if _army_dots.instance_count<capacity:
		_army_dots.instance_count = nearest_po2(capacity)

func _field() -> void:
	_zones()
	var viewport := Rect2(Vector2.ZERO,size).grow(120.)
	var burrow_ready := placing<0 and not watching and not aiming and not selected_burrowers().is_empty()
	for i in state.deposits.size():
		if state.owners.has(i):
			continue
		var up := state.deposits[i]
		if view.distance<230. and up.dot(view.axes.y)<.80:
			continue
		var point := state.ore_positions[i]
		if not view.visible(point):
			continue
		var p := view.screen(point)
		if not viewport.has_point(p):
			continue
		var allowed: bool = placing==R.MINE and state.sides[0].metal>=R.PRICE[R.MINE]
		var can_burrow := burrow_ready and not R.Maps.offshore(i) and state.terrain.sample(up).x>=0.
		if view.distance<68:
			p.y -= 16
		var color := PAPER if (allowed or can_burrow) else (CYAN if R.Maps.offshore(i) else GOLD)
		_diamond(p,(6 if (allowed or can_burrow) else 4) if view.distance>220 else (11 if (allowed or can_burrow) else 7),color)
		_diamond(p,2 if view.distance>220 else 4,INK)
		if allowed and view.distance<68:
			_panel(Rect2(p.x-37,p.y-38,74,24),INK)
			_label("Đặt mỏ",p+Vector2(0,-21),15,CYAN,true,1)
		elif can_burrow and view.distance<68:
			var count := State.Burrower.workers_on_vein(state,i).size()
			var full := count>=R.BURROWER_MAX_PER_VEIN
			_panel(Rect2(p.x-44,p.y-38,88,24),INK)
			_label("Khoan %d/%d" % [count,R.BURROWER_MAX_PER_VEIN],p+Vector2(0,-21),14,RED if full else CYAN,true,1)
	var dense := state.bodies.size()>R.crowd_limit
	var strategic := dense and view.distance>72.
	if not strategic or not _same_map(view.camera):
		_map_time = -1.
		_map_leaders.clear()
		_draw_units(viewport,dense,strategic)
	if strategic:
		if _army_dots.visible_instance_count>0:
			draw_multimesh(_army_dots,null)
		for item in _map_leaders:
			_diamond(item[0],11 if item[2] else 6,item[1])
			if item[2]:
				_diamond(item[0],6,INK)
	_field_overlay(viewport)

func _draw_units(viewport: Rect2,dense: bool,strategic: bool) -> void:
	var dots := {}
	var camera := view.camera
	var origin := camera.global_position
	var axes := camera.global_basis.transposed()
	var half := size*.5
	var focal := half.y/tan(deg_to_rad(camera.fov)*.5)
	var dot_count := 0
	var has_mark := false
	if strategic:
		_reserve_dots(state.bodies.size())
	# Không tìm tuyến tính trong danh sách hàng trăm lính được chọn.
	var highlighted := {}
	if dense:
		for uid in selected:
			highlighted[uid] = true
		for uid in group:
			highlighted[uid] = true
	var limit := pow(view.distance*1.75+32.,2.)
	var frame_id := Engine.get_process_frames()
	var shared_projection := dense and not strategic and size==camera.get_viewport().get_visible_rect().size
	for id in state.bodies:
		var b: State.Body = state.bodies[id]
		if dense and view.distance<300. and b.up.distance_squared_to(view.axes.y)*Sim.R*Sim.R>limit:
			continue
		var pos := Bay.dock_up(b.up,b.forward)*Sim.R if b.kind==R.DOCK else b.center()
		if (b.hidden and b.team!=0) or b.riding>=0:
			continue
		var local: Vector3
		var p: Vector2
		if shared_projection and b.projected_frame==frame_id:
			local = b.projected
			if local.z>=-.01:
				continue
			p = Vector2(local.x,local.y)
		else:
			local = axes*(pos-origin)
			if local.z>=-.01:
				continue
			p = half-Vector2(local.x,-local.y)*(focal/local.z)
		if not viewport.has_point(p):
			continue
		# local.z đã loại điểm sau camera. Kiểm tra phần khuất sau hành tinh.
		var ray := origin-pos
		var closest := pos+ray*clampf(-pos.dot(ray)/ray.length_squared(),0.,1.)
		if closest.length_squared()<(Sim.R-.12)*(Sim.R-.12):
			continue
		if b.marked>state.time:
			has_mark = true
			draw_arc(p,17.,0.,TAU,28,CYAN,2.,true)
			_label("ẤN KÝ · %ds" % ceili(b.marked-state.time),p-Vector2(0,29),13,CYAN,true,1)
		var active: bool = id==inspected or (highlighted.has(id) if dense else (selected.has(id) or group.has(id)))
		var color := RED if b.team else (CYAN if active else BLUE)
		if b.kind==R.SUB and b.platform.dive and not b.hidden:
			draw_arc(p,12.+fmod(state.time,1.)*17.,0.,TAU,28,GOLD,2.,true)
		var cmd := b.kind==R.COMMANDER
		if view.distance>72:
			if cmd or b.structure:
				if dense:
					_map_leaders.append([p,color,cmd])
					continue
				_diamond(p,11 if cmd else 6,color)
				if cmd:
					_diamond(p,6,INK)
			else:
				if view.distance>175 and state.bodies.size()>R.crowd_limit:
					var bucket := Vector3i(int(p.x/7.),int(p.y/7.),2*b.team+int(active))
					if dots.has(bucket):
						continue
					dots[bucket] = true
				if dense:
					var radius := 6. if active else 4.
					_army_dots.set_instance_transform_2d(dot_count,Transform2D(Vector2(radius,0.),Vector2(0.,radius),p))
					_army_dots.set_instance_color(dot_count,color)
					dot_count += 1
				else:
					draw_circle(p,6 if active else 4,color)
			continue
		var rad := b.radius*1.15*focal/maxf(.1,-local.z)
		if active and b.mobile() and b.mode in [R.TRAVEL,R.MARCH] and b.moving:
			var last := b.up
			for j in range(b.waypoint,mini(b.waypoint+4,b.path.size())):
				var count := clampi(ceili(R.dist(last,b.path[j])/1.7),1,32)
				for k in count:
					var point := state.terrain.surface(last.slerp(b.path[j],float(k+1)/count),.24)
					if view.visible(point):
						draw_circle(view.screen(point),1.8,Color(CYAN,.78))
				last = b.path[j]
		var mining_burrow := b.burrow!=null and b.burrow.anchored()
		if not active and not mining_burrow and b.mobile() and not cmd and b.team==0 and b.hp>=b.maximum and b.under_fire<state.time:
			continue
		var w := 110 if cmd or b.kind==R.CARRIER else (74 if b.radius>=8. or b.structure else 39)
		var bar := Vector2(p.x-w*.5,p.y-maxf(13.,rad)-10)
		draw_rect(Rect2(bar-Vector2(2,2),Vector2(w+4,9)),INK)
		draw_rect(Rect2(bar,Vector2(w*b.hp/b.maximum,5)),color)
		var label := ""
		if cmd:
			label = ("TITAN" if b.titan else "COMMANDER")+"  ·  "+str(b.level)
		elif b.burrow and b.burrow.is_mining() and (active or view.distance<52.):
			label = "Khoan +%.1f KL/s" % R.BURROWER_RATE
		elif b.burrow and active and b.burrow.state==State.Burrower.DEPLOYING:
			label = "Cắm neo khoan..."
		elif b.burrow and active and b.burrow.state==State.Burrower.FOLDING:
			label = "Nhổ neo..."
		elif not b.complete():
			label = "%s  %d%%" % [R.NAMES[b.kind],int(100*b.built)]
		elif b.kind==R.MISSILE_PAD and b.pad:
			if b.pad.state==State.MissilePad.PRODUCING:
				draw_rect(Rect2(bar+Vector2(-2,8),Vector2(w+4,6)),INK)
				draw_rect(Rect2(bar+Vector2(0,9),Vector2(w*b.pad.progress,4)),CYAN)
				label = "Nạp tên lửa  %d%%" % int(b.pad.progress*100.)
			elif b.pad.state==State.MissilePad.READY:
				label = "ICBM SẴN SÀNG"
			elif b.pad.state==State.MissilePad.LAUNCHING:
				label = "ĐANG PHÓNG ICBM!"
			elif b.pad.state==State.MissilePad.RELOADING:
				label = "Đang đóng bệ..."
			elif active:
				label = "%s · C%d" % [R.NAMES[b.kind],b.level]
		elif b.kind in R.PLANTS and not b.jobs.is_empty():
			label = "%s  %d%%" % [R.NAMES[b.jobs.front()],int(100*b.progress)]
		elif b.kind in [R.MINE,R.POWER,R.FACTORY,R.DOCK,R.BARRACKS,R.SUPPORT_FACTORY] and (active or b.level>1):
			label = "%s · C%d" % [R.NAMES[b.kind],b.level]
		elif b.structure and active:
			label = R.NAMES[b.kind]
		if label!="":
			var length := bold.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x+15
			_panel(Rect2(p.x-length*.5,bar.y-26,length,23),INK,Color.TRANSPARENT,4)
			_label(label,Vector2(p.x,bar.y-9),14,color if cmd else PAPER,true,1)
	if strategic:
		_army_dots.visible_instance_count = dot_count
		if not has_mark:
			_remember_map(camera)

func _field_overlay(viewport: Rect2) -> void:
	if ping>0 and view.visible(marker) and viewport.has_point(view.screen(marker)):
		_reticle(view.screen(marker),9+ping*21.,RED if enemy_ping else CYAN)
	if marquee.has_area():
		draw_rect(marquee,Color(CYAN,.13))
		draw_rect(marquee,CYAN,false,1.7)
	if state.sides[0].rate<.99:
		_panel(Rect2(size.x*.5-211,95,422,32),INK)
		_label("Thiếu điện   •   Hiệu suất %d%%   •   Xây máy phát [W]" % roundi(state.sides[0].rate*100),Vector2(size.x*.5,117),16,RED,true,1)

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

func station_selection() -> Array:
	var ids := []
	for id in (group if not group.is_empty() else [inspected]):
		var tower: State.Body = state.bodies.get(id)
		if tower and tower.kind==R.REPAIR and tower.team==0 and tower.complete() and not tower.demolishing:
			ids.append(id)
	return ids

func _hint() -> String:
	if placing>=0:
		if not preview.is_empty() and preview.error!="":
			return preview.error+"    •    Esc để hủy"
		return ("Chọn quặng trên đất hoặc ngoài biển" if placing==R.MINE else ("Chọn bờ biển hoặc hồ · Mũi tên chỉ hướng ra tàu" if placing==R.DOCK else "Nhấp vùng đất bằng phẳng"))+"    •    Chuột phải hoặc Esc để hủy"
	if status_left>0:
		return status
	if not watching and not aiming and placing<0:
		var stations := station_selection()
		if stations.size()>1:
			return "%d trạm  •  Nhấp phải để sửa, xây, nâng cấp hoặc phụ tháo dỡ  •  U nâng nhóm" % stations.size()
		if stations.size()==1:
			var tower: State.Body = state.bodies[stations[0]]
			var target: State.Body = state.bodies.get(tower.service_target)
			var job := "Tự động"
			if target:
				var task := target.service_task()
				job = "%s %s" % [task.left(1).to_upper()+task.substr(1),R.NAMES[target.kind]]
			return job+"  •  Nhấp phải vào mục tiêu trong 22 m để đổi việc"
	if not group.is_empty():
		return "U  •  Nâng các công trình đủ tiền theo thứ tự xây dựng"
	if landing_ship>=0:
		return "Chọn bãi đổ bộ gần bờ biển  •  Chuột phải hoặc Esc để hủy"
	if aiming and launcher>=0:
		var source := "Hầm %d" % (launch_slot+1) if launch_slot>=0 else "Tên lửa"
		return source+"  •  Chọn mục tiêu cách hơn %d m  •  Chuột phải hoặc Esc để hủy" % R.MISSILE_MIN
	if selected.size()==1 and state.bodies.has(selected[0]) and state.bodies[selected[0]].seats()>0:
		if state.bodies[selected[0]].kind==R.FERRY:
			return "Nhấp phải lên tàu khi đã chọn lính gần bờ  •  [U] Chọn bãi đổ bộ"
		return "Chọn lính bộ rồi nhấp phải vào xe hoặc tàu trong 16 m để lên phương tiện"
	if not watching and not aiming and placing<0 and not selected_burrowers().is_empty():
		return "Robot khoan ngầm  •  Nhấp phải vỉa quặng trống để đào (+%.1f KL/s)  •  [J] Tự đào  •  +35%% dame công trình/tăng" % R.BURROWER_RATE
	if watching:
		return "Đang xem AI đấu    •    N xem xưởng tàu    •    Chọn Tiếp quản quân xanh để ra lệnh"
	if aiming:
		if secondary_aim and state.secondary(0):
			return state.secondary(0).title+"   •   Nhấp trái xác nhận   •   Chuột phải hoặc Esc để hủy"
		if tactical_aim and selected_power():
			return selected_power().title+"   •   Nhấp trái xác nhận   •   Chuột phải hoặc Esc để hủy"
		if not aiming_classic_missile():
			return state.primary(0).title + "    •    Chọn mục tiêu    •    Chuột phải hoặc Esc để hủy"
		return "Classic  •  Chọn mục tiêu cách "+R.CLASSIC_STRIKE_TEXT+"  •  Chuột phải hoặc Esc để hủy"
	if show_units and state.bodies.has(factory) and state.bodies[factory].kind==R.SUPPORT_FACTORY:
		var shop: State.Body = state.bodies[factory]
		if shop.storage_full():
			return "Kho đầy    •    Xuất quân để tiếp tục sản xuất"
		return "[1] Drone xây dựng    •    [2] Robot khoan    •    Quân trong kho vẫn tính vào giới hạn quân số"
	if state.can_rescue(0):
		return "Hết drone    •    Chọn Dựng Xưởng hỗ trợ dưới thông tin Commander"
	if state.sides[0].workers.is_empty():
		if not state.building_ids(0,R.SUPPORT_FACTORY).is_empty():
			return "Chọn Xưởng hỗ trợ rồi nhấn [1] để tạo drone"
		if state.commander(0).titan:
			return "Hạ Titan về dạng trụ để dựng Xưởng hỗ trợ khẩn cấp"
		return "Commander đang dựng Xưởng hỗ trợ khẩn cấp"
	if state.building_ids(0,R.MINE,false).is_empty():
		return "Bước 1   /   Chọn Mỏ kim loại [Q] rồi nhấp một vỉa quặng vàng"
	if state.building_ids(0,R.POWER,false).is_empty():
		return "Bước 2   /   Chọn Máy phát điện [W] rồi đặt gần căn cứ"
	if state.building_ids(0,R.FACTORY,false).is_empty() and state.building_ids(0,R.BARRACKS,false).is_empty():
		return "Bước 3   /   Đặt Nhà máy Xe [E] hoặc Nhà máy Robot [I]"
	if state.building_ids(0,R.FACTORY).is_empty() and state.building_ids(0,R.BARRACKS).is_empty():
		return "Drone đang thi công    •    Chọn công trình để kiểm tra hoặc hủy"
	var dock: State.Body = state.bodies.get(factory)
	if show_units and dock and dock.kind==R.DOCK:
		if dock.progress>=1. and not dock.jobs.is_empty():
			return "Đang chờ luồng ra hoặc ô đậu trống · Di chuyển tàu chắn cửa xưởng"
		return "1 tuần tra    •    2 phòng không    •    3 pháo hạm    •    4 đa năng    •    5 tuần dương"
	if state.sides[0].produced==0:
		return "Nhấn 1–6 hoặc chọn Sản xuất để thêm robot vào hàng đợi"
	return "Nhấp phải để di chuyển    •    0 chọn quân chiến đấu    •    F đánh căn cứ địch    •    Tab xem hành tinh"

func _bottom() -> void:
	var side := state.sides[0]
	var o := Vector2((size.x-WIDTH)*.5,size.y-148.)
	var s := _hint()
	var w := regular.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x+38
	_panel(Rect2(size.x*.5-w*.5,o.y-54,w,32),BG)
	var shortage := s.begins_with("Thiếu ") or s.begins_with("Đủ thời gian. Cần ") or (s.begins_with("Cần ") and ("kim loại" in s or "điện" in s))
	_label(s,Vector2(size.x*.5,o.y-32),17,RED if shortage else PAPER,false,1)
	var sites := side.sites.size()
	_tiny_button("build",Rect2(o,Vector2(172,55)),"Xây dựng  "+("· "+str(sites) if sites>0 else "[B]"),not show_units)
	_tiny_button("produce",Rect2(o+Vector2(0,62),Vector2(172,55)),"Sản xuất  [T]",show_units)
	var plants := state.factories(0)
	var line := o+Vector2(183,0)
	var bar := Rect2(line,Vector2(839,117))
	var item: State.Body = state.bodies.get(inspected)
	var plant: State.Body = state.bodies.get(factory)
	if show_units and plant_ready(plant):
		item = plant
	var choices: Array = lineup() if show_units else R.BUILD
	var per := 6 if show_units else 4
	var pages := ceili(float(choices.size())/per)
	var current := clampi(offsets[int(show_units)],0,pages-1)
	offsets[int(show_units)] = current
	var width := 757./per
	_tiny_button("prevlist",Rect2(line,Vector2(33,85)),"‹",false,26)
	_tiny_button("nextlist",Rect2(line+Vector2(796,0),Vector2(36,85)),"›",false,26)
	var tip: Array[String] = []
	var tip_colors: Array[Color] = []
	# Electricity is drawn over time. A queued job replaces the current job.
	var other_drain := side.drain + side.build_drain
	if show_units and plant_ready(plant) and plant.producing_unit():
		other_drain = maxf(0.,other_drain-R.DRAIN[plant.jobs.front()])
	for i in mini(per,choices.size()-current*per):
		var kind: int = choices[current*per+i]
		var p := line+Vector2(39+i*width,0)
		var rect := Rect2(p,Vector2(width-5,85))
		var hot := rect.has_point(pointer)
		var chosen := placing==kind
		var blocked := ""
		if show_units and plant_ready(plant) and plant.kind==R.DOCK:
			blocked = state.harbor.restriction(plant,kind)
		if blocked.is_empty():
			buttons[("unit" if show_units else "site")+str(kind)] = rect
		_panel(rect,Color("16394e") if hot or chosen else BG,CYAN if hot or chosen else BORDER,7)
		var label := R.NAMES[kind] as String
		var role := ""
		var seconds: int = R.SECONDS[kind]
		if show_units and plant_ready(plant):
			seconds = plant.training_seconds(kind)
		var low_metal: bool = side.metal<R.PRICE[kind]
		var low_power: bool = R.DRAIN[kind]>0 and side.power+side.generation<other_drain+R.DRAIN[kind]
		if not _icons:
			_icons = CardIcons.new()
		var thumb := 36 if show_units else 54
		if kind>=R.SILO:
			if kind==R.BARRACKS:
				role = "8 Robot & Walker"
			elif kind==R.SUPPORT_FACTORY:
				role = R.spec(kind).role
			elif kind==R.MISSILE_PAD:
				role = "Chế tạo & phóng ICBM"
			else:
				role = R.spec(kind).role if show_units else R.ROLES[kind-15]
			draw_texture_rect(_icons.icon(kind),Rect2(p+Vector2(5,6),Vector2.ONE*thumb),false)
		elif show_units:
			role = "Xây dựng" if kind==R.DRONE else R.spec(kind).role
			if kind==R.DRONE:
				draw_circle(p+Vector2(23,23),11.,CYAN)
				for j in 3:
					draw_circle(p+Vector2(23,23)+Vector2.from_angle(j*TAU/3)*14.,4.,BLUE)
			else:
				draw_texture_rect(_icons.icon(kind),Rect2(p+Vector2(4,5),Vector2.ONE*thumb),false)
		else:
			role = ["+4,6 KL/s","+13 điện/s","Xe cơ giới","Tàu chiến"][i]
			var texture := _icons.icon(kind)
			if texture:
				draw_texture_rect(texture,Rect2(p+Vector2(5,6),Vector2.ONE*thumb),false)
			elif kind==R.DOCK:
				draw_arc(p+Vector2(30,33),17.,0,PI,20,CYAN,4.)
				draw_line(p+Vector2(30,13),p+Vector2(30,49),CYAN,4.)
				draw_circle(p+Vector2(30,13),5.,CYAN)
			else:
				_icon(kind,p+Vector2(30,33),GOLD if i==0 else CYAN)
		if show_units:
			_label("[%d]  %ds" % [i+1,seconds],p+Vector2(47,22),13,CYAN,true)
			_label("%d KL" % R.PRICE[kind],p+Vector2(47,39),13,RED if low_metal else GOLD,true)
			var center_x := (width-5)/2.
			if bold.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,13).x>width-11.:
				var cut := label.rfind(" ")
				var first := label.left(cut) if cut>0 else label
				_label(first,p+Vector2(center_x,65),11,PAPER,true,1)
				if cut>0:
					_label(label.substr(cut+1),p+Vector2(center_x,79),11,PAPER,true,1)
			else:
				_label(label,p+Vector2(center_x,70),13,PAPER,true,1)
		else:
			_label(label,p+Vector2(63,24),14,PAPER,true)
			var price := "%d KL" % R.PRICE[kind]
			_label(price,p+Vector2(63,45),13,RED if low_metal else GOLD,true)
			var price_width := bold.get_string_size(price,HORIZONTAL_ALIGNMENT_LEFT,-1,13).x
			_label("  ·  %ds" % seconds,p+Vector2(63+price_width,45),13,GOLD,true)
			_label((["Q","W","E","R"][i]+"   " if current==0 else "")+role,p+Vector2(10,75),12,CYAN,true)
		if not blocked.is_empty():
			draw_rect(rect,Color("061423bb"))
			_label("Biển quá hẹp",p+Vector2((width-5.)*.5,49),13,RED,true,1)
			if hot:
				tip = [blocked]
				tip_colors = [RED]
			continue
		if low_power:
			_label("−%d Đ/s" % R.DRAIN[kind],p+(Vector2(47,53) if show_units else Vector2(63,60)),12,RED,true)
		if hot:
			tip = [label,role,"%d KL" % R.PRICE[kind],"%d giây" % seconds,"%d điện/s" % R.DRAIN[kind],"%d HP" % R.HEALTH[kind]]
			tip_colors = [PAPER,PAPER,RED if low_metal else PAPER,PAPER,RED if low_power else PAPER,PAPER]
			if kind==R.VANGUARD:
				tip.append("Kiếm %.1f m · Chỉ đánh đất" % R.MELEE_REACH)
				tip_colors.append(CYAN)
			elif kind==R.RECON:
				tip.append("Tầm nhìn %d m" % roundi(R.RECON_VISION))
				tip_colors.append(CYAN)
			elif kind==R.BURROWER:
				tip.append("Đào +%.1f KL/s · Khoan %.1f m (+35%% công trình/tăng)" % [R.BURROWER_RATE,R.BURROWER_REACH])
				tip_colors.append(CYAN)
			elif kind in R.LAUNCHERS or kind in [R.MISSILE_PAD,R.CRUISER]:
				var blast := R.BLAST if kind in R.LAUNCHERS else State.MissilePad.ICBM_RADIUS
				tip.append("Tầm phóng > %d m · Nổ lan %d m" % [R.MISSILE_MIN,blast])
				tip_colors.append(CYAN)
	if tip.is_empty() and item and item.complete() and not item.demolishing:
		if item.kind in [R.MISSILEWORKS,R.MISSILE_PAD]:
			var is_shop := item.kind==R.MISSILEWORKS
			var power := R.factory_missile_power(item.level) if is_shop else R.MISSILE_POWER
			var seconds := R.factory_missile_seconds(item.level) if is_shop else R.missile_seconds(item.level)
			tip = ["Chế tạo C%d · %ds/quả" % [item.level,seconds],"%d KL" % R.MISSILE_METAL,"%d điện" % power]
			tip_colors = [PAPER,RED if side.metal<R.MISSILE_METAL else GOLD,RED if side.power<power else CYAN]
		if item.kind in R.LAUNCHERS or item.kind==R.MISSILE_PAD:
			var bonus := R.launcher_bonus(item.level)
			tip.append("Sát thương C%d · %d lên quân · %d lên công trình" % [item.level,R.MISSILE_DAMAGE+bonus,R.MISSILE_STRUCTURE_DAMAGE+bonus])
			tip_colors.append(PAPER)
	if not tip.is_empty():
		var rect := Rect2(line+Vector2(0,-96),Vector2(833,34))
		_panel(rect,BG,CYAN)
		var separator := "    •    "
		var font_size := 14
		while font_size>10 and bold.get_string_size(separator.join(tip),HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x>rect.size.x-18:
			font_size -= 1
			separator = "  •  "
		var total := bold.get_string_size(separator.join(tip),HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x
		var cursor := Vector2(rect.get_center().x-total*.5,line.y-73)
		var gap := bold.get_string_size(separator,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x
		for i in tip.size():
			if i>0:
				_label(separator,cursor,font_size,PAPER,true)
				cursor.x += gap
			_label(tip[i],cursor,font_size,tip_colors[i],true)
			cursor.x += bold.get_string_size(tip[i],HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x
	_label("%d/%d" % [current+1,pages],line+Vector2(815,76),11,CYAN,true,1)
	var chosen_body: State.Body = state.bodies.get(selected[0]) if selected.size()==1 else null
	var ctx: State.Body = item if item else chosen_body
	if not show_units and chosen_body and chosen_body.kind in [R.FERRY,R.CRUISER,R.SUB]:
		ctx = chosen_body
	var burrow_sel := selected_burrowers()
	if not item and not burrow_sel.is_empty() and not watching:
		var any_auto := false
		for br_body in burrow_sel:
			if br_body.burrow and br_body.burrow.auto_mine:
				any_auto = true
				break
		_tiny_button("automine",Rect2(o+Vector2(0,-99),Vector2(172,43)),"[J] Tự đào: BẬT" if any_auto else "[J] Tự đào quặng",any_auto,14)
	elif ctx and ctx.team==0 and ctx.complete() and not watching and not ctx.demolishing:
		var action := Rect2(o+Vector2(0,-99),Vector2(172,43))
		if ctx.kind==R.SUPPORT_FACTORY:
			var count := ctx.stored.size()
			_panel(Rect2(o+Vector2(0,-178),Vector2(172,30)),BG)
			_label("Kho %d / %d" % [count,R.SUPPORT_CAPACITY],o+Vector2(86,-157),15,CYAN,true,1)
			_tiny_button("store_support",Rect2(o+Vector2(0,-146),action.size),"Giữ quân: BẬT" if ctx.hold_output else "Giữ quân: TẮT",ctx.hold_output,14)
			_tiny_button("release_support",action,"Xuất 1 · "+R.NAMES[ctx.stored[0]] if count else "Kho trống",count>0,12)
		elif ctx.kind==R.SUB:
			var diving := ctx.platform.dive
			_tiny_button("dive",action,"[D] Nổi lên" if diving else "[D] Lặn",diving,15)
			if diving:
				_label("Đã bị phát hiện" if not ctx.hidden else "Đang ẩn mình",action.position+Vector2(86,-9),14,GOLD if not ctx.hidden else CYAN,true,1)
		elif ctx.kind==R.CRUISER:
			var rack := ctx.platform
			_tiny_button("radar",action,"[R] Radar ×2" if rack.radar else "[R] Bật radar",rack.radar,14)
			for slot in 4:
				var box := Rect2(o+Vector2((slot%2)*88,-195+floori(slot/2.)*48),Vector2(84,43))
				var ready: bool = rack.slots[slot] and rack.slot<0 and rack.reload_slot<0
				var caption := "[%d] %s" % [slot+1,"Phóng" if ready else ("Chờ" if rack.slots[slot] else "Trống")]
				_tiny_button("tube"+str(slot),box,caption,launcher==ctx.id and launch_slot==slot,13)
			var status := "Dự trữ %d/4" % rack.reserve
			if rack.slot>=0:
				status += " · Phóng"
			elif rack.reload_slot>=0:
				status += " · Nạp"
			elif rack.production_duration>0.:
				status += " · Còn %ds" % ceili(rack.production_duration-rack.production)
			elif rack.reserve<4 or rack.slots.has(false):
				status += " · %ds/quả" % rack.next_build_time()
				_panel(Rect2(o+Vector2(0,-245),Vector2(172,24)),BG)
				_missile_price(o+Vector2(86,-233))
			_label(status,o+Vector2(86,-204),14,CYAN,true,1)
		elif ctx.kind==R.MISSILE_PAD and ctx.pad:
			var pad := ctx.pad
			if pad.state==State.MissilePad.READY:
				var pad_aim := aiming and launcher==ctx.id
				_tiny_button("pad_launch",action,"Hủy ngắm phóng" if pad_aim else "Phóng Tên Lửa",true,15)
			elif pad.state==State.MissilePad.PRODUCING:
				_tiny_button("pad_produce",action,"Đang nạp · %d%%" % int(pad.progress*100.),true,14)
			elif pad.state==State.MissilePad.LAUNCHING:
				_tiny_button("pad_busy",action,"Đang khai hỏa...",false,14)
			elif pad.state==State.MissilePad.RELOADING:
				_tiny_button("pad_busy",action,"Đang đóng bệ...",false,14)
			elif side.ammo>0:
				_tiny_button("pad_produce",action,"Nạp từ kho",true,14)
			else:
				_button("pad_produce",action)
				_missile_price(action.get_center())
		elif ctx.kind==R.MISSILEWORKS:
			if ctx.fabricating:
				_tiny_button("fabricate",action,"Chế tạo %d%% · +1" % int(ctx.progress*100),true,14)
			elif ctx.rollout>=0.:
				_tiny_button("fabricate",action,"Đang ra lò · +1",false,14)
			else:
				_button("fabricate",action)
				_missile_price(action.get_center(),R.factory_missile_power(ctx.level))
			_tiny_button("autofab",Rect2(o+Vector2(0,-146),Vector2(172,43)),"Tự động "+("Bật" if ctx.auto_missile else "Tắt"),ctx.auto_missile,14)
		elif ctx.kind in R.LAUNCHERS:
			_tiny_button("salvo",action,"Phóng · %d/%d" % [side.ammo,side.slots] if ctx.missile<=state.time else "Hồi %ds" % ceili(ctx.missile-state.time),aiming and launcher>=0,14)
		elif ctx.seats()>0:
			var caption := "Thả quân · %d/%d" % [ctx.cargo.size(),ctx.seats()]
			if ctx.kind==R.FERRY:
				caption = "[U] Đổ bộ · %d/16" % ctx.platform.loaded_weight
			_tiny_button("unload",action,caption,landing_ship==ctx.id,14)
	var bottom := line+Vector2(0,89)
	_panel(Rect2(bottom,Vector2(833,34)),BG)
	var label := "Drone đang chờ lệnh"
	var can_cancel := false
	var can_demolish := false
	if not group.is_empty():
		var count := 0
		var total := 0
		for id in group:
			var cost := state.upgrade_cost(state.bodies.get(id))
			if cost>0:
				count += 1
				total += cost
		label = "%d công trình  ·  %d có thể nâng  ·  %d KL" % [group.size(),count,total]
		_tiny_button("upgrade",Rect2(bottom+Vector2(547,0),Vector2(285,34)),"[U]  Nâng cấp tất cả",count>0,15,side.metal<total)
	elif show_units:
		label = "Chọn xưởng đã hoàn thành"
		if plant_ready(item):
			can_demolish = not watching and R.building(item.kind)
			label = "%s C%d  ·  " % [R.NAMES[item.kind],item.level]
			if item.demolishing:
				label += "Tháo dỡ %d%%" % int(item.demolish_progress*100)
			elif item.upgrading:
				label += "Tạm dừng · nâng %d%%" % int(item.upgrade_progress*100)
			elif item.kind in [R.AIRBASE,R.CARRIER] and item.bay_phase>0:
				label += "Đang cất cánh · %d/8" % item.jobs.size()
			elif item.storage_full():
				label += "Kho đầy · %d/8 lệnh" % item.jobs.size()
			elif item.jobs.is_empty():
				label += "Hàng đợi trống"
			else:
				label += "%s %d%% · %d/8" % [R.NAMES[item.jobs[0]],int(item.progress*100),item.jobs.size()]
			can_cancel = item.demolishing or item.upgrading or not item.jobs.is_empty()
			# Máy bay đang lăn trên đường băng thì không còn gì để hủy.
			if item.kind in [R.AIRBASE,R.CARRIER] and item.bay_phase==1 and item.jobs.size()==1 and not item.upgrading:
				can_cancel = false
			var cost := state.upgrade_cost(item)
			if cost>0:
				_tiny_button("upgrade",Rect2(bottom+Vector2(345,0),Vector2(158,34)),"[U] Nâng · %d KL" % cost,side.metal>=cost,14,side.metal<cost)
			if plants.size()>1:
				_tiny_button("next",Rect2(bottom+Vector2(509,0),Vector2(96,34)),"Đổi xưởng",false,14)
	elif placing>=0:
		label = "Đang đặt "+R.NAMES[placing]
		can_cancel = true
	elif item and item.demolishing:
		var left := ceili((1.-item.demolish_progress)*state.demolish_seconds(item))
		label = "%s · tháo dỡ %d%% (%ds · +%d KL)" % [R.NAMES[item.kind],int(item.demolish_progress*100),left,roundi(state.demolish_refund(item))]
		can_cancel = true
	elif item and not item.complete():
		label = "%s  %d%%    •    %d drone    •    Chọn drone rồi nhấp phải để hỗ trợ" % [R.NAMES[item.kind],int(item.built*100),item.builders.size()]
		if item.kind==R.SUPPORT_FACTORY and side.workers.is_empty():
			label = "Xưởng hỗ trợ  %d%%    •    Commander xây khẩn cấp" % int(item.built*100)
		can_cancel = true
	elif item and item.upgrading:
		can_demolish = not watching and item.team==0 and R.building(item.kind)
		label = "%s · đang lên cấp %d · nhấp phải drone hỗ trợ" % [R.NAMES[item.kind],item.level+1]
		can_cancel = true
	elif item and item.kind in R.PLANTS:
		can_demolish = not watching and item.team==0 and R.building(item.kind)
		label = "%s  ·  Cấp %d/3  ·  giảm %d giây/đơn vị" % [R.NAMES[item.kind],item.level,R.TRAINING_REDUCTION*(item.level-1)]
		var cost := state.upgrade_cost(item)
		if cost>0:
			_tiny_button("upgrade",Rect2(bottom+Vector2(505 if can_demolish else 582,0),Vector2(220 if can_demolish else 251,34)),"[U]  Nâng cấp  ·  %d KL" % cost,side.metal>=cost,15,side.metal<cost)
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
			_tiny_button("upgrade",Rect2(bottom+Vector2(505 if can_demolish else 582,0),Vector2(220 if can_demolish else 251,34)),"[U]  Nâng cấp  ·  %d KL" % cost,side.metal>=cost,15,side.metal<cost)
		else:
			label += "    •    Tối đa"
	elif item and item.kind==R.MISSILE_PAD and item.pad:
		can_demolish = not watching and item.team==0
		var pad := item.pad
		can_cancel = pad.state==State.MissilePad.PRODUCING
		if pad.state==State.MissilePad.PRODUCING:
			draw_rect(Rect2(bottom+Vector2(4,28),Vector2(360,4)),BORDER)
			draw_rect(Rect2(bottom+Vector2(4,28),Vector2(360*pad.progress,4)),CYAN)
			var rem := ceili((1.-pad.progress)*R.missile_seconds(item.level)/maxf(.1,side.rate))
			label = "Bệ phóng C%d · Đang nạp ICBM %d%% (%ds)" % [item.level,int(pad.progress*100.),rem]
		elif pad.state==State.MissilePad.READY:
			label = "Bệ phóng C%d · Tên lửa SẴN SÀNG PHÓNG" % item.level
		elif pad.state==State.MissilePad.LAUNCHING:
			label = "Bệ phóng C%d · Đang khai hỏa ICBM!" % item.level
		elif pad.state==State.MissilePad.RELOADING:
			label = "Bệ phóng C%d · Thu cẩu & đóng bệ phóng..." % item.level
		else:
			label = "Bệ phóng C%d · Nạp từ kho hoặc chế tạo %ds" % [item.level,R.missile_seconds(item.level)]
		_tiny_button("pad_auto",Rect2(bottom+Vector2(374,0),Vector2(106,34)),"Tự nạp: BẬT" if pad.auto_produce else "Tự nạp: TẮT",pad.auto_produce,13)
		var cost := state.upgrade_cost(item)
		if cost>0:
			_tiny_button("upgrade",Rect2(bottom+Vector2(484,0),Vector2(106,34)),"[U] %d KL" % cost,side.metal>=cost,13,side.metal<cost)
	elif item and R.building(item.kind):
		can_demolish = not watching
		can_cancel = item.fabricating or item.orders>0
		label = "%s  ·  C%d/3  ·  %s" % [R.NAMES[item.kind],item.level,R.ROLES[item.kind-15]]
		if item.kind in [R.BATTERY,R.DEPOT]:
			label = "%s  ·  C%d/3  ·  +%d sức chứa" % [R.NAMES[item.kind],item.level,[100,150,225][item.level-1]]
		if item.kind==R.REPAIR:
			label = "C%d · %d HP · +%d/nhịp · ×%.2f · 22 m" % [item.level,item.maximum,item.pulse_hp(),item.service_speed()]
		if item.kind==R.MISSILEWORKS:
			label = "Xưởng TL C%d · Kho %d/%d · Chờ %d · %ds/quả" % [item.level,side.ammo,side.slots,item.orders,R.factory_missile_seconds(item.level)]
		var cost := state.upgrade_cost(item)
		if cost>0:
			_tiny_button("upgrade",Rect2(bottom+Vector2(390,0),Vector2(194,34)),"[U] Nâng · %d KL" % cost,side.metal>=cost,14,side.metal<cost)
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
	return item!=null and item.kind in R.PLANTS and item.complete()

func _reference() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color("061321aa"))
	var o := (size-Vector2(900,630))*.5
	_panel(Rect2(o,Vector2(900,630)),BG,BORDER,18.)
	_label("Hướng dẫn chiến dịch",o+Vector2(38,59),29,PAPER,true)
	var skill := state.primary(0) if state else _commander_display(variant).skill()
	var rows := [
		["Chiến thắng","Hạ Commander hoặc Titan đối phương. Cả hai dạng dùng chung một mạng."],
		["Q / W / E / R","Xây mỏ, điện, nhà máy, xưởng tàu. Chọn công trình và nhấn U để nâng cấp."],
		["Drone  [D]","D chọn đội xây dựng. 0 chọn lính chiến. Bỏ chọn để tự phân công drone."],
		["Hải quân","Tàu ngầm [D] lặn/nổi. Tuần dương [R] bật radar, [1–4] phóng tên lửa."],
		["Đổ bộ","Chọn quân gần bờ, nhấp phải vào tàu. Chọn tàu, nhấn [U] rồi chọn bãi."],
		["Hỗ trợ","Chọn drone rồi nhấp phải để xây, nâng cấp hoặc sửa đơn vị mất máu."],
		["Sản xuất  [T]","Cuộn trên thẻ hoặc bấm mũi tên. Alt + kéo chọn công trình, U nâng cấp."],
		["Commander  [C]","Cấp 2–5 hồi %s HP tối đa mỗi giây. Cấp 4 tăng 50%% tầm." % ("0,5% / 0,6% / 0,8% / 1,1%" if watching else "0,2% / 0,3% / 0,5% / 0,8%")],
		["Kỹ năng riêng",R.TITANS[variant]+" · "+skill.title+" · Cấp %d" % skill.level],
		["Titan cấp 5","Hồi %s HP tối đa mỗi giây. Hạ trụ trên đất bằng. Đổi dạng sau 30 giây." % ("0,8%" if watching else "0,5%")],
		["Chọn quân","Nhấp trái hoặc kéo khung. Shift để thêm bớt. 0 chọn quân chiến đấu."],
		["Điều quân","Nhấp phải hoặc chạm để đi. Nhấp địch để bắn. F tiến đánh Commander. S dừng."],
		["Góc nhìn","Kéo hai ngón ngang để xoay, dọc để nghiêng. Chụm hoặc tách để thu phóng." if OS.has_feature("mobile") else "Kéo giữa ngang để xoay, dọc để nghiêng. Kéo phải để đi quanh. Home về căn cứ."],
		["Home / End","Xem Commander ta hoặc địch. Space tìm quân. P tạm dừng. M bật tắt âm thanh."]]
	for i in rows.size():
		var pos := o+Vector2(38,100+i*33)
		_label(rows[i][0],pos,16,CYAN,true)
		_label(rows[i][1],pos+Vector2(173,0),16,PAPER)
	_tiny_button("back",Rect2(o+Vector2(38,552),Vector2(824,49)),"Quay lại",true,18)
	buttons["outside"] = Rect2(Vector2.ZERO,size)
