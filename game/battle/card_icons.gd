extends RefCounted
## Unit and construction icons, retained only for the current battle.
const R = preload("res://battle/rules.gd")
const Installation = preload("res://battle/installation.gd")
const PORTRAIT := "res://assets/portraits/%s.png"
const FACTORIES := {R.MISSILEWORKS:"missile_factory",R.AIRBASE:"air_factory"}
var _icons: Dictionary[int,Texture2D] = {}

func icon(kind: int) -> Texture2D:
	if not _icons.has(kind):
		var path := _path(kind)
		_icons[kind] = load(path) if not path.is_empty() else null
	return _icons[kind]

func _path(kind: int) -> String:
	if R.FLEET.has(kind):
		return PORTRAIT % R.spec(kind).id
	if kind==R.BARRACKS:
		for slug in ["robot_factory","infantry_factory"]:
			if ResourceLoader.exists(PORTRAIT % slug):
				return PORTRAIT % slug
		return PORTRAIT % R.Roster.UNITS[R.VANGUARD].id
	if kind==R.MISSILE_PAD:
		return PORTRAIT % "missile_pad"
	if kind==R.BURROWER:
		return PORTRAIT % "burrower"
	if kind==R.RECON:
		return PORTRAIT % "recon"
	var building: String = R.BAY_MODELS.get(kind,Installation.TYPES.get(kind,FACTORIES.get(kind,"")))
	if not building.is_empty() and ResourceLoader.exists(PORTRAIT % building):
		return PORTRAIT % building
	if kind in [R.TRUCK,R.HOVERTANK,R.SIEGE] or kind in R.ROBOT_LINE or kind<R.COMMANDER or (kind>=R.BARRACUDA and kind<R.SILO):
		return PORTRAIT % R.spec(kind).id
	if kind>=R.SILO and kind<R.SILO+R.ROLES.size():
		return "res://assets/expansion/%s.png" % R.ASSETS[kind-R.SILO]
	return ""
