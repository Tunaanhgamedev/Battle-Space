extends RefCounted
## Gói độc lập, chỉ tạo kỹ năng khi bên gọi yêu cầu.
const Forms = preload("res://battle/skills/forms.gd")

var _data: Dictionary

func _init(source: JSON) -> void:
	_data = source.data.duplicate(true)

func config() -> Dictionary:
	return _data.duplicate(true)

func create_skill(form: String, slot := 1) -> Forms:
	if form not in ["commander", "titan", "mounted", "flight"] or slot not in [1, 2]:
		return null
	if form == "commander" and slot != 1:
		return null
	var key := "commander_skill" if form == "commander" else "%s_skill_%d" % [form, slot]
	if not _data.has(key):
		return null
	return Forms.new(_data.name, form != "commander", _data[key].duplicate(true), slot)

func transformation() -> Dictionary:
	return _data.get("transformation_skill", {}).duplicate(true)
