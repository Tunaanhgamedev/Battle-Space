shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

varying vec3 world;
void vertex() {
    world = VERTEX;
}

void fragment() {
    vec3 p = normalize(world);
    vec3 c = COLOR.rgb;
    // The only painted surface is the practice range on the northern cap.
    if (p.y > .82) {
        vec2 pos = world.xz;
        float dist = length(pos);
        float edge = max(fwidth(dist),.001);
        float sector = atan(pos.y,pos.x) * 12.0;
        float circle = 1.-smoothstep(.025,.055+edge,abs(dist-19.));
        circle *= smoothstep(-.25,.0,cos(sector));
        float arcs = (1.-smoothstep(.010,.055+edge,abs(dist-18.45))) * step(.73,cos(sector*2.));
        float blocks = (1.-smoothstep(.05,.09+edge,abs(dist-5.5))) * step(.4,cos(sector*.5));
        c = mix(c, vec3(.74,.87,.78), (circle+arcs+blocks)*.43/(1.+edge*3.));
    }
    float rim = pow(1.-max(dot(NORMAL,VIEW),0.), 4.);
    ALBEDO = c;
    ROUGHNESS = .95;
    EMISSION = vec3(.10,.53,.75)*rim*.8;
}
