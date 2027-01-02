extends RefCounted
## Dedicated ornate volumetric & ribbon VFX presets for all 86 historical Titan & Commander skills.
## Combines camera-billboarded volumetric plasma beams, 3D crescent slash waves, glowing light pillars,
## planet-hugging shockwave bands, sculpted 3D holo-blades, star-flares, and crisp energy lines inside
## SkillVisuals' single ImmediateMesh (zero extra scene nodes, zero idle overhead).

const S = preload("res://scripts/simulation.gd")

enum { PILLAR, VOLLEY, CUT, BEAM, SHIELD, SIGIL, WAVE, DASH, ARC, ORB, SPECIAL }
const PRESETS := {
	"orbital_pillar":[PILLAR,1],
	"divine_thunderstorm":[PILLAR,5],
	"heavenly_sword_severance":[PILLAR,1],
	"orbital_excalibur_drop":[PILLAR,1],
	"emp_spire_zone":[PILLAR,1],
	"astral_rune_cataclysm":[PILLAR,1],
	"sky_plasma_fire_sweep":[PILLAR,1],
	"halo_barrage":[VOLLEY,6],
	"artillery_rain":[VOLLEY,6],
	"arrow_rain_cyan":[VOLLEY,12],
	"lunar_sky_volley":[VOLLEY,10],
	"siege_missile_barrage":[VOLLEY,8],
	"sulde_rocket_salvo":[VOLLEY,18],
	"wide_rocket_rain":[VOLLEY,25],
	"sky_gate_barrage":[VOLLEY,16],
	"scarab_swarm_drop":[VOLLEY,15],
	"arena_spear_barrage":[VOLLEY,12],
	"shoulder_missile_burst":[VOLLEY,8],
	"twin_artillery_blast":[VOLLEY,2],
	"rotary_plasma_stream":[VOLLEY,20],
	"crescent_plasma_wave":[CUT,1],
	"eightfold_lightning_execution":[CUT,10],
	"paladin_arc_slash":[CUT,1],
	"dragon_glaive_arc":[CUT,1],
	"giant_dragon_slash_drop":[CUT,1],
	"excalibur_ground_wave":[CUT,1],
	"twin_blade_flurry":[CUT,8],
	"iron_bamboo_sweep":[CUT,1],
	"x_cross_plasma_slash":[CUT,2],
	"five_rings_slash_matrix":[CUT,10],
	"serrated_plasma_rend":[CUT,2],
	"homing_lance":[BEAM,1],
	"lunar_rail_arrow":[BEAM,1],
	"sarissa_shock_lance":[BEAM,1],
	"cobra_plasma_beam":[BEAM,1],
	"piercing_cyan_arrow":[BEAM,1],
	"iron_steed_plasma_flame_cone":[BEAM,1],
	"aegis_shield_turrets":[SHIELD,6],
	"hex_shield_nova":[SHIELD,6],
	"hex_dome_sanctuary":[SHIELD,6],
	"vergina_shield_rail":[SHIELD,16],
	"round_table_barrier":[SHIELD,12],
	"vitruvian_repair_sphere":[SHIELD,8],
	"optical_cloak_shimmer":[SHIELD,6],
	"siege_anchor_holo":[SIGIL,4],
	"holo_banner_aura":[SIGIL,6],
	"banner_drop_zone":[SIGIL,6],
	"lion_aura_overdrive":[SIGIL,12],
	"twin_holo_flags_aura":[SIGIL,8],
	"divine_conquest":[SIGIL,16],
	"hex_portal_volley":[SIGIL,12],
	"rotating_rune_circle":[SIGIL,12],
	"solar_burst":[WAVE,3],
	"aegis_divine_explosion":[WAVE,6],
	"lightning_ring_360":[WAVE,8],
	"ground_cone_slam":[WAVE,5],
	"seismic_crater_blast":[WAVE,8],
	"dragon_aura_slam":[WAVE,4],
	"red_hare_stomp_whirlwind":[WAVE,6],
	"iron_hero_ground_slam":[WAVE,8],
	"smoke_jam_arrow_zone":[WAVE,6],
	"moving_feather_tornado":[WAVE,8],
	"spiked_shield_dash":[DASH,3],
	"red_hare_transformation":[DASH,4],
	"red_hare_cavalry_dash":[DASH,5],
	"summon_iron_steed":[DASH,4],
	"iron_steed_jet_leap_slam":[DASH,4],
	"iaijutsu_void_dash":[DASH,3],
	"feathered_serpent_ascend":[DASH,4],
	"sky_serpent_blade_dive":[DASH,3],
	"wing_glide_mines":[DASH,3],
	"cyan_energy_chains":[SPECIAL,1],
	"chain_arc_lightning":[ARC,10],
	"broken_chain_burst":[SPECIAL,8],
	"plasma_ball_orb":[ORB,2],
	"arcane_orb_burst":[ORB,2],
	"drone_ravens":[SPECIAL,9],
	"triple_plasma_arrows":[SPECIAL,5],
	"energy_stakes_trap":[SPECIAL,9],
	"bach_dang_stake_field":[SPECIAL,16],
	"eight_orb_lightning_charge":[SPECIAL,8],
	"feathered_cyclone_wave":[SPECIAL,16],
	"aerial_feather_rain":[SPECIAL,24],
	"scarab_companion_orbit":[SPECIAL,3],
	"scarab_drones_overdrive":[SPECIAL,3],
}

static func has_preset(code: String) -> bool:
	return PRESETS.has(code) or code == "lightning_impact"

static func preset_kind(code: String) -> int:
	return int(PRESETS[code][0]) if PRESETS.has(code) else WAVE

static func shader_style(code: String) -> int:
	if code in ["orbital_pillar","solar_burst","halo_barrage","hex_dome_sanctuary","aegis_divine_explosion","aegis_shield_turrets","hex_shield_nova","banner_drop_zone","paladin_arc_slash","holo_banner_aura","divine_conquest","vergina_shield_rail","round_table_barrier","orbital_excalibur_drop","scarab_swarm_drop","scarab_companion_orbit","scarab_drones_overdrive"]:
		return 7
	if code in ["artillery_rain","twin_artillery_blast","seismic_crater_blast","ground_cone_slam","lion_aura_overdrive","siege_missile_barrage","shoulder_missile_burst","spiked_shield_dash","wide_rocket_rain","sulde_rocket_salvo","red_hare_transformation","red_hare_cavalry_dash","red_hare_stomp_whirlwind","sky_plasma_fire_sweep","iron_hero_ground_slam","summon_iron_steed","iron_steed_plasma_flame_cone","iron_steed_jet_leap_slam","arena_spear_barrage","broken_chain_burst"]:
		return 8
	if code in ["heavenly_sword_severance","crescent_plasma_wave","eight_orb_lightning_charge","lightning_ring_360","lightning_impact","eightfold_lightning_execution","bach_dang_stake_field","energy_stakes_trap","dragon_glaive_arc","dragon_aura_slam","giant_dragon_slash_drop","emp_spire_zone","plasma_ball_orb","chain_arc_lightning","smoke_jam_arrow_zone","optical_cloak_shimmer","moving_feather_tornado","serrated_plasma_rend","feathered_cyclone_wave","feathered_serpent_ascend","sky_serpent_blade_dive","aerial_feather_rain"]:
		return 9
	return 6

static func _poly(fx, o: Vector3, x: Vector3, y: Vector3, sides: int, rad: float, rot := 0.0) -> void:
	var prev := o + (x * cos(rot) + y * sin(rot)) * rad
	for i in range(1, sides + 1):
		var a := rot + i * TAU / float(sides)
		var cur := o + (x * cos(a) + y * sin(a)) * rad
		fx.line(prev, cur)
		prev = cur

static func _star(fx, o: Vector3, x: Vector3, y: Vector3, points: int, rad: float, step: int, rot := 0.0) -> void:
	for i in points:
		var a0 := rot + i * TAU / float(points)
		var a1 := rot + ((i + step) % points) * TAU / float(points)
		fx.line(o + (x * cos(a0) + y * sin(a0)) * rad, o + (x * cos(a1) + y * sin(a1)) * rad)

# Volumetric 3D translucent cylinder / funnel / dome wall with silky non-clipping additive veil.
static func _cylinder_wall(fx, o: Vector3, up: Vector3, fwd: Vector3, r_bot: float, r_top: float, h_bot: float, h_top: float, col_bot: Color, col_top: Color, segs := 16, twist := 0.0, rot := 0.0) -> void:
	var n_segs := maxi(6, int(segs * 0.6)) if fx.live.size() > 8 else segs
	var side := up.cross(fwd).normalized()
	var cb := Color(col_bot.darkened(0.16), col_bot.a * 0.44)
	var ct := Color(col_top.darkened(0.16), col_top.a * 0.44)
	for i in n_segs:
		var a0 := rot + i * TAU / float(n_segs)
		var a1 := rot + (i + 1) * TAU / float(n_segs)
		var b0 := o + up * h_bot + (fwd * cos(a0) + side * sin(a0)) * r_bot
		var b1 := o + up * h_bot + (fwd * cos(a1) + side * sin(a1)) * r_bot
		var t0 := o + up * h_top + (fwd * cos(a0 + twist) + side * sin(a0 + twist)) * r_top
		var t1 := o + up * h_top + (fwd * cos(a1 + twist) + side * sin(a1 + twist)) * r_top
		fx.quad(b0, b1, t1, t0, cb, cb, ct, ct)

# Planet-hugging volumetric shockwave / aura torus band on curved terrain (1 terrain sample per step).
static func _surface_band(fx, center_up: Vector3, r_in: float, r_mid: float, r_out: float, lift: float, peak_col: Color, outer_col: Color, segs := 24) -> void:
	if r_out <= 0.15:
		return
	var pk := Color(peak_col, peak_col.a * 0.62)
	var steps := 14 if fx.live.size() > 10 else (20 if fx.live.size() > 5 else mini(segs, 28))
	var tan_x := S.tangent(center_up, Vector3.RIGHT)
	var zero_in := Color(peak_col.r, peak_col.g, peak_col.b, 0.0)
	var zero_out := Color(outer_col.r, outer_col.g, outer_col.b, 0.0)
	var in_span := maxf(0.05, r_mid - maxf(0.05, r_in))
	var out_span := maxf(0.05, r_out - r_mid)
	var first_in := Vector3.ZERO
	var first_mid := Vector3.ZERO
	var first_out := Vector3.ZERO
	var prev_in := Vector3.ZERO
	var prev_mid := Vector3.ZERO
	var prev_out := Vector3.ZERO
	for i in steps + 1:
		var p_in := first_in
		var p_mid := first_mid
		var p_out := first_out
		if i < steps:
			var dir := tan_x.rotated(center_up, i * TAU / float(steps))
			var mid_n := S.point_on_sphere(center_up, dir * maxf(0.1, r_mid))
			p_mid = fx.sim.terrain.surface(mid_n, lift + 0.08)
			var local_out := S.tangent(mid_n, dir)
			p_in = p_mid - local_out * in_span - mid_n * 0.06
			p_out = p_mid + local_out * out_span - mid_n * 0.08
			if i == 0:
				first_in = p_in
				first_mid = p_mid
				first_out = p_out
		if i > 0:
			fx.quad(prev_in, p_in, p_mid, prev_mid, zero_in, zero_in, pk, pk)
			fx.quad(prev_mid, p_mid, p_out, prev_out, pk, pk, zero_out, zero_out)
		prev_in = p_in
		prev_mid = p_mid
		prev_out = p_out

# Ornate anime/mecha 3D crescent slash wave with razor-tapered horn tips & 3-stop energy gradient.
static func _slash_crescent(fx, o: Vector3, up: Vector3, fwd: Vector3, half_ang: float, r_outer: float, width: float, lift_mid: float, lift_tip: float, edge_col: Color, body_col: Color, wake_col: Color, segs := 18) -> void:
	if r_outer <= 0.2:
		return
	var n_segs := maxi(8, int(segs * 0.6)) if fx.live.size() > 8 else segs
	var side := up.cross(fwd).normalized()
	var wake_zero := Color(wake_col.r, wake_col.g, wake_col.b, 0.0)
	var prev_e := Vector3.ZERO
	var prev_m := Vector3.ZERO
	var prev_w := Vector3.ZERO
	fx.paint = edge_col
	for i in n_segs + 1:
		var u := float(i) / float(n_segs)
		var th := lerpf(-half_ang, half_ang, u)
		var profile := sin(u * PI)
		var dir := fwd * cos(th) + side * sin(th)
		var h_lift := lerpf(lift_tip, lift_mid, profile)
		var cur_w := width * (0.12 + 0.88 * profile)
		var p_e := o + dir * r_outer + up * h_lift
		var p_m := o + dir * maxf(0.1, r_outer - cur_w * 0.36) + up * (h_lift * 0.94)
		var p_w := o + dir * maxf(0.05, r_outer - cur_w) + up * (h_lift * 0.82)
		if i > 0:
			fx.quad(prev_m, p_m, p_e, prev_e, body_col, body_col, edge_col, edge_col)
			fx.quad(prev_w, p_w, p_m, prev_m, wake_zero, wake_zero, body_col, body_col)
			fx.line(prev_e, p_e)
		prev_e = p_e
		prev_m = p_m
		prev_w = p_w

