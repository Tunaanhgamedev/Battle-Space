shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
uniform float age;
uniform float opacity;
void fragment() {
	float bands = pow(.5+.5*sin(UV.x*75.3982 + UV.y*7. - age*6.),5.);
	float foam = pow(.5+.5*cos(UV.y*32.+age*9.+sin(UV.x*18.8496)),8.);
	ALBEDO = vec3(.02,.44,.95);
	EMISSION = vec3(.1,.9,1.)*(bands+foam);
	ALPHA = opacity*(.1+.46*bands+.2*foam);
}