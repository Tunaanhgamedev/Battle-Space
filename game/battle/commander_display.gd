extends RefCounted
## Menu artwork for one selection. A direct match only needs the Titan icon.
const R = preload("res://battle/rules.gd")
const Forms = preload("res://battle/skills/forms.gd")
const TitanArt = preload("res://battle/titan_art.gd")
const HISTORICAL_PAIRS := {
	"ra":"Ra/Gemini_Generated_Image_f5c1d7550d43a22d (8).png",
	"odin":"Odin/Gemini_Generated_Image_f5c1d7550d43a22d (5).png",
	"athena":"Athena/Gemini_Generated_Image_f7a4d00f49359ec4.png",
	"susanoo":"Susano/Gemini_Generated_Image_a259b3e36acd0b7c (1).png",
	"napoleon":"Napoleon/Gemini_Generated_Image_f5c1d7550d43a22d (3).png",
	"joan_of_arc":"Joan of Arc/Gemini_Generated_Image_f7a4d00f49359ec4 (1).png",
	"da_vinci":"Da Vinci/Gemini_Generated_Image_f7a4d00f49359ec4 (2).png",
	"artemis":"Artemis/Gemini_Generated_Image_f7a4d00f49359ec4 (3).png",
	"heracles":"Heracles/Gemini_Generated_Image_f7a4d00f49359ec4 (4).png",
	"ares":"Ares/Gemini_Generated_Image_f7a4d00f49359ec4 (5).png",
	"tran_hung_dao":"Trần Hưng Đạo/Gemini_Generated_Image_a259b3e36acd0b7c (4).png",
	"alexander":"Alexander/Gemini_Generated_Image_f7a4d00f49359ec4 (6).png",
	"genghis_khan":"Thành Cát Tư Hãn (Steppe Khagan Titan)/Gemini_Generated_Image_a259b3e36acd0b7c (2).png",
	"guan_yu":"Quan Vũ (War Saint Glaive Titan)/Gemini_Generated_Image_f5c1d7550d43a22d (6).png",
	"king_arthur":"King Arthur/Gemini_Generated_Image_f5c1d7550d43a22d.png",
	"gilgamesh":"Gilgamesh/Gemini_Generated_Image_f7a4d00f49359ec4 (7).png",
	"nikola_tesla":"Nikola Tesla/Gemini_Generated_Image_f5c1d7550d43a22d (4).png",
	"cleopatra":"Cleopatra/Gemini_Generated_Image_f7a4d00f49359ec4 (8).png",
	"spartacus":"Spartacus/Gemini_Generated_Image_a259b3e36acd0b7c.png",
	"merlin":"Merlin/Gemini_Generated_Image_f5c1d7550d43a22d (1).png",
	"thanh_giong":"Thánh Gióng (Phù Đổng Thiên Vương)/Gemini_Generated_Image_a259b3e36acd0b7c (3).png",
	"robin_hood":"Robin Hood/Gemini_Generated_Image_f5c1d7550d43a22d (9).png",
	"miyamoto_musashi":"Miyamoto Musashi/Gemini_Generated_Image_f5c1d7550d43a22d (2).png",
	"quetzalcoatl":"Quetzalcoatl/Gemini_Generated_Image_f5c1d7550d43a22d (7).png",
}
static var _external_pairs: Dictionary = {}

var index: int
var _commander: Texture2D
var _titan: Texture2D
var _pair: Texture2D
var _pair_checked := false
var _skill: R.Skill

func _init(variant: int) -> void:
	index = variant

func pair() -> Texture2D:
	if not _pair_checked:
		_pair_checked = true
		_pair = TitanArt.portrait(index,"pair",null)
		if not _pair and index<R.CLASSIC:
			_pair = load("res://assets/pairs/%s.png" % R.TITANS[index].to_lower())
		var slug: String = R.historical_slugs.get(index,"")
		if not _pair and not slug.is_empty():
			var imported := "res://assets/pairs/%s.png" % slug
			if ResourceLoader.exists(imported,"Texture2D"):
				_pair = load(imported) as Texture2D
			elif _external_pairs.has(slug):
				_pair = _external_pairs[slug]
			elif HISTORICAL_PAIRS.has(slug):
				var disk := ProjectSettings.globalize_path("res://").path_join("../art/renders/titan/" + String(HISTORICAL_PAIRS[slug])).simplify_path()
				if FileAccess.file_exists(disk):
					var img := Image.load_from_file(disk)
					if img and not img.is_empty():
						_pair = ImageTexture.create_from_image(img)
						_external_pairs[slug] = _pair
	return _pair

func commander() -> Texture2D:
	if not _commander:
		_commander = TitanArt.portrait(index,"commander",null)
		if not _commander:
			var slug: String = R.HQ[index] if index<R.HQ.size() else R.HQ[R.CLASSIC]
			_commander = load("res://assets/portraits/%s.png" % slug)
	return _commander

func titan() -> Texture2D:
	if not _titan:
		_titan = TitanArt.portrait(index,"titan",null)
		if not _titan:
			if index<7:
				_titan = load("res://assets/expansion/%s.png" % R.ASSETS[R.ROLES.size()+index])
			else:
				_titan = load("res://assets/portraits/zeus.png" if index==7 else "res://assets/portraits/titan.png")
	return _titan

func skill() -> R.Skill:
	if not _skill:
		var hero: String = R.TITANS[index]
		var slug: String = R.historical_slugs.get(index,"")
		if not slug.is_empty():
			_skill = R.historical.packages[slug].create_skill("commander")
		else:
			_skill = Forms.new(hero,false) if Forms.commander_skills.has(hero) else R.new_skill(index)
	return _skill
