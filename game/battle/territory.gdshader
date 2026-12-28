shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
uniform float strength = 0.;
uniform vec3 strike;
uniform float age = 1.;
varying vec3 local_pos;
void vertex(){ local_pos = VERTEX; }
void fragment(){
	if (local_pos.y < -1.35) discard;
	vec2 p = vec2(UV.x * 48., UV.y * 24.);
	vec2 s = vec2(1.,1.73205);
	vec2 a = mod(p,s)-s*.5;
	vec2 b = mod(p+s*.5,s)-s*.5;
	vec2 h = abs(dot(a,a)<dot(b,b)?a:b);
	float edge = smoothstep(.46,.5,max(h.x,dot(h,vec2(.5,.866))));
	float rim = pow(1.-abs(dot(NORMAL,VIEW)),3.);
	float wave = (1.-smoothstep(0.,.75,abs(length(local_pos-strike)-age*12.)))*max(0.,1.-age*2.);
	ALBEDO = vec3(.12,.85,1.)*(.25+edge+rim+3.*wave);
	ALPHA = strength*(.1+.12*edge+.22*rim+.4*wave);
}
