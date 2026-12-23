extends Node3D
## Đồng hồ đếm ngược nổi trên các công trình phe mình đang nâng cấp.
const State = preload("res://battle/state.gd")

var _labels := {}

func reset() -> void:
	for label in _labels.values():
		label.queue_free()
	_labels.clear()

func refresh(state) -> void:
	var alive := {}
	for id in state.sides[0].buildings:
		var b = state.bodies[id]
		if not b.upgrading:
			continue
		alive[id] = true
		if not _labels.has(id):
			_labels[id] = _make()
		var total: float = State.UPGRADE_SECONDS[b.kind][b.level - 1]
		var left := ceili((1.0 - b.upgrade_progress) * total)
		var label: Label3D = _labels[id]
		@warning_ignore("integer_division")
		label.text = "Cấp %d  %d:%02d  (x%.1f)" % [b.level + 1, left / 60, left % 60, b.upgrade_speed]
		label.position = state.terrain.surface(b.up, 9.0)
	for id in _labels.keys():
		if not alive.has(id):
			_labels[id].queue_free()
			_labels.erase(id)

func _make() -> Label3D:
	var label := Label3D.new()
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.fixed_size = true
	label.pixel_size = 0.0009
	label.font_size = 32
	label.outline_size = 10
	label.modulate = Color(0.55, 1.0, 0.65)
	add_child(label)
	return label
