extends RefCounted

static func check(skill,origin: Vector3,point: Vector3,rules) -> String:
	if not point.is_finite() or point.is_zero_approx():
		return "Hãy chọn một điểm trên hành tinh."
	var distance: float = rules.dist(origin,point.normalized())
	if skill.reach > 0 and distance > skill.reach + .05:
		return "Ngoài tầm %d m." % roundi(skill.reach)
	if distance < skill.minimum:
		return "Quá gần! Khoảng cách tối thiểu %d m." % roundi(skill.minimum)
	return ""

static func preview(hud,skill,origin: Vector3,point: Vector3,rules) -> void:
	if skill.reach > 0:
		hud._zone(origin,skill.reach,Color.CYAN)
	if point.is_zero_approx():
		return
	var hist: Dictionary = skill.get("historical") if skill is Object and "historical" in skill else {}
	var targeting := String(hist.get("targeting",""))
	var aimed := constrain(skill,origin,point,rules)
	var valid: bool = check(skill,origin,aimed,rules).is_empty()
	var tint: Color = skill.tint if valid else Color.RED
	if targeting == "line_skillshot" and skill.reach > 0 and not origin.is_equal_approx(aimed):
		var s = rules.Sphere
		var fwd: Vector3 = s.tangent(origin,aimed)
		var arc_deg := float(hist.get("arc_deg",hist.get("cone_deg",hist.get("spread_deg",0.0))))
		if arc_deg > 0.0:
			var half_rad := deg_to_rad(arc_deg * 0.5)
			var tip_a: Vector3 = s.point_on_sphere(origin,fwd.rotated(origin,-half_rad)*skill.reach)
			var tip_b: Vector3 = s.point_on_sphere(origin,fwd.rotated(origin,half_rad)*skill.reach)
			_sphere_line(hud,origin,tip_a,tint,2.1)
			_sphere_line(hud,origin,tip_b,tint,2.1)
			var last_arc := Vector3.ZERO
			for i in 17:
				var ang := lerpf(-half_rad,half_rad,i/16.0)
				var edge_n: Vector3 = s.point_on_sphere(origin,fwd.rotated(origin,ang)*skill.reach)
				var eq: Vector3 = hud.state.terrain.surface(edge_n,.65)
				if i>0 and hud.view.visible(last_arc) and hud.view.visible(eq):
					hud.draw_line(hud.view.screen(last_arc),hud.view.screen(eq),tint,2.2,true)
				last_arc = eq
		else:
			var end_n: Vector3 = aimed if hist.has("dash_range") or String(hist.get("id","")) in ["ares_berserker_charge","guanyu_mounted_qua_ngu_quan"] else s.point_on_sphere(origin,fwd*skill.reach)
			var axis: Vector3 = origin.cross(end_n).normalized()
			var half_w := maxf(1.5,float(hist.get("width",5.0))*0.5)
			if not axis.is_zero_approx():
				for sign_x in [-1.0,1.0]:
					var a_side: Vector3 = s.point_on_sphere(origin,axis*(half_w*sign_x))
					var b_side: Vector3 = s.point_on_sphere(end_n,axis*(half_w*sign_x))
					_sphere_line(hud,a_side,b_side,tint,2.0)
			_sphere_line(hud,origin,end_n,Color(tint,.75),1.8)
	elif targeting == "single_target":
		hud._zone(aimed,3.2,tint)
	elif skill.radius > 0:
		hud._zone(aimed,skill.radius,tint)
	hud._label("%d m" % roundi(rules.dist(origin,aimed)),hud.pointer+Vector2(12,-16),16,tint,true)

# 1 đơn vị = 1 mét. Cắt theo độ dài cung, không dùng dây cung xuyên hành tinh.
static func constrain(skill,origin: Vector3,p: Vector3,rules) -> Vector3:
	if not p.is_finite() or p.is_zero_approx():
		return Vector3.ZERO
	var q := p.normalized()
	var hist: Dictionary = skill.get("historical") if skill is Object and "historical" in skill else {}
	var line_aim: bool = String(hist.get("targeting","")) == "line_skillshot" and float(skill.reach) > 0.0
	if (skill.code in ["storm","vault"] or line_aim) and rules.dist(origin,q)>float(skill.reach):
		var dir: Vector3 = rules.Sphere.tangent(origin,q)
		if not dir.is_zero_approx():
			return rules.Sphere.point_on_sphere(origin,dir*float(skill.reach))
	return q

static func _sphere_line(hud,a_up: Vector3,b_up: Vector3,tint: Color,width:=2.0,lift:=.65) -> void:
	var last := Vector3.ZERO
	for i in 17:
		var q: Vector3 = hud.state.terrain.surface(a_up.slerp(b_up,i/16.),lift)
		if i>0 and hud.view.visible(last) and hud.view.visible(q):
			hud.draw_line(hud.view.screen(last),hud.view.screen(q),tint,width,true)
		last = q

