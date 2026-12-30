extends RefCounted
## Bộ điều khiển chung. Mô phỏng điều khiển các tư thế bằng sample(), các lớp
## độc lập dùng run()/trigger() và trả quyền cho tư thế nền khi kết thúc.
enum { IDLE, MOVING, PRODUCING, DEPLOYING, FOLDING, FIRING, LAUNCHING, RELOADING, MINING, LOADING, SUBMERGED, RADAR_ACTIVE, DYING }
const LOOPS := {"idle_loop":IDLE,"move_loop":MOVING,"produce_loop":PRODUCING,"mine_loop":MINING,
	"power_loop":PRODUCING,"load_loop":LOADING,"submerged_loop":SUBMERGED,"radar_loop":RADAR_ACTIVE,
	"combat_idle_loop":IDLE,"charge_loop":LOADING,"full_charge_loop":LOADING,
	"fill_loop":LOADING,"overflow_loop":IDLE,"shield_active_loop":RADAR_ACTIVE,
	"recharge_loop":RELOADING,"assist_loop":PRODUCING}
const ACTIONS := {"deploy":DEPLOYING,"fold":FOLDING,"reload_bay":RELOADING,"death_crash":DYING}
const MIN_SPEED := .15
static var logging := "--animation-log" in OS.get_cmdline_user_args()

var player: AnimationPlayer
var state := IDLE
var clip := ""
var event := -1.
var base := ""
var base_speed := 1.
var pending := false
var phase := 0.
var base_state := IDLE

static func configure(ap: AnimationPlayer) -> void:
	if not ap.autoplay.is_empty():
		ap.autoplay = &""
	# Godot có thể bỏ hậu tố _loop khi nhập glTF. Đổi tên trên thư viện
	# của riêng instance để không đổi tên clip của PackedScene dùng chung.
	for lib_name in ap.get_animation_library_list():
		var source := ap.get_animation_library(lib_name)
		var canonical: AnimationLibrary
		for name in source.get_animation_list():
			var key := String(name)+"_loop"
			if LOOPS.has(key) and not source.has_animation(key):
				if not canonical:
					canonical = source.duplicate(false)
				canonical.rename_animation(name,key)
		if canonical:
			ap.remove_animation_library(lib_name)
			ap.add_animation_library(lib_name,canonical)
	if ap.is_playing():
		ap.stop()
	for key in ap.get_animation_list():
		var animation := ap.get_animation(key)
		var mode := Animation.LOOP_LINEAR if LOOPS.has(String(key).get_file()) else Animation.LOOP_NONE
		if animation.loop_mode!=mode:
			animation.loop_mode = mode

# Phải gọi trước add_child để _ready của GLB không tự khởi chạy clip.
static func prepare(root: Node) -> AnimationPlayer:
	var first: AnimationPlayer
	for ap: AnimationPlayer in root.find_children("*","AnimationPlayer",true,false):
		configure(ap)
		ap.set_meta(&"animation_prepared",true)
		if not first:
			first = ap
	for fx: GPUParticles3D in root.find_children("*","GPUParticles3D",true,false):
		fx.emitting = false
	return first

func _init(ap: AnimationPlayer, sampled:=true) -> void:
	player = ap
	if not player:
		return
	# prepare() đã chuẩn hóa các rig thủ công trước khi chúng vào cây.
	# Các lớp ghép sau đó (recoil / override_clips) có thư viện riêng.
	if not sampled or not player.has_meta(&"animation_prepared"):
		configure(player)
	if sampled:
		player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	else:
		player.animation_finished.connect(_finished)

