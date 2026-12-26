extends "res://battle/skills/skill.gd"
# Tên, mã hiệu ứng, hồi chiêu, tầm (0 = toàn cầu hoặc tự dùng), bán kính, thời gian, màu.
const commander_skills = {
	"Anubis":["Judgment Obliteration","ankh",36,0,35,6,"32ddff"],
	"Thor":["Mjolnir Tempest","tempest",40,0,35,4,"60bcff"],
	"Vigilante":["Orbital Rail-Strike","rail",45,0,10,1.2,"ff6952"],
	"Poseidon":["Tidal Barrage","tide",34,0,35,6,"2adfff"],
	"Hades":["Underworld Protocol","mist",38,0,35,6,"b890ff"],
	"Wukong":["Phantom Drop","drop",30,0,15,8,"ffce52"],
	"Achilles":["Phalanx Rally","rally",32,0,45,7,"8aff92"],
	"Zeus":["Olympus Arc Strike","olympus",34,0,36,4,"52faff"]
}
const titan_skills = {
	"Titan gốc":["Tactical Repair Field","repair",15,0,32,5,"55ffcd"],
	"Thor":["Mjolnir Stormfall","storm",16,200,30,2,"56dfff"],
	"Zeus":["Aegis Overload","aegis",16,0,36,3,"69eeff"],
	"Achilles":["Phalanx Salvo","salvo",16,0,48,2.5,"ffd86e"],
	"Poseidon":["Riptide Surge","surge",14,0,32,4,"42cdff"],
	"Hades":["Soul Siphon","siphon",16,0,30,4,"b08aff"],
	"Anubis":["Sands of Judgment","mark",15,100,6,6,"31ccff"],
	"Wukong":["Nimbus Vault","vault",12,36,3,3,"ffe68a"],
	"Vigilante":["Target Lock-On","lock",18,0,0,4,"ff895e"]
}
# Tên tiếng Việt và mô tả cho nút kỹ năng chiến thuật.
const tips = {
	"olympus":["Thiên Lôi Liên Hoàn","Giáng cột sét plasma xuống vùng chỉ định gây sát thương nổ, nhảy sét dây chuyền sang tối đa 6 mục tiêu và gây nhiễu EMP trong 4s: giảm 35% tốc độ bắn, 25% tốc độ di chuyển và 35% tốc độ sản xuất khoáng & điện."],
	"storm":["Lôi Thần Giáng Thế","Chọn điểm trong 200 m. Sau 0,35s gây 420 sát thương và choáng 2s trong 30 m."],
	"aegis":["Quá Tải Khiên Điện","Bật khiên điện hấp thụ sát thương trong 3s. Khi hết thời gian hoặc vỡ khiên, phóng xung kích EMP làm chậm/nhiễu quân địch xung quanh và trả lại toàn bộ 100% lượng sát thương đã hấp thụ."],
	"salvo":["Loạt Tên Lửa Hộ Thân","Giảm 35% sát thương trong 2,5s. Bắn 12 tên lửa vào địch gần trong 48 m."],
	"surge":["Đẩy Sóng Tua-bin","Đẩy địch trong 32 m ra xa và giảm 40% tốc độ bắn trong 4s."],
	"siphon":["Hút Hồn Hắc Diện","Hút 110 HP mỗi giây trong 30 m suốt 4s. Hồi 50% sát thương thực."],
	"mark":["Ấn Ký Phán Xét","Chọn địch trong 100 m hoặc bấm đất để khóa địch lớn nhất. Lộ diện và nhận thêm 25% sát thương trong 6s."],
	"vault":["Cân Đẩu Vân","Chọn hướng lướt tối đa 36 m, né đạn và để lại ảnh ảo hút hỏa lực trong 3s."],
	"lock":["Khóa Mục Tiêu Kép","Đứng yên 4s. Tăng 60% tốc độ bắn và 20% tầm bắn."],
	"repair":["Trường Sửa Chữa","Hồi 300 HP mỗi giây cho Titan và đồng minh trong 32 m suốt 5s."]
}
var code: String
var duration: float
var tint: Color
var ready_at := 0.0

func _init(hero: String,titan: bool) -> void:
	var row: Array = (titan_skills if titan else commander_skills)[hero]
	title = row[0]
	code = row[1]
	cooldown = row[2]
	reach = row[3]
	radius = row[4]
	duration = row[5]
	tint = Color(row[6])
	level = 5 if titan else 3
	titan_only = titan
	mode = Mode.INSTANT if code in ["repair","aegis","salvo","surge","siphon","lock"] else Mode.POINT

func unlocked(cmd) -> bool:
	return super.unlocked(cmd) and cmd.titan == titan_only and cmd.hp > 0

func cast(sim,cmd,point: Vector3) -> String:
	if not sim.is_player_controlled(cmd) or not unlocked(cmd) or sim.time < ready_at:
		return "Kỹ năng chưa sẵn sàng."
	return sim.powers.start(sim,cmd,self,point if mode == Mode.POINT else cmd.up)
