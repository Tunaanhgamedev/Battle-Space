extends Control
const Sim = preload("res://scripts/simulation.gd")
const Data = preload("res://scripts/roster.gd")
const Orbit = preload("res://scripts/orbit.gd")
const CYAN := Color("50efdd")
const PAPER := Color("f0f8ff")
const SUB := Color("a9bed2")
const INK := Color("081626f5")
const RED := Color("ff664e")
const BORDER := Color("3a556c")
const WIDTH := 1368.0
var sim: Sim
var view: Orbit
var selected: Array = []
var buttons := {}
var cards: Array[Texture2D] = []
var regular := SystemFont.new()
var bold := SystemFont.new()
var pointer := Vector2(-1,-1)
var marquee := Rect2()
var help := false
var sound := true
var status := ""
var status_left := 0.0
var marker := Vector3.ZERO
var ping := 0.0
var enemy_ping := false
var hovered := ""
var initial_tip := true

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	regular.font_names = PackedStringArray(["Segoe UI","Roboto","Noto Sans","Arial"])
	bold.font_names = regular.font_names
	bold.font_weight = 700
	cards.resize(Data.UNITS.size())

func _card(i: int) -> Texture2D:
	if not cards[i]:
		cards[i] = load("res://assets/portraits/%s.png" % Data.UNITS[i].id)
	return cards[i]

func notify(text: String,seconds:=2.0) -> void:
	status = text
	status_left = seconds
	initial_tip = false

func designate(p: Vector3,enemy: bool) -> void:
	marker = p
	ping = .85
	enemy_ping = enemy

func _process(delta: float) -> void:
	status_left -= delta
	ping -= delta
	queue_redraw()

func action_at(p: Vector2) -> String:
	for id in buttons:
		if buttons[id].has_point(p):
			return id
	return "dismiss" if help else ""

func _label(text: String,at: Vector2,px: int,col: Color,heavy:=false,align:=0) -> void:
	var font := bold if heavy else regular
	var width := font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
	draw_string(font,(at-Vector2(width*.5*align,0)).round(),text,HORIZONTAL_ALIGNMENT_LEFT,-1,px,col)

func _panel(r: Rect2,bg: Color,border: Color=Color.TRANSPARENT,bevel:=8.) -> void:
	var a := r.position
	var b := r.end
	var pts := PackedVector2Array([a+Vector2(bevel,0), Vector2(b.x,a.y), b-Vector2(0,bevel),
		b-Vector2(bevel,0),Vector2(a.x,b.y),a+Vector2(0,bevel)])
	draw_colored_polygon(pts,bg)
	if border.a>.01:
		pts.append(pts[0])
		draw_polyline(pts,border,1.3,true)

func _button(id: String,r: Rect2,accent:=false) -> void:
	buttons[id] = r
	var over := r.has_point(pointer)
	var fill := Color("143449") if over else INK
	_panel(r, (CYAN.lightened(.20) if over else CYAN) if accent else fill, CYAN if over else BORDER)

func _reticle(p: Vector2,r: float,c: Color) -> void:
	draw_arc(p,r,0,TAU,32,c,2,true)
	draw_circle(p,2.5,c)
	for d in [Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT,Vector2.UP]:
		draw_line(p+d*(r-2),p+d*(r+4),c,2,true)

func _world() -> void:
	if ping>0 and view.visible(marker):
		var p := view.screen(marker)
		var col := RED if enemy_ping else CYAN
		draw_arc(p,9+29*ping,0,TAU,44,Color(col,ping),2.8,true)
		_reticle(p,8,col)
	for j in sim.targets.size():
		var t := sim.targets[j]
		if not view.visible(t.center()) or t.hp<=0:
			continue
		var p := view.screen(t.center())
		var locked := false
		for i in selected:
			if sim.units[i].locks.values().has(j):
				locked = true
		var radius := maxf(13.,view.pixels(1.56,t.center()))
		if view.distance>76.:
			draw_colored_polygon(PackedVector2Array([p+Vector2(0,-8),p+Vector2(8,0),p+Vector2(0,8),p+Vector2(-8,0)]),RED)
		else:
			var a := p - Vector2(0,radius+12)
			draw_rect(Rect2(a.x-24,a.y-3,48,7),INK)
			draw_rect(Rect2(a.x-23,a.y-2,46*t.hp/160.,5),RED)
			if t.kind=="air":
				for s in [-1,1]:
					draw_line(a+Vector2(s*10,-7),a+Vector2(0,-13),RED,3,true)
			if locked:
				for k in 4:
					draw_arc(p,radius+1,k*PI*.5+.4,k*PI*.5+1.18,9,RED,3,true)
	for i in sim.units.size():
		var u := sim.units[i]
		var spec: Dictionary = Data.UNITS[i]
		var center: Vector3 = u.up * (Sim.R+spec.alt+spec.height)
		if view.visible(center):
			var pos := view.screen(center)
			var active := selected.has(i)
			if view.distance>66:
				draw_circle(pos,10.0,INK)
				draw_circle(pos,10.0,CYAN if active else Color("6cb4ff"),false,1.6,true)
				_label(str(i+1),pos+Vector2(0,5),14,PAPER,true,1)
			elif active:
				var cap := pos-Vector2(0,view.pixels(spec.height+.76,center)+5)
				draw_colored_polygon(PackedVector2Array([cap-Vector2(7,5),cap+Vector2(0,2),cap+Vector2(7,-5)]),CYAN)
		if selected.has(i) and u.manual:
			for k in 15:
				var v := u.up.slerp(u.goal,float(k+1)/15.)*(Sim.R+.12)
				if view.visible(v):
					draw_circle(view.screen(v),1.9,Color(CYAN,.84))
			if view.visible(u.goal*Sim.R):
				draw_arc(view.screen(u.goal*Sim.R),7,0,TAU,20,CYAN,2,true)
	if marquee.has_area():
		draw_rect(marquee,Color(CYAN,.14))
		draw_rect(marquee,CYAN,false,1.5)

