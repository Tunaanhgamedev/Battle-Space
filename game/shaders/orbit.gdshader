shader_type sky;

float hash(vec2 p) {
    vec3 p3 = fract(p.xyx * vec3(0.1031,0.1030,0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y)*p3.z);
}

float stars(vec2 p) {
    vec2 id = floor(p);
    float f = hash(id);
    vec2 offset = vec2(hash(id+61.1),hash(id+78.6))*.75+.125;
    float radius = .013 + pow(f,16.)*.046;
    return (1.-smoothstep(0.,radius,length(fract(p)-offset))) * smoothstep(.71,1.,f);
}

void sky() {
    vec3 d = EYEDIR;
    vec2 p = SKY_COORDS * vec2(2.,1.);
    float dust = abs(d.x*.44 + d.y*.83 - d.z*.24 + .15*sin(d.z*6.) + .1);
    vec3 col = mix(vec3(.011,.025,.07),vec3(.072,.15,.26),exp(-dust*4.));
    col += vec3(.19,.25,.43)*exp(-dust*14.)*.29;
    col += vec3(.74,.89,1.)*(stars(p*106.)+stars(p*241.)*.68);
    vec3 moon_dir = normalize(vec3(-.41,-.56,-.9));
    float r = length(d-moon_dir)/.069;
    vec3 n = (d - moon_dir)/.069 - moon_dir*sqrt(max(0.,1.-r*r));
    float l = max(0.,dot(normalize(n),normalize(vec3(-1.,.78,-.23))));
    float band = .90 + .07*sin(dot(n,vec3(8.,30.,2.))) + .03*sin(n.y*54.);
    col += vec3(.025,.09,.16)*exp(-3.*abs(r-1.));
    vec3 moon = mix(vec3(.055,.10,.16),vec3(.57,.81,1.)*band,pow(l,.65));
    col = mix(col,moon,1.-smoothstep(.974,1.,r));
    COLOR = col;
}
