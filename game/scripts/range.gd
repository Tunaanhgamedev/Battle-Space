extends "res://scripts/controls.gd"
const Actors = preload("res://scripts/actors.gd")
var sim: Sim
var actors: Actors

func _ready() -> void:
	selected = [0,1,2,3,4]
	Planet.new().build($Planet)
	view = Orbit.new($TacticalCamera)
	sim = Sim.new()
	audio = Sound.new(self)
	actors = Actors.new(sim,$Units,$Effects,audio)
	hud = Overlay.new()
	hud.view = view
	hud.sim = sim
	hud.selected = selected
	$HUD.add_child(hud)
	actors.update(0,selected)

func _physics_process(dt: float) -> void:
	if not hud.help:
		sim.tick(dt)

func _process(dt: float) -> void:
	if hud.help:
		return
	var arrows := Input.get_vector("ui_left","ui_right","ui_up","ui_down")
	if not arrows.is_zero_approx():
		view.pan(arrows*dt*view.distance*.77)
	view.update(dt)
	actors.update(dt,selected)

func _select(ids: Array, append:=false) -> void:
	if not append:
		selected.clear()
	for i in ids:
		if append and selected.has(i):
			selected.erase(i)
		else:
			selected.append(i)
	if not ids.is_empty():
		audio.cue("select")

func _center() -> void:
	var sum := Vector3.ZERO
	var indices := selected if not selected.is_empty() else range(sim.units.size())
	for i in indices:
		sum += sim.units[i].up
	if sum.length_squared() < .001:
		sum = sim.units[indices[0]].up
	var center := sum.normalized()
	var spread := 0.0
	for i in indices:
		spread = maxf(spread,center.angle_to(sim.units[i].up))
	view.focus(center,indices.size()>1)
	view.desired = maxf(view.desired,minf(Orbit.FAR,spread*140.))
	audio.cue("select")

func _issue_attack(target: int = -1) -> void:
	if selected.is_empty():
		hud.notify("Chọn robot hoặc nhấn 0 để chọn cả đội.")
		return
	var count := sim.attack(selected,target)
	if count==0:
		audio.cue("deny")
		if target<0:
			hud.notify("Đang chờ bia phù hợp xuất hiện lại.")
		elif sim.targets[target].kind=="air":
			hud.notify("Bia bay • Chọn Skyguard [2] hoặc Gemini [4].")
		else:
			hud.notify("Skyguard chỉ bắn trên không. Chọn 1, 3, 4 hoặc 5 để bắn bia mặt đất.")
		return
	audio.cue("order")
	if target>=0:
		hud.designate(sim.targets[target].center(),true)
	hud.notify("Đã giao mục tiêu cho %d robot    •    S để ngừng bắn" % count)

func _action(id: String,shift:=false,double:=false) -> void:
	if id.is_valid_int():
		var i := int(id)
		if double and not shift:
			_select([i])
			_center()
		else:
			_select([i],shift)
			var spec: Dictionary = Data.UNITS[i]
			hud.notify("%s    •    %s    •    F để bắn bia phù hợp gần nhất" % [spec.id.capitalize(),spec.role])
		return
	match id:
		"duel": get_tree().change_scene_to_file("res://battle/duel.tscn")
		"all": _select(range(5))
		"focus": _center()
		"fire": _issue_attack()
		"stop":
			sim.halt(selected)
			hud.notify("Đã hủy lệnh của nhóm đã chọn.")
			audio.cue("order")
		"planet":
			if view.desired>90.0:
				_center()
			else:
				view.desired = Orbit.FAR
		"home": view.home()
		"reset":
			sim = Sim.new()
			actors.sim = sim
			sim.shot.connect(actors._shot)
			sim.impact.connect(actors._impact)
			hud.sim = sim
			hud.ping = 0
			for item in $Effects.get_children():
				item.queue_free()
			actors.traces.clear()
			actors.sparks.clear()
			_select(range(5))
			view.home()
			hud.notify("Đã khôi phục bãi tập.")
		"sound":
			audio.enabled = not audio.enabled
			hud.sound = audio.enabled
			audio.cue("select")
		"help","dismiss":
			hud.help = not hud.help
			audio.cue("select")

func _key(event: InputEventKey) -> void:
	var key: int = event.keycode
	if hud.help:
		if key in [KEY_ESCAPE,KEY_H,KEY_F1]:
			_action("dismiss")
		return
	if key>=KEY_1 and key<=KEY_5:
		_action(str(key-KEY_1),event.shift_pressed)
	elif key==KEY_ESCAPE:
		_select([])
		hud.notify("Đã bỏ chọn    •    Nhấn 0 để chọn tất cả")
	else:
		var shortcuts := {KEY_F:"fire",KEY_SPACE:"focus",KEY_0:"all",KEY_S:"stop",KEY_TAB:"planet",
			KEY_HOME:"home",KEY_R:"reset",KEY_M:"sound",KEY_H:"help",KEY_F1:"help"}
		if shortcuts.has(key):
			_action(shortcuts[key])
	return

func _release(p: Vector2,shift: bool,double: bool,touch: bool) -> void:
	var b := button
	button = 0
	if not pressed.is_empty():
		if hud.action_at(p)==pressed and b==MOUSE_BUTTON_LEFT:
			_action(pressed,shift,double)
		return
	if dragged:
		if hud.marquee.has_area():
			var ids := []
			for i in sim.units.size():
				var pos := _center_of(i)
				if view.visible(pos) and hud.marquee.has_point(view.screen(pos)):
					ids.append(i)
			_select(ids,shift)
		hud.marquee = Rect2()
		return
	if hud.help or b==MOUSE_BUTTON_MIDDLE:
		return
	var near_unit := _pick(p,false)
	var target := _pick(p,true)
	if near_unit>=0 and b==MOUSE_BUTTON_LEFT:
		_action(str(near_unit),shift,double)
	elif target>=0:
		_issue_attack(target)
	elif b==MOUSE_BUTTON_RIGHT or touch:
		var point := view.pick(p)
		if not point.is_zero_approx() and not selected.is_empty():
			sim.move(selected,point,view.axes.x)
			hud.designate(point*Sim.R,false)
			hud.notify("Đang di chuyển    •    Space để tìm quân    •    S để dừng")
			audio.cue("order")
		elif selected.is_empty():
			hud.notify("Chọn ít nhất một robot trước khi ra lệnh.")
	elif not shift:
		_select([])

func _center_of(i: int) -> Vector3:
	var spec: Dictionary = Data.UNITS[i]
	return sim.units[i].up*(Sim.R+spec.alt+spec.height)

func _pick(p: Vector2,enemy: bool) -> int:
	var best := -1
	var distance := INF
	for i in (sim.targets.size() if enemy else sim.units.size()):
		if enemy and sim.targets[i].hp<=0:
			continue
		var pos := sim.targets[i].center() if enemy else _center_of(i)
		if not view.visible(pos):
			continue
		var d := view.screen(pos).distance_to(p)
		var r := view.pixels(1.85 if enemy else Data.UNITS[i].width+.31,pos)
		if d < maxf(19,r) and d<distance:
			best = i
			distance = d
	return best
