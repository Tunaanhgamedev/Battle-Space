extends SceneTree
const Atlas = preload("res://battle/atlas.gd")
const WIDTH = 48

func block(file: FileAccess) -> PackedByteArray:
    return file.get_buffer(file.get_32())

func _initialize() -> void:
    var previews_only := "--previews-only" in OS.get_cmdline_user_args()
    for i in 4:
        if previews_only:
            var atlas := load("res://battle/planet%d.res" % i) as Atlas
            if not atlas or not save_preview(atlas,i):
                quit(1)
                return
            continue
        var path := "res://../.range_work/planet%d.raw" % i
        var file := FileAccess.open(ProjectSettings.globalize_path(path),FileAccess.READ)
        if not file:
            quit(1)
            return
        var data := Atlas.new()
        data.points = block(file).to_vector3_array()
        data.cells = block(file).to_int32_array()
        data.fields = block(file).to_vector3_array()
        data.edges = block(file).to_int32_array()
        data.ports = block(file).to_int32_array()
        data.launches = block(file).to_int32_array()
        data.veins = block(file).to_int32_array()
        data.nearest_land = block(file).to_int32_array()
        data.nearest_sea = block(file).to_int32_array()
        var normals := block(file).to_vector3_array()
        file.close()
        for f in 6:
            for y in range(0,Atlas.N,WIDTH):
                for x in range(0,Atlas.N,WIDTH):
                    data.chunks.append(patch(data,normals,f,x,y))
        var err := ResourceSaver.save(data,"res://battle/planet%d.res" % i, ResourceSaver.FLAG_COMPRESS)
        print("Planet ",i," chunks ",data.chunks.size()," ",error_string(err))
        if err or not save_preview(data,i):
            quit(1)
            return
    quit()

func patch(data: Atlas, normals: PackedVector3Array, f: int, x: int,y: int) -> ArrayMesh:
    var positions := PackedVector3Array()
    var ns := PackedVector3Array()
    var info := PackedVector2Array()
    var idx := PackedInt32Array()
    for row in WIDTH+1:
        for col in WIDTH+1:
            var i := data.cells[((f*Atlas.SIZE+y+row)*Atlas.SIZE+x+col)]
            var field := data.fields[i]
            var n := positions.size()
            positions.append(data.points[i]*(Atlas.Planets.RADIUS+maxf(0.,field.x)))
            ns.append(normals[i])
            info.append(Vector2(field.x,field.y))
            if row<WIDTH and col<WIDTH:
                idx.append_array(PackedInt32Array([n,n+WIDTH+1,n+1,n+1,n+WIDTH+1,n+WIDTH+2]))
    var arrays := []
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX] = positions
    arrays[Mesh.ARRAY_NORMAL] = ns
    arrays[Mesh.ARRAY_TEX_UV] = info
    arrays[Mesh.ARRAY_INDEX] = idx
    var mesh := ArrayMesh.new()
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    return mesh

func save_preview(atlas: Atlas,i: int) -> bool:
    var err := ResourceSaver.save(orbit_mesh(atlas),"res://battle/preview%d.res" % i,ResourceSaver.FLAG_COMPRESS)
    print("Preview ",i," ",error_string(err))
    return err==OK

# The orbit view samples the same cube faces and coast heights as the atlas.
# Repeated face edges use the same cell IDs so the six faces stay connected.
func orbit_mesh(atlas: Atlas) -> ArrayMesh:
    const STRIDE := 4
    var width: int = atlas.N / STRIDE
    var side := width+1
    var positions := PackedVector3Array()
    var normals := PackedVector3Array()
    var info := PackedVector2Array()
    var indices := PackedInt32Array()
    positions.resize(6*side*side)
    normals.resize(positions.size())
    info.resize(positions.size())
    indices.resize(36*width*width)
    var cells: PackedInt32Array = atlas.cells
    var points: PackedVector3Array = atlas.points
    var fields: PackedVector3Array = atlas.fields
    var vertex := 0
    var offset := 0
    for face in 6:
        for y in side:
            var row: int = (face*atlas.SIZE+y*STRIDE)*atlas.SIZE
            for x in side:
                var id := cells[row+x*STRIDE]
                var field := fields[id]
                positions[vertex] = points[id]*(Atlas.Planets.RADIUS+maxf(0.,field.x))
                normals[vertex] = points[id]
                info[vertex] = Vector2(field.x,field.y)
                if x<width and y<width:
                    indices[offset] = vertex
                    indices[offset+1] = vertex+side
                    indices[offset+2] = vertex+1
                    indices[offset+3] = vertex+1
                    indices[offset+4] = vertex+side
                    indices[offset+5] = vertex+side+1
                    offset += 6
                vertex += 1
    var arrays := []
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX] = positions
    arrays[Mesh.ARRAY_NORMAL] = normals
    arrays[Mesh.ARRAY_TEX_UV] = info
    arrays[Mesh.ARRAY_INDEX] = indices
    var mesh := ArrayMesh.new()
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    return mesh
