extends RefCounted

static func paint(color: Color, unlit := false) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = .78
	if unlit:
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if color.a < 1.0:
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return mat

static func place(parent: Node3D, mesh: Mesh, material: Material, pos: Vector3) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = material
	parent.add_child(node)
	node.position = pos
	return node

static func box(parent: Node3D, mat: Material, pos: Vector3, size: Vector3) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	return place(parent,mesh,mat,pos)

static func cylinder(parent: Node3D, mat: Material, pos: Vector3, r: float, height: float, sides := 12, taper := 1.0) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = r*taper
	mesh.bottom_radius = r
	mesh.height = height
	mesh.radial_segments = sides
	mesh.rings = 0
	return place(parent,mesh,mat,pos)

static func ring(parent: Node3D, mat: Material, pos: Vector3, radius: float, width: float) -> MeshInstance3D:
	var mesh := TorusMesh.new()
	mesh.inner_radius = radius-width
	mesh.outer_radius = radius+width
	mesh.rings = 56
	mesh.ring_segments = 6
	var node := place(parent,mesh,mat,pos)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node

static var balls := {}

static func ball(parent: Node3D, mat: Material, pos: Vector3, r: float) -> MeshInstance3D:
	# Reuse projectile and particle meshes. Arbitrary radii stay uncached.
	if not balls.has(r):
		var mesh := SphereMesh.new()
		mesh.radius = r
		mesh.height = 2*r
		mesh.radial_segments = 12
		mesh.rings = 6
		if balls.size()>=64:
			return place(parent,mesh,mat,pos)
		balls[r] = mesh
	return place(parent,balls[r],mat,pos)
