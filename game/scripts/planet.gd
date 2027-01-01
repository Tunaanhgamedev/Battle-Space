extends RefCounted
const Sim = preload("res://scripts/simulation.gd")
const Geo = preload("res://scripts/geometry.gd")
const SECTIONS = 94
var noise := FastNoiseLite.new()
var rng := RandomNumberGenerator.new()

var skirmish := false
var patches: Array[MeshInstance3D] = []
var centers := PackedVector3Array()
var margins := PackedFloat32Array()
var previous_eye := Vector3.ZERO
var detailed: Node3D
var overview: MeshInstance3D

const PREVIEW := "res://battle/preview%d.res"
var previews: Array[Mesh] = []

func select_preview(planet: int) -> void:
	overview.mesh = previews[planet]
	_set_palette(overview.material_override,planet)

func _set_palette(mat: ShaderMaterial,planet: int) -> void:
	var palette: Array = [
		["538e6b","a3b774","665f50","0d4476","27b4b7"],
		["2d936c","87c780","446967","0c3477","24c8cf"],
		["9d4b34","e0945a","4f3940","183a57","459998"],
		["88b2c9","deefff","61839c","163962","4bbacb"]]
	for i in 5:
		mat.set_shader_parameter(["valley","highland","stone","deep","lagoon"][i],Color(palette[planet][i]))

# Hai điểm nhìn thấy nhau nếu góc giữa chúng không vượt tổng hai góc chân trời.
# Tính dư theo hộp bao của mảnh đất để cả đỉnh núi vẫn hiện ở đường chân trời.
func update_horizon(eye: Vector3) -> void:
	if patches.is_empty() or eye.distance_squared_to(previous_eye)<.25:
		return
	previous_eye = eye
	if overview:
		var far_view := eye.length()>Sim.R+(720. if overview.visible else 800.)
		if overview.visible!=far_view:
			overview.visible = far_view
			detailed.visible = not far_view
		if far_view:
			return
	var radius := Sim.R-1.
	var direction := eye.normalized()
	var horizon := acos(clampf(radius/maxf(eye.length(),radius),0.,1.))
	for i in patches.size():
		var visible := direction.dot(centers[i])>=cos(minf(PI,horizon+margins[i]))
		if patches[i].visible!=visible:
			patches[i].visible = visible


func build(root: Node3D,duel:=false,atlas: Resource=null,planet:=0) -> void:
	skirmish = duel
	rng.seed = 2348
	noise.seed = 284
	noise.frequency = .014
	noise.fractal_octaves = 3
	var world := WorldEnvironment.new()
	root.add_child(world)
	var env := Environment.new()
	world.environment = env
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sky := ShaderMaterial.new()
	sky.shader = preload("res://shaders/orbit.gdshader")
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("c1dcfa")
	env.ambient_light_energy = .44
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	var sun := DirectionalLight3D.new()
	sun.name = "KeyLight"
	root.add_child(sun)
	sun.rotation_degrees = Vector3(-53,-38,0)
	sun.light_color = Color("fff2d7")
	sun.light_energy = .77
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 102
	sun.shadow_bias = .055
	var fill := DirectionalLight3D.new()
	root.add_child(fill)
	fill.rotation_degrees = Vector3(50,156,0)
	fill.light_energy = .56
	fill.light_color = Color("b3d5ff")
	if atlas or duel:
		sun.light_energy = .61
		fill.light_energy = .4
		env.ambient_light_energy = .39
		var mat := ShaderMaterial.new()
		var lite := OS.has_feature("web") or OS.has_feature("mobile") or "--lite" in OS.get_cmdline_user_args()
		mat.shader = preload("res://shaders/biosphere_lite.gdshader") if lite else preload("res://shaders/biosphere.gdshader")
		mat.set_shader_parameter("surface_noise",preload("res://shaders/surface_noise.res"))
		_set_palette(mat,planet)
		if not atlas:
			for i in 4:
				previews.append(load(PREVIEW % i))
			overview = Geo.place(root,previews[planet],mat,Vector3.ZERO)
			return
		detailed = root
		if lite:
			detailed = Node3D.new()
			root.add_child(detailed)
			overview = Geo.place(root,load(PREVIEW % planet),mat,Vector3.ZERO)
			overview.visible = false
		for chunk in atlas.chunks:
			patches.append(Geo.place(detailed,chunk,mat,Vector3.ZERO))
			var box: AABB = chunk.get_aabb()
			var center := box.get_center()
			var half := box.size.length()*.5
			centers.append(center.normalized())
			var span := asin(clampf(half/center.length(),0.,1.))
			var top := (box.position.abs().max(box.end.abs())).length()
			margins.append(span+acos(clampf((Sim.R-1.)/top,0.,1.))+.01)
		return
	var ground := SurfaceTool.new()
	ground.begin(Mesh.PRIMITIVE_TRIANGLES)
	for normal in [Vector3.UP,Vector3.DOWN,Vector3.LEFT,Vector3.RIGHT,Vector3.FORWARD,Vector3.BACK]:
		_face(ground,normal)
	var rock := ShaderMaterial.new()
	rock.shader = preload("res://shaders/terrain.gdshader")
	Geo.place(root,ground.commit(),rock,Vector3.ZERO).name = "Surface"
	_outcrops(root)
	if not skirmish:
		_beacons(root)

