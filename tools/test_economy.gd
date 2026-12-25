extends SceneTree
## Kiểm chứng kinh tế và hàng đợi drone (chạy headless, không cần màn hình):
##   godot --headless --path game --script ../tools/test_economy.gd
## Phần 1: công trình chưa xong không cộng sản lượng, thi công không kéo hiệu suất
## sản xuất xuống; xong thì cộng, bị phá thì trừ.
## Phần 2: drone bấm liên tiếp mỏ -> máy phát -> sửa chữa thì làm tuần tự từng việc.
const State = preload("res://battle/state.gd")
const Rules = preload("res://battle/rules.gd")

var fails := 0

func check(title: String,ok: bool,detail:="") -> void:
	if not ok:
		fails += 1
	print(("PASS  " if ok else "FAIL  ")+title+("   "+detail if detail!="" else ""))

func _find(game: State,team: int,kind: int,incomplete:=true) -> int:
	for id in game.sides[team].buildings:
		var b: State.Body = game.bodies[id]
		if b.kind==kind and (not incomplete or not b.complete()):
			return id
	return -1

func _initialize() -> void:
	# ---------- Phần 1: kinh tế ----------
	var game := State.new(0,0)
	var base := game.sides[0]
	var income0 := base.income
	var drones: Array = game.drones(0)
	check("Đặt mỏ mới",game.construct(0,Rules.MINE,game.deposits[0],drones)=="")
	var mine := _find(game,0,Rules.MINE)
	check("Có công trường mỏ đang xây",mine>=0)
	check("Mỏ chưa xong thì chưa cộng sản lượng",absf(base.income-income0)<.001,"KL/s=%f" % base.income)
	var complete := false
	for step in 1200:   # 60 giây mô phỏng
		game.tick(.05)
		if game.bodies[mine].complete():
			complete = true
			break
		if base.rate<1.:
			check("Hiệu suất sản xuất không tụt lúc thi công",false,"rate=%f tại %fs" % [base.rate,game.time])
			break
		if absf(base.income-income0)>.001:
			check("Kim loại/s không đổi lúc thi công",false,"KL/s=%f" % base.income)
			break
	check("Hiệu suất sản xuất giữ 100% lúc thi công",base.rate>=1.)
	check("Mỏ xây xong trong 60 giây",complete,"built=%f" % game.bodies[mine].built)
	if complete:
		check("Mỏ xong thì cộng 4,6 KL/s",absf(base.income-(income0+4.6))<.01,"KL/s=%f" % base.income)
		game._erase(game.bodies[mine],true)
		check("Mỏ bị phá thì mất phần sản lượng",absf(base.income-income0)<.01,"KL/s=%f" % base.income)

	# ---------- Phần 2: hàng đợi drone ----------
	game = State.new(0,0)
	var worker: State.Body = game.bodies[game.drones(0)[0]]
	var home: Vector3 = Rules.HOMES[0]
	var spot := Vector3.ZERO
	var tangent := Rules.Sphere.tangent(home,Vector3.RIGHT)
	for ring in 12:
		for angle in 24:
			var p := Rules.Sphere.point_on_sphere(home,tangent.rotated(home,angle*TAU/24)*(15.+ring*2.5))
			if game.placement(0,Rules.POWER,p).error=="":
				spot = p
				break
		if not spot.is_zero_approx():
			break
	check("Tìm được chỗ xây máy phát",not spot.is_zero_approx())
	game.construct(0,Rules.MINE,game.deposits[0],[worker.id])
	var mine2 := _find(game,0,Rules.MINE)
	game.construct(0,Rules.POWER,spot,[worker.id])
	var plant := _find(game,0,Rules.POWER)
	var cmd: State.Body = game.commander(0)
	cmd.hp -= 150.
	game.repair(0,[worker.id],cmd.id)
	check("Drone vẫn đang xây mỏ",worker.site==mine2)
	check("Máy phát được xếp vào hàng đợi",worker.queue.has(plant))
	check("Sửa Commander xếp sau máy phát",
		worker.queue.size()==2 and worker.queue[0]==plant and worker.queue[1]==cmd.id)
	var mine_done := false
	var power_start := false
	var mend_start := false
	for step in 4800:   # 240 giây mô phỏng
		game.tick(.05)
		if game.winner>=0:
			break
		if not mine_done:
			if game.bodies[mine2].complete():
				mine_done = true
			continue
		if not power_start:
			power_start = worker.site==plant
		elif plant>=0 and game.bodies[plant].complete() and worker.mend==cmd.id:
			mend_start = true
			break
	check("Mỏ xây xong",mine_done)
	check("Drone tự chuyển sang máy phát sau khi xong mỏ",power_start)
	check("Drone tự chuyển sang sửa Commander sau khi xong máy phát",mend_start)
	if mend_start:
		while game.winner<0 and worker.mend>=0:
			game.tick(.05)
		check("Commander được sửa đầy máu",cmd.hp>=cmd.maximum-.01,"HP=%f/%f" % [cmd.hp,cmd.maximum])
		check("Hàng đợi trống sau khi hết việc",worker.queue.is_empty())

	# ---------- Phần 3: thêm drone phụ vào công trình đang xây ----------
	game = State.new(0,0)
	var lead: State.Body = game.bodies[game.drones(0)[0]]
	var helper: State.Body = game.bodies[game.drones(0)[1]]
	game.construct(0,Rules.MINE,game.deposits[0],[lead.id])
	var mine3 := _find(game,0,Rules.MINE)
	var joined := game.assist(0,[helper.id],mine3)
	check("Drone phụ nhận việc ngay, không xếp hàng",joined==1 and helper.site==mine3)
	var site: State.Body = game.bodies[mine3]
	check("Công trường có 2 drone",site.builders.has(lead.id) and site.builders.has(helper.id),
		"builders=%d" % site.builders.size())
	var done3 := false
	for step in 1200:   # 60 giây
		game.tick(.05)
		if site.complete():
			done3 = true
			break
	check("Mỏ xong nhanh hơn với 2 drone",done3 and game.time<8.,"xong sau %fs" % game.time)
	check("Cả hai drone rảnh sau khi xong",lead.site<0 and helper.site<0 and lead.queue.is_empty() and helper.queue.is_empty())
	print("Kết quả: %d lỗi" % fails)
	quit(1 if fails>0 else 0)
