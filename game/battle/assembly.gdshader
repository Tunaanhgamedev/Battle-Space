shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never;

uniform vec3 up;
uniform float floor_level;
uniform float height;
uniform float progress : hint_range(0.0, 1.0);
varying float level;

void vertex() {
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	level = (dot(world, up) - floor_level) / height;
}

void fragment() {
	if (level > progress) discard;
	float edge = 1.0 - smoothstep(0.0, 0.035, progress - level);
	float rim = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0);
	float scan = 0.5 + 0.5 * cos(level * 150.0);
	ALBEDO = vec3(0.03, 0.82, 1.0) * (0.8 + rim + scan * 0.25) + vec3(0.52, 1.0, 1.0) * edge;
	ALPHA = 0.38 + 0.34 * rim + 0.28 * edge;
}