# Sculpted 3D diamond-ridge energy sword / spearhead / arrow / feather blade.
static func _holo_blade(fx, tip: Vector3, hilt: Vector3, side_axis: Vector3, half_w: float, guard_w: float, core_col: Color, edge_col: Color) -> void:
	var dir := (tip - hilt).normalized()
	if dir.is_zero_approx():
		return
	var spine_n := dir.cross(side_axis).normalized() * (half_w * 0.32)
	var shoulder := hilt.lerp(tip, 0.78)
	var edge_fade := Color(edge_col.r, edge_col.g, edge_col.b, edge_col.a * 0.35)
	var l_pt := shoulder - side_axis * half_w
	var r_pt := shoulder + side_axis * half_w
	var hl_pt := hilt - side_axis * (half_w * 0.72)
	var hr_pt := hilt + side_axis * (half_w * 0.72)
	var ridge_s := shoulder + spine_n
	var ridge_h := hilt + spine_n * 0.6
	fx.tri(tip, r_pt, ridge_s, core_col, edge_fade, core_col)
	fx.tri(tip, ridge_s, l_pt, core_col, core_col, edge_fade)
	fx.quad(hl_pt, hr_pt, r_pt, l_pt, edge_fade, edge_fade, edge_col, edge_col)
	fx.beam(hilt, tip, half_w * 0.48, core_col, edge_col)
	if guard_w > 0.05:
		fx.beam(hilt - side_axis * guard_w, hilt + side_axis * guard_w, half_w * 0.42, core_col, edge_col)
	fx.paint = core_col
	fx.line(ridge_h, tip)

# Parabolic volumetric ribbon trajectory returning the current projectile head.
static func _parabola_ribbon(fx, a: Vector3, b: Vector3, up: Vector3, apex: float, u0: float, u1: float, width: float, core_col: Color, glow_col: Color, steps := 6) -> Vector3:
	var prev := a.lerp(b, u0) + up * (sin(u0 * PI) * apex)
	var last := prev
	for i in range(1, steps + 1):
		var f := float(i) / float(steps)
		var u := lerpf(u0, u1, f)
		var cur := a.lerp(b, u) + up * (sin(u * PI) * apex)
		var seg_w := width * (0.25 + 0.75 * f)
		var ca := Color(core_col, core_col.a * f)
		var cg := Color(glow_col, glow_col.a * f)
		fx.beam(prev, cur, seg_w, ca, cg)
		prev = cur
		last = cur
	return last

# Jagged volumetric lightning bolt with bright plasma ribbon + outer arc crackle.
static func _lightning_bolt(fx, a: Vector3, b: Vector3, jitter: float, width: float, seed_val: float, core_col: Color, glow_col: Color, segs := 8) -> void:
	var span := b - a
	var dir := span.normalized()
	var ax := dir.cross(Vector3.UP).normalized()
	if ax.is_zero_approx():
		ax = Vector3.RIGHT
	var ay := dir.cross(ax).normalized()
	var prev := a
	for i in range(1, segs + 1):
		var f := float(i) / float(segs)
		var pt := a.lerp(b, f)
		if i < segs:
			var env := sin(f * PI) * jitter
			pt += ax * sin(i * 7.3 + seed_val * 37.0) * env + ay * cos(i * 11.1 + seed_val * 29.0) * env
		fx.beam(prev, pt, width, core_col, glow_col)
		prev = pt