func _draw() -> void:
	if not sim:
		return
	buttons.clear()
	_world()
	var x := size.x
	var y := size.y
	for i in 40:
		var t := 1.0-i/40.
		draw_rect(Rect2(0,i*2.8,x,2.84),Color(.009,.026,.058,t*t*.74))
		draw_rect(Rect2(0,y-(i+1)*5,x,5.04),Color(.009,.026,.058,t*t*.91))
	for j in 2:
		var mark := Vector2(48,23+16*j)
		draw_polyline(PackedVector2Array([mark+Vector2(-22,11),mark,mark+Vector2(22,11)]),CYAN if j else Color("5199ff"),9,true)
	_label("BATTLE SPACE",Vector2(87,43),27,PAPER,true)
	_label("BÃI TẬP   /   01",Vector2(88,64),14,CYAN,true)
	_button("duel",Rect2(298,22,145,46))
	_label("Cốt truyện",Vector2(370,51),17,CYAN,true,1)
	_reticle(Vector2(x-355,46),11,RED)
	_label("BIA ĐÃ HẠ",Vector2(x-330,51),15,SUB,true)
	_label("%02d" % sim.score,Vector2(x-232,54),25,PAPER,true)
	for j in 3:
		var id: String = ["sound","reset","help"][j]
		var r := Rect2(x-185+55*j,22,46,46)
		_button(id,r)
		var c := r.get_center()
		if j==0:
			draw_colored_polygon(PackedVector2Array([c+Vector2(-12,-4),c+Vector2(-7,-4),c+Vector2(0,-10),c+Vector2(0,10),c+Vector2(-7,4),c+Vector2(-12,4)]),PAPER)
			if sound:
				for rad in [6.,11.]:
					draw_arc(c,rad,-.83,.83,12,PAPER,2,true)
			else:
				draw_line(c+Vector2(3,-5),c+Vector2(12,5),RED,2,true)
				draw_line(c+Vector2(3,5),c+Vector2(12,-5),RED,2,true)
		elif j==1:
			draw_arc(c,10,-1.45,3.9,28,PAPER,2,true)
			draw_polyline(PackedVector2Array([c+Vector2(-10,-13),c+Vector2(-9,-5),c+Vector2(-2,-6)]),PAPER,2,true)
		else:
			_label("?",c+Vector2(0,8),24,PAPER,true,1)
	var start := (x-WIDTH)*.5
	var bottom := y-20
	var hint := "Chuột trái chọn   •   Chuột phải di chuyển hoặc bắn   •   Kéo chuột giữa để xoay   •   Cuộn để thu phóng"
	if DisplayServer.is_touchscreen_available():
		hint = "Chạm để chọn, di chuyển hoặc bắn    •    Kéo để xoay    •    Chụm hai ngón để thu phóng"
	if status_left>0:
		hint = status
	elif not initial_tip:
		hint = "Chọn %d/5    •    Kéo khung để chọn nhóm    •    F  Bắn thử    •    Space  Tìm quân    •    H  Trợ giúp" % selected.size()
	var hint_y := bottom-135
	var w := regular.get_string_size(hint,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x+44
	_panel(Rect2((x-w)*.5,hint_y-22,w,33),Color("071424d8"),Color.TRANSPARENT,6)
	_label(hint,Vector2(x*.5,hint_y+1),17,CYAN if status_left>0 else PAPER,false,1)
	_button("all",Rect2(start,bottom-109,141,51))
	_label("Tất cả  [0]",Vector2(start+70,bottom-77),17,CYAN if selected.size()==5 else PAPER,true,1)
	_button("focus",Rect2(start,bottom-50,141,50))
	_label("Tìm quân",Vector2(start+70,bottom-19),17,PAPER,true,1)
	for i in 5:
		var left := start+151+190*i
		var spec: Dictionary = Data.UNITS[i]
		var rect := Rect2(left,bottom-109,181,109)
		buttons[str(i)] = rect
		var active := selected.has(i)
		var over := rect.has_point(pointer)
		_panel(rect,Color("134358fa") if active else (Color("153249fa") if over else INK),CYAN if active or over else BORDER)
		if active:
			draw_rect(Rect2(left+9,bottom-110,172,3),CYAN)
		draw_texture_rect(_card(i),Rect2(left+4,bottom-93,64,64),false)
		_label(str(i+1),Vector2(left+13,bottom-85),14,CYAN,true)
		_label(spec.id.capitalize(),Vector2(left+70,bottom-66),16,PAPER,true)
		_label(spec.role,Vector2(left+70,bottom-43),14,SUB)
		var u := sim.units[i]
		var info := "Đang đi" if u.moving else ("Khai hỏa" if not u.locks.is_empty() else "Sẵn sàng")
		draw_circle(Vector2(left+17,bottom-15),3.6,CYAN if u.locks.is_empty() else RED)
		_label(info,Vector2(left+29,bottom-10),14,SUB)
		var ready := 1.0
		for key in spec.weapons:
			ready = minf(ready,1.-u.cooldown.get(key,0.)/spec.weapons[key][1])
		draw_rect(Rect2(left+105,bottom-17,60,4),BORDER)
		draw_rect(Rect2(left+105,bottom-17,60*ready,4),CYAN)
	var commands := start+1101
	_button("fire",Rect2(commands,bottom-109,267,59),true)
	_reticle(Vector2(commands+43,bottom-79),12,INK)
	_label("BẮN THỬ",Vector2(commands+76,bottom-71),23,INK,true)
	_label("[F]",Vector2(commands+213,bottom-73),17,INK,true)
	_button("stop",Rect2(commands,bottom-42,129,42))
	_label("Dừng  [S]",Vector2(commands+64,bottom-15),16,PAPER,true,1)
	_button("planet",Rect2(commands+137,bottom-42,130,42))
	_label("Hành tinh",Vector2(commands+202,bottom-15),16,PAPER,true,1)
	if help:
		_help()
	hovered = action_at(pointer)
	if hovered in ["sound","reset","help"] and not help:
		var tip: String = {"sound":"Âm thanh  [M]","reset":"Đặt lại  [R]","help":"Điều khiển  [H]"}[hovered]
		var pos := Vector2(clampf(buttons[hovered].get_center().x,90,x-90),99)
		_panel(Rect2(pos.x-77,pos.y-21,154,32),INK)
		_label(tip,pos,15,PAPER,false,1)

func _help() -> void:
	buttons.clear()
	draw_rect(Rect2(Vector2.ZERO,size),Color("020b16bb"))
	var at := (size-Vector2(778,552))*.5
	_panel(Rect2(at,Vector2(778,552)),INK,BORDER,20.)
	_label("Điều khiển sân tập",at+Vector2(38,59),30,PAPER,true)
	_label("BATTLE SPACE",at+Vector2(734,56),15,CYAN,true,2)
	var rows := [
		["Chọn quân","Nhấp trái, kéo khung hoặc nhấn 1–5. Giữ Shift để chọn thêm."],
		["Cả đội","Nhấn 0. Nhấn Esc để bỏ chọn."],
		["Di chuyển","Nhấp phải lên mặt cầu. Trên màn hình cảm ứng, chạm đất."],
		["Tấn công","Nhấp bia đỏ. Robot tự áp sát nếu mục tiêu ngoài tầm."],
		["Bắn thử   F","Mỗi súng chọn bia gần nhất. Bia hồi lại sau 4 giây."],
		["Dừng   S","Hủy lệnh di chuyển và ngừng bắn."],
		["Camera","Kéo giữa ngang để xoay, dọc để nghiêng. Kéo phải để đi quanh."],
		["Thu phóng","Cuộn chuột hoặc chụm hai ngón. Tab xem toàn hành tinh."],
		["Tìm quân","Space đưa camera về nhóm đã chọn. Home về bãi tập."],
		["Đặt lại   R","Khôi phục vị trí ban đầu, bia và điểm số. M bật hoặc tắt tiếng."]]
	for i in rows.size():
		var p := at+Vector2(38,107+37*i)
		_label(rows[i][0],p,16,CYAN,true)
		_label(rows[i][1],p+Vector2(158,0),16,PAPER)
	_button("dismiss",Rect2(at+Vector2(38,484),Vector2(702,45)),true)
	_label("Đóng hướng dẫn",at+Vector2(389,514),18,INK,true,1)
