shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

void fragment() {
	// Viền trắng mảnh, xanh cyan nhạt dần về phía chuôi kiếm.
	float rim = smoothstep(0.87, 1.0, UV.x);
	vec3 plasma = mix(vec3(0.005, 0.70, 1.0), vec3(0.14, 1.0, 1.0), rim);
	ALBEDO = plasma;
	EMISSION = plasma * (0.65 + rim);
	ALPHA = UV.y * (0.025 + 0.50 * UV.x + 0.475 * rim);
}
