uniform vec3 valley : source_color;
uniform vec3 highland : source_color;
uniform vec3 stone : source_color;
uniform vec3 deep : source_color;
uniform vec3 lagoon : source_color;
uniform sampler2D surface_noise : repeat_enable, filter_linear_mipmap;

varying vec3 world;
varying vec3 weights;

void vertex() {
	world = VERTEX;
	// Project in world space so the material stays continuous across cube faces.
	vec3 w = abs(normalize(VERTEX));
	w *= w;
	w *= w;
	weights = w / dot(w, vec3(1.0));
}

vec4 surface(vec3 p) {
	return texture(surface_noise,p.zy)*weights.x
		+ texture(surface_noise,p.xz)*weights.y
		+ texture(surface_noise,p.yx)*weights.z;
}

void fragment() {
	float h = UV.x * .5;
	float distance_m = length(VERTEX);
	float near_view = 1. - smoothstep(90.,480.,distance_m);
	float aa = clamp(fwidth(h)*.55,.015,.55);
	float rim = 1. - clamp(dot(NORMAL, VIEW),0.,1.);
	vec4 regions = surface(world*.0046);
	vec4 detail = vec4(.5);
	if (near_view > 0.) {
		detail = mix(detail,surface(world*.024),near_view);
	}
	float mottling = .65*regions.r + .35*detail.a;
	vec3 c;
	if (h < 0.) {
		float depth = -h;
		float shallow = exp(-depth*.62);
		c = mix(deep*.83, lagoon, shallow);
		c *= .84 + .32*regions.a;
		if (near_view > 0.) {
			// Two independent currents break up the crests without moving the coastline.
			vec3 flow = vec3(.012,.008,-.016)*TIME;
			vec4 swell = surface(world*vec3(.031,.068,.042)+flow+.14*(regions.rab-.5));
			vec4 chop = surface(world*vec3(.105,.068,.086)-flow.yzx*1.4+.05*(swell.rab-.5));
			float crest = .52*swell.r + .30*chop.a + .18*swell.b;
			float glint = smoothstep(.54,.82,crest);
			c += vec3(.44,.81,.95) * near_view * (.15*glint + .28*glint*glint*glint);
			c *= 1. + (crest-.5)*.54*near_view;
			float caustic = (1.-smoothstep(.01,.105,swell.g+.10*(chop.r-.5)));
			c += vec3(.14,.47,.46)*caustic*shallow*near_view*.41;
			float wash = depth + (swell.a-.5)*.45 + (chop.r-.5)*.24;
			float surf = 1.-smoothstep(.06,.55,wash);
			float lace = smoothstep(.27,.65,swell.r*.45 + chop.b*.55 + surf*.39);
			float breaker = 1.-smoothstep(.012,.10+aa,abs(wash-.21-.09*sin(TIME*1.7+detail.a*7.)));
			float foam = clamp(surf*lace*.77 + breaker*lace*.64,0.,1.);
			c = mix(c,vec3(.87,.98,1.),foam*near_view);
#ifndef LITE
			NORMAL = normalize(NORMAL+vec3((swell.ra+chop.ba-1.)*.18,0.)*near_view);
#endif
		}
	} else {
		vec4 grit = vec4(.5);
		if (near_view > 0.) {
			grit = surface(world*.106 + vec3(.31,.71,.27));
		}
		float rough = .56*detail.r + .27*grit.r + .17*detail.b;
		float mask = .45*regions.a + .35*detail.r + .2*grit.a;
		float rock = smoothstep(.54,.75,mask + .51*UV.y);
		float cracks = 1.-smoothstep(.015,.11, detail.g+.08*(grit.r-.5));
		float chips = smoothstep(.55,.80,grit.r*.74 + grit.b*.26);
		float bands = smoothstep(.23,.82,mottling+.06*h);
		c = mix(valley,highland,bands);
		vec3 rock_color = mix(stone,highland,.18+.3*detail.a);
		c = mix(c,rock_color,max(rock,smoothstep(.23,.72,UV.y)));
		float beach = 1.-smoothstep(.14,.92,h + .72*(rough-.5));
		c = mix(c,mix(vec3(.87,.72,.49),highland,.24),beach);
		c = mix(c,vec3(.84,.89,.93),smoothstep(14.,29.,h+3.*(detail.r-.5)));
		float shade = .84 + (rough-.5)*.49 + (detail.b-.5)*.13;
		shade += near_view*((grit.b-.5)*.13 + chips*.13 - cracks*(.05+.23*rock));
		c *= shade;
		c *= mix(.67,1.,smoothstep(0.,.28,h));
	}
#ifndef LITE
	ROUGHNESS = h < 0. ? .31 : .98;
	SPECULAR = h < 0. ? .63 : .24;
#endif
	float edge = 1.-smoothstep(0.,.045+aa,abs(h));
	c = mix(c,vec3(.75,.91,.93),edge*mix(.32,.59,near_view));
	ALBEDO = c;
	EMISSION = c*.11 + vec3(.09,.43,.78)*rim*rim*rim*rim*.78;
}
