extends Node3D
const Data = preload("res://scripts/roster.gd")
const Sim = preload("res://scripts/simulation.gd")
const Planet = preload("res://scripts/planet.gd")
const Orbit = preload("res://scripts/orbit.gd")
const Sound = preload("res://scripts/sound.gd")
const Overlay = preload("res://scripts/interface.gd")

var view: Orbit
var hud: Overlay
var audio: Sound
var selected: Array = []
var down := Vector2.ZERO
var button := 0
var pressed := ""
var dragged := false
var fingers := {}
var multi := false

func _exit_tree() -> void:
	if audio:
		audio.stop_all()

func _key(_event: InputEventKey) -> void:
	pass

func _release(_p: Vector2,_shift: bool,_double: bool,_touch_input: bool) -> void:
	pass

func _preview_orbit() -> bool:
	return false

func _input(event: InputEvent) -> void:
	if not hud:
		return
	if event is InputEventMouse and event.device==InputEvent.DEVICE_ID_EMULATION:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		_key(event)
		return
	if event is InputEventScreenTouch or event is InputEventScreenDrag:
		_touch(event)
		return
	if event is InputEventMouseMotion:
		hud.pointer = event.position
		if button!=0:
			_drag(event.position,event.relative,false)
	if event is InputEventMouseButton:
		hud.pointer = event.position
		var b: int = event.button_index
		if b==MOUSE_BUTTON_WHEEL_UP or b==MOUSE_BUTTON_WHEEL_DOWN:
			if event.pressed and (not hud.help or (_preview_orbit() and hud.action_at(event.position).is_empty())):
				view.zoom(.84 if b==MOUSE_BUTTON_WHEEL_UP else 1./.84)
			return
		if event.pressed:
			_begin(event.position,b)
		elif b==button:
			_release(event.position,event.shift_pressed,event.double_click,false)

func _begin(p: Vector2,kind: int) -> void:
	down = p
	dragged = false
	button = kind
	pressed = hud.action_at(p)
	if pressed=="dismiss" and hud.help and hud.buttons.has("dismiss") and not hud.buttons["dismiss"].has_point(p):
		pressed = "outside"

func _drag(p: Vector2,relative: Vector2,touch: bool) -> void:
	if not pressed.is_empty() or (hud.help and not _preview_orbit()):
		return
	dragged = dragged or p.distance_to(down) > (12. if touch else 6.)
	if not dragged:
		return
	if button==MOUSE_BUTTON_LEFT and not touch and not _preview_orbit():
		hud.marquee = Rect2(down,p-down).abs()
	elif button==MOUSE_BUTTON_MIDDLE and not touch and not _preview_orbit():
		view.turn(relative)
	else:
		view.drag(relative)

func _touch(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			fingers[event.index] = event.position
			if fingers.size()==1:
				_begin(event.position,MOUSE_BUTTON_LEFT)
			else:
				multi = true
				hud.marquee = Rect2()
		else:
			fingers.erase(event.index)
			if fingers.is_empty():
				if not multi:
					_release(event.position,false,false,true)
				multi = false
				button = 0
	elif fingers.has(event.index):
		if fingers.size()==2 and (not hud.help or _preview_orbit()):
			var other: Vector2 = fingers.values()[1 if fingers.keys()[0]==event.index else 0]
			view.zoom(maxf(1.,other.distance_to(fingers[event.index]))/maxf(1.,other.distance_to(event.position)))
		elif not multi:
			_drag(event.position,event.relative,true)
		fingers[event.index] = event.position
