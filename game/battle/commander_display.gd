extends RefCounted
## Menu artwork for one selection. A direct match only needs the Titan icon.
const R = preload("res://battle/rules.gd")
const Forms = preload("res://battle/skills/forms.gd")
const TitanArt = preload("res://battle/titan_art.gd")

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
		_skill = Forms.new(hero,false) if Forms.commander_skills.has(hero) else R.new_skill(index)
	return _skill
