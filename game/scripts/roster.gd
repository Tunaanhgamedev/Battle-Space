extends RefCounted
# Distances and speeds are surface metres. Attack channels correspond to GLB clips.
const VANGUARD := 0
const MELEE_REACH := 2.8 # từ tâm Vanguard tới mép va chạm mục tiêu
# Kiếm chỉ có tầm, chu kỳ và sát thương. Không có tốc độ đạn.
const UNITS = [
	{"id":"vanguard", "role":"Đột kích cận chiến", "speed":7.4, "width":2.0, "height":2.0, "alt":0.0,
	 "weapons":{"ground":[MELEE_REACH, .90, 145]}},
	{"id":"skyguard", "role":"Phòng không", "speed":6.5, "width":1.9, "height":1.7, "alt":0.0,
	 "weapons":{"air":[32.0, 0.9, 52, 28.0]}},
	{"id":"earthbreaker", "role":"Pháo tầm xa", "speed":5.2, "width":2.65, "height":1.8, "alt":0.0,
	 "weapons":{"ground":[50.0, 1.4, 98, 25.0]}},
	{"id":"gemini", "role":"Đất + Không", "speed":8.3, "width":2.15, "height":1.4, "alt":0.0,
	 "weapons":{"ground":[24.0, 0.7, 33, 38.0], "air":[29.0, 1.0, 43, 30.0]}},
	{"id":"falcon", "role":"Không đối đất", "speed":11.8, "width":3.2, "height":0.9, "alt":3.9,
	 "weapons":{"ground":[26.0, 0.5, 26, 43.0]}},
]
const START = [Vector2(-12,2.9),Vector2(-6.1,5.1),Vector2(.45,3.95),Vector2(7.1,5.0),Vector2(13.55,3.6)]
const TARGETS = [
	[Vector2(-16,-8), "ground"], [Vector2(-8.5,-11.5), "air"],
	[Vector2(-.1,-10.5), "ground"], [Vector2(8.9,-9.4), "air"],
	[Vector2(16.4,-7.8), "ground"], [Vector2(-4.25,-25.5), "ground"],
]
