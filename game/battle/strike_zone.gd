extends MeshInstance3D
## Chỉ kỹ năng tên lửa của Commander Classic có vùng cấm quanh điểm phóng.
const Sphere = preload("res://scripts/simulation.gd")
const Rules = preload("res://battle/rules.gd")
const STEPS := 72    # số đoạn quanh vòng tròn
const BANDS := 10    # số vành từ tâm ra, để đĩa ôm theo mặt cầu
const LIFT := 1.0    # nâng khỏi mặt đất

var _last := Vector3.ZERO

func _init() -> void:
	mesh = ImmediateMesh.new()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visible = false

func reset() -> void:
	visible = false
	_last = Vector3.ZERO

func refresh(cmd, terrain, aiming: bool) -> void:
	visible = aiming
	if not visible or cmd.up.is_equal_approx(_last):
		return
	_last = cmd.up
	var im: ImmediateMesh = mesh
	im.clear_surfaces()

	# Nền đỏ mờ
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLES, _paint(Color(1.0, 0.15, 0.1, 0.25)))
	for band in BANDS:
		var near := Rules.CLASSIC_STRIKE_MIN * band / BANDS
		var far := Rules.CLASSIC_STRIKE_MIN * (band + 1) / BANDS
		for i in STEPS:
			var a := _point(cmd.up, terrain, near, i)
			var b := _point(cmd.up, terrain, far, i)
			var c := _point(cmd.up, terrain, far, i + 1)
			var d := _point(cmd.up, terrain, near, i + 1)
			for v in [a, b, c, a, c, d]:
				im.surface_add_vertex(v)
	im.surface_end()

	# Viền đỏ đậm
	im.surface_begin(Mesh.PRIMITIVE_LINE_STRIP, _paint(Color(1.0, 0.2, 0.15, 1.0)))
	for i in STEPS + 1:
		im.surface_add_vertex(_point(cmd.up, terrain, Rules.CLASSIC_STRIKE_MIN, i))
	im.surface_end()

func _point(center: Vector3, terrain, distance: float, i: int) -> Vector3:
	var dir := Sphere.tangent(center, Vector3.RIGHT).rotated(center, TAU * i / STEPS)
	return terrain.surface(Sphere.point_on_sphere(center, dir * distance), LIFT)

func _paint(color: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = color
	return m
