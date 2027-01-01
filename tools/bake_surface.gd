extends SceneTree

# A single seamless, mipmapped data texture shared by all four worlds.
const SIZE := 512

func layer(seed_value: int, period: float, octaves: int, cells := false) -> Image:
	var noise := FastNoiseLite.new()
	noise.seed = seed_value
	noise.frequency = 1.0 / period
	noise.fractal_octaves = octaves
	noise.fractal_gain = 0.53
	if cells:
		noise.noise_type = FastNoiseLite.TYPE_CELLULAR
		noise.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
		noise.cellular_distance_function = FastNoiseLite.DISTANCE_EUCLIDEAN
		noise.domain_warp_enabled = true
		noise.domain_warp_amplitude = 8.0
		noise.domain_warp_frequency = 0.04
	return noise.get_seamless_image(SIZE,SIZE,false,false,0.18)

func _initialize() -> void:
	var soil := layer(74,81.,6)
	var cracks := layer(183,31.,1,true)
	var gravel := layer(35,7.,3)
	var drift := layer(261,133.,4)
	var result := Image.create_empty(SIZE,SIZE,false,Image.FORMAT_RGBA8)
	for y in SIZE:
		for x in SIZE:
			result.set_pixel(x,y,Color(soil.get_pixel(x,y).r,cracks.get_pixel(x,y).r,
				gravel.get_pixel(x,y).r,drift.get_pixel(x,y).r))
	result.generate_mipmaps()
	var texture := ImageTexture.create_from_image(result)
	var err := ResourceSaver.save(texture,"res://shaders/surface_noise.res",ResourceSaver.FLAG_COMPRESS)
	print("Surface texture ",error_string(err))
	quit(err)
