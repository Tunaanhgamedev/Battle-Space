extends MeshInstance3D
## Vòng tầm bắn của các đơn vị đang chọn. Vàng: bắn mặt đất/biển. Xanh: bắn máy bay.
const Sphere = preload("res://scripts/simulation.gd")
const Rules = preload("res://battle/rules.gd")
const STEPS := 64
const MAX_UNITS := 20   # giới hạn số đơn vị được vẽ để không giật
const LIFT := 1.2
const COLORS := {"repair": Color("44ffcb"), "shield": Color("80baff"), "min": Color("fb6255"), "ground": Color(1.0, 0.85, 0.2), "air": Color(0.35, 0.7, 1.0)}

var _key := 0
var _paints := {}

func _init() -> void:
	mesh = ImmediateMesh.new()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for channel in COLORS:
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = COLORS[channel]
		_paints[channel] = m

func reset() -> void:
	(mesh as ImmediateMesh).clear_surfaces()
	_key = 0

func refresh(state, selected: Array, inspected: int = -1, group: Array = []) -> void:
	var rings := []
	var count := 0
	var ids := ([inspected] if inspected>=0 else []) + group + selected
	for id in ids:
		var b = state.bodies.get(id)
		if not b or b.team != 0 or b.demolishing:
			continue
		match b.kind:
			Rules.REPAIR: rings.append([b.up,Rules.SERVICE_RANGE,"repair"])
			Rules.SHIELD: rings.append([b.up,Rules.SHIELD_RANGE,"shield"])
			Rules.SILO:
				rings.append([b.up,Rules.STRIKE_MIN,"min"])
				rings.append([b.up,Rules.STRIKE_RANGE,"ground"])
			_:
				if b.guns.is_empty():
					continue
		for channel in b.guns:
			rings.append([b.up, float(b.guns[channel][0]), channel])
		count += 1
		if count >= MAX_UNITS:
			break
	var key := hash(rings)
	if key == _key:
		return
	_key = key
	var im: ImmediateMesh = mesh
	im.clear_surfaces()
	for ring in rings:
		var up: Vector3 = ring[0]
		var start := Sphere.tangent(up, Vector3.RIGHT)
		im.surface_begin(Mesh.PRIMITIVE_LINE_STRIP, _paints[ring[2]])
		var segments := 512 if ring[1]>500 else STEPS
		for i in segments + 1:
			var dir := start.rotated(up, TAU * i / segments)
			im.surface_add_vertex(state.terrain.surface(Sphere.point_on_sphere(up, dir * ring[1]), LIFT))
		im.surface_end()
