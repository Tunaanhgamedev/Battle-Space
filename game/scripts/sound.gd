extends RefCounted
# Compact, locally synthesized cues. No samples or audio files are required.
var enabled := true
var sounds := {}
var pool: Array[AudioStreamPlayer] = []
var index := 0
var cue_frames := {}

func _init(root: Node) -> void:
	# Bộ trộn Dummy không có đầu ra khi mô phỏng nhanh. Xuất phim vẫn cần tiếng.
	if DisplayServer.get_name()=="headless" and AudioServer.get_driver_name()=="Dummy" and "--write-movie" not in OS.get_cmdline_args():
		return
	for i in 10:
		var voice := AudioStreamPlayer.new()
		root.add_child(voice)
		pool.append(voice)
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	for key in ["order","select","ground","artillery","air","hit","burst","deny"]:
		var length: float = {"order":.12,"select":.09,"ground":.18,"artillery":.38,"air":.3,"hit":.13,"burst":.48,"deny":.16}[key]
		var samples := PackedByteArray()
		var n := int(22050*length)
		samples.resize(n*2)
		var rumble := 0.0
		for k in n:
			var t := float(k)/22050
			var x := float(k)/n
			var noise := rng.randf_range(-1.,1.)
			rumble = lerpf(rumble,noise,.23)
			var value := 0.0
			match key:
				"select": value = sin(TAU*t*(570+220*x))*.28
				"order": value = sin(TAU*t*(830-216*x))*.32
				"deny": value = sin(TAU*t*168.)*.42
				"ground": value = .6*sin(TAU*(680*t - 293*t*x)) + .3*noise
				"air": value = rumble*1.4 + .24*sin(TAU*t*(198+448*x))
				"artillery","burst": value = rumble*1.45 + .55*sin(TAU*t*(106-49*x))
				"hit": value = .58*noise+.25*sin(TAU*t*135)
			var env := minf(1.,t*460.) * pow(1.-x,3.)
			samples.encode_s16(k*2,int(clampf(value*env,-1.,1.)*21000))
		var audio := AudioStreamWAV.new()
		audio.format = AudioStreamWAV.FORMAT_16_BITS
		audio.mix_rate = 22050
		audio.data = samples
		sounds[key] = audio

func cue(key: String) -> void:
	if not enabled or pool.is_empty():
		return
	# Nhiều nòng có thể khai hỏa cùng khung. Một mẫu âm trùng thời điểm
	# chỉ cần một giọng, tránh cắt và tạo lại hàng chục playback trong bộ trộn.
	var frame := Engine.get_process_frames()
	if cue_frames.get(key,-1)==frame:
		return
	cue_frames[key] = frame
	var voice := pool[index]
	index = (index+1)%pool.size()
	if voice.playing:
		voice.stop()
	if voice.stream!=sounds[key]:
		voice.stream = sounds[key]
	voice.volume_db = -10 if key!="hit" else -17
	voice.play()

func stop_all() -> void:
	for voice in pool:
		if is_instance_valid(voice):
			voice.stop()
			voice.stream = null
