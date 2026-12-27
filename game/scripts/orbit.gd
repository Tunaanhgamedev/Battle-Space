extends RefCounted

const Sim = preload("res://scripts/simulation.gd")
const HOME := 68.0
const FAR := 3700.0
var terrain: Resource
var camera: Camera3D
var axes := Basis.IDENTITY
var distance := HOME
var desired := HOME
var framing := Vector3.ZERO
var heading := Vector3.ZERO
var manual_elevation := -1.0
var shake_left := 0.0
var shake_span := 0.55
var shake_amp := 0.0
var shake_clock := 0.0

func trigger_shake(amp: float, duration := 0.55) -> void:
	var current := shake_amp * (shake_left / maxf(0.01, shake_span))
	if amp >= current:
		shake_amp = amp
		shake_span = maxf(0.05, duration)
		shake_left = shake_span

func _init(cam: Camera3D) -> void:
	camera = cam
	camera.far = Sim.R*2.+FAR+100.
	update(0.0)

func home() -> void:
	manual_elevation = -1.0
	framing = Vector3.ZERO
	axes = Basis.IDENTITY
	distance = HOME
	desired = HOME
	update(0)

func zoom(factor: float) -> void:
	desired = clampf(desired*factor, 13.0,FAR)

func focus(normal: Vector3, wide: bool, front := Vector3.ZERO) -> void:
	heading = front
	if not front.is_zero_approx():
		manual_elevation = -1.0
	framing = normal.normalized()
	desired = HOME if wide else 20.0

func pan(delta: Vector2) -> void:
	framing = Vector3.ZERO
	var step := (axes.x*delta.x + axes.z*delta.y)
	if step.length_squared() > 0.0:
		axes = axes.rotated(axes.y.cross(step).normalized(),step.length()/Sim.R).orthonormalized()

func turn(delta: Vector2) -> void:
	framing = Vector3.ZERO
	var size := camera.get_viewport().get_visible_rect().size
	axes = axes.rotated(axes.y,-TAU*delta.x/size.x).orthonormalized()
	if delta.y != 0.0 and distance < 350.0:
		manual_elevation = clampf(_elevation() + 120.0*delta.y/size.y,25.0,90.0)

func _elevation() -> float:
	if manual_elevation >= 0.0:
		return manual_elevation
	return lerpf(50,90,smoothstep(34,110,distance))

func drag(delta: Vector2) -> void:
	var size := camera.get_viewport().get_visible_rect().size
	pan(-delta * distance*.9/size.y)

func update(delta: float) -> void:
	distance = lerpf(distance,desired,1.0-exp(-delta*12.0))
	if not framing.is_zero_approx() and not heading.is_zero_approx():
		var target := Sim.frame(framing,heading)
		axes = axes.slerp(target,1.0-exp(-delta*8.0)).orthonormalized()
		if axes.y.distance_squared_to(target.y) < 1e-9 and axes.z.distance_squared_to(target.z) < 1e-7:
			axes = target
			framing = Vector3.ZERO
	elif not framing.is_zero_approx():
		var angle := axes.y.angle_to(framing)
		var axis := axes.y.cross(Sim.tangent(axes.y,framing)).normalized()
		axes = axes.rotated(axis,angle*(1.0-exp(-delta*8.0))).orthonormalized()
		if angle < .001:
			framing = Vector3.ZERO
	var elevation := deg_to_rad(lerpf(_elevation(),90.0,smoothstep(110,350,distance)))
	var view := axes.rotated(axes.x,-elevation)
	var cam_pos: Vector3 = axes.y*(Sim.R + (float(terrain.sample(axes.y).y) if terrain else 0.)) + view.z*distance
	if shake_left > 0.0:
		shake_left = maxf(0.0, shake_left - delta)
		shake_clock += delta * 46.0
		var decay := pow(shake_left / shake_span, 1.7)
		var mag := shake_amp * decay
		cam_pos += (view.x * sin(shake_clock * 1.13) + view.y * cos(shake_clock * 1.71)) * mag
	camera.global_transform = Transform3D(view, cam_pos)

func pick(pixel: Vector2) -> Vector3:
	var origin := camera.global_position
	var ray := camera.project_ray_normal(pixel)
	var b := origin.dot(ray)
	var h := b*b - origin.length_squared() + Sim.R*Sim.R
	if h < 0.0 or b > 0.0:
		return Vector3.ZERO
	if not terrain:
		return (origin - ray*(b+sqrt(h))).normalized()
	# Find the first terrain crossing, rather than picking behind a ridge.
	var start := maxf(0.,-b-sqrt(h+75.*(2.*Sim.R+75.)))
	var end := -b-sqrt(h)
	var t := start
	while t<end:
		var sample := origin+ray*t
		var gap: float = sample.length()-Sim.R-terrain.sample(sample.normalized()).y
		if gap<.015:
			break
		t = minf(end,t+maxf(.1,gap*.48))
	return (origin+ray*t).normalized()

func visible(p: Vector3) -> bool:
	if camera.is_position_behind(p):
		return false
	# Reject results hidden behind the planet, including markers across the limb.
	var dir := camera.global_position - p
	var nearest := p + dir * clampf(-p.dot(dir)/dir.length_squared(),0,1)
	return nearest.length_squared() >= (Sim.R-.12)*(Sim.R-.12)

func screen(p: Vector3) -> Vector2:
	return camera.unproject_position(p)

func pixels(metres: float, p: Vector3) -> float:
	var depth := maxf(.1,camera.global_basis.z.dot(camera.global_position-p))
	return metres * camera.get_viewport().get_visible_rect().size.y / (2.0*tan(deg_to_rad(camera.fov*.5))*depth)
