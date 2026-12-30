shader_type spatial;
render_mode cull_disabled;

uniform vec3 paint : source_color;
uniform vec3 glow : source_color;
uniform float rough;
uniform float metal;
uniform mat4 world_to_dock;
uniform vec4 shore; // min.xz, max.xz của cụm nhà trong hệ trục xưởng
uniform vec4 slip;
varying vec3 local;
varying vec3 eye;

void vertex() {
	local = (world_to_dock * MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	eye = (world_to_dock * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
}

void fragment() {
	// Chiếu tia nhìn xuống mặt biển. Dừng ở hàng nhà để phần đỉnh
	// của tháp không hiện lại phía trên căn cứ khi camera hạ thấp.
	vec3 ray = local - eye;
	if (local.y > 0.0) {
		float water = local.y / max(-ray.y, 0.01);
		vec2 target = (shore.xy + shore.zw) * 0.5 - local.xz;
		float closest = dot(target, ray.xz) / max(dot(ray.xz, ray.xz), 0.001);
		vec2 p = local.xz + ray.xz * clamp(closest, 0.0, water);
		vec2 inside = min(p - shore.xy, shore.zw - p);
		vec2 outside = max(slip.xy - p, p - slip.zw);
		float fade = smoothstep(0.0, 5.0, min(min(inside.x, inside.y), max(outside.x, outside.y)));
		// Dùng chung mẫu cho mọi lớp vỏ để các mặt sau không che trở lại.
		float pattern = fract(52.982 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711, 0.00584))));
		if (pattern < 0.90 * fade) discard;
	}
	ALBEDO = paint * COLOR.rgb;
	EMISSION = glow;
	METALLIC = metal;
	ROUGHNESS = rough;
	if (!FRONT_FACING) NORMAL = -NORMAL;
}