static func draw_preset(fx, e: Dictionary, p: Vector3, fwd: Vector3, r: float, t: float, fade: float, source: Vector3, muzzles: Array) -> void:
	var code: String = e.code
	var tint: Color = e.tint
	var core := Color(Color.WHITE.lerp(tint, 0.22), fade)
	var glow := Color(tint, fade * 0.88)
	var gold := Color(Color("#ffd968").lerp(tint, 0.28), fade * 0.92)
	var crimson := Color(Color("#ff543e").lerp(tint, 0.25), fade * 0.92)
	var violet := Color(Color("#b684ff").lerp(tint, 0.32), fade * 0.92)
	var jade := Color(Color("#44ffc2").lerp(tint, 0.3), fade * 0.92)
	var life := maxf(0.25, float(e.life))
	var prog := clampf(t / life, 0.0, 1.0)
	var phase := fposmod(t, 1.0)
	var side := p.cross(fwd).normalized()
	if side.is_zero_approx():
		side = S.tangent(p, Vector3.RIGHT)
		fwd = side.cross(p).normalized()
	var o: Vector3 = fx.sim.terrain.surface(p, 0.45)
	var muz0: Vector3 = muzzles[0] if not muzzles.is_empty() else source
	var detail_scale := 0.45 if fx.live.size() > 10 else (0.72 if fx.live.size() > 5 else 1.0)

	match code:
		# =====================================================================
		# 01. RA — Solar Falcon
		# =====================================================================
		"orbital_pillar":
			var charge_u := smoothstep(0.0, 0.2, t)
			var col_r := clampf(r * 0.24, 3.4, 9.5) * (0.35 + 0.65 * charge_u) * (1.0 + 0.06 * sin(t * 14.0))
			_cylinder_wall(fx, o, p, fwd, col_r, col_r * 0.55, 0.0, 56.0, Color(gold, fade * 0.48), Color(tint, 0.0), 16, 0.6, t * 1.4)
			fx.beam(o, o + p * 60.0, col_r * 0.36, core, gold)
			fx.flare(o + p * 1.6, col_r * 1.15, core, gold, 8, t * 1.5)
			for h_i in 3:
				var ring_h := fposmod(t * 0.9 + h_i / 3.0, 1.0) * 44.0 + 1.5
				var rr := col_r * (1.28 - ring_h * 0.012)
				fx.paint = gold if h_i % 2 == 0 else core
				fx.ring(o + p * ring_h, fwd * rr, side * rr)
			_surface_band(fx, p, r * 0.25, r * (0.5 + 0.42 * phase), r * minf(1.08, 0.68 + 0.42 * phase), 0.45, gold, glow, 32)
			for i in 8:
				var a := i * TAU / 8.0 + t * 0.85
				var ray := fwd * cos(a) + side * sin(a)
				fx.beam(o + p * 0.8 + ray * col_r * 0.5, o + ray * (r * 0.96) + p * 0.4, 0.44, core, gold)
		"solar_burst":
			var wave := r * smoothstep(0.0, 0.48, prog)
			fx.flare(o + p * 2.8, clampf(r * 0.32, 4.5, 13.0) * (1.15 - 0.45 * prog), core, gold, 8, t * 2.2)
			_surface_band(fx, p, maxf(0.2, wave * 0.62), maxf(0.5, wave * 0.88), maxf(1.0, wave * 1.06), 0.52, core, gold, 40)
			_surface_band(fx, p, maxf(0.1, wave * 0.25), maxf(0.3, wave * 0.46), maxf(0.6, wave * 0.62), 0.42, gold, glow, 32)
			_cylinder_wall(fx, o, p, fwd, maxf(1.0, wave * 0.82), maxf(1.2, wave * 0.96), 0.0, 6.5 * (1.0 - 0.45 * prog), Color(gold, fade * 0.48), Color(glow, 0.0), 20, 0.25, t)
			for i in 12:
				var a := i * TAU / 12.0 + t * 0.7
				var ray := fwd * cos(a) + side * sin(a)
				var reach_i := wave * (1.08 if i % 2 == 0 else 0.74)
				fx.beam(o + p * 1.6 + ray * 1.5, o + ray * reach_i + p * (2.6 if i % 2 == 0 else 0.7), 0.68 if i % 2 == 0 else 0.42, core, gold)
		"halo_barrage":
			var crown := o + p * 8.4 - fwd * 0.8
			fx.paint = gold
			fx.ring(crown, side * 3.8, p * 3.8)
			fx.ring(crown, side * 3.1, p * 3.1)
			for i in 6:
				var ang := i * TAU / 6.0 + t * 0.9
				var node_pt: Vector3 = muzzles[i + 1] if muzzles.size() > i + 1 else crown + (side * cos(ang) + p * sin(ang)) * 3.5
				fx.flare(node_pt, 1.45, core, gold, 4, t * 3.0 + i)
				var u := fposmod(t * 2.1 + i / 6.0, 1.0)
				var strike_dir := fwd.rotated(p, i * TAU / 6.0 + t * 0.95)
				var land: Vector3 = fx.sim.terrain.surface(S.point_on_sphere(p, strike_dir * (r * (0.35 + 0.56 * u))), 0.38)
				fx.beam(node_pt, land, 0.52 * (1.1 - 0.4 * u), core, gold if i % 2 == 0 else glow)
				fx.flare(land + p * 0.4, 2.2 * (1.0 - 0.3 * u), core, glow, 4, -t * 2.0)

		# =====================================================================
		# 02. ODIN — Allfather
		# =====================================================================
		"divine_thunderstorm":
			var active_idx := int(floor(t)) % 5
			var is_finale := int(floor(t)) >= 4
			_surface_band(fx, p, r * 0.72, r * 0.9, r * 1.04, 0.48, core if is_finale else glow, violet, 40)
			fx.paint = glow
			_star(fx, o + p * 0.65, fwd, side, 6, r * 0.82, 2, t * 0.35)
			for i in 5:
				var ang := i * TAU / 5.0 + 0.35
				var off := (fwd * cos(ang) + side * sin(ang)) * (0.0 if i == 4 else r * 0.48)
				var foot_n := S.point_on_sphere(p, off)
				var foot: Vector3 = fx.sim.terrain.surface(foot_n, 0.4)
				var hot := i == active_idx
				if hot:
					_lightning_bolt(fx, foot + p * 72.0, foot, 2.6, 1.25 if i == 4 else 0.92, t + i, core, glow, 9)
					_cylinder_wall(fx, foot, p, fwd, 4.5, 2.2, 0.0, 42.0, Color(glow, fade * 0.45), Color(violet, 0.0), 10, 0.4, t * 3.0)
					fx.flare(foot + p * 1.2, 6.8 if i == 4 else 4.6, core, glow, 8, t * 4.0)
					_surface_band(fx, foot_n, 1.0, r * (0.45 if i == 4 else 0.25) * fposmod(t, 1.0), r * (0.62 if i == 4 else 0.34), 0.45, core, glow, 24)
				else:
					fx.paint = Color(tint, fade * 0.35)
					fx.arc(foot + p * 46.0, foot, 0.85)
		"homing_lance":
			var end_pt := o + p * 1.8
			var u := clampf(t * 2.8, 0.0, 1.0)
			var head := muz0.lerp(end_pt, u)
			var tail := muz0.lerp(end_pt, maxf(0.0, u - 0.55))
			var dir := (end_pt - muz0).normalized()
			if dir.is_zero_approx():
				dir = fwd
			var rx := dir.cross(p).normalized()
			fx.flare(muz0, 2.2 * (1.0 - 0.5 * u), core, glow, 4, t * 4.0)
			fx.beam(tail, head, 0.68, core, glow)
			_holo_blade(fx, head + dir * 2.6, head - dir * 3.6, rx, 1.45, 2.2, core, gold)
			var prev_a := tail
			var prev_b := tail
			for i in range(1, 11):
				var f := lerpf(maxf(0.0, u - 0.55), u, i / 10.0)
				var bp := muz0.lerp(end_pt, f)
				var sp := (rx * cos(f * TAU * 3.0 + t * 11.0) + p * sin(f * TAU * 3.0 + t * 11.0)) * 1.15
				fx.beam(prev_a, bp + sp, 0.24, core, glow)
				fx.beam(prev_b, bp - sp, 0.24, gold, glow)
				prev_a = bp + sp
				prev_b = bp - sp
			if u >= 0.85:
				fx.flare(end_pt, 4.5, core, gold, 8, t * 3.0)
				_poly(fx, end_pt, rx, p, 4, 3.2, t * 3.0)
		"drone_ravens":
			_surface_band(fx, p, r * 0.42, r * 0.5, r * 0.58, 0.4, glow, violet, 32)
			var r_cnt := int(9 * detail_scale) if detail_scale < 1.0 else 9
			for i in r_cnt:
				var a := i * TAU / float(r_cnt) + t * 2.5
				var prev_a := a - 0.36
				var b_pos := o + p * (6.5 + sin(t * 5.0 + i) * 1.0) + (fwd * cos(a) + side * sin(a)) * (r * 0.36)
				var tail_p := o + p * (6.5 + sin(t * 5.0 + i - 0.4) * 1.0) + (fwd * cos(prev_a) + side * sin(prev_a)) * (r * 0.36)
				var tang := (-fwd * sin(a) + side * cos(a)).normalized()
				var rad_out := (fwd * cos(a) + side * sin(a)).normalized()
				var flap := sin(t * 15.0 + i) * 0.75
				fx.beam(tail_p, b_pos, 0.32, core, violet)
				_holo_blade(fx, b_pos + tang * 1.2, b_pos - tang * 1.0, rad_out + p * (flap * 0.4), 1.6, 0.0, core, glow)
				if i % 2 == 0:
					var mark_pt: Vector3 = fx.sim.terrain.surface(S.point_on_sphere(p, rad_out * (r * 0.64)), 0.6)
					fx.beam(b_pos, mark_pt, 0.18, core, glow)

		# =====================================================================
		# 03. ATHENA — Aegis
		# =====================================================================
		"hex_dome_sanctuary":
			var dome_h := clampf(r * 0.54, 12.0, 26.0)
			_surface_band(fx, p, r * 0.86, r * 0.98, r * 1.08, 0.45, gold, glow, 36)
			_cylinder_wall(fx, o, p, fwd, r, r * 0.74, 0.0, dome_h * 0.6, Color(glow, fade * 0.36), Color(gold, fade * 0.22), 6, PI / 6.0, t * 0.16)
			_cylinder_wall(fx, o, p, fwd, r * 0.74, 0.4, dome_h * 0.6, dome_h, Color(gold, fade * 0.24), Color(core, fade * 0.45), 6, 0.0, t * 0.16 + PI / 6.0)
			var apex := o + p * dome_h
			fx.flare(apex, 3.6, core, gold, 6, t)
			for i in 6:
				var a0 := t * 0.16 + i * TAU / 6.0
				var a1 := a0 + PI / 6.0
				var p0 := o + (fwd * cos(a0) + side * sin(a0)) * r
				var p1 := o + p * (dome_h * 0.6) + (fwd * cos(a1) + side * sin(a1)) * (r * 0.74)
				fx.beam(p0, p1, 0.38, core, gold)
				fx.beam(p1, apex, 0.34, core, glow)
		"aegis_divine_explosion":
			var burst_r := r * smoothstep(0.0, 0.52, prog)
			fx.flare(o + p * 3.0, clampf(r * 0.35, 6.0, 18.0) * (1.1 - 0.5 * prog), core, gold, 8, t * 3.0)
			_surface_band(fx, p, maxf(0.5, burst_r * 0.7), maxf(1.0, burst_r * 0.94), maxf(1.5, burst_r * 1.12), 0.55, core, gold, 36)
			for i in 6:
				var a := i * TAU / 6.0 + t * 1.2
				var dir_i := fwd * cos(a) + side * sin(a)
				var shard := o + p * (2.5 + 8.0 * prog) + dir_i * (burst_r * 0.88)
				var sx := p.cross(dir_i).normalized()
				var sz := 3.4 * (1.0 - 0.35 * prog)
				fx.quad(shard - sx * sz, shard + p * sz, shard + sx * sz, shard - p * sz, gold, core, gold, glow)
				fx.beam(o + p * 2.0, shard, 0.55, core, gold)
		"aegis_shield_turrets":
			var sh_c := (muz0 if not muzzles.is_empty() else (o + p * 3.8 + fwd * 2.6)) + fwd * 1.2
			fx.flare(sh_c, 2.2, core, gold, 6, t * 1.5)
			for i in 6:
				var a0 := i * TAU / 6.0
				var a1 := (i + 1) * TAU / 6.0
				var v0 := sh_c + (side * cos(a0) + p * sin(a0)) * 3.8
				var v1 := sh_c + (side * cos(a1) + p * sin(a1)) * 3.8
				fx.tri(sh_c, v0, v1, Color(gold, fade * 0.42), Color(glow, fade * 0.22), Color(glow, fade * 0.22))
				fx.beam(v0, v1, 0.28, core, gold)
			for k in 2:
				var gun_pt: Vector3 = muzzles[k + 1] if muzzles.size() > k + 1 else (o + p * 5.8 + side * (-1.6 if k == 0 else 1.6))
				var u := fposmod(t * 2.8 + k * 0.5, 1.0)
				var aim_end := o + fwd.rotated(p, sin(t * 2.2 + k * 2.1) * 0.42) * minf(r, 32.0) + p * 1.5
				fx.flare(gun_pt, 1.2, core, glow, 4, t * 6.0)
				fx.beam(gun_pt.lerp(aim_end, maxf(0.0, u - 0.35)), gun_pt.lerp(aim_end, u), 0.42, core, glow)
		"hex_shield_nova":
			var pulse := r * fposmod(t * 0.85, 1.0)
			_cylinder_wall(fx, o, p, fwd, maxf(0.5, pulse * 0.92), maxf(0.6, pulse), 0.0, 5.2, Color(gold, fade * 0.45), Color(glow, 0.0), 6, 0.0, t * 0.35)
			_surface_band(fx, p, r * 0.86, r * 0.97, r * 1.05, 0.45, glow, gold, 36)
			fx.flare(o + p * 4.2, 3.0, core, gold, 6, -t * 2.0)
			for i in 6:
				var ray := fwd.rotated(p, i * TAU / 6.0 + t * 0.35)
				fx.beam(o + p * 3.8, o + ray * r + p * 0.6, 0.36, core, gold)

		# =====================================================================
		# 04. SUSANOO — Storm Samurai
		# =====================================================================
		"heavenly_sword_severance":
			var drop := 1.0 - smoothstep(0.0, 0.34, t)
			var tip_pt := o + p * (0.5 + 36.0 * drop)
			var hilt := tip_pt + p * 28.0
			fx.flare(hilt + p * 4.0, 5.5, core, violet, 8, t * 2.0)
			_holo_blade(fx, tip_pt, hilt, side, 2.8, 7.2, core, glow)
			if t >= 0.2:
				var cleave_r := r * smoothstep(0.2, 0.65, t)
				fx.beam(o - fwd * cleave_r + p * 0.6, o + fwd * cleave_r + p * 0.6, 1.35, core, glow)
				_slash_crescent(fx, o, p, fwd, 1.25, cleave_r, 7.5, 2.4, 0.5, core, glow, violet, 18)
				_surface_band(fx, p, cleave_r * 0.65, cleave_r * 0.92, cleave_r * 1.08, 0.48, core, violet, 36)
		"crescent_plasma_wave":
			var half_a := float(e.get("half_angle", deg_to_rad(55.0)))
			var reach := r * (0.28 + 0.72 * smoothstep(0.0, 0.38, t))
			_slash_crescent(fx, o, p, fwd, half_a, reach, maxf(6.5, reach * 0.34), 2.5, 0.7, core, glow, violet, 22)
			_slash_crescent(fx, o, p, fwd, half_a * 0.9, reach * 0.76, maxf(4.0, reach * 0.2), 1.8, 0.5, glow, violet, violet, 16)
			fx.flare(o + p * 2.4 + fwd * 2.0, 2.6 * (1.0 - 0.5 * prog), core, glow, 4, t * 4.0)
			for i in 4:
				var th := lerpf(-half_a * 0.8, half_a * 0.8, i / 3.0)
				var dir := fwd * cos(th) + side * sin(th)
				_lightning_bolt(fx, o + p * 1.8, o + dir * reach + p * 1.1, 0.95, 0.28, t * 2.0 + i, core, glow, 6)
		"eight_orb_lightning_charge":
			var ring_c := o + p * 6.4 - fwd * 1.3
			var lit := clampi(int(floor(t * 8.0 / maxf(0.2, life))) + 1, 1, 8)
			fx.paint = Color(glow, fade * 0.75)
			fx.ring(ring_c, side * 3.3, p * 3.3)
			for i in 8:
				var a := i * TAU / 8.0 - PI * 0.5
				var orb := ring_c + (side * cos(a) + p * sin(a)) * 3.3
				if i < lit:
					fx.flare(orb, 1.65 + 0.25 * sin(t * 14.0 + i), core, glow, 4, t * 4.0 + i)
					_lightning_bolt(fx, ring_c, orb, 0.35, 0.22, t + i, core, glow, 4)
				else:
					fx.paint = Color(tint, fade * 0.28)
					fx.ring(orb, side * 0.48, p * 0.48)
		"lightning_ring_360":
			var wave := r * smoothstep(0.0, 0.52, prog)
			_surface_band(fx, p, maxf(0.4, wave * 0.72), maxf(0.8, wave * 0.94), maxf(1.2, wave * 1.1), 0.6, core, glow, 40)
			_cylinder_wall(fx, o, p, fwd, maxf(1.0, wave * 0.88), maxf(1.2, wave), 0.2, 5.4 * (1.0 - 0.4 * prog), Color(glow, fade * 0.5), Color(violet, 0.0), 20, 0.5, t * 2.5)
			for i in 8:
				var ray := fwd.rotated(p, i * TAU / 8.0 + t * 0.8)
				var drum := o + p * 5.4 + ray * 3.0
				fx.flare(drum, 1.35, core, glow, 4, t * 3.0)
				_lightning_bolt(fx, drum, o + ray * maxf(4.0, wave) + p * 0.8, 1.3, 0.42, t + i, core, glow, 6)
		"lightning_impact":
			var imp_r := r * smoothstep(0.0, 0.45, prog)
			_lightning_bolt(fx, o + p * 52.0, o, 2.2, 1.15, t * 3.0, core, glow, 8)
			fx.flare(o + p * 1.6, 5.4 * (1.1 - 0.5 * prog), core, glow, 8, t * 5.0)
			_surface_band(fx, p, maxf(0.3, imp_r * 0.65), maxf(0.6, imp_r * 0.92), maxf(1.0, imp_r * 1.1), 0.5, core, glow, 32)
		"eightfold_lightning_execution":
			_cylinder_wall(fx, o, p, fwd, r, r * 0.94, 0.0, 8.5, Color(glow, fade * 0.26), Color(violet, 0.0), 16, 0.35, t * 1.6)
			_surface_band(fx, p, r * 0.84, r * 0.96, r * 1.06, 0.5, glow, violet, 36)
			var active_cut := int(floor(t * 10.0)) % 10
			for i in 10:
				var a0 := i * 1.88495 + 0.2
				var a1 := a0 + PI * 0.84
				var p0 := o + (fwd * cos(a0) + side * sin(a0)) * r * 0.92 + p * (1.2 + (i % 3) * 2.2)
				var p1 := o + (fwd * cos(a1) + side * sin(a1)) * r * 0.92 + p * (1.4 + ((i + 1) % 3) * 2.2)
				var hot := i == active_cut or i == (active_cut + 5) % 10
				if hot:
					fx.beam(p0, p1, 0.85, core, glow)
					fx.flare((p0 + p1) * 0.5, 3.2, core, violet, 4, t * 6.0)
				else:
					fx.beam(p0, p1, 0.22, Color(glow, fade * 0.32), Color(violet, fade * 0.22))

		# =====================================================================
		# 05. NAPOLEON — Grand Artillery
		# =====================================================================
		"artillery_rain":
			_surface_band(fx, p, r * 0.82, r * 0.95, r * 1.05, 0.42, gold, crimson, 36)
			for i in 6:
				var u := fposmod(t * 1.4 + i / 6.0, 1.0)
				var a := i * 2.39996
				var land_n := S.point_on_sphere(p, fwd.rotated(p, a) * (r * 0.72 * sqrt((i + 0.6) / 6.0)))
				var land: Vector3 = fx.sim.terrain.surface(land_n, 0.38)
				var sky := land + p * 46.0 - fwd * 16.0
				var head := sky.lerp(land, u)
				var tail := sky.lerp(land, maxf(0.0, u - 0.28))
				fx.beam(tail, head, 0.68, core, gold)
				fx.flare(head, 1.8, core, crimson, 4, t * 5.0)
				if u > 0.74:
					var bu := (u - 0.74) / 0.26
					var cr := r * 0.34 * bu
					_surface_band(fx, land_n, cr * 0.45, cr * 0.85, cr * 1.15, 0.45, core, crimson, 20)
					fx.flare(land + p * 0.9, 4.2 * (1.1 - bu * 0.5), core, gold, 8, i)
		"twin_artillery_blast":
			var left_m: Vector3 = muzzles[0] if muzzles.size() > 0 else source - side * 1.8
			var right_m: Vector3 = muzzles[1] if muzzles.size() > 1 else source + side * 1.8
			var u := clampf(t * 2.2, 0.0, 1.0)
			for k in 2:
				var m_pt := left_m if k == 0 else right_m
				var land := o + side * (-3.6 if k == 0 else 3.6)
				fx.flare(m_pt, 2.2 * (1.0 - 0.6 * u), core, gold, 4, t * 4.0)
				var head := _parabola_ribbon(fx, m_pt, land, p, 15.0, maxf(0.0, u - 0.45), u, 0.65, core, gold, 6)
				fx.flare(head, 1.8, core, crimson, 4, t * 6.0)
			if u >= 0.62:
				var bu := smoothstep(0.62, 1.0, u)
				_surface_band(fx, p, r * 0.45 * bu, r * 0.86 * bu, r * 1.06 * bu, 0.5, core, gold, 32)
				fx.flare(o + p * 1.6, 5.5 * (1.1 - 0.4 * bu), core, crimson, 8, t * 2.0)
		"siege_anchor_holo":
			_surface_band(fx, p, r * 0.68, r * 0.82, r * 0.94, 0.38, glow, gold, 32)
			_poly(fx, o + p * 0.45, fwd, side, 4, r * 0.88, PI * 0.25)
			for i in 4:
				var corner := (fwd * (-1.0 if i < 2 else 1.0) + side * (-1.0 if i % 2 == 0 else 1.0)).normalized() * (r * 0.85)
				var pylon := o + corner
				fx.beam(pylon - p * 0.3, pylon + p * 4.6, 0.42, core, gold)
				fx.flare(pylon + p * 4.6, 1.3, core, glow, 4, t * 2.0)
			var sweep_a := t * 2.0
			var r_dir0 := fwd.rotated(p, sweep_a)
			var r_dir1 := fwd.rotated(p, sweep_a - 0.55)
			var hub := o + p * 2.4
			fx.tri(hub, hub + r_dir0 * (r * 0.72), hub + r_dir1 * (r * 0.72), Color(glow, fade * 0.45), Color(gold, fade * 0.28), Color(glow, 0.0))
			fx.beam(hub, hub + r_dir0 * (r * 0.74), 0.26, core, gold)

		# =====================================================================
		# 06. JOAN OF ARC — Paladin of Orleans
		# =====================================================================
		"banner_drop_zone":
			var drop := 1.0 - smoothstep(0.0, 0.36, t)
			var base_pt := o + p * (28.0 * drop)
			var top_pt := base_pt + p * 20.0
			fx.beam(base_pt, top_pt, 0.52, core, gold)
			fx.beam(top_pt - p * 2.2 - side * 4.2, top_pt - p * 2.2 + side * 4.2, 0.38, core, gold)
			fx.flare(top_pt, 3.4, core, gold, 8, t * 1.5)
			var prev_top := top_pt - p * 1.8
			var prev_bot := top_pt - p * 8.6
			for seg in range(1, 7):
				var f := seg / 6.0
				var wave_s := side * (sin(t * 6.5 - f * 3.5) * 1.6 * f)
				var cur_t := (top_pt - p * 1.8) + fwd * (f * 10.5) + wave_s - p * (f * 0.8)
				var cur_b := (top_pt - p * 8.6) + fwd * (f * 9.5) + wave_s + p * (f * 1.2)
				var ca := Color(gold, fade * (0.72 - 0.35 * f))
				fx.quad(prev_bot, cur_b, cur_t, prev_top, ca, ca, core if seg == 1 else ca, core if seg == 1 else ca)
				prev_top = cur_t
				prev_bot = cur_b
			if t >= 0.25:
				_surface_band(fx, p, r * 0.72, r * 0.92, r * 1.04, 0.48, gold, glow, 44)
		"paladin_arc_slash":
			var half_a := float(e.get("half_angle", deg_to_rad(50.0)))
			var reach := r * smoothstep(0.0, 0.36, t)
			_slash_crescent(fx, o, p, fwd, half_a, reach, maxf(6.2, reach * 0.36), 2.3, 0.6, core, gold, glow, 20)
			var halo_c := o + p * 4.6
			_cylinder_wall(fx, o, p, fwd, 3.4, 3.4, 1.0, 6.2, Color(gold, fade * 0.36), Color(glow, 0.0), 12, 0.0, t)
			fx.beam(halo_c - fwd * 2.8, halo_c + fwd * 2.8, 0.32, core, gold)
			fx.beam(halo_c - side * 2.8, halo_c + side * 2.8, 0.32, core, gold)
		"holo_banner_aura":
			var pole_b := muz0 if not muzzles.is_empty() else (o + p * 4.5 - fwd * 1.2)
			var pole_t := pole_b + p * 9.2
			fx.beam(pole_b, pole_t, 0.36, core, gold)
			fx.flare(pole_t, 2.2, core, gold, 6, t * 2.0)
			for s_i in 3:
				var root_t := pole_t - p * (0.9 + s_i * 1.9)
				var root_b := root_t - p * 1.35
				var tip_f := root_t - p * 0.7 - fwd * (6.8 - s_i * 0.8) + side * (sin(t * 7.5 + s_i * 1.3) * 1.4)
				fx.tri(root_t, root_b, tip_f, gold, Color(glow, fade * 0.55), Color(gold, 0.0))
			var pulse := r * fposmod(t * 0.72, 1.0)
			_surface_band(fx, p, maxf(0.4, pulse * 0.78), maxf(0.8, pulse * 0.94), maxf(1.2, pulse * 1.06), 0.45, gold, glow, 36)
			fx.beam(o + p * 0.55 - fwd * (r * 0.32), o + p * 0.55 + fwd * (r * 0.32), 0.45, core, gold)
			fx.beam(o + p * 0.55 - side * (r * 0.32), o + p * 0.55 + side * (r * 0.32), 0.45, core, gold)

		# =====================================================================
		# 07. DA VINCI — Renaissance Inventor
		# =====================================================================
		"vitruvian_repair_sphere":
			_surface_band(fx, p, r * 0.85, r * 0.96, r * 1.05, 0.48, jade, glow, 40)
			_poly(fx, o + p * 0.55, fwd, side, 4, r, t * 0.25 + PI * 0.25)
			_cylinder_wall(fx, o, p, fwd, r, r * 0.62, 0.0, r * 0.45, Color(glow, fade * 0.24), Color(jade, 0.0), 16, 0.25, t * 0.4)
			var sq := r * 0.7071
			fx.paint = gold
			fx.ring(o + p * (r * 0.28), fwd.rotated(p, t * 0.45) * (sq * 0.82), p * (r * 0.44))
			fx.ring(o + p * (r * 0.28), side.rotated(p, t * 0.45) * (sq * 0.82), p * (r * 0.44))
			for i in 4:
				var a := i * TAU / 4.0 + t * 1.7
				var dr := o + p * 5.2 + (fwd * cos(a) + side * sin(a)) * (r * 0.56)
				fx.flare(dr, 1.75, core, jade, 4, t * 5.0)
				fx.beam(dr, dr - p * 4.6, 0.32, core, jade)
		"rotary_plasma_stream":
			var gun := muz0
			var end_pt := o + p * 1.6
			if e.origin.is_equal_approx(p):
				end_pt = gun + fwd * r
			var dir := (end_pt - gun).normalized()
			var rx := dir.cross(p).normalized()
			fx.flare(gun, 2.1, core, gold, 6, t * 12.0)
			_poly(fx, gun, rx, p, 10, 1.55, t * 14.0)
			for i in 16:
				var u := fposmod(t * 4.2 + i / 16.0, 1.0)
				var ang := i * 2.1 + t * 18.0
				var off := (rx * cos(ang) + p * sin(ang)) * (0.35 + 0.55 * u)
				var b0 := gun.lerp(end_pt, u) + off
				var b1 := gun.lerp(end_pt, minf(1.0, u + 0.11)) + off
				fx.beam(b0, b1, 0.34, core, gold if i % 3 == 0 else glow)
		"wing_glide_mines":
			var body_c := source.lerp(o + p * 2.6, clampf(t * 2.5, 0.0, 1.0))
			for s_x: float in [-1.0, 1.0]:
				var w_tip := body_c + side * (s_x * 7.8) - fwd * 2.6 + p * 2.2
				var w_mid := body_c + side * (s_x * 4.2) + fwd * 0.8 + p * 1.5
				var w_back := body_c - fwd * 2.4
				fx.quad(body_c, w_mid, w_tip, w_back, core, Color(gold, fade * 0.65), Color(glow, fade * 0.45), Color(glow, 0.0))
				fx.beam(body_c, w_tip, 0.32, core, gold)
			for m_i in 3:
				var mine_n: Vector3 = e.origin.slerp(p, float(m_i + 1) / 3.0)
				var m_o: Vector3 = fx.sim.terrain.surface(mine_n, 0.48)
				fx.flare(m_o + mine_n * 0.5, 1.85 + 0.35 * sin(t * 9.0 + m_i), core, glow, 6, t * 2.0)
				_surface_band(fx, mine_n, 1.2, 2.6, 3.6, 0.42, gold, glow, 18)

		# =====================================================================
		# 08. ARTEMIS — Lunar Huntress
		# =====================================================================
		"lunar_sky_volley":
			var moon := o + p * 30.0 - fwd * 8.0
			_slash_crescent(fx, moon, fwd, p, 1.45, r * 0.48, r * 0.16, 0.0, 0.0, core, glow, violet, 16)
			fx.flare(moon, 3.6, core, glow, 8, t)
			_surface_band(fx, p, r * 0.78, r * 0.94, r * 1.05, 0.42, glow, violet, 36)
			for i in 10:
				var u := fposmod(t * 2.5 + i / 10.0, 1.0)
				var land_n := S.point_on_sphere(p, fwd.rotated(p, i * 2.39996) * (r * 0.84 * sqrt((i + 0.5) / 10.0)))
				var land: Vector3 = fx.sim.terrain.surface(land_n, 0.35)
				var start_m := moon + side * ((i % 5 - 2) * 2.6)
				var arr := start_m.lerp(land, u)
				var dir := (land - start_m).normalized()
				_holo_blade(fx, arr, arr - dir * 5.8, side, 0.75, 0.0, core, glow)
				if u > 0.82:
					fx.flare(land + p * 0.4, 2.4, core, glow, 4, i)
		"lunar_rail_arrow":
			var tip_pt := o + p * 1.8
			var dir := (tip_pt - muz0).normalized()
			if dir.is_zero_approx():
				dir = fwd
			var rx := dir.cross(p).normalized()
			_slash_crescent(fx, muz0 - dir * 1.8, p, dir, 1.2, 3.6, 1.2, 0.0, 0.0, core, glow, violet, 14)
			fx.beam(muz0, tip_pt, 0.72, core, glow)
			_holo_blade(fx, tip_pt + dir * 2.2, tip_pt - dir * 4.5, rx, 1.5, 0.0, core, glow)
			fx.flare(tip_pt, 3.8, core, glow, 8, t * 4.0)
			for i in 4:
				var ring_pt := muz0.lerp(tip_pt, 0.2 + i * 0.22)
				_cylinder_wall(fx, ring_pt - dir * 0.5, dir, rx, 2.1 - i * 0.25, 1.7 - i * 0.2, 0.0, 1.1, Color(core, fade * 0.55), Color(glow, 0.0), 12)
		"arrow_rain_cyan":
			_surface_band(fx, p, r * 0.8, r * 0.94, r * 1.04, 0.4, glow, violet, 36)
			for i in 12:
				var u := fposmod(t * 2.15 + i / 12.0, 1.0)
				var land: Vector3 = fx.sim.terrain.surface(S.point_on_sphere(p, fwd.rotated(p, i * 2.39996) * (r * 0.86 * sqrt((i + 0.5) / 12.0))), 0.35)
				var head := _parabola_ribbon(fx, muz0, land, p, 24.0, maxf(0.0, u - 0.24), u, 0.38, core, glow, 4)
				fx.flare(head, 1.25, core, glow, 4, i)

		# =====================================================================
		# 09. HERACLES — Nemean Titan
		# =====================================================================
		"seismic_crater_blast":
			var cr := r * smoothstep(0.0, 0.38, prog)
			fx.flare(o + p * 2.2, 6.2 * (1.1 - 0.4 * prog), core, gold, 8, t * 2.0)
			_surface_band(fx, p, maxf(0.5, cr * 0.65), maxf(1.0, cr * 0.9), maxf(1.5, cr * 1.08), 0.5, gold, crimson, 36)
			for i in 8:
				var ray := fwd.rotated(p, i * TAU / 8.0)
				var rx := p.cross(ray).normalized()
				_lightning_bolt(fx, o + p * 0.4, o + ray * cr + p * 0.4, 1.2, 0.52, i + 1.0, core, gold, 5)
				var spike_b := o + ray * (cr * 0.78)
				var sh := (6.5 + (i % 2) * 3.0) * (1.0 - 0.3 * prog)
				_holo_blade(fx, spike_b + p * sh + ray * 1.6, spike_b - p * 0.3, rx, 1.55, 0.0, gold, crimson)
		"ground_cone_slam":
			var half_a := float(e.get("half_angle", deg_to_rad(45.0)))
			var reach := r * smoothstep(0.0, 0.36, prog)
			fx.flare(o + p * 1.5, 4.2 * (1.0 - 0.4 * prog), core, gold, 6, t * 3.0)
			for band: float in [0.45, 0.74, 1.0]:
				_slash_crescent(fx, o, p, fwd, half_a, reach * band, maxf(3.2, reach * 0.16), 0.9, 0.35, core if band > 0.9 else gold, gold, crimson, 14)
			for i in range(-3, 4):
				var th := half_a * i / 3.4
				var dir := fwd * cos(th) + side * sin(th)
				var sp := o + dir * (reach * 0.86)
				_holo_blade(fx, sp + p * 5.2 + dir * 1.4, sp - p * 0.2, p.cross(dir).normalized(), 1.25, 0.0, core, gold)
		"lion_aura_overdrive":
			var mane := o + p * 5.6
			_cylinder_wall(fx, o, p, fwd, 4.2, 5.8, 0.3, 9.5, Color(gold, fade * 0.46), Color(crimson, 0.0), 14, 0.35, t * 1.6)
			_surface_band(fx, p, maxf(2.0, r * 0.65), maxf(3.5, r * 0.88), maxf(4.8, r * 1.04), 0.45, gold, crimson, 32)
			fx.flare(mane, 3.8, core, gold, 8, t * 1.8)
			for i in 12:
				var a := i * TAU / 12.0 + t * 1.4
				var radial := side * cos(a) + p * sin(a)
				_holo_blade(fx, mane + radial * (5.2 + 0.7 * sin(t * 9.0 + i)), mane + radial * 1.8, fwd, 0.75, 0.0, core, gold)

		# =====================================================================
		# 10. ARES — Warlord
		# =====================================================================
		"siege_missile_barrage":
			_surface_band(fx, p, r * 0.78, r * 0.94, r * 1.05, 0.45, crimson, glow, 36)
			for i in 8:
				var u := fposmod(t * 1.7 + i / 8.0, 1.0)
				var land_n := S.point_on_sphere(p, fwd.rotated(p, i * TAU / 8.0 + 0.3) * (r * 0.68))
				var land: Vector3 = fx.sim.terrain.surface(land_n, 0.35)
				var sky := land + p * 42.0 + side * (sin(u * TAU * 2.0 + i) * 3.5)
				var cur := sky.lerp(land, u)
				var tail := sky.lerp(land, maxf(0.0, u - 0.26))
				fx.beam(tail, cur, 0.58, core, crimson)
				_holo_blade(fx, cur - p * 1.6, cur + p * 2.4, side, 0.85, 0.0, core, crimson)
				if u > 0.78:
					fx.flare(land + p * 0.8, 3.6, core, crimson, 4, i)
		"shoulder_missile_burst":
			for i in 8:
				var pod: Vector3 = muzzles[i % 2] if muzzles.size() >= 2 else (source + side * (-1.7 if i % 2 == 0 else 1.7))
				var u := clampf(t * 1.95 - i * 0.055, 0.0, 1.0)
				if u <= 0.0:
					continue
				var land: Vector3 = fx.sim.terrain.surface(S.point_on_sphere(p, fwd.rotated(p, i * TAU / 8.0) * (r * 0.58)), 0.35)
				var head := _parabola_ribbon(fx, pod, land, p, 17.0 + (i % 3) * 2.8, maxf(0.0, u - 0.38), u, 0.46, core, crimson if i % 2 == 0 else glow, 5)
				fx.flare(head, 1.5, core, crimson, 4, t * 5.0 + i)
		"spiked_shield_dash":
			var nose := o + p * 2.8 + fwd * 3.8
			var top_w := nose - fwd * 4.8 + p * 3.0
			var l_w := nose - fwd * 4.8 - side * 3.8 + p * 0.8
			var r_w := nose - fwd * 4.8 + side * 3.8 + p * 0.8
			fx.tri(nose, top_w, l_w, core, Color(crimson, fade * 0.65), Color(glow, fade * 0.25))
			fx.tri(nose, r_w, top_w, core, Color(glow, fade * 0.25), Color(crimson, fade * 0.65))
			fx.flare(nose, 2.8, core, crimson, 6, t * 4.0)
			for s_x: float in [-1.9, 1.9]:
				fx.beam(source + side * s_x - p * 3.1, o + side * s_x + p * 0.4, 0.55, core, crimson)

		# =====================================================================
		# 11. TRẦN HƯNG ĐẠO — Đại Việt Grand Marshal
		# =====================================================================
		"bach_dang_stake_field", "energy_stakes_trap":
			var retreat := smoothstep(0.0, 0.85, t)
			var water_col := Color(Color("#39b8ff"), fade * (0.95 - 0.4 * retreat))
			for band: float in [0.55, 0.8, 1.0]:
				var wr := r * band * (1.0 - 0.38 * retreat)
				_surface_band(fx, p, wr * 0.82, wr * 0.95, wr * 1.06, 0.32, water_col, glow, 36)
			if code == "energy_stakes_trap":
				_poly(fx, o + p * 0.35, fwd, side, 4, r * 0.94, t * 0.3)
			var stakes := 16 if code == "bach_dang_stake_field" else 9
			for i in stakes:
				var off := fwd.rotated(p, i * 2.39996) * r * sqrt((i + 1.0) / (stakes + 1.0)) * 0.88
				var normal := S.point_on_sphere(p, off)
				var foot: Vector3 = fx.sim.terrain.surface(normal, 0.05)
				var sh := smoothstep(0.06 + i * 0.015, 0.42 + i * 0.015, t) * (9.2 if stakes == 16 else 6.8)
				if sh > 0.3:
					var tip_s := foot + normal * sh + fwd * (sh * 0.16)
					var sx := normal.cross(fwd).normalized()
					_holo_blade(fx, tip_s, foot, sx, 1.15 if stakes == 16 else 0.95, 0.0, core, gold if i % 2 == 0 else glow)
		"twin_holo_flags_aura":
			var back_o := muz0 if not muzzles.is_empty() else (o + p * 5.0 - fwd * 1.1)
			for s_x: float in [-1.0, 1.0]:
				var base_f := back_o + side * (s_x * 1.5)
				var top_f := base_f + p * 7.8 + side * (s_x * 0.85)
				fx.beam(base_f, top_f, 0.32, core, gold)
				fx.flare(top_f, 1.4, core, gold, 4, t * 2.0)
				var prev_t := top_f - p * 0.4
				var prev_b := top_f - p * 3.4
				for seg in range(1, 6):
					var f := seg / 5.0
					var fl := side * (sin(t * 8.0 + s_x - f * 3.2) * 1.1 * f + s_x * 0.9 * f)
					var ct := (top_f - p * 0.4) - fwd * (f * 5.4) + fl - p * (f * 0.6)
					var cb := (top_f - p * 3.4) - fwd * (f * 4.8) + fl + p * (f * 0.4)
					var col_f := Color(crimson if seg % 2 == 0 else gold, fade * (0.78 - 0.35 * f))
					fx.quad(prev_b, cb, ct, prev_t, col_f, col_f, gold, gold)
					prev_t = ct
					prev_b = cb
			var drum_r := r * fposmod(t * 0.78, 1.0)
			_surface_band(fx, p, maxf(0.4, drum_r * 0.8), maxf(0.8, drum_r * 0.95), maxf(1.2, drum_r * 1.06), 0.45, gold, crimson, 40)

		# =====================================================================
		# 12. ALEXANDER — Macedonian Conqueror
		# =====================================================================
		"divine_conquest":
			var drop := 1.0 - smoothstep(0.0, 0.3, t)
			var spear_tip := o + p * (28.0 * drop + 0.4)
			_holo_blade(fx, spear_tip, spear_tip + p * 26.0, side, 2.4, 4.2, core, gold)
			_cylinder_wall(fx, o, p, fwd, 5.2, 2.5, 0.0, 36.0, Color(gold, fade * 0.42), Color(gold, 0.0), 14, 0.3, t * 1.5)
			fx.flare(o + p * 1.8, 5.5, core, gold, 8, t)
			for i in 16:
				var ray := fwd.rotated(p, i * TAU / 16.0 + t * 0.25)
				var ray_len := r * (0.98 if i % 2 == 0 else 0.62)
				fx.beam(o + ray * 2.0 + p * 0.4, o + ray * ray_len + p * 0.3, 0.55 if i % 2 == 0 else 0.32, core, gold)
			var pulse := r * fposmod(t, 1.0)
			_surface_band(fx, p, maxf(0.4, pulse * 0.78), maxf(0.8, pulse * 0.94), maxf(1.2, pulse * 1.06), 0.45, core, gold, 40)
		"sarissa_shock_lance":
			var tip_pt := o + p * 1.8
			if e.origin.is_equal_approx(p):
				tip_pt = muz0 + fwd * r
			var dir := (tip_pt - muz0).normalized()
			var rx := dir.cross(p).normalized()
			fx.beam(muz0, tip_pt, 0.78, core, gold)
			_holo_blade(fx, tip_pt + dir * 2.8, tip_pt - dir * 5.8, rx, 2.1, 0.0, core, glow)
			_cylinder_wall(fx, tip_pt - dir * 10.0, dir, rx, 4.2, 0.35, 0.0, 12.2, Color(glow, fade * 0.38), Color(core, fade * 0.8), 12, 0.8, t * 8.0)
			fx.flare(tip_pt, 3.6, core, gold, 6, t * 5.0)
		"vergina_shield_rail":
			var sh_c := (muz0 if not muzzles.is_empty() else (o + p * 4.0 + fwd * 2.6)) + fwd * 1.0
			fx.flare(sh_c, 2.6, core, gold, 8, t * 1.6)
			for i in 16:
				var a0 := i * TAU / 16.0 + t * 1.1
				var a1 := (i + 1) * TAU / 16.0 + t * 1.1
				var v0 := sh_c + (side * cos(a0) + p * sin(a0)) * 3.6
				var v1 := sh_c + (side * cos(a1) + p * sin(a1)) * 3.6
				fx.tri(sh_c, v0, v1, Color(gold, fade * 0.46), Color(glow, fade * 0.18), Color(glow, fade * 0.18))
				var spike_len := 4.4 if i % 2 == 0 else 3.2
				fx.beam(sh_c + (side * cos(a0) + p * sin(a0)) * 1.0, sh_c + (side * cos(a0) + p * sin(a0)) * spike_len, 0.22, core, gold)
			for k in 2:
				var rail_m: Vector3 = muzzles[k + 1] if muzzles.size() > k + 1 else (o + p * 5.8 + side * (-1.6 if k == 0 else 1.6))
				var u := fposmod(t * 3.4 + k * 0.5, 1.0)
				var rail_end := rail_m + fwd * 28.0 - p * 3.2
				fx.flare(rail_m, 1.35, core, gold, 4, t * 7.0)
				fx.beam(rail_m.lerp(rail_end, maxf(0.0, u - 0.4)), rail_m.lerp(rail_end, u), 0.45, core, glow)

		# =====================================================================
		# 13. GENGHIS KHAN — Steppe Khagan
		# =====================================================================
		"wide_rocket_rain":
			_surface_band(fx, p, r * 0.84, r * 0.96, r * 1.06, 0.42, gold, crimson, 40)
			var cnt_w := int(25 * detail_scale) if detail_scale < 1.0 else 25
			for i in cnt_w:
				var u := fposmod(t * 1.95 + i * 0.137, 1.0)
				var land_n := S.point_on_sphere(p, fwd.rotated(p, i * 2.39996) * (r * 0.92 * sqrt((i + 0.5) / float(cnt_w))))
				var land: Vector3 = fx.sim.terrain.surface(land_n, 0.32)
				var sky := land + p * 38.0 - fwd * 14.0 + side * ((i % 5 - 2) * 2.0)
				var head := sky.lerp(land, u)
				fx.beam(sky.lerp(land, maxf(0.0, u - 0.22)), head, 0.48, core, crimson if i % 2 == 0 else gold)
				if u > 0.82:
					fx.flare(land + p * 0.5, 2.8, core, gold, 4, i)
		"triple_plasma_arrows":
			var spread := deg_to_rad(36.0)
			var u := clampf(t * 3.2, 0.0, 1.0)
			_slash_crescent(fx, muz0 - fwd * 1.2, p, fwd, spread * 0.72, 3.8, 1.25, 0.0, 0.0, core, gold, glow, 12)
			fx.flare(muz0, 2.0 * (1.0 - 0.5 * u), core, gold, 4, t * 5.0)
			for i in 5:
				var ang := spread * (float(i) / 4.0 - 0.5)
				var dir := fwd.rotated(p, ang)
				var rx := dir.cross(p).normalized()
				var tip_a := muz0 + dir * (r * u)
				var tail_a := muz0 + dir * (r * maxf(0.0, u - 0.34))
				fx.beam(tail_a, tip_a, 0.44, core, glow)
				_holo_blade(fx, tip_a + dir * 1.8, tip_a - dir * 2.8, rx, 1.05, 0.0, core, gold)
		"sulde_rocket_salvo":
			var sulde_t := source + p * 8.2
			fx.beam(source, sulde_t, 0.38, core, gold)
			fx.flare(sulde_t, 2.5, core, gold, 8, t * 2.0)
			var cnt_s := int(18 * detail_scale) if detail_scale < 1.0 else 18
			for i in cnt_s:
				var pod: Vector3 = muzzles[i % 2] if muzzles.size() >= 2 else (source + side * (-1.6 if i % 2 == 0 else 1.6))
				var u := fposmod(t * 1.9 + i / float(cnt_s), 1.0)
				var land: Vector3 = fx.sim.terrain.surface(S.point_on_sphere(p, fwd.rotated(p, i * 2.39996) * (r * 0.88 * sqrt((i + 0.5) / float(cnt_s)))), 0.35)
				var head := _parabola_ribbon(fx, pod, land, p, 19.0 + (i % 4) * 2.5, maxf(0.0, u - 0.25), u, 0.4, core, gold if i % 2 == 0 else glow, 4)
				if u > 0.85:
					fx.flare(head, 2.2, core, crimson, 4, i)

		# =====================================================================
		# 14. GUAN YU — War Saint & Red Hare
		# =====================================================================
		"giant_dragon_slash_drop":
			var drop := 1.0 - smoothstep(0.0, 0.36, t)
			var blade_b := o + p * (30.0 * drop + 0.8)
			_holo_blade(fx, blade_b, blade_b + p * 26.0, fwd, 3.2, 5.2, core, jade)
			_slash_crescent(fx, blade_b + p * 7.0, side, fwd, 1.05, 9.2, 3.8, 0.0, 0.0, core, jade, gold, 14)
			var prev_d := o + p * 1.0
			for i in range(1, 19):
				var f := i / 18.0
				var ang := f * TAU * 2.2 + t * 5.5
				var dp := o + p * (1.0 + f * 26.0) + (fwd * cos(ang) + side * sin(ang)) * (r * 0.36 * (1.0 - 0.35 * f))
				fx.beam(prev_d, dp, 0.95 * (1.15 - 0.5 * f), core if i == 18 else jade, jade)
				prev_d = dp
			fx.flare(prev_d, 3.2, core, gold, 6, t * 3.0)
			_surface_band(fx, p, r * 0.68, r * 0.92, r * 1.08, 0.48, jade, gold, 36)
		"dragon_glaive_arc":
			var half_a := float(e.get("half_angle", deg_to_rad(60.0)))
			var reach := r * smoothstep(0.0, 0.36, t)
			_slash_crescent(fx, o, p, fwd, half_a, reach, maxf(7.2, reach * 0.38), 2.4, 0.6, core, jade, gold, 22)
			var prev_s := Vector3.ZERO
			for i in 15:
				var th := lerpf(-half_a, half_a, i / 14.0)
				var dir := fwd * cos(th) + side * sin(th)
				var sp := o + dir * (reach * (0.9 + 0.08 * sin(i * 2.2 + t * 12.0))) + p * (2.0 + 0.85 * cos(i * 1.8 + t * 8.0))
				if i > 0:
					fx.beam(prev_s, sp, 0.52, core, jade)
				prev_s = sp
			fx.flare(prev_s, 2.8, core, gold, 6, t * 4.0)
		"dragon_aura_slam":
			_cylinder_wall(fx, o, p, fwd, r * 0.78, r * 0.28, 0.0, 16.0, Color(jade, fade * 0.42), Color(gold, 0.0), 16, 1.2, -t * 2.8)
			fx.beam(o, o + p * 17.0, 0.85, core, jade)
			var prev_c := o + p * 0.6
			for i in range(1, 21):
				var f := i / 20.0
				var ang := f * TAU * 2.4 - t * 6.5
				var cp := o + p * (0.6 + f * 15.0) + (fwd * cos(ang) + side * sin(ang)) * (r * (0.95 - 0.6 * f))
				fx.beam(prev_c, cp, 0.65 * (1.1 - 0.4 * f), core if i == 20 else jade, gold)
				prev_c = cp
			_surface_band(fx, p, r * 0.65 * smoothstep(0.0, 0.5, prog), r * 0.92 * smoothstep(0.0, 0.5, prog), r * 1.08, 0.45, jade, gold, 36)
		"red_hare_transformation":
			_surface_band(fx, p, r * 0.55, r * 0.86, r * 1.05, 0.45, crimson, gold, 32)
			_poly(fx, o + p * 0.5, fwd, side, 8, r * (0.55 + 0.45 * prog), t * 2.2)
			fx.flare(o + p * 3.5, 4.4, core, crimson, 8, t * 3.0)
			for i in 4:
				var hoof := o + (fwd * (-1.0 if i < 2 else 1.0) + side * (-0.78 if i % 2 == 0 else 0.78)) * 2.8
				_cylinder_wall(fx, hoof, p, fwd, 1.25, 0.45, 0.0, 8.5 * (1.0 - 0.25 * prog), Color(crimson, fade * 0.65), Color(gold, 0.0), 8, 0.5, t * 4.0)
				fx.flare(hoof + p * 0.5, 1.8, core, gold, 4, i)
		"red_hare_cavalry_dash":
			fx.beam(source, o + p * 2.2, 1.15, core, crimson)
			_holo_blade(fx, o + p * 2.2 + fwd * 4.2, o + p * 2.2 - fwd * 3.5, side, 2.4, 0.0, core, gold)
			for gate in 5:
				var gp := source.lerp(o + p * 1.5, float(gate + 1) / 5.0)
				var l_b := gp - side * 4.0 - p * 1.2
				var r_b := gp + side * 4.0 - p * 1.2
				var apex := gp + fwd * 2.8 + p * 3.6
				fx.beam(l_b, apex, 0.48, gold, crimson)
				fx.beam(r_b, apex, 0.48, gold, crimson)
		"red_hare_stomp_whirlwind":
			var stomp_r := r * smoothstep(0.0, 0.42, prog)
			_cylinder_wall(fx, o, p, fwd, maxf(1.5, stomp_r * 0.35), maxf(2.5, stomp_r * 0.95), 0.0, 11.0, Color(crimson, fade * 0.52), Color(gold, 0.0), 18, 1.4, t * 4.5)
			_slash_crescent(fx, o, p, fwd.rotated(p, t * 7.0), 2.2, stomp_r, maxf(5.0, stomp_r * 0.28), 2.2, 0.6, core, crimson, gold, 18)
			_surface_band(fx, p, maxf(0.5, stomp_r * 0.72), maxf(1.0, stomp_r * 0.94), maxf(1.5, stomp_r * 1.1), 0.5, gold, crimson, 40)

		# =====================================================================
		# 15. KING ARTHUR — Excalibur & Camelot
		# =====================================================================
		"orbital_excalibur_drop":
			var drop := 1.0 - smoothstep(0.0, 0.35, t)
			var tip_e := o + p * (0.5 + 34.0 * drop)
			var guard := tip_e + p * 21.0
			_cylinder_wall(fx, o, p, fwd, r * 0.28, r * 0.18, 0.0, 44.0, Color(gold, fade * 0.32), Color(glow, 0.0), 12, 0.0, t)
			_holo_blade(fx, tip_e, guard, side, 3.2, 8.6, core, gold)
			fx.beam(guard, guard + p * 8.5, 0.68, core, gold)
			fx.flare(guard, 3.2, core, gold, 6, t * 1.5)
			_surface_band(fx, p, r * 0.72, r * 0.94, r * 1.08, 0.48, gold, glow, 36)
			_poly(fx, o + p * 0.5, fwd, side, 12, r, t * 0.2)
			for i in 12:
				var ray := fwd.rotated(p, i * TAU / 12.0 + t * 0.2)
				fx.beam(o + ray * (r * 0.48) + p * 0.35, o + ray * r + p * 0.35, 0.32, core, gold)
		"excalibur_ground_wave":
			var end_pt := o + p * 1.2
			if e.origin.is_equal_approx(p):
				end_pt = source + fwd * r
			var u := clampf(t * 2.2, 0.0, 1.0)
			var crest := (source - p * 3.0).lerp(end_pt, u)
			_slash_crescent(fx, crest - fwd * 4.2, side, (fwd + p * 0.55).normalized(), 0.88, 11.5, 4.8, 0.0, 0.0, core, gold, glow, 16)
			fx.flare(crest + p * 2.5, 3.6, core, gold, 6, t * 4.0)
			for s_x: float in [-2.2, 2.2]:
				fx.beam(source - p * 3.2 + side * s_x, crest + side * s_x, 0.52, core, gold)
		"round_table_barrier":
			_cylinder_wall(fx, o, p, fwd, r, r * 0.93, 0.0, 8.2, Color(gold, fade * 0.38), Color(glow, fade * 0.08), 12, 0.0, t * 0.2)
			_surface_band(fx, p, r * 0.88, r * 0.98, r * 1.06, 0.48, gold, glow, 40)
			_poly(fx, o + p * 8.2, fwd, side, 12, r * 0.93, t * 0.2)
			for i in 12:
				var a := t * 0.2 + i * TAU / 12.0
				var col_b := o + (fwd * cos(a) + side * sin(a)) * r
				var col_t := o + p * 8.2 + (fwd * cos(a) + side * sin(a)) * (r * 0.93)
				_holo_blade(fx, col_t + p * 2.2, col_b, side.rotated(p, a), 0.9, 1.5, core, gold)

		# =====================================================================
		# 16. GILGAMESH — King of Babylon
		# =====================================================================
		"sky_gate_barrage":
			_surface_band(fx, p, r * 0.78, r * 0.94, r * 1.05, 0.45, gold, glow, 36)
			var cnt_g := int(16 * detail_scale) if detail_scale < 1.0 else 16
			for i in cnt_g:
				var a := lerpf(-PI * 0.86, PI * 0.86, float(i) / maxi(1, cnt_g - 1))
				var gate := o + p * (23.0 + 5.5 * cos(a)) + (fwd * cos(a) + side * sin(a)) * (r * 0.68)
				fx.flare(gate, 2.3, core, gold, 6, i * 0.5 + t)
				_poly(fx, gate, fwd.rotated(p, a), p, 6, 2.5, 0.0)
				var u := fposmod(t * 2.5 + float(i) / cnt_g, 1.0)
				var land: Vector3 = fx.sim.terrain.surface(S.point_on_sphere(p, fwd.rotated(p, i * 2.39996) * (r * 0.8 * sqrt((i + 0.5) / float(cnt_g)))), 0.35)
				var blade := gate.lerp(land, u)
				var dir_b := (land - gate).normalized()
				fx.beam(gate.lerp(land, maxf(0.0, u - 0.25)), blade, 0.4, core, gold)
				_holo_blade(fx, blade, blade - dir_b * 4.6, side, 0.85, 1.3, core, gold)
		"cyan_energy_chains":
			var tgt_pt := o + p * 2.5
			var span := tgt_pt - muz0
			fx.flare(muz0, 2.2, core, gold, 6, t * 2.0)
			fx.beam(muz0, tgt_pt, 0.48, core, glow)
			var links := clampi(ceili(span.length() / 2.6), 4, 14)
			var step_v := span / float(links)
			var cx := span.cross(p).normalized()
			if cx.is_zero_approx():
				cx = side
			fx.paint = gold
			for i in links:
				var hub := muz0 + step_v * (i + 0.5)
				var c_axis := cx.rotated(span.normalized(), 0.62 if i % 2 == 0 else -0.62)
				fx.ring(hub, step_v * 0.66, c_axis * 0.92)
			_cylinder_wall(fx, o, p, fwd, 3.0, 3.0, 1.0, 4.2, Color(glow, fade * 0.42), Color(gold, fade * 0.25), 10, 0.8, t * 2.0)
			fx.flare(tgt_pt, 2.6, core, glow, 4, -t * 3.0)
		"hex_portal_volley":
			var halo_c := muz0 if not muzzles.is_empty() else (source + p * 3.0 - fwd * 1.8)
			for i in 12:
				var ang := lerpf(-PI * 0.76, PI * 0.76, i / 11.0)
				var port := halo_c + (side * sin(ang) + p * (0.55 + cos(ang))) * 5.8
				fx.flare(port, 0.92, core, gold, 4, t + i)
				fx.paint = gold
				_poly(fx, port, side, p, 6, 1.25, 0.0)
				var u := fposmod(t * 2.7 + i / 12.0, 1.0)
				var land := o + fwd.rotated(p, i * 2.39996) * (r * 0.72 * sqrt((i + 0.5) / 12.0))
				var head := port.lerp(land, u)
				var b_dir := (land - port).normalized()
				fx.beam(port.lerp(land, maxf(0.0, u - 0.24)), head, 0.28, core, gold)
				_holo_blade(fx, head, head - b_dir * 4.2, side, 0.68, 1.15, core, gold)

		# =====================================================================
		# 17. NIKOLA TESLA — Wardenclyffe Master
		# =====================================================================
		"emp_spire_zone":
			var tower_t := o + p * 20.5
			_cylinder_wall(fx, o, p, fwd, 3.8, 1.4, 0.0, 20.0, Color(glow, fade * 0.38), Color(core, fade * 0.65), 6, 0.3, 0.0)
			for i in 3:
				var leg := fwd.rotated(p, i * TAU / 3.0) * 4.0
				fx.beam(o + leg, tower_t, 0.38, core, glow)
			fx.flare(tower_t, 4.6 + 0.6 * sin(t * 16.0), core, glow, 8, t * 4.0)
			fx.paint = core
			fx.ring(tower_t, fwd * 3.8, side * 3.8)
			for i in 8:
				var rim := o + fwd.rotated(p, i * TAU / 8.0 + t * 0.9) * r
				_lightning_bolt(fx, tower_t, rim + p * 0.5, 1.6, 0.45, t * 2.0 + i, core, glow, 6)
			var emp_w := r * fposmod(t * 1.15, 1.0)
			_surface_band(fx, p, maxf(0.4, emp_w * 0.75), maxf(0.8, emp_w * 0.94), maxf(1.2, emp_w * 1.06), 0.45, core, glow, 40)
		"plasma_ball_orb":
			var end_pt := o + p * 2.6
			var orb := muz0.lerp(end_pt, prog)
			var det := prog >= 0.86
			var orb_r := 2.8 if not det else lerpf(2.8, maxf(7.5, r * 0.72), (prog - 0.86) / 0.14)
			fx.flare(orb, orb_r * 1.8, core, glow, 8, t * 5.0)
			_cylinder_wall(fx, orb - p * (orb_r * 0.85), p, fwd, orb_r * 0.65, orb_r * 0.65, 0.0, orb_r * 1.7, Color(core, fade * 0.55), Color(glow, fade * 0.35), 12, 0.8, t * 4.0)
			fx.beam(muz0, orb, 0.42 * (1.0 - 0.5 * prog), core, glow)
			for i in 8:
				var a := i * TAU / 8.0 + t * 5.5
				var tendril := orb + (fwd * cos(a) + side * sin(a)) * (orb_r * 2.2) - p * 1.6
				_lightning_bolt(fx, orb, tendril, 0.75, 0.34, t * 3.0 + i, core, glow, 5)
		"chain_arc_lightning":
			var coil_l: Vector3 = muzzles[1] if muzzles.size() > 1 else (o + p * 6.0 - side * 1.6)
			var coil_r: Vector3 = muzzles[2] if muzzles.size() > 2 else (o + p * 6.0 + side * 1.6)
			fx.flare(coil_l, 2.2, core, glow, 6, t * 6.0)
			fx.flare(coil_r, 2.2, core, glow, 6, -t * 6.0)
			_lightning_bolt(fx, coil_l, coil_r, 0.45, 0.42, t * 4.0, core, glow, 4)
			_surface_band(fx, p, r * 0.78, r * 0.94, r * 1.04, 0.45, glow, violet, 36)
			var prev_node := coil_l
			for i in 10:
				var origin_c := coil_l if i % 2 == 0 else coil_r
				var hop := o + fwd.rotated(p, i * TAU / 10.0 + sin(t * 3.0 + i) * 0.25) * (r * (0.45 + 0.5 * ((i % 3) / 2.0))) + p * 1.6
				_lightning_bolt(fx, origin_c if i < 2 else prev_node, hop, 1.05, 0.44, t * 2.5 + i, core, glow, 5)
				fx.flare(hop, 1.5, core, glow, 4, i)
				prev_node = hop

		# =====================================================================
		# 18. CLEOPATRA — Nile Empress & Royal Scarabs
		# =====================================================================
		"scarab_swarm_drop":
			var gate_c := o + p * 26.0
			fx.flare(gate_c, 4.4, core, gold, 8, t * 1.5)
			for s_x: float in [-1.0, 1.0]:
				fx.quad(gate_c, gate_c + side * (s_x * r * 0.32) + p * 3.5, gate_c + side * (s_x * r * 0.56) + p * 1.5, gate_c + side * (s_x * r * 0.22) - p * 1.8, core, gold, Color(jade, fade * 0.4), Color(gold, 0.0))
			_surface_band(fx, p, r * 0.8, r * 0.94, r * 1.05, 0.45, gold, jade, 40)
			var cnt_sc := int(15 * detail_scale) if detail_scale < 1.0 else 15
			for i in cnt_sc:
				var u := fposmod(t * 1.85 + float(i) / cnt_sc, 1.0)
				var ang := i * 2.39996 + u * 2.2
				var land := o + fwd.rotated(p, ang) * (r * 0.85 * sqrt((i + 0.5) / float(cnt_sc)))
				var cur := gate_c.lerp(land, u)
				var tail := gate_c.lerp(land, maxf(0.0, u - 0.22))
				fx.beam(tail, cur, 0.38, core, jade if i % 2 == 0 else gold)
				fx.flare(cur, 1.4, core, gold, 4, t * 5.0 + i)
		"scarab_companion_orbit":
			var orb_c := o + p * 4.2
			_surface_band(fx, p, r * 0.82, r * 0.96, r * 1.1, 4.0, gold, jade, 28)
			for i in 3:
				var a := t * 2.4 + i * TAU / 3.0
				var dr := orb_c + (fwd * cos(a) + side * sin(a)) * r
				fx.flare(dr, 2.1, core, gold, 6, t * 4.0 + i)
				_holo_blade(fx, dr + side.rotated(p, a) * 1.8, dr - side.rotated(p, a) * 1.8, p, 0.85, 0.0, core, jade)
		"cobra_plasma_beam":
			var end_pt := o + p * 2.0
			var dir := (end_pt - muz0).normalized()
			if dir.is_zero_approx():
				dir = fwd
			var rx := dir.cross(p).normalized()
			_slash_crescent(fx, muz0 - dir * 1.0, dir, p, 1.28, 3.0, 1.35, 0.0, 0.0, gold, jade, glow, 14)
			fx.flare(muz0, 2.1, core, gold, 6, t * 3.0)
			fx.beam(muz0, end_pt, 0.68, core, jade)
			var prev_a := muz0
			var prev_b := muz0
			for i in range(1, 15):
				var f := i / 14.0
				var off := (rx * cos(f * TAU * 3.0 - t * 11.0) + p * sin(f * TAU * 3.0 - t * 11.0)) * 0.95
				var ha := muz0.lerp(end_pt, f) + off
				var hb := muz0.lerp(end_pt, f) - off
				fx.beam(prev_a, ha, 0.25, jade, gold)
				fx.beam(prev_b, hb, 0.25, glow, jade)
				prev_a = ha
				prev_b = hb
			fx.flare(end_pt, 3.2, core, jade, 6, -t * 4.0)
		"scarab_drones_overdrive":
			var apex := o + p * 9.5
			fx.flare(apex, 3.0, core, gold, 8, t * 3.0)
			var corners: Array[Vector3] = []
			for i in 3:
				var a := t * 2.2 + i * TAU / 3.0
				var pt := o + p * 4.2 + (fwd * cos(a) + side * sin(a)) * minf(r * 0.45, 12.0)
				corners.append(pt)
				fx.flare(pt, 1.9, core, jade, 4, t * 5.0 + i)
				fx.beam(apex, pt, 0.42, core, gold)
				fx.beam(pt, o + (fwd * cos(a) + side * sin(a)) * r + p * 0.5, 0.35, jade, glow)
			for i in 3:
				var c_next := corners[(i + 1) % 3]
				fx.tri(apex, corners[i], c_next, Color(gold, fade * 0.38), Color(jade, fade * 0.18), Color(jade, fade * 0.18))
				fx.beam(corners[i], c_next, 0.38, core, gold)
			_surface_band(fx, p, r * 0.78, r * 0.94, r * 1.06, 0.45, gold, jade, 36)

		# =====================================================================
		# 19. SPARTACUS — Unchained Gladiator
		# =====================================================================
		"arena_spear_barrage":
			_cylinder_wall(fx, o, p, fwd, r, r, 0.0, 6.5, Color(crimson, fade * 0.32), Color(gold, 0.0), 8, 0.0, 0.0)
			_surface_band(fx, p, r * 0.84, r * 0.96, r * 1.06, 0.45, gold, crimson, 32)
			for i in 12:
				var u := clampf(t * 2.6 - (i % 4) * 0.12, 0.0, 1.0)
				var land: Vector3 = fx.sim.terrain.surface(S.point_on_sphere(p, fwd.rotated(p, i * 2.39996) * (r * 0.82 * sqrt((i + 0.5) / 12.0))), 0.25)
				var sky := land + p * 24.0 - fwd * 5.5
				var tip_j := sky.lerp(land, u)
				var shaft_dir := (sky - land).normalized()
				_holo_blade(fx, tip_j, tip_j + shaft_dir * 8.5, side, 1.05, 1.4, core, crimson if i % 2 == 0 else gold)
				if u >= 0.95:
					fx.flare(land + p * 0.5, 2.0, core, gold, 4, i)
		"twin_blade_flurry":
			for i in 8:
				var u := fposmod(t * 3.6 + i / 8.0, 1.0)
				var reach_i := r * (0.38 + 0.62 * u)
				var tilt := (0.52 if i % 2 == 0 else -0.52) + sin(i * 1.7) * 0.14
				var slash_up := (p * cos(tilt) + side * sin(tilt)).normalized()
				_slash_crescent(fx, o + p * (1.2 + (i % 3) * 0.7), slash_up, fwd, 0.72, reach_i, maxf(3.8, reach_i * 0.28), 1.4, 0.4, core, crimson if i % 2 == 0 else glow, gold, 12)
		"broken_chain_burst":
			var burst_r := maxf(r, 10.0) * (0.32 + 0.68 * smoothstep(0.0, 0.45, prog))
			fx.flare(o + p * 3.4, 5.2 * (1.1 - 0.5 * prog), core, crimson, 8, t * 4.0)
			_surface_band(fx, p, maxf(0.5, burst_r * 0.68), maxf(1.0, burst_r * 0.92), maxf(1.5, burst_r * 1.12), 0.55, core, crimson, 36)
			for i in 8:
				var ray := fwd.rotated(p, i * TAU / 8.0 + t * 0.7)
				var hub := o + p * 3.4 + ray * burst_r
				var link_x := ray * 1.35
				var link_y := p.cross(ray).rotated(ray, t * 4.5 + i) * 0.85
				fx.beam(hub - link_x, hub + link_y, 0.34, core, gold)
				fx.beam(hub + link_y, hub + link_x * 0.45, 0.34, core, crimson)
				fx.beam(hub - link_x, hub - link_y, 0.34, gold, crimson)

		# =====================================================================
		# 20. MERLIN — Astral Archmage
		# =====================================================================
		"astral_rune_cataclysm":
			var sky_c := o + p * 24.0
			var col_r := r * 0.32 * (1.05 - 0.45 * smoothstep(0.0, 0.55, prog))
			_cylinder_wall(fx, o, p, fwd, col_r * 0.48, col_r * 1.45, 0.0, 24.0, Color(violet, fade * 0.42), Color(glow, 0.0), 16, 0.9, t * 2.0)
			fx.beam(sky_c, o, col_r * 0.28, core, violet)
			fx.flare(sky_c, r * 0.28, core, violet, 8, t * 1.5)
			fx.flare(o + p * 1.6, r * 0.26, core, violet, 8, -t * 2.5)
			fx.paint = violet
			fx.ring(sky_c, fwd.rotated(p, t) * (r * 0.76), side.rotated(p, t) * (r * 0.76))
			_star(fx, sky_c, fwd, side, 8, r * 0.72, 3, t * 0.8)
			_star(fx, o + p * 0.55, fwd, side, 8, r * 0.94, 3, -t * 0.6)
			_surface_band(fx, p, r * 0.78, r * 0.94, r * 1.08, 0.48, violet, glow, 40)
		"arcane_orb_burst":
			var end_pt := o + p * 2.4
			var travel := clampf(t * 2.6, 0.0, 1.0)
			var orb := muz0.lerp(end_pt, travel)
			fx.beam(muz0.lerp(end_pt, maxf(0.0, travel - 0.38)), orb, 0.72, core, violet)
			fx.flare(orb, 3.2, core, violet, 8, t * 5.0)
			if travel >= 0.82:
				var br := r * smoothstep(0.82, 1.0, minf(1.0, t * 1.85))
				_surface_band(fx, p, maxf(0.5, br * 0.65), maxf(1.0, br * 0.92), maxf(1.5, br * 1.1), 0.5, core, violet, 32)
				_star(fx, o + p * 0.65, fwd, side, 8, maxf(4.5, br * 0.82), 3, t * 1.4)
				for i in 8:
					fx.beam(end_pt, o + fwd.rotated(p, i * TAU / 8.0) * maxf(4.0, br) + p * 0.5, 0.42, core, violet)
		"rotating_rune_circle":
			_surface_band(fx, p, r * 0.86, r * 0.97, r * 1.05, 0.48, violet, glow, 48)
			_surface_band(fx, p, r * 0.46, r * 0.54, r * 0.62, 0.42, glow, violet, 36)
			_cylinder_wall(fx, o, p, fwd, r, r * 0.96, 0.0, 6.2, Color(violet, fade * 0.26), Color(glow, 0.0), 18, 0.25, t * 0.4)
			fx.paint = core
			_poly(fx, o + p * 0.55, fwd, side, 6, r * 0.88, t * 0.45)
			_poly(fx, o + p * 0.55, fwd, side, 6, r * 0.88, t * 0.45 + PI / 6.0)
			_star(fx, o + p * 0.65, fwd, side, 6, r * 0.54, 2, -t * 0.75)
			for i in 12:
				var u := fposmod(t * 0.85 + i / 12.0, 1.0)
				var mote := o + fwd.rotated(p, i * TAU / 12.0 + t * 0.45) * (r * 0.74) + p * (u * 8.5)
				fx.flare(mote, 1.25 * sin(u * PI), core, violet, 4, t * 3.0 + i)

		# =====================================================================
		# 21. THÁNH GIÓNG — Phù Đổng Thiên Vương & Iron Steed
		# =====================================================================
		"sky_plasma_fire_sweep":
			var sweep_x := lerpf(-r, r, prog)
			var curtain := o + fwd * sweep_x
			_surface_band(fx, p, r * 0.8, r * 0.95, r * 1.06, 0.45, gold, crimson, 36)
			for i in range(-4, 5):
				var lane := curtain + side * (i * r * 0.21)
				var sky_l := lane + p * 32.0 - fwd * 7.0
				fx.beam(sky_l, lane, 1.05, core, crimson if i % 2 == 0 else gold)
				fx.flare(lane + p * 1.0, 2.8, core, gold, 4, t * 6.0 + i)
		"iron_bamboo_sweep":
			var half_a := float(e.get("half_angle", deg_to_rad(65.0)))
			var reach := r * smoothstep(0.0, 0.36, t)
			_slash_crescent(fx, o, p, fwd, half_a, reach, maxf(7.5, reach * 0.38), 2.3, 0.6, core, gold, jade, 22)
			for seg: float in [0.38, 0.7]:
				_slash_crescent(fx, o, p, fwd, half_a * 0.94, reach * seg, 2.6, 1.5, 0.4, gold, glow, jade, 14)
			var sweep_ang := lerpf(-half_a, half_a, clampf(t * 3.2, 0.0, 1.0))
			var staff_dir := fwd * cos(sweep_ang) + side * sin(sweep_ang)
			fx.beam(o + p * 2.3, o + p * 2.3 + staff_dir * reach, 0.68, core, gold)
			for node_u: float in [0.33, 0.66, 1.0]:
				fx.flare(o + p * 2.3 + staff_dir * (reach * node_u), 1.9, core, gold, 4, t * 5.0)
		"iron_hero_ground_slam":
			fx.beam(o, o + p * 15.0, 1.1, core, gold)
			fx.flare(o + p * 2.0, 5.4 * (1.1 - 0.45 * prog), core, gold, 8, t * 3.0)
			for ring_i in 3:
				var rw := r * clampf(prog * 1.65 - ring_i * 0.22, 0.0, 1.0)
				if rw > 0.6:
					_surface_band(fx, p, rw * 0.72, rw * 0.92, rw * 1.06, 0.42 + ring_i * 0.14, core if ring_i == 0 else gold, crimson, 36)
			for i in 8:
				var ray := fwd.rotated(p, i * TAU / 8.0)
				var sp := o + ray * (r * 0.74 * smoothstep(0.0, 0.4, prog))
				_holo_blade(fx, sp + p * 5.8 + ray * 1.2, sp - p * 0.3, p.cross(ray).normalized(), 1.3, 0.0, core, gold)
		"summon_iron_steed":
			_surface_band(fx, p, r * 0.55, r * 0.88, r * 1.08, 0.45, gold, crimson, 32)
			_cylinder_wall(fx, o, p, fwd, 4.2, 2.2, 0.0, 10.5, Color(crimson, fade * 0.48), Color(gold, 0.0), 6, 0.35, t * 2.2)
			fx.flare(o + p * 3.8, 4.6, core, gold, 8, t * 3.0)
			for s_x: float in [-1.6, 1.6]:
				var jet := o + p * 3.4 - fwd * 2.0 + side * s_x
				fx.beam(jet, jet - fwd * 7.2 + p * 2.2, 0.82, core, crimson)
				fx.flare(jet, 2.0, core, gold, 4, t * 8.0)
		"iron_steed_plasma_flame_cone":
			var half_a := float(e.get("half_angle", deg_to_rad(30.0)))
			var mouth := muz0
			var end_mid: Vector3 = fx.sim.terrain.surface(S.point_on_sphere(p, fwd * r), 1.4)
			var cone_dir := (end_mid - mouth).normalized()
			var cone_end_r := r * sin(half_a) * 0.92
			fx.flare(mouth, 2.2, core, gold, 6, t * 8.0)
			_cylinder_wall(fx, mouth, cone_dir, side, 0.65, cone_end_r, 0.0, mouth.distance_to(end_mid), Color(gold, fade * 0.62), Color(crimson, 0.0), 14, 1.15, t * 7.5)
			fx.beam(mouth, end_mid, 0.95, core, gold)
			for s_i in 7:
				var th := lerpf(-half_a * 0.88, half_a * 0.88, s_i / 6.0)
				var f_dir := fwd * cos(th) + side * sin(th)
				var prev_f := mouth
				for seg in range(1, 7):
					var fu := seg / 6.0
					var swirl := sin(fu * 8.0 - t * 14.0 + s_i * 1.7) * (1.6 * fu)
					var fp: Vector3 = mouth.lerp(fx.sim.terrain.surface(S.point_on_sphere(p, f_dir * (r * (0.85 + 0.15 * sin(t * 9.0 + s_i)))), 1.0), fu) + side * (swirl * 0.55) + p * (absf(swirl) * 0.45)
					fx.beam(prev_f, fp, (0.38 + 0.65 * fu) * (1.15 - 0.55 * fu), gold if seg < 4 else crimson, crimson)
					prev_f = fp
			for ring_k in 3:
				var ru := fposmod(t * 2.4 + ring_k / 3.0, 1.0)
				var rc := mouth.lerp(end_mid, ru)
				var rr := lerpf(0.8, cone_end_r * 0.9, ru)
				fx.paint = Color(gold.lerp(crimson, ru), fade * (1.0 - 0.55 * ru))
				fx.ring(rc, side * rr, p * (rr * 0.72))
		"iron_steed_jet_leap_slam":
			var u := clampf(t * 2.2, 0.0, 1.0)
			for s_x: float in [-1.3, 1.3]:
				var head := _parabola_ribbon(fx, source + side * s_x, o + side * s_x, p, 22.0, 0.0, u, 0.72, core, crimson, 8)
				fx.flare(head, 2.1, core, gold, 4, t * 6.0)
			if u >= 0.55:
				var bu := smoothstep(0.55, 1.0, u)
				_surface_band(fx, p, r * 0.55 * bu, r * 0.9 * bu, r * 1.1 * bu, 0.52, core, crimson, 40)
				fx.flare(o + p * 1.8, 6.2 * (1.1 - 0.35 * bu), core, gold, 8, t * 3.0)

		# =====================================================================
		# 22. ROBIN HOOD — Sherwood Outlaw
		# =====================================================================
		"smoke_jam_arrow_zone":
			_surface_band(fx, p, r * 0.78, r * 0.94, r * 1.05, 0.45, jade, glow, 40)
			for i in 5:
				var puff_n := S.point_on_sphere(p, fwd.rotated(p, i * TAU / 5.0 + t * 0.45) * (r * 0.46))
				var puff_o: Vector3 = fx.sim.terrain.surface(puff_n, 0.3)
				_cylinder_wall(fx, puff_o, puff_n, fwd, r * 0.34, r * 0.44, 0.2, 5.2, Color(jade, fade * 0.25), Color(glow, 0.0), 12, 0.4, t + i)
			for i in 10:
				var u := fposmod(t * 2.35 + i / 10.0, 1.0)
				var land: Vector3 = fx.sim.terrain.surface(S.point_on_sphere(p, fwd.rotated(p, i * 2.39996) * (r * 0.82 * sqrt((i + 0.5) / 10.0))), 0.3)
				var sky := land + p * 22.0 - fwd * 7.5
				var arr := sky.lerp(land, u)
				var a_dir := (land - sky).normalized()
				_holo_blade(fx, arr, arr - a_dir * 5.2, side, 0.72, 0.0, core, jade)
		"piercing_cyan_arrow":
			var end_pt := o + p * 1.8
			if e.origin.is_equal_approx(p):
				end_pt = muz0 + fwd * r
			var dir := (end_pt - muz0).normalized()
			var rx := dir.cross(p).normalized()
			_slash_crescent(fx, muz0 - dir * 1.5, p, dir, 1.15, 3.4, 1.1, 0.0, 0.0, core, jade, glow, 12)
			fx.beam(muz0, end_pt, 0.76, core, jade)
			_holo_blade(fx, end_pt + dir * 2.8, end_pt - dir * 5.0, rx, 1.65, 0.0, core, jade)
			fx.flare(muz0, 2.2, core, jade, 4, t * 4.0)
			for i in 5:
				var u := 0.16 + i * 0.18
				var rp := muz0.lerp(end_pt, u)
				_cylinder_wall(fx, rp - dir * 0.5, dir, rx, 2.3 - i * 0.22, 1.9 - i * 0.18, 0.0, 1.0, Color(jade, fade * 0.55), Color(glow, 0.0), 6, 0.0, t * 3.0 + i)
		"optical_cloak_shimmer":
			_cylinder_wall(fx, o, p, fwd, 3.1, 2.4, 0.2, 7.6, Color(jade, fade * 0.26), Color(violet, 0.0), 6, 0.35, t * 1.4)
			for band in 5:
				var y_h := fposmod(t * 1.85 + band / 5.0, 1.0) * 7.6
				var rad_b := maxf(1.2, 3.1 * sin(clampf(y_h / 7.6, 0.1, 0.95) * PI))
				_poly(fx, o + p * y_h, fwd, side, 6, rad_b, band * 0.5 + t)
			_surface_band(fx, p, 2.2, 3.6, 4.8, 0.35, jade, violet, 24)

		# =====================================================================
		# 23. MIYAMOTO MUSASHI — Niten Ichi-Ryu Sword Saint
		# =====================================================================
		"five_rings_slash_matrix":
			var ring_offsets := [Vector2(0, 0), Vector2(0.48, 0.48), Vector2(-0.48, 0.48), Vector2(0.48, -0.48), Vector2(-0.48, -0.48)]
			var ring_cols := [core, gold, glow, crimson, jade]
			for ri in 5:
				var ro: Vector2 = ring_offsets[ri]
				var rn := S.point_on_sphere(p, (fwd * ro.x + side * ro.y) * r)
				_surface_band(fx, rn, r * 0.32, r * 0.42, r * 0.5, 0.45, ring_cols[ri], glow, 28)
			var hot_i := int(floor(t * 10.0)) % 10
			for i in 10:
				var a := i * PI / 5.0 + 0.15
				var c0 := o + (fwd * cos(a) + side * sin(a)) * r + p * (0.9 + (i % 3) * 1.6)
				var c1 := o - (fwd * cos(a + 0.35) + side * sin(a + 0.35)) * r + p * (2.6 - (i % 2) * 1.3)
				var hot := i == hot_i or i == (hot_i + 5) % 10
				fx.beam(c0, c1, 0.85 if hot else 0.24, core if hot else Color(glow, fade * 0.38), violet if i % 2 == 0 else glow)
				if hot:
					fx.flare((c0 + c1) * 0.5, 3.0, core, glow, 4, t * 6.0)
		"x_cross_plasma_slash":
			var u := smoothstep(0.0, 0.35, t)
			var mid := o + fwd * (r * 0.55 * u) + p * 2.6
			var span := maxf(6.5, r * 0.48)
			var up_a := (p * 0.82 - side * 0.57).normalized()
			var up_b := (p * 0.82 + side * 0.57).normalized()
			_slash_crescent(fx, mid - fwd * 3.5, up_a, fwd, 0.95, span, span * 0.42, 0.0, 0.0, core, glow, violet, 16)
			_slash_crescent(fx, mid - fwd * 3.0, up_b, fwd, 0.88, span * 0.88, span * 0.38, 0.0, 0.0, core, violet, glow, 16)
			fx.flare(mid + fwd * (span * 0.55), 3.8 * (1.1 - 0.4 * prog), core, violet, 4, PI * 0.25)
		"iaijutsu_void_dash":
			if t < 2.0 and life > 2.1:
				var guard_c := o + p * 3.2 + fwd * 2.2
				_slash_crescent(fx, guard_c - fwd * 1.2, side, fwd, 1.2, 4.2, 1.65, 0.0, 0.0, core, glow, violet, 16)
				_surface_band(fx, p, 2.6, 3.8, 4.8, 0.38, glow, violet, 28)
				fx.flare(guard_c + fwd * 1.4, 2.0, core, glow, 4, t * 2.5)
			else:
				fx.beam(source, o + p * 2.3, 1.05, core, violet)
				var fin := o + p * 2.4
				fx.flare(fin, 5.2, core, glow, 8, PI * 0.25)
				fx.beam(fin - side * 5.2 - p * 2.6, fin + side * 5.2 + p * 2.6, 0.65, core, glow)
				fx.beam(fin - side * 5.2 + p * 2.6, fin + side * 5.2 - p * 2.6, 0.65, core, violet)

		# =====================================================================
		# 24. QUETZALCOATL — Feathered Serpent
		# =====================================================================
		"moving_feather_tornado":
			_surface_band(fx, p, r * 0.45, r * 0.7, r * 0.92, 0.45, jade, gold, 36)
			_cylinder_wall(fx, o, p, fwd, r * 0.18, r * 0.58, 0.0, 12.5, Color(jade, fade * 0.38), Color(gold, fade * 0.22), 16, 1.4, t * 4.2)
			_cylinder_wall(fx, o, p, fwd, r * 0.58, r * 0.86, 12.5, 24.0, Color(gold, fade * 0.22), Color(jade, 0.0), 16, 1.4, t * 4.2 + 1.4)
			for strand in 2:
				var prev_t := o + fwd.rotated(p, strand * PI + t * 5.5) * (r * 0.18)
				for i in range(1, 17):
					var f := i / 16.0
					var rad_t := r * (0.18 + 0.66 * f)
					var ang := strand * PI + f * TAU * 2.4 + t * 5.5
					var tp := o + p * (f * 23.0) + (fwd * cos(ang) + side * sin(ang)) * rad_t
					fx.beam(prev_t, tp, 0.42 * (1.1 - 0.35 * f), core if i % 4 == 0 else jade, gold if strand == 0 else jade)
					prev_t = tp
			for f_k in 10:
				var fa := f_k * TAU / 10.0 + t * 5.2
				var fh := 2.5 + (f_k % 5) * 3.8
				var fr := r * (0.24 + 0.52 * (fh / 22.0))
				var f_tip := o + p * fh + (fwd * cos(fa) + side * sin(fa)) * fr
				var tang_f := (-fwd * sin(fa) + side * cos(fa)).normalized()
				_holo_blade(fx, f_tip + tang_f * 2.2 + p * 0.8, f_tip - tang_f * 1.4, p, 0.72, 0.0, core, gold if f_k % 2 == 0 else jade)
		"serrated_plasma_rend":
			var half_a := float(e.get("half_angle", deg_to_rad(50.0)))
			var reach := r * smoothstep(0.0, 0.35, t)
			for jaw: float in [-1.0, 1.0]:
				var jaw_up := (p + side * (jaw * 0.22)).normalized()
				_slash_crescent(fx, o + p * 0.6, jaw_up, fwd, half_a * 0.95, reach, maxf(5.5, reach * 0.32), 2.0, 0.5, core, jade if jaw < 0.0 else gold, glow, 16)
				for tooth in 6:
					var f := (tooth + 1.0) / 6.0
					var th := jaw * lerpf(half_a, 0.08, f)
					var dir := fwd * cos(th) + side * sin(th)
					var tp := o + dir * (reach * f) + p * 2.0
					_holo_blade(fx, tp + dir * 2.6 - side * (jaw * 1.2), tp - dir * 1.2, p, 0.85, 0.0, core, gold)
			fx.flare(o + fwd * (reach * 0.92) + p * 2.0, 3.6, core, jade, 6, t * 5.0)
		"feathered_cyclone_wave":
			var wave_n: Vector3 = e.origin.slerp(p, prog)
			var w_fwd := S.tangent(wave_n, fwd)
			var w_side := wave_n.cross(w_fwd).normalized()
			var w_o: Vector3 = fx.sim.terrain.surface(wave_n, 0.5)
			_cylinder_wall(fx, w_o, wave_n, w_fwd, r * 0.45, r * 1.05, 0.0, 11.5, Color(jade, fade * 0.48), Color(gold, 0.0), 14, 1.3, t * 6.5)
			_surface_band(fx, wave_n, r * 0.5, r * 0.92, r * 1.15, 0.45, jade, gold, 28)
			for i in 16:
				var a := i * TAU / 16.0 + t * 8.0
				var rad_f := r * (0.38 + 0.62 * ((i % 4) / 3.0))
				var tip_f := w_o + wave_n * (1.2 + (i % 5) * 1.8) + (w_fwd * cos(a) + w_side * sin(a)) * rad_f
				var tail_f := tip_f + (wave_n * 2.2 - w_fwd * 1.1)
				_holo_blade(fx, tip_f, tail_f, w_side, 0.85, 0.0, core, gold if i % 2 == 0 else jade)
		"feathered_serpent_ascend":
			_cylinder_wall(fx, o, p, fwd, 3.6, 5.2, 0.0, 15.0, Color(jade, fade * 0.42), Color(gold, 0.0), 14, 1.1, t * 4.0)
			var prev_s := o + p * 0.4
			for i in range(1, 19):
				var f := i / 18.0
				var ang := f * TAU * 2.2 + t * 6.0
				var sp := o + p * (f * 15.0) + (fwd * cos(ang) + side * sin(ang)) * (3.4 * sin(f * PI + 0.25))
				fx.beam(prev_s, sp, 0.62, core if i == 18 else jade, gold)
				prev_s = sp
			var wing_c := o + p * (8.5 * smoothstep(0.0, 0.6, prog) + 3.2)
			fx.flare(wing_c, 3.6, core, gold, 8, t * 2.0)
			for s_x: float in [-1.0, 1.0]:
				for f_i in 4:
					var w_tip := wing_c + side * (s_x * (8.6 - f_i * 1.3)) + p * (3.8 - f_i * 1.1) - fwd * (1.4 + f_i * 0.5)
					_holo_blade(fx, w_tip, wing_c, p, 1.05, 0.0, core, jade if f_i % 2 == 0 else gold)
		"sky_serpent_blade_dive":
			var dive_top := source + p * 14.0
			var u := clampf(t * 2.8, 0.0, 1.0)
			var cur := dive_top.lerp(o + p * 1.2, u)
			fx.beam(dive_top, cur, 1.1, core, jade)
			_holo_blade(fx, cur, cur + (dive_top - cur).normalized() * 6.5, side, 2.2, 4.5, core, gold)
			if u >= 0.35:
				var su := smoothstep(0.35, 1.0, u)
				_surface_band(fx, p, r * 0.62 * su, r * 0.92 * su, r * 1.1 * su, 0.48, jade, gold, 36)
				_slash_crescent(fx, o, p, fwd, 1.35, r * 0.85 * su, 5.5, 1.8, 0.5, core, jade, gold, 16)
				fx.flare(o + p * 1.6, 4.8 * (1.1 - 0.35 * su), core, gold, 8, t * 3.0)
			for i in 3:
				var da := t * 2.6 + i * TAU / 3.0
				var dp := o + p * 4.8 + (fwd * cos(da) + side * sin(da)) * (r * 0.52)
				fx.flare(dp, 1.8, core, jade, 4, t * 5.0 + i)
		"aerial_feather_rain":
			_surface_band(fx, p, r * 0.8, r * 0.95, r * 1.06, 0.45, jade, gold, 40)
			var cnt_f := int(24 * detail_scale) if detail_scale < 1.0 else 24
			for i in cnt_f:
				var u := fposmod(t * 2.3 + i * 0.381966, 1.0)
				var dir_i := fwd.rotated(p, i * 2.39996)
				var normal := S.point_on_sphere(p, dir_i * (r * 0.92 * sqrt((i + 1.0) / float(cnt_f))))
				var tip_r: Vector3 = fx.sim.terrain.surface(normal, 0.35 + (1.0 - u) * 18.0)
				var tail_r := tip_r + (normal * 3.6 - dir_i * 1.2)
				_holo_blade(fx, tip_r, tail_r, normal.cross(dir_i).normalized(), 0.78, 0.0, core, gold if i % 3 == 0 else jade)
				if u > 0.84:
					fx.flare(fx.sim.terrain.surface(normal, 0.45), 1.9, core, jade, 4, i)
		_:
			_surface_band(fx, p, r * 0.75, r * 0.94, r * 1.08, 0.45, core, glow, 32)
