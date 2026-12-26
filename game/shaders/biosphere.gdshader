shader_type spatial;
render_mode diffuse_lambert;

uniform vec3 valley : source_color;
uniform vec3 highland : source_color;
uniform vec3 stone : source_color;
uniform vec3 deep : source_color;
uniform vec3 lagoon : source_color;
varying vec3 world;

float grain(vec3 p) {
    p = fract(p * 0.1031);
    p += dot(p, p.yzx + 33.33);
    return fract((p.x+p.y)*p.z);
}
float field(vec3 p) {
    vec3 u = fract(p);
    vec3 f = floor(p);
    u = u*u*(3.0-2.0*u);
    return mix(mix(mix(grain(f),grain(f+vec3(1,0,0)),u.x),
                   mix(grain(f+vec3(0,1,0)),grain(f+vec3(1,1,0)),u.x),u.y),
               mix(mix(grain(f+vec3(0,0,1)),grain(f+vec3(1,0,1)),u.x),
                   mix(grain(f+vec3(0,1,1)),grain(f+vec3(1,1,1)),u.x),u.y),u.z);
}
void vertex() {
    world = VERTEX;
}
void fragment() {
    float h = UV.x * 0.5;
    float slope = UV.y;
    float rim = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0), 4.0);
    float dist = length(VERTEX) * 0.5;
    // Fade subpixel features before skipping their eight-corner noise samples.
    float micro = .5;
    if (dist < 480.) {
        micro = mix(field(world*.51), .5, smoothstep(180.,480.,dist));
    }
    float wide = field(world*0.073);
    float breakup = .5;
    if (dist < 850.) {
        breakup = mix(field(.21*world+wide*3.), .5, smoothstep(400.,850.,dist));
    }
    vec3 c;
    if (h<0.) {
        float wave = sin(dot(world,vec3(.81,.65,.37))*2.6 + TIME*1.9+wide*7.+breakup*10.);
        float ripple = sin(dot(world,vec3(-.3,.81,.96))*4.1+TIME*2.45+micro*6.+breakup*8.);
        float foam = (1.-smoothstep(.05,.32,abs(h+.08*wave)))*(.50+.23*ripple);
        c = mix(deep,lagoon,exp(h*.76));
        c += vec3(.45,.91,1.)*(foam+.13*smoothstep(1.45,1.99,wave+ripple)*(1.-smoothstep(50.,200.,dist)));
        ROUGHNESS = .31;
        SPECULAR = .63;
    } else {
        c = mix(valley,highland,clamp(.72*wide+.037*h+.12*micro,0.,1.));
        c = mix(vec3(.75,.61,.37),c,smoothstep(.18,.97,h));
        c = mix(c,stone,smoothstep(.31,.83,slope));
        c = mix(c,vec3(.81,.85,.88),smoothstep(15.,30.,h));
        float grit = .5;
        if (dist < 135.) {
            grit = mix(.5,field(world*2.65),1.-smoothstep(48.,135.,dist));
        }
        float pockets = smoothstep(.58,.74,breakup+.17*micro);
        c *= .56+.16*wide+.16*micro+.13*grit-.1*pockets;
        c += .025*smoothstep(.68,.71,grit+breakup*.12);
        vec3 facet = normalize(cross(dFdx(VERTEX),dFdy(VERTEX)));
        NORMAL = normalize(mix(NORMAL,facet*sign(dot(facet,NORMAL)),.34));
        ROUGHNESS = .98;
    }
    ALBEDO = c;
    EMISSION = c*.09+vec3(.10,.50,.78)*rim*.68;
}
