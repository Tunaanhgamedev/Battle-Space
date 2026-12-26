shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
uniform vec4 tint : source_color;
uniform float age;
uniform float strength;
uniform float emission_scale = 1.0;
uniform int style;
void fragment(){
	vec2 p = UV*2.-1.;
	float r = length(p);
	float a = atan(p.y,p.x+0.00001);
	if(style==5){
		float tick_age = max(0.,age-.2);
		float pulse = fract(tick_age*4.);
		float rim = 1.-smoothstep(.004,.022,abs(r-.96));
		float inner = (1.-smoothstep(.003,.018,abs(r-.64)))*.32;
		float ripple = (1.-smoothstep(.0,.085,abs(r-pulse*.96)))*(1.-pulse*.42);
		float wave2 = .15*pow(max(0.,sin(22.*r-tick_age*12.56637)),4.);
		float core = .05+.09*pow(clamp(r/.96,0.,1.),2.1)+.08*(1.-smoothstep(0.,.32,r));
		float body = core+wave2+inner+ripple*.54;
		float heartbeat = 1.+.36*exp(-5.*pulse);
		ALBEDO = mix(tint.rgb,vec3(.55,1.,.96),ripple*.45+rim*.25);
		EMISSION = ALBEDO*(rim*1.4+ripple*1.15+wave2*.9+.28)*heartbeat*emission_scale;
		ALPHA = clamp(body+rim,0.,1.)*strength*(1.-smoothstep(.97,1.,r));
	}else{
		float wave = sin(32.*r-7.*age+4.*a);
		float ring = 1.-smoothstep(.005,.025,abs(r-.92));
		float body = .04 + .09*pow(r,3.);
		if(style==1){
			body += .5*pow(max(0.,wave),6.) + .22*pow(max(0.,sin(68.*r+7.*a-10.*age)),10.);
		}else if(style==2){
			body = .36+.26*sin(5.*p.y+age)*cos(p.x*9.-age)+.12*wave;
		}else if(style==3){
			body += step(.76,r)*step(.83,cos(36.*a-age*2.))*.8;
		}else if(style==4){
			body += .065*sin(46.*r-age*9.);
		}
		ALBEDO = tint.rgb;
		EMISSION = tint.rgb*(ring+.25)*emission_scale;
		ALPHA = clamp(body+ring,0.,1.)*strength*(1.-smoothstep(.94,1.,r));
	}
}