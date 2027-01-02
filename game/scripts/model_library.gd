extends RefCounted
## One owner per match or practice session. Only immutable scenes are shared.
## Each rig instantiates its own nodes, animator and team materials.
var _scenes: Dictionary[String,PackedScene] = {}
static var _robot_paths: Dictionary[String,String] = {}

func scene(path: String) -> PackedScene:
	if not _scenes.has(path):
		_scenes[path] = load(path) as PackedScene
	return _scenes[path]

func robot(slug: String,lod: int) -> PackedScene:
	return scene(robot_path(slug,lod))

static func robot_path(slug: String,lod: int) -> String:
	var stem := "res://assets/robots/%s/%s_lod" % [slug,slug]
	var path := "%s%d.glb" % [stem,lod]
	if _robot_paths.has(path):
		return _robot_paths[path]
	if lod != 0 and not ResourceLoader.exists(path,"PackedScene"):
		var base := stem + "0.glb"
		if ResourceLoader.exists(base,"PackedScene"):
			_robot_paths[path] = base
			return base
	_robot_paths[path] = path
	return path
