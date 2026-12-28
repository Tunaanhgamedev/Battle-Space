extends "res://battle/presentation.gd"
## Gắn Recon Walker và Nhà máy tên lửa lên lớp hiển thị có sẵn.
const Walker = preload("res://battle/walker_art.gd")
const Factory = preload("res://battle/missile_factory_art.gd")
const Hangar = preload("res://battle/air_factory_art.gd")
const RISE_SECONDS := 1.2   # từ độ cao TakeoffExit về độ cao bay
var hangars := {}
var rising := {}
var walkers := {}
var factories := {}

# Walker được quản lý riêng (không nằm trong models) vì cách xoay thân và hoạt ảnh khác.
func create(id: int,lod:=1) -> void:
	var b: State.Body = state.bodies[id]
	# Bộ điều khiển Mecha đã quản lý đầy đủ 4 nòng của mẫu mới.
	if b.kind==R.RECON_WALKER and not b.mech:
		walkers[id] = Walker.new(world,effects,state,id,b,ring,lod)
		return
	super.create(id,lod)
	if b.kind==R.MISSILEWORKS and Factory.available():
		var model: Dictionary = models[id]
		factories[id] = Factory.new(model.get("pivot",model.node),b,state)
	elif b.kind==R.AIRBASE and Hangar.available():
		var model: Dictionary = models[id]
		hangars[id] = Hangar.new(model.get("pivot",model.node),b,lod)

func remove(id: int) -> void:
	if walkers.has(id):
		walkers[id].free_nodes()
		walkers.erase(id)
		return
	factories.erase(id) # các node con bị giải phóng cùng model
	hangars.erase(id)
	super.remove(id)

func _shot(id: int,channel: String,target: int,seconds: float) -> void:
	if not walkers.has(id):
		super._shot(id,channel,target,seconds)
		return
	var b: State.Body = state.bodies[id]
	var victim: State.Body = state.bodies.get(target)
	if not victim or view.distance>260. or not view.visible(b.center()):
		return
	walkers[id].shoot(channel,victim,seconds)
	audio.cue("air" if channel.begins_with("missile") else "ground")

func update(dt: float,selected: Array,inspected: int,speed: float,ahead:=0.) -> void:
	for launch in state.takeoffs:
		if models.has(launch[0]):
			models[launch[0]].taking_off = true
	super.update(dt,selected,inspected,speed,ahead)
	var swaps := 0
	for id in walkers:
		var walker = walkers[id]
		var b: State.Body = state.bodies[id]
		var shown: bool = view.distance<420. and b.riding<0 and view.visible(b.center()+b.up*2.)
		if shown and swaps<3:
			var wanted: int = 2 if view.distance>145. else (1 if view.distance<105. else walker.lod)
			if wanted!=walker.lod:
				walker.set_lod(wanted,b)
				swaps += 1
		walker.update(dt,b,shown,selected.has(id) or id==inspected)
	for id in hangars:
		var hangar = hangars[id]
		hangar.update(state.bodies[id],hangar.root.is_visible_in_tree(),state.time,speed)
	_takeoff(dt)
	for id in factories:
		var factory = factories[id]
		var shown: bool = factory.root.is_visible_in_tree()
		factory.update(dt,state.bodies[id],shown,speed)

# Đơn vị vừa cất cánh bắt đầu đúng độ cao TakeoffExit rồi về độ cao bay.
# Chỉ cộng thêm độ lệch lên vị trí mà lớp hiển thị gốc đã đặt.
func _takeoff(dt: float) -> void:
	for launch in state.takeoffs:
		rising[launch[0]] = {"height":launch[1],"age":0.,"base":0.,"written":-1.}
	state.takeoffs.clear()
	for id in rising.keys():
		if not state.bodies.has(id) or not models.has(id):
			rising.erase(id)
			continue
		var unit: State.Body = state.bodies[id]
		var entry: Dictionary = rising[id]
		entry.age += dt
		var left := clampf(1.-entry.age/RISE_SECONDS,0.,1.)
		var node: Node3D = models[id].node
		var now := node.position.length()
		if absf(now-entry.written)>.002:
			entry.base = now
		entry.written = entry.base+(entry.height-R.HEIGHT[unit.kind])*left
		node.position = node.position.normalized()*entry.written
		if left<=0.:
			models[id].erase("taking_off")
			rising.erase(id)
