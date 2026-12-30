extends SceneTree
## godot --headless --path game --script ../tools/test_station.gd
const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
const STEP := .05
var failures := 0

func check(label: String, ok: bool) -> void:
	if not ok:
		failures += 1
	print(("PASS " if ok else "FAIL ") + label)

func _initialize() -> void:
	var sim := State.new(0,0)
	var tower := sim.bodies[sim._spawn(0,R.REPAIR,sim.local(0,Vector2(50,0)))] as State.Body
	var b := sim.bodies[sim._spawn(0,R.POWER,sim.local(0,Vector2(60,0)))] as State.Body
	sim.tick(STEP) # Việc mới xuất hiện ngay sau lượt quét khi trạm rảnh.
	b.hp -= 100.
	var hp := b.hp
	sim.tick(STEP)
	sim.tick(STEP)
	check("Nhận sửa và hồi trong 0,1 giây",tower.service_active and tower.service_target==b.id and b.hp==hp+25.)
	check("Phát tín hiệu khi đang mở",tower.installation.phase==State.Installation.OPENING)
	for i in 14:
		sim.tick(STEP)
	check("Không tăng tốc độ hồi",b.hp==hp+25.)
	var site := sim.bodies[sim._spawn(0,R.DEPOT,sim.local(0,Vector2(41,0)),true)] as State.Body
	sim.direct_stations(0,[tower.id],site.id)
	sim.tick(STEP)
	check("Đổi lệnh phụ xây ngay",tower.service_target==site.id and tower.service_active and site.built>0.)
	var built := site.built
	var health := site.hp
	sim.demolish(0,site.id)
	sim.tick(STEP)
	check("Phụ dỡ công trường, không xây tiếp",site.built==built and site.hp==health and is_equal_approx(site.demolish_progress,STEP*1.4/sim.demolish_seconds(site)))
	sim.cancel(0,site.id)
	sim.tick(STEP)
	check("Hủy dỡ thì tiếp tục xây",site.demolish_progress==0. and site.built>built)
	sim.direct_stations(0,[tower.id],b.id)
	sim.tick(STEP)
	check("Nhận sửa khi đang chờ nhịp HP",tower.service_active and tower.service_target==b.id)
	b.hp=b.maximum
	sim.demolish(0,b.id)
	sim.direct_stations(0,[tower.id],site.id)
	sim.direct_stations(0,[tower.id],b.id)
	sim.tick(STEP)
	check("Chỉ định phụ dỡ công trình đầy HP",tower.service_target==b.id and is_equal_approx(b.demolish_progress,STEP*1.4/sim.demolish_seconds(b)))
	sim.cancel(0,b.id)
	sim.tick(STEP)
	check("Bỏ mục tiêu đã hủy dỡ",tower.service_target!=b.id)
	var other := State.new(0,0)
	var station := other.bodies[other._spawn(0,R.REPAIR,other.local(0,Vector2(50,0)))] as State.Body
	var job := other.bodies[other._spawn(0,R.POWER,other.local(0,Vector2(60,0)))] as State.Body
	other.tick(STEP)
	other.demolish(0,job.id)
	other.tick(STEP)
	other.tick(STEP)
	check("Tự phụ dỡ sau tối đa 0,1 giây",station.service_active and station.service_target==job.id and job.demolish_progress>2.*STEP/other.demolish_seconds(job))
	var second := other.bodies[other._spawn(0,R.REPAIR,other.local(0,Vector2(70,0)))] as State.Body
	var progress := job.demolish_progress
	other.tick(STEP)
	check("Hai trạm cộng dồn",is_equal_approx(job.demolish_progress-progress,1.8*STEP/other.demolish_seconds(job)))
	second.stunned=other.time+1.
	progress=job.demolish_progress
	other.tick(STEP)
	check("Trạm bị choáng không phụ dỡ",is_equal_approx(job.demolish_progress-progress,1.4*STEP/other.demolish_seconds(job)))
	for i in 75:
		other.tick(STEP)
	check("Hoàn tất tháo dỡ và nhả mục tiêu",not other.bodies.has(job.id) and station.service_target<0 and second.service_target<0)
	var far := other.bodies[other._spawn(0,R.POWER,other.local(0,Vector2(100,0)))] as State.Body
	far.hp -= 100.
	for i in 3:
		other.tick(STEP)
	check("Bỏ qua ngoài tầm 22 m",station.service_target<0 and second.service_target<0 and far.hp==far.maximum-100.)
	var ally := other.bodies[other._spawn(0,R.POWER,other.local(0,Vector2(35,0)))] as State.Body
	ally.hp -= 100.
	other.sides[0].power=3.
	other._stations(0)
	check("Thiếu điện không phát nhịp hồi",ally.hp==ally.maximum-100. and not station.service_active)
	other.sides[0].power=40.
	other.direct_stations(0,[station.id],ally.id)
	other._stations(0)
	check("Trừ 4 điện cho mỗi 25 HP",other.sides[0].power==36. and ally.hp==ally.maximum-75.)
	other.time+=.1
	other._stations(0)
	check("Quét lại không phát thêm nhịp",other.sides[0].power==36. and ally.hp==ally.maximum-75.)
	other.time+=.9
	other._stations(0)
	check("Nhịp kế tiếp sau 1 giây",other.sides[0].power==32. and ally.hp==ally.maximum-50.)
	ally.hp=ally.maximum
	other.tick(STEP)
	other.upgrade(0,ally.id)
	other.tick(STEP)
	other.tick(STEP)
	check("Phụ nâng cấp trong 0,1 giây",station.service_active and station.service_target==ally.id and is_equal_approx(ally.upgrade_speed,1.4))
	print("Station failures=",failures)
	quit(1 if failures else 0)
