extends RefCounted
## Đồng hồ dùng chung cho trận chiến, bãi tập và hoạt ảnh Vanguard.
const CLIP := .5
const SPEED := .90 # 45% của clip rơi đúng bước thứ 5 (mỗi bước 50 ms).
const CONTACT := CLIP*.45/SPEED
const SPRINT := 1.42
var started := -100.
var victim := -1
var stride := 0.
var step_length := 0.
var previous := Vector3.ZERO
var lunge := 0.

func begin(now: float,target: int,gap: float) -> void:
	started = now
	victim = target
	lunge = clampf(gap-1.,0.,2.7)

func cancel() -> void:
	victim = -1
	started = -100.
	step_length = 0.
