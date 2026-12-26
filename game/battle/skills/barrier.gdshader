shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back;
uniform vec4 tint : source_color;
uniform float strength;
uniform float age;
uniform float charge = 0.0;
void fragment(){
	vec2 p=UV*vec2(25.,12.);
	vec2 tile=vec2(1.,1.73205);
	vec2 a=mod(p,tile)-tile*.5;
	vec2 b=mod(p+tile*.5,tile)-tile*.5;
	vec2 h=abs(dot(a,a)<dot(b,b)?a:b);
	float hex=max(dot(h,vec2(.5,.866025)),h.x);
	float rim=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),2.);
	float edge=smoothstep(.445,.485,hex);
	float pulse=.5+.5*cos(30.*UV.y-age*(6.+charge*8.));
	vec3 col=mix(tint.rgb,vec3(.88,1.,1.),charge*.45);
	ALBEDO=col;
	EMISSION=col*(.25+rim*(1.+charge*1.4)+edge*(.4+charge*.9));
	ALPHA=strength*clamp(.04+charge*.12+(.6+charge*.35)*rim+edge*(.2+.28*pulse+charge*.25),0.,1.);
}