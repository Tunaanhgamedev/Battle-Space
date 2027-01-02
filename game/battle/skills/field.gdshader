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
	}else if(style>=6){
		float outer_rim = 1.-smoothstep(.005,.028,abs(r-.93));
		float mid_rim = (1.-smoothstep(.004,.024,abs(r-.66)))*.65;
		float core_glow = (1.-smoothstep(0.,.34,r))*.52;
		float pulse_r = fract(age*1.15);
		float sweep = (1.-smoothstep(0.,.075,abs(r-pulse_r*.93)))*(1.-pulse_r*.5);
		float ornament = 0.0;
		vec3 accent = vec3(1.0);
		if(style==6){
			// Arcane / Runic Astrolabe Matrix
			float ticks = smoothstep(.78,.93,r)*step(.72,cos(24.*a+age*2.2))*.75;
			float hex_star = (1.-smoothstep(.008,.045,abs(r-(.52+.11*cos(6.*a-age*2.4)))))*.85;
			float inner_glyph = smoothstep(.24,.36,r)*(1.-smoothstep(.36,.42,r))*step(.55,cos(12.*a-age*3.5))*.7;
			ornament = ticks + hex_star + inner_glyph;
			accent = vec3(.86,.78,1.);
		}else if(style==7){
			// Solar / Divine Sunburst Corona
			float rays16 = pow(max(0.,cos(8.*a-age*1.4)),6.)*(1.-smoothstep(.15,.94,r))*.78;
			float rays_fine = pow(max(0.,cos(16.*a+age*1.1)),10.)*smoothstep(.35,.92,r)*.62;
			float halo = (1.-smoothstep(.004,.03,abs(r-.44)))*.72;
			ornament = rays16 + rays_fine + halo;
			accent = vec3(1.,.93,.72);
		}else if(style==8){
			// Molten Plasma / Tectonic Crater
			float cracks = pow(max(0.,cos(7.*a+sin(r*9.-age*4.)*1.6)),10.)*(1.-smoothstep(.12,.92,r))*.85;
			float shock2 = (1.-smoothstep(0.,.055,abs(r-fract(age*1.7+.45)*.92)))*.65;
			ornament = cracks + shock2;
			accent = vec3(1.,.82,.58);
		}else{
			// Tempest / Cyclone Vortex
			float blades = pow(max(0.,.5+.5*sin(18.*r-5.*a-age*9.5)),5.)*smoothstep(.14,.92,r)*.78;
			float counter = pow(max(0.,.5+.5*cos(26.*r+4.*a-age*7.)),7.)*.38;
			ornament = blades + counter;
			accent = vec3(.78,1.,.98);
		}
		float total = core_glow*.45 + mid_rim*.85 + outer_rim + sweep*.65 + ornament*.88;
		float hot = clamp(outer_rim*.45 + ornament*.38 + core_glow*.5 + sweep*.35, 0., 1.);
		vec3 base_c = pow(tint.rgb, vec3(1.12));
		vec3 col = mix(base_c, accent, hot*.38);
		ALBEDO = col;
		EMISSION = col*(.32 + outer_rim*1.15 + ornament*1.05 + sweep*.85 + core_glow*.85)*emission_scale;
		ALPHA = clamp(total*.64,0.,1.)*strength*(1.-smoothstep(.94,1.,r));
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