func _face(mesh: SurfaceTool, axis: Vector3) -> void:
	var u := Vector3.RIGHT if absf(axis.y) > .9 else Vector3.UP
	var v := u.cross(axis)
	var rows: Array[PackedVector3Array] = []
	for j in SECTIONS+1:
		var row := PackedVector3Array()
		for i in SECTIONS+1:
			var a := 2.0*i/SECTIONS-1
			var b := 2.0*j/SECTIONS-1
			if i>0 and j>0 and j<SECTIONS and i<SECTIONS:
				a += rng.randf_range(-.006,.006)
				b += rng.randf_range(-.006,.006)
			row.append((axis+u*a+v*b).normalized()*Sim.R)
		rows.append(row)
	for j in SECTIONS:
		for i in SECTIONS:
			var a := rows[j][i]
			var b := rows[j][i+1]
			var c := rows[j+1][i+1]
			var d := rows[j+1][i]
			if rng.randf()>.5:
				_triangle(mesh,a,b,d)
				_triangle(mesh,b,c,d)
			else:
				_triangle(mesh,a,b,c)
				_triangle(mesh,c,d,a)

func _climate(p: Vector3) -> float:
	return noise.get_noise_3dv(p) + smoothstep(Sim.R-6.,Sim.R-1.8,_cap(p))*.86

func _cap(p: Vector3) -> float:
	if not skirmish:
		return p.y
	return maxf(p.y,p.dot(Vector3(0,-.5,-.8660254)))

func _triangle(mesh: SurfaceTool,a: Vector3,b: Vector3,c: Vector3) -> void:
	var center := (a+b+c)/3.0
	var climate := _climate(center)
	var biome: Color
	if climate < -.18:
		biome = Color("104b72").lerp(Color("157f96"),smoothstep(-.66,-.18,climate))
	elif climate < -.06:
		biome = Color("24a9ac")
	elif climate < .035:
		biome = Color("d2b578")
	else:
		biome = Color("549786").lerp(Color("859f78"),smoothstep(.08,.78,climate))
	var dust := smoothstep(Sim.R-5.,Sim.R-1.2,_cap(center))
	var detail := noise.get_noise_3dv(center*2.7)
	var tundra := Color("667e77").lerp(Color("a4a982"),smoothstep(-.6,.72,detail))
	biome = biome.lerp(tundra,dust)*rng.randf_range(.86,.93)
	biome.a = 1
	var flat := (c-a).cross(b-a).normalized()
	mesh.set_color(biome)
	for p in [a,b,c]:
		mesh.set_normal(flat.lerp(p.normalized(),.58).normalized())
		mesh.add_vertex(p)

func _outcrops(root: Node3D) -> void:
	# A single batched mesh for low ridges and crystal clusters.
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var palette := [Color("384757"),Color("52616b"),Color("627174"),Color("485661")]
	var sites: Array[Vector3] = []
	for k in 220:
		var p := Vector3(rng.randfn(),rng.randfn(),rng.randfn()).normalized()
		if _climate(p*Sim.R)>.06 and _cap(p)<.85:
			sites.append(p)
	for p in [Vector2(-22,6),Vector2(23,2),Vector2(-22,-17),Vector2(22,-13),
			Vector2(-13,-23),Vector2(10,-23),Vector2(-8,15),Vector2(18,14)]:
		if not skirmish or p.length()>22.:
			sites.append(Sim.at(p))
	for normal in sites:
		var basis := Sim.frame(normal,Vector3.BACK)
		for k in 6:
			var off := basis * Vector3(rng.randf_range(-2,2),0,rng.randf_range(-1.6,1.6))
			var p := Sim.point_on_sphere(normal,off)
			var scale := rng.randf_range(.26,1.23)
			var crystal := k==0 or (k==1 and rng.randf()>.65)
			var color: Color = Color("30caba") if crystal else palette[rng.randi()%4]
			var dims := Vector3(.38,1.65,.36) if crystal else Vector3(1,.69,.81)
			var trans := Transform3D(basis.rotated(basis.z,rng.randf_range(-.4,.4)).scaled_local(dims*scale),p*(Sim.R-.24))
			_prism(st,trans,color,crystal)
	var mat := Geo.paint(Color.WHITE)
	mat.vertex_color_use_as_albedo = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	Geo.place(root,st.commit(),mat,Vector3.ZERO).name = "Minerals"

func _prism(st: SurfaceTool,trans: Transform3D,color: Color,crystal: bool) -> void:
	var top := trans * Vector3(0,1.55 if crystal else 1.16,.13)
	for j in 6:
		var a := Vector3(sin(j*TAU/6),0,cos(j*TAU/6))
		var b := a.rotated(Vector3.UP,TAU/6)
		var c := trans*(a*.68+Vector3.UP)
		var d := trans*(b*.68+Vector3.UP)
		st.set_color(color)
		st.set_normal((trans.basis*(a+b)).normalized())
		for pos in [trans*a,c,trans*b,c,d,trans*b]:
			st.add_vertex(pos)
		st.set_color(color.lightened(.21))
		st.set_normal(trans.basis.y.normalized())
		for pos in [c,top,d]:
			st.add_vertex(pos)

func _beacons(root: Node3D) -> void:
	var base := Geo.paint(Color("28394b"))
	var plate := Geo.paint(Color("b8d3cf"))
	var strip := Geo.paint(Color("ffb452"),true)
	for i in 8:
		var normal := Sim.at(Vector2.from_angle((i+.5)*PI/4)*21.0)
		var beacon := Node3D.new()
		root.add_child(beacon)
		beacon.transform = Transform3D(Sim.frame(normal,Vector3.UP),normal*Sim.R)
		Geo.cylinder(beacon,base,Vector3.UP*.10,.68,.26,6,.83)
		Geo.cylinder(beacon,plate,Vector3.UP*.51,.36,.73,6,.63)
		Geo.cylinder(beacon,strip,Vector3.UP*.98,.245,.28,6)
		Geo.cylinder(beacon,base,Vector3.UP*1.19,.26,.15,6)
