extends RefCounted
## One owner per match or practice session. Only immutable scenes are shared.
## Each rig instantiates its own nodes, animator and team materials.
var _scenes: Dictionary[String,PackedScene] = {}

func scene(path: String) -> PackedScene:
	if not _scenes.has(path):
		_scenes[path] = load(path) as PackedScene
	return _scenes[path]

func robot(slug: String,lod: int) -> PackedScene:
	return scene("res://assets/robots/%s/%s_lod%d.glb" % [slug,slug,lod])