func _enter(key: String,stamp: float,force:=false,blend:=0.) -> bool:
	if not player or key.is_empty() or not player.has_animation(key):
		return false
	if force or key!=clip or stamp!=event:
		clip = key
		event = stamp
		phase = 0.
		var name := key.get_file()
		state = LOOPS.get(name,ACTIONS.get(name,LAUNCHING if name.begins_with("launch_") else FIRING))
		base_state = state
		if force and player.assigned_animation==key:
			player.stop(true)
		player.play(key,blend)
		if logging:
			print("ANIM ",player.get_path() if player.is_inside_tree() else player.name," ",key," event=",stamp)
	return true

# Thời gian do mô phỏng cấp. Chỉ quấn thời gian cho clip được phép lặp.
# Khi giữ một tư thế cuối (cửa mở, quỳ ngắm), không phát lại hành động.
func sample(key: String,seconds: float,normalized:=false,stamp:=-1.) -> void:
	if not _enter(key,stamp):
		return
	var length := maxf(.001,player.current_animation_length)
	var at := seconds*length if normalized else seconds
	if LOOPS.has(clip.get_file()):
		at = fposmod(at,length)
	else:
		at = clampf(at,0.,length)
	player.seek(at,true)
	state = base_state

func cycle(key: String,delta: float,rate:=1.) -> void:
	var next := (phase if key==clip else 0.)+delta*rate
	sample(key,next)
	phase = next

func run(key: String,rate:=1.,blend:=0.) -> void:
	base = key
	base_speed = rate
	if not pending and _enter(key,-1.,false,blend):
		player.speed_scale = rate

func trigger(key: String,rate:=1.) -> void:
	if _enter(key,-1.,true):
		pending = true
		player.speed_scale = rate
		player.seek(0.,true)

func cancel_event() -> void:
	if pending and player:
		player.seek(player.current_animation_length,true)
		player.stop(true)
		_finished(clip)

func _finished(key: StringName) -> void:
	if key!=clip:
		return
	pending = false
	clip = ""
	state = IDLE
	base_state = IDLE
	if not base.is_empty():
		run(base,base_speed)

func transition(key: String,seconds: float) -> void:
	pending = false
	sample(key,seconds)
	if player:
		player.pause()

# Lớp độc lập trên cùng GLB. Lưu các track đã lọc theo cụm vũ khí một lần.
# Khôi phục trước pose nền ở khung tiếp theo để không giữ giật nòng/chớp lửa.
var layers := {}
var previous := {}

func clear_layers() -> void:
	state = base_state
	for part: Node3D in previous:
		part.transform = previous[part]
		if "Flash" in String(part.name):
			part.visible = false
	previous.clear()

func overlay(key: String,bank: String,age: float,accept: Callable) -> void:
	if not player or age<0. or not player.has_animation(key):
		return
	var anim := player.get_animation(key)
	if LOOPS.has(key):
		age = fposmod(age,maxf(.001,anim.length))
	elif age>=anim.length:
		return
	if state in [IDLE,MOVING,SUBMERGED,RADAR_ACTIVE]:
		state = LOOPS.get(key,ACTIONS.get(key,FIRING))
	var id := key+"/"+bank
	if not layers.has(id):
		var tracks := []
		var root := player.get_node(player.root_node)
		for i in anim.get_track_count():
			if anim.track_get_key_count(i)<2:
				continue
			var part := root.get_node_or_null(anim.track_get_path(i)) as Node3D
			if part and accept.call(String(part.name),bank):
				tracks.append([part,i])
		layers[id] = tracks
		if logging:
			print("ANIM layer ",id," tracks=",tracks.size())
	for track in layers[id]:
		var part: Node3D = track[0]
		var i: int = track[1]
		if not previous.has(part):
			previous[part] = part.transform
		if "Flash" in String(part.name):
			part.visible = true
		match anim.track_get_type(i):
			Animation.TYPE_POSITION_3D:
				part.position = anim.position_track_interpolate(i,age)
			Animation.TYPE_ROTATION_3D:
				part.quaternion = anim.rotation_track_interpolate(i,age)
			Animation.TYPE_SCALE_3D:
				part.scale = anim.scale_track_interpolate(i,age)
