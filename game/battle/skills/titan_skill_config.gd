extends RefCounted
## Giữ nguyên thứ tự chỉ số trong trận và đưa các gói vào bản xuất Godot.

const Package = preload("res://assets/titans/skill_package.gd")
const PACKAGES := {
	"ra": preload("res://assets/titans/ra/skills/skill.gd"),
	"odin": preload("res://assets/titans/odin/skills/skill.gd"),
	"athena": preload("res://assets/titans/athena/skills/skill.gd"),
	"susanoo": preload("res://assets/titans/susanoo/skills/skill.gd"),
	"napoleon": preload("res://assets/titans/napoleon/skills/skill.gd"),
	"joan_of_arc": preload("res://assets/titans/joan_of_arc/skills/skill.gd"),
	"da_vinci": preload("res://assets/titans/da_vinci/skills/skill.gd"),
	"artemis": preload("res://assets/titans/artemis/skills/skill.gd"),
	"heracles": preload("res://assets/titans/heracles/skills/skill.gd"),
	"ares": preload("res://assets/titans/ares/skills/skill.gd"),
	"tran_hung_dao": preload("res://assets/titans/tran_hung_dao/skills/skill.gd"),
	"alexander": preload("res://assets/titans/alexander/skills/skill.gd"),
	"genghis_khan": preload("res://assets/titans/genghis_khan/skills/skill.gd"),
	"guan_yu": preload("res://assets/titans/guan_yu/skills/skill.gd"),
	"king_arthur": preload("res://assets/titans/king_arthur/skills/skill.gd"),
	"gilgamesh": preload("res://assets/titans/gilgamesh/skills/skill.gd"),
	"nikola_tesla": preload("res://assets/titans/nikola_tesla/skills/skill.gd"),
	"cleopatra": preload("res://assets/titans/cleopatra/skills/skill.gd"),
	"spartacus": preload("res://assets/titans/spartacus/skills/skill.gd"),
	"merlin": preload("res://assets/titans/merlin/skills/skill.gd"),
	"thanh_giong": preload("res://assets/titans/thanh_giong/skills/skill.gd"),
	"robin_hood": preload("res://assets/titans/robin_hood/skills/skill.gd"),
	"miyamoto_musashi": preload("res://assets/titans/miyamoto_musashi/skills/skill.gd"),
	"quetzalcoatl": preload("res://assets/titans/quetzalcoatl/skills/skill.gd"),
}

var packages: Dictionary[String, Package] = {}
var titans: Dictionary = {}
var sectors: Dictionary = {}

func _init() -> void:
	for slug: String in PACKAGES:
		var package: Package = PACKAGES[slug].new()
		packages[slug] = package
		var titan := package.config()
		titans[slug] = titan
		for data in titan.values():
			if data is Dictionary and (data.has("arc_deg") or data.has("cone_deg")):
				sectors[data.vfx_preset] = Vector2(data.range,deg_to_rad(data.get("arc_deg",data.get("cone_deg")))*0.5)

func skill(slug: String, form: String, slot: int) -> Dictionary:
	var entry: Dictionary = titans.get(slug, {})
	if form == "commander":
		return entry.get("commander_skill", {}).duplicate(true) if slot == 1 else {}
	if slot not in [1, 2] or form not in ["titan", "mounted", "flight"]:
		return {}
	return entry.get("%s_skill_%d" % [form, slot], {}).duplicate(true)