# Vẽ trên mặt cầu để đường ngắm không cắt xuyên đồi hay hiện sau hành tinh.
static func secondary_preview(hud,k,c,p: Vector3,enemy) -> void:
	var s = preload("res://scripts/simulation.gd")
	var hero: String = String(k.hero)
	var reach: float = float(k.reach)
	var radius: float = float(k.radius)
	var tint: Color = k.tint
	# 1) Khóa 1 mục tiêu (Anubis).
	if hero=="Anubis":
		hud._zone(c.up,reach,Color(tint,.75))
		if k.valid(enemy) and enemy.team!=c.team:
			var dist_e: float = c.up.angle_to(enemy.up)*s.R
			var in_range := dist_e<=reach+.05
			var lock_col := tint if in_range else Color.RED
			hud._zone(enemy.up,enemy.radius+1.15,lock_col)
			var center_3d: Vector3 = enemy.center()
			if hud.view.visible(center_3d):
				hud._reticle(hud.view.screen(center_3d),18.,lock_col)
			hud._label("%d / %d m" % [roundi(dist_e),roundi(reach)],hud.pointer+Vector2(14,-16),15,lock_col,true)
		else:
			hud._label("Chọn địch ≤ %d m" % roundi(reach),hud.pointer+Vector2(14,-16),15,tint,true)
		return
	var end: Vector3 = k.endpoint(c,p)
	# 2) Chọn vùng nhỏ tự kẹp trong tầm (Poseidon) & Pháo mục tiêu/hướng (Classic).
	if hero in ["Poseidon","Titan gốc"]:
		hud._zone(c.up,reach,Color(tint,.55))
		if not end.is_zero_approx():
			hud._zone(end,radius,tint)
			_sphere_line(hud,c.up,end,Color(tint,.7),1.8)
			var d_aoe: float = c.up.angle_to(end)*s.R
			hud._label("%d / %d m" % [roundi(d_aoe),roundi(reach)],hud.pointer+Vector2(14,-16),15,tint,true)
		if hero=="Poseidon":
			return
	if end.is_zero_approx() or c.up.angle_to(end)*s.R<.2:
		return
	# 3) Đường thẳng / Định hướng từ chân Titan về phía con trỏ (Thor, Zeus, Achilles, Hades, Wukong, Classic).
	var axis: Vector3 = c.up.cross(end).normalized()
	if axis.is_zero_approx():
		return
	var width: float = radius if hero!="Titan gốc" else 1.4
	var neck_frac := .86
	for sign_x in [-1.,1.]:
		var last := Vector3.ZERO
		for i in 19:
			var frac := (i/18.)*neck_frac
			var normal: Vector3 = s.point_on_sphere(c.up.slerp(end,frac),axis*(width*sign_x))
			var q: Vector3 = hud.state.terrain.surface(normal,.65)
			if i>0 and hud.view.visible(last) and hud.view.visible(q):
				hud.draw_line(hud.view.screen(last),hud.view.screen(q),tint,2.1,true)
			last = q
	# Đường tâm định hướng & đầu mũi tên rõ nét ở cuối tầm.
	_sphere_line(hud,c.up,end,Color(tint,.58),1.6)
	var neck_up: Vector3 = c.up.slerp(end,neck_frac)
	var barb_w: float = maxf(width*1.32,3.4)
	var tip_3d: Vector3 = hud.state.terrain.surface(end,.68)
	for sign_x in [-1.,1.]:
		var shoulder_n: Vector3 = s.point_on_sphere(neck_up,axis*(width*sign_x))
		var barb_n: Vector3 = s.point_on_sphere(neck_up,axis*(barb_w*sign_x))
		var sh_3d: Vector3 = hud.state.terrain.surface(shoulder_n,.68)
		var bb_3d: Vector3 = hud.state.terrain.surface(barb_n,.68)
		if hud.view.visible(sh_3d) and hud.view.visible(bb_3d):
			hud.draw_line(hud.view.screen(sh_3d),hud.view.screen(bb_3d),tint,2.2,true)
		if hud.view.visible(bb_3d) and hud.view.visible(tip_3d):
			hud.draw_line(hud.view.screen(bb_3d),hud.view.screen(tip_3d),tint,2.5,true)
	# Vòng cung bán nguyệt quét rộng cho Song Kích của Hades.
	if hero=="Hades":
		var fwd_end: Vector3 = s.tangent(end,end-c.up)
		var last_arc := Vector3.ZERO
		for i in 17:
			var ang := -1.15+i*(2.3/16.)
			var arc_n: Vector3 = s.point_on_sphere(end,fwd_end.rotated(end,ang)*radius - fwd_end*(radius*.75))
			var aq: Vector3 = hud.state.terrain.surface(arc_n,.68)
			if i>0 and hud.view.visible(last_arc) and hud.view.visible(aq):
				hud.draw_line(hud.view.screen(last_arc),hud.view.screen(aq),tint,2.2,true)
			last_arc = aq
	if hero!="Titan gốc":
		hud._label("%d m" % roundi(reach),hud.pointer+Vector2(14,-16),15,tint,true)
