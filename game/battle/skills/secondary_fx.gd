extends RefCounted
const S = preload("res://scripts/simulation.gd")
const Scene = preload("res://battle/skills/burst.tscn")
const Field = preload("res://battle/skills/field.gdshader")
const Cage = preload("res://battle/skills/cage.gdshader")

var active: Array[Dictionary] = []
var cylinder := CylinderMesh.new()

func _init() -> void:
	cylinder.top_radius = 1.
	cylinder.bottom_radius = 1.
	cylinder.height = 2.
	cylinder.cap_top = false
	cylinder.cap_bottom = false
	cylinder.radial_segments = 32

func water(root: Node3D) -> MeshInstance3D:
	var mesh := MeshInstance3D.new()
	mesh.mesh = cylinder
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = Cage
	mesh.material_override = mat
	root.add_child(mesh)
	return mesh

func _model_root(v,c) -> Node3D:
	if not is_instance_valid(c) or not v.models.has(c.id):
		return null
	var m: Dictionary = v.models[c.id]
	var node = m.get("node")
	return node as Node3D if is_instance_valid(node) else null

func _bone(v,c,names: Array) -> Node3D:
	var root := _model_root(v,c)
	if not root:
		return null
	for key: String in names:
		var found := root.find_child(key,true,false) as Node3D
		if found:
			return found
	return null

func _bone_pos(v,c,names: Array,fallback: Vector3) -> Vector3:
	var node := _bone(v,c,names)
	return node.global_position if node else fallback

func _tween_rot(v,bone: Node3D,offset: Vector3,windup: float,hold: float,recover: float) -> void:
	if not is_instance_valid(bone):
		return
	var base: Vector3 = bone.get_meta("orig_rot",bone.rotation)
	bone.set_meta("orig_rot",base)
	var tw := bone.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_property(bone,"rotation",base+offset,windup)
	if hold>0.:
		tw.tween_interval(hold)
	tw.tween_property(bone,"rotation",base,recover)
	v.motions.append(tw)

func _pose_cast(v,c,hero: String,item: Dictionary) -> void:
	var root := _model_root(v,c)
	if not root:
		return
	match hero:
		"Titan gốc":
			_tween_rot(v,_bone(v,c,["ArmR"]),Vector3(-.45,0.,0.),.36,.08,.28)
			_tween_rot(v,_bone(v,c,["ArmL"]),Vector3(-.45,0.,0.),.36,.08,.28)
		"Thor":
			_tween_rot(v,_bone(v,c,["ArmR"]),Vector3(-.95,0.,-.25),.15,.95,.25)
			var hammer := _bone(v,c,["Mjolnir"])
			if hammer:
				item.hammer = hammer
		"Zeus":
			_tween_rot(v,_bone(v,c,["ArmR"]),Vector3(-.52,0.,0.),.32,.14,.28)
			var slide := _bone(v,c,["RailSlide"])
			if slide:
				var base_p: Vector3 = slide.get_meta("orig_pos",slide.position)
				slide.set_meta("orig_pos",base_p)
				var tw := slide.create_tween().set_trans(Tween.TRANS_SINE)
				tw.tween_interval(.34)
				tw.tween_property(slide,"position",base_p+Vector3(0.,.32,0.),.05)
				tw.tween_property(slide,"position",base_p,.26)
				v.motions.append(tw)
		"Achilles":
			_tween_rot(v,_bone(v,c,["HopliteShield","ArmL"]),Vector3(-.28,-.38,0.),.1,.34,.22)
			_tween_rot(v,_bone(v,c,["SpearLance","ArmR"]),Vector3(-.55,0.,0.),.1,.34,.22)
		"Poseidon":
			_tween_rot(v,_bone(v,c,["Trident","ArmR"]),Vector3(-.62,0.,0.),.18,.24,.28)
		"Hades":
			var arm := _bone(v,c,["ArmR"])
			if is_instance_valid(arm):
				var base_r: Vector3 = arm.get_meta("orig_rot",arm.rotation)
				arm.set_meta("orig_rot",base_r)
				var tw := arm.create_tween().set_trans(Tween.TRANS_SINE)
				tw.tween_property(arm,"rotation",base_r+Vector3(-.35,.65,.35),.12)
				tw.tween_property(arm,"rotation",base_r+Vector3(-.45,-.85,-.25),.34)
				tw.tween_property(arm,"rotation",base_r,.26)
				v.motions.append(tw)
		"Anubis":
			_tween_rot(v,_bone(v,c,["WingL"]),Vector3(0.,0.,.36),.25,2.05,.3)
			_tween_rot(v,_bone(v,c,["WingR"]),Vector3(0.,0.,-.36),.25,2.05,.3)
		"Wukong":
			var arm_w := _bone(v,c,["ArmR"])
			if is_instance_valid(arm_w):
				var base_w: Vector3 = arm_w.get_meta("orig_rot",arm_w.rotation)
				arm_w.set_meta("orig_rot",base_w)
				var tw := arm_w.create_tween().set_trans(Tween.TRANS_SINE)
				tw.tween_property(arm_w,"rotation",base_w+Vector3(-1.35,0.,0.),.34)
				tw.tween_property(arm_w,"rotation",base_w+Vector3(.22,0.,0.),.08)
				tw.tween_property(arm_w,"rotation",base_w,.3)
				v.motions.append(tw)
		"Vigilante":
			_tween_rot(v,_bone(v,c,["WingL"]),Vector3(0.,0.,.42),.1,.45,.28)
			_tween_rot(v,_bone(v,c,["WingR"]),Vector3(0.,0.,-.42),.1,.45,.28)
			_tween_rot(v,_bone(v,c,["ArmL"]),Vector3(-.5,0.,0.),.1,.72,.25)
			_tween_rot(v,_bone(v,c,["ArmR"]),Vector3(-.5,0.,0.),.1,.72,.25)

func launch(v,e: Dictionary) -> void:
	if active.size()>=24:
		return
	var hero: String = String(e.hero)
	var tint: Color = e.tint
	var root := Scene.instantiate() as Node3D
	v.parent.add_child(root)
	var disk := root.get_node("Disk") as MeshInstance3D
	var mat := ShaderMaterial.new()
	mat.shader = Field
	mat.set_shader_parameter("tint",tint)
	mat.set_shader_parameter("emission_scale",1.15)
	var style := 0
	if hero=="Poseidon":
		style = 1
	elif hero=="Hades":
		style = 2
	elif hero in ["Anubis","Achilles","Wukong"]:
		style = 3
	elif hero in ["Titan gốc","Zeus","Thor","Vigilante"]:
		style = 4
	mat.set_shader_parameter("style",style)
	disk.material_override = mat
	var sparks := root.get_node("Sparks") as GPUParticles3D
	var pmat := sparks.process_material.duplicate() as ParticleProcessMaterial
	pmat.color = tint
	sparks.visibility_aabb = AABB(Vector3(-40,-8,-40),Vector3(80,28,80))
	if hero=="Titan gốc":
		sparks.amount = 56
		sparks.lifetime = .65
		pmat.initial_velocity_min = 7.
		pmat.initial_velocity_max = 24.
	elif hero=="Poseidon":
		sparks.amount = 60
		sparks.lifetime = .75
		pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pmat.emission_ring_axis = Vector3.UP
		pmat.emission_ring_radius = float(e.radius)
		pmat.emission_ring_inner_radius = float(e.radius)*.65
		pmat.initial_velocity_min = 4.
		pmat.initial_velocity_max = 14.
		pmat.color = Color("8ef7ff")
	elif hero=="Wukong":
		sparks.amount = 52
		sparks.lifetime = .7
		pmat.initial_velocity_min = 5.
		pmat.initial_velocity_max = 18.
		pmat.color = Color("ffe07d")
	elif hero=="Vigilante":
		sparks.amount = 44
		sparks.lifetime = .52
		pmat.initial_velocity_min = 6.
		pmat.initial_velocity_max = 19.
		pmat.color = Color("ffb457")
	elif hero=="Anubis":
		sparks.amount = 48
		sparks.lifetime = .45
		pmat.initial_velocity_min = 4.
		pmat.initial_velocity_max = 13.
	sparks.process_material = pmat
	var cage: MeshInstance3D = water(root) if hero=="Poseidon" else null
	var delay: float = {"Thor":.15,"Zeus":.35,"Titan gốc":.4,"Wukong":.4,"Achilles":.1,"Poseidon":.2,"Hades":.12,"Anubis":.25,"Vigilante":.1}[hero]
	var item := {"event":e,"root":root,"mat":mat,"sparks":sparks,"water":cage,"delay":delay,"fading":false,"fade_at":-1.,"fade":1.,"n":-1,"rise":0.,"hammer":null}
	_pose_cast(v,v.sim.commander(0),hero,item)
	var tw := root.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(x: float): item.rise = x,0.,1.,delay)
	v.motions.append(tw)
	active.append(item)

func _begin_fade(v,a: Dictionary,t: float) -> void:
	if bool(a.fading):
		return
	a.fading = true
	a.fade_at = t
	var hammer = a.get("hammer")
	if is_instance_valid(hammer):
		(hammer as Node3D).visible = true
	var root := a.root as Node3D
	if not is_instance_valid(root):
		active.erase(a)
		return
	var tw := root.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(val: float): a.fade = val,1.,0.,.5)
	tw.tween_callback(func():
		var hm = a.get("hammer")
		if is_instance_valid(hm):
			(hm as Node3D).visible = true
		if is_instance_valid(root):
			root.queue_free()
		active.erase(a))
	v.motions.append(tw)

func draw(v,c,speed:=1.0) -> void:
	for a in active.duplicate():
		var e: Dictionary = a.event
		var hero: String = String(e.hero)
		var t: float = maxf(0.,v.clock-float(e.start))
		if not is_instance_valid(a.root):
			var hm = a.get("hammer")
			if is_instance_valid(hm):
				(hm as Node3D).visible = true
			active.erase(a)
			continue
		if (bool(e.done) or not is_instance_valid(c) or c.hp<=0 or not c.titan) and not bool(a.fading):
			_begin_fade(v,a,t)
		var fade: float = float(a.fade)
		var root := a.root as Node3D
		if fade<=.005 or (bool(a.fading) and t>float(a.fade_at)+.62):
			var hm2 = a.get("hammer")
			if is_instance_valid(hm2):
				(hm2 as Node3D).visible = true
			root.queue_free()
			active.erase(a)
			continue
		var origin: Vector3 = e.from
		var dest: Vector3 = e.to
		var up: Vector3 = origin
		if is_instance_valid(c) and hero in ["Anubis","Vigilante","Achilles","Thor"]:
			up = c.up
		var start: Vector3 = v.sim.terrain.surface(up,4.8)
		var end: Vector3 = v.sim.terrain.surface(dest,1.)
		var dir: Vector3 = S.tangent(origin,dest)
		var x: Vector3 = dir.cross(origin).normalized()
		if x.is_zero_approx():
			x = S.tangent(origin,Vector3.RIGHT)
		var delay_s: float = float(a.delay)
		var rise: float = maxf(float(a.rise),smoothstep(0.,maxf(.04,delay_s),t))
		var q: Vector3 = start
		var r: float = .4+rise*1.35
		var burst := int(t>=delay_s)
		var color: Color = e.tint
		var radius_e: float = float(e.radius)
		v.paint = Color(color,fade)
		var sparks := a.sparks as GPUParticles3D
		sparks.speed_scale = speed

		match hero:
			"Titan gốc":
				# Nhịp 1 (0..0.4s): lõi pháo Classic tụ cầu sáng xanh trắng.
				var muzzle: Vector3 = _bone_pos(v,c,["GroundMuzzleR","Sentinel","ArmR"],start+dir*1.4)
				if t<.42:
					var cu := clampf(t/.4,0.,1.)
					var orb_r := .45+1.35*cu
					v.paint = Color(Color.WHITE,fade*(.55+.45*cu))
					v.ring(muzzle,x*orb_r*.55,up*orb_r*.55)
					v.paint = Color(color,fade)
					v.ring(muzzle,x*orb_r,up*orb_r)
					v.ring(muzzle,dir*orb_r,up*orb_r)
					for k in 6:
						var ang := k*TAU/6.+t*10.
						var rim := muzzle+(x*cos(ang)+up*sin(ang))*(2.6*(1.-cu*.65))
						v.line(rim,muzzle)
					q = muzzle
					r = 1.6*cu
					burst = 0
				else:
					# Nhịp 2 (0.4..0.75s): đạn đại bác plasma kéo vệt sáng bay dứt khoát.
					var u := clampf((t-.4)/.35,0.,1.)
					var shell_pt: Vector3 = muzzle.lerp(end,u)+up*sin(PI*u)*5.5
					if t<.76:
						var tail_pt: Vector3 = muzzle.lerp(end,maxf(0.,u-.22))+up*sin(PI*maxf(0.,u-.22))*5.5
						v.trace(shell_pt,tail_pt)
						v.paint = Color(Color.WHITE,fade)
						v.line(tail_pt,shell_pt)
						v.ring(shell_pt,x*.85,up*.85)
						v.paint = Color(color,fade)
						for i in 4:
							v.ring(shell_pt,x.rotated(dir,i*PI*.25)*1.45,up*1.45)
					# Nhịp 3 (>=0.75s): nổ xung kích xanh cyan–trắng lan rộng.
					q = shell_pt if t<.75 else end
					burst = int(t>=.75)
					if burst>0:
						var w_u := smoothstep(.74,1.12,t)
						r = radius_e*(.25+.75*w_u)
						v.paint = Color(Color.WHITE,fade*(1.-w_u*.5))
						v._surface_ring(dest,r,.55,56)
						v.paint = Color(color,fade*.85)
						v._surface_ring(dest,r*.72,.42,44)
						for k in 8:
							var sp := x.rotated(dest,k*TAU/8.)
							v.arc(end+dest*1.5,end+sp*r*.88+dest*.6,.85)

			"Thor":
				# Nhịp 1 (0..0.15s): tụ sét xanh coban quanh búa Mjolnir trên tay phải.
				var hand: Vector3 = _bone_pos(v,c,["ArmR","Mjolnir"],start+x*1.2)
				var hm_node = a.get("hammer")
				if is_instance_valid(hm_node):
					(hm_node as Node3D).visible = t<.15 or bool(a.fading)
				if t<.15:
					q = hand
					v.paint = Color("86f7ff",fade)
					v.ring(hand,x*(.8+rise),up*(.8+rise))
					for k in 4:
						v.arc(hand,hand+up*2.4+x*sin(t*35.+k)*1.4,.38)
					burst = 0
				else:
					# Nhịp 2 (0.15..1.35s): Mjolnir xoay tròn bay đi & đổi chiều bay vút về tay.
					var back := t>=.75
					var u := clampf((t-.75)/.6,0.,1.) if back else clampf((t-.15)/.6,0.,1.)
					var apex: Vector3 = end+dest*3.8
					q = apex.lerp(hand,u) if back else hand.lerp(apex,u)
					var travel_dir: Vector3 = -dir if back else dir
					var shaft := x.rotated(up,t*28.)
					var across := shaft.cross(up).normalized()
					# Đầu búa & cán búa Mjolnir xoay vù vù.
					v.paint = Color(Color.WHITE,fade)
					v.ring(q,x*1.9,across*1.9)
					v.paint = Color("8cf8ff",fade)
					for j in 6:
						var h := q+shaft*(.65+j*.22)
						v.line(h-across*1.75,h+across*1.75)
					v.line(q-shaft*2.1,q+shaft*.9)
					# Vệt sét ribbon coban–cyan & tia sét nhỏ tóe quanh búa.
					v.trace(q,q-travel_dir*6.5)
					v.paint = Color("2d6bff",fade*.95)
					v.arc(q,q-travel_dir*9.5,.75)
					v.paint = Color("7ef9ff",fade*.9)
					v.arc(q+x*.7,q-travel_dir*7.5-x*.7,.55)
					for k in 3:
						var spark_tip := q+(x*cos(t*19.+k*2.1)+up*sin(t*23.+k*2.1))*2.6
						v.arc(q,spark_tip,.32)
					r = 3.2
					burst = 1+int(back)+int(bool(e.done))
				# Nhịp 3: chớp sáng bắt búa tại tay Thor.
				if bool(a.fading):
					q = hand
					var catch_r := 1.4+(1.-fade)*5.2
					v.paint = Color(Color.WHITE,fade)
					v.ring(hand,x*catch_r,up*catch_r)
					v.paint = Color("498fff",fade*.9)
					for k in 6:
						var br := x.rotated(up,k*TAU/6.)
						v.arc(hand,hand+br*catch_r,.45)

			"Zeus":
				# Nhịp 1 (0..0.35s): 2 thanh ray khẩu Railgun tay phải phát sáng tụ điện.
				var gun_pt: Vector3 = _bone_pos(v,c,["GroundMuzzle","RailSlide","RailGun","ArmR"],start+x*1.2+dir*1.6)
				for sign_x in [-1.,1.]:
					var rail_a: Vector3 = gun_pt+x*sign_x*.36-dir*(.5+float(burst)*.65*fade)
					var rail_b: Vector3 = rail_a+dir*(3.2+rise*1.4)
					v.paint = Color(Color.WHITE if burst>0 else color,fade)
					v.line(rail_a,rail_b)
					v.line(rail_a+up*.14,rail_b+up*.14)
				if t<.35:
					v.paint = Color("b5ffff",fade*rise)
					v.ring(gun_pt+dir*1.2,x*(2.4-1.5*rise),up*(2.4-1.5*rise))
					v.arc(gun_pt-x*.4,gun_pt+x*.4,.28)
					v.arc(gun_pt+dir*1.8-x*.36,gun_pt+dir*1.8+x*.36,.32)
					q = gun_pt
					r = 1.8*rise
				else:
					# Nhịp 2 & 3 (>=0.35s): tia beam lõi trắng–viền cyan xuyên thẳng + vòng nén khí + tia điện tan chậm.
					var beam_end: Vector3 = v.sim.terrain.surface(dest,3.6)
					q = beam_end
					r = 4.5
					for i in 11:
						var off: Vector3 = x*(i-5)*.11
						var is_core: bool = absf(float(i-5))<=1.
						v.paint = Color(Color.WHITE if is_core else color,fade*(1. if is_core else .82))
						v.line(gun_pt+off,beam_end+off)
					for k in 10:
						var frac := (k+1.)/11.
						var ring_pt := gun_pt.lerp(beam_end,frac)
						var comp_r := (1.5+1.8*(1.-fade))*(1.-frac*.25)
						v.paint = Color(Color.WHITE if k%2==0 else color,fade*.85)
						v.ring(ring_pt,x*comp_r,up*comp_r)
					v.paint = Color("70f6ff",fade*.9)
					v.arc(gun_pt,beam_end,.55)
					v.arc(gun_pt+up*.25,beam_end-up*.25,.85)

			"Achilles":
				# Nhịp 1 & 2: màn chắn hình nón vàng–cyan trước Khiên Hoplite + dư ảnh tốc độ phía sau.
				var shield_pt: Vector3 = _bone_pos(v,c,["HopliteShield","ArmL"],start+dir*1.5-x*.9)
				var lance_tip: Vector3 = _bone_pos(v,c,["GroundMuzzleR","SpearSlide","SpearLance"],start+dir*3.6+x*1.1)
				var cone_apex: Vector3 = start+dir*5.2
				q = cone_apex
				for i in 12:
					var ang := i*TAU/12.+t*5.
					var edge: Vector3 = (x*cos(ang)+up*sin(ang))*3.8*rise
					v.paint = Color(Color("6bf8ff") if i%2==0 else color,fade*.92)
					v.line(shield_pt.lerp(start,.4)+edge,cone_apex)
					v.line(start+edge,start+edge-dir*(9.5*rise))
				v.paint = Color(Color.WHITE,fade)
				v.ring(cone_apex-dir*1.8,x*2.4*rise,up*2.4*rise)
				v.line(lance_tip-dir*2.4,cone_apex+dir*1.2)
				# Dư ảnh tốc độ (afterimage chevrons) dọc đường lướt.
				var begin_pt: Vector3 = v.sim.terrain.surface(origin,3.8)
				for g in 4:
					var gu := float(g)/4.
					var ghost_pt := begin_pt.lerp(start,gu)
					v.paint = Color(color,fade*(.25+.5*gu))
					v.line(ghost_pt-x*3.2-dir*1.8,ghost_pt+dir*1.4)
					v.line(ghost_pt+x*3.2-dir*1.8,ghost_pt+dir*1.4)
				# Nhịp 3: chớp nổ mũi giáo & sóng xung kích khi chạm mục tiêu.
				if bool(e.done):
					var imp_u := 1.-fade
					var imp_pt: Vector3 = v.sim.terrain.surface(up,1.2)+dir*3.2
					q = imp_pt
					r = 3.5+8.5*imp_u
					burst = 2
					v.paint = Color(Color.WHITE,fade)
					v.ring(imp_pt+up*2.2,x*(2.5+6.*imp_u),up*(2.5+6.*imp_u))
					v.paint = Color(color,fade*.9)
					v._surface_ring(up,r,.55,44)
					for k in 8:
						var ray := (x*cos(k*TAU/8.)+up*sin(k*TAU/8.))*(2.+5.5*imp_u)
						v.line(lance_tip,lance_tip+ray+dir*2.)

			"Poseidon":
				# Nhịp 1 (0..0.2s): tia nước áp suất bắn từ mũi Đinh Ba xuống tâm vùng chọn.
				var trident_pt: Vector3 = _bone_pos(v,c,["GroundMuzzleR","TridentSlide","Trident","ArmR"],start+dir*2.)
				q = end
				r = radius_e*rise
				if t<.42:
					var jet_fade := fade*(1.-smoothstep(.2,.42,t))
					var jet_tip := trident_pt.lerp(end+dest*1.5,rise)
					v.paint = Color(Color.WHITE,jet_fade)
					v.line(trident_pt,jet_tip)
					v.paint = Color(color,jet_fade)
					v.arc(trident_pt,jet_tip,.35)
					v.trace(jet_tip,trident_pt.lerp(jet_tip,maxf(0.,rise-.35)))
				# Nhịp 2 (0.2..2.7s): lồng trụ nước xanh biển–cyan xoay cuộn + vòng bọt sáng.
				var cage_h := 5.4*rise*(1.+.08*(1.-fade))
				var cage_mesh := a.water as MeshInstance3D
				cage_mesh.position.y = cage_h
				cage_mesh.scale = Vector3(maxf(.01,r),maxf(.01,cage_h),maxf(.01,r))
				var cage_mat := cage_mesh.material_override as ShaderMaterial
				cage_mat.set_shader_parameter("age",t)
				cage_mat.set_shader_parameter("opacity",fade*rise)
				v.paint = Color("9efaff",fade*rise*.88)
				v._surface_ring(dest,r,.45,52)
				v.ring(end+dest*(cage_h*2.-.4),x*r,dir*r)
				for k in 6:
					var swirl_ang := k*TAU/6.+t*2.8
					var wall_pt := end+(x*cos(swirl_ang)+dir*sin(swirl_ang))*r
					v.paint = Color("66e6ff",fade*rise*.65)
					v.line(wall_pt,wall_pt+dest*(cage_h*1.8))
				# Nhịp 3 (>=2.7s): vỡ tan thành hạt nước bắn tung tóe.
				burst = 1+int(bool(e.done))

			"Hades":
				# Nhịp 1 (0..0.12s): 2 lưỡi pha lê Song Kích bừng sáng xanh băng.
				var bident_pt: Vector3 = _bone_pos(v,c,["GroundMuzzle","Bident","ArmR"],start+x*1.1+dir*1.5)
				for side in [-1.,1.]:
					var prong_base: Vector3 = bident_pt+x*side*.38
					v.paint = Color("86faff",fade)
					v.line(prong_base-up*.8,prong_base+up*2.6*rise+dir*1.1*rise)
					v.paint = Color("7b4dff",fade*.85)
					v.arc(prong_base,prong_base+up*2.2*rise,.24)
				# Nhịp 2 & 3: vệt chém lưỡi liềm đen tím–xanh băng quét rộng mặt đất + sương lạnh tan chậm.
				var wave_u := clampf((t-.12)/.4,0.,1.)
				var wave_up: Vector3 = origin.slerp(dest,wave_u)
				q = v.sim.terrain.surface(wave_up,1.2)
				r = radius_e*(.5+.5*rise)
				if t>=.1:
					var w_dir := S.tangent(wave_up,dest) if wave_up.angle_to(dest)>.005 else dir
					for j in 6:
						var is_edge := j==0
						var is_ice := j==1
						var col_c := Color.WHITE if is_edge else (Color("67f5ff") if is_ice else Color("6b3fd4"))
						v.paint = Color(col_c,fade*(1. if j<2 else .78-j*.09))
						var arc_rad := 13.5-j*.85
						var last_pt := q+w_dir.rotated(wave_up,-1.22)*arc_rad-w_dir*(arc_rad*.78+j*.7)
						for i in range(1,25):
							var cur_pt := q+w_dir.rotated(wave_up,-1.22+i*.1016)*arc_rad-w_dir*(arc_rad*.78+j*.7)
							v.line(last_pt,cur_pt)
							last_pt = cur_pt
					# Sương băng thấp dọc mặt đất phía sau vệt chém.
					for m in 8:
						var mist_u := wave_u*(m+1.)/9.
						var mist_n := origin.slerp(dest,mist_u)
						var mist_o: Vector3 = v.sim.terrain.surface(mist_n,.45)
						var mist_r := 4.5+3.5*sin(mist_u*PI)
						v.paint = Color("8deeff",fade*.35)
						v._surface_ring(mist_n,mist_r,.4,24)
						v.line(mist_o-x*mist_r*.6,mist_o+x*mist_r*.6+mist_n*1.1)

			"Anubis":
				# Nhịp 1 & 2: 6 đỉnh trụ Obelisk sau lưng phát sáng rực → 6 tia laser vàng–cyan hội tụ đốt mục tiêu, tăng nhiệt theo giây.
				var victim = v.sim.bodies.get(int(e.id))
				var burn_pt: Vector3 = victim.center() if is_instance_valid(victim) and victim.hp>0 else end+dest*2.4
				q = v.sim.terrain.surface(dest,1.)
				var heat := clampf(t/2.2,0.,1.)
				r = 1.6+2.6*heat
				var frame_c := S.frame(up,c.forward if is_instance_valid(c) else dir)
				var wing_l: Vector3 = _bone_pos(v,c,["WingL"],start-frame_c.z*1.4-frame_c.x*1.8+up*1.8)
				var wing_r: Vector3 = _bone_pos(v,c,["WingR"],start-frame_c.z*1.4+frame_c.x*1.8+up*1.8)
				for j in 6:
					var left_side := j<3
					var slot := j%3
					var anchor_base := wing_l if left_side else wing_r
					var sign_s := -1. if left_side else 1.
					var tip_pos := anchor_base+frame_c.x*(sign_s*(.35+slot*.52))+up*(1.15+(2-slot)*.42)-frame_c.z*(.2+slot*.18)
					var beam_col := Color("ffd95e") if j%2==0 else Color("58f7ff")
					var alpha_b := fade*rise*(.72+.28*heat)
					v.paint = Color(Color.WHITE,alpha_b)
					v.ring(tip_pos,frame_c.x*(.35+.25*heat),up*(.35+.25*heat))
					v.paint = Color(beam_col,alpha_b)
					v.ring(tip_pos,frame_c.x*(.65+.35*heat),up*(.65+.35*heat))
					var mid_ctrl := tip_pos.lerp(burn_pt,.46)+up*(1.8+sin(t*7.+j)*.45)+frame_c.x*(sign_s*(1.1-heat*.45))
					var prev_p := tip_pos
					for seg in range(1,9):
						var su := seg/8.
						var omt := 1.-su
						var bez := omt*omt*tip_pos + 2.*omt*su*mid_ctrl + su*su*burn_pt
						v.paint = Color(beam_col,alpha_b)
						v.line(prev_p,bez)
						if heat>.35:
							v.paint = Color(Color.WHITE,alpha_b*heat*.85)
							v.line(prev_p+up*.06,bez+up*.06)
						prev_p = bez
				# Tâm hội tụ bốc cháy rực dần theo tầng sát thương (100% -> 135% -> 175%).
				v.paint = Color(Color.WHITE,fade*rise)
				v.ring(burn_pt,x*(.9+1.3*heat),up*(.9+1.3*heat))
				v.paint = Color("ffd567",fade*rise*(.7+.3*heat))
				v.ring(burn_pt,dir*(1.4+1.8*heat),up*(1.4+1.8*heat))
				if heat>.45:
					for k in 6:
						var fl := (x*cos(t*14.+k*TAU/6.)+up*sin(t*14.+k*TAU/6.))*(1.5+2.2*heat)
						v.arc(burn_pt,burn_pt+fl,.35*heat)
				burst = int(e.count)
				sparks.amount_ratio = minf(1.,.28+heat*.72)

			"Wukong":
				# Nhịp 1 (0..0.4s): Gậy Như Ý phát hào quang vàng kim–cyan phóng đại & vươn cao (+up) đập xuống.
				var grip_pt: Vector3 = _bone_pos(v,c,["Staff","ArmR"],start+x*1.1)
				var shrink: float = fade if bool(a.fading) else 1.
				var lift_angle: float = (1.-rise)*1.18
				var pole_dir: Vector3 = dir.rotated(x,lift_angle).normalized()
				var full_len: float = grip_pt.distance_to(end)
				var cur_len: float = full_len*(.35+.65*rise)*(.18+.82*shrink)
				var staff_tip: Vector3 = grip_pt+pole_dir*cur_len
				var thick: float = (.42+.28*rise)*shrink
				for i in 9:
					var offset_w := x*((i-4)*.25*thick/.65)
					var is_band := absf(float(i-4))<=1.
					v.paint = Color(Color.WHITE if is_band else (Color("67f8ff") if i in [0,8] else color),fade)
					v.line(grip_pt+offset_w,staff_tip+offset_w)
				# Hai đầu bịt kim cô vàng–cyan trên bóng gậy phóng đại.
				for band_u in [.12,.88,1.]:
					var bp := grip_pt.lerp(staff_tip,band_u)
					v.paint = Color("74fbff" if band_u<.95 else Color.WHITE,fade)
					v.ring(bp,x*(thick*1.6),up*(thick*1.6))
				q = staff_tip
				# Nhịp 2 & 3 (>=0.4s): vệt nứt sáng dọc mặt đất + sóng khí áp vàng kim + bóng gậy thu nhỏ mượt.
				if burst>0:
					q = end
					r = radius_e
					var last_g: Vector3 = v.sim.terrain.surface(origin,.38)
					for seg in range(1,17):
						var su := seg/16.
						var gn := origin.slerp(dest,su)
						var gp: Vector3 = v.sim.terrain.surface(gn,.38)
						v.paint = Color(Color.WHITE,fade)
						v.line(last_g,gp)
						v.paint = Color(color,fade*.9)
						v.line(last_g+x*1.1,gp+x*.8)
						v.line(last_g-x*1.1,gp-x*.8)
						if seg%3==0:
							var jag := x*(3.8 if seg%2==0 else -3.8)
							v.paint = Color("74fbff",fade*.8)
							v.line(gp,gp+jag-dir*2.2)
						last_g = gp
					v.paint = Color(color,fade*.9)
					v.arc(v.sim.terrain.surface(origin,.8),end,1.2)
					for j in 6:
						var wave_pt: Vector3 = v.sim.terrain.surface(origin.slerp(dest,(j+1.)/6.),.9)
						var wave_r := 1.8+(1.-fade)*7.5
						v.paint = Color("ffe07d" if j%2==0 else "74fbff",fade*.85)
						v.ring(wave_pt,x*wave_r,up*wave_r)

			"Vigilante":
				# Nhịp 1 & 2: 2 luồng lửa phản lực xanh cyan–hổ phách phụt mạnh sau cánh X-Wing + vệt gió lướt.
				var old_ground: Vector3 = v.sim.terrain.surface(origin,1.)
				q = old_ground
				var frame_v := S.frame(up,c.forward if is_instance_valid(c) else -dir)
				var wing_lv: Vector3 = _bone_pos(v,c,["WingL"],start-frame_v.x*2.+up*.8)
				var wing_rv: Vector3 = _bone_pos(v,c,["WingR"],start+frame_v.x*2.+up*.8)
				var muz_l: Vector3 = _bone_pos(v,c,["GroundMuzzleL","CannonSlideL","BlasterL","ArmL"],start-frame_v.x*1.4+frame_v.z*1.4)
				var muz_r: Vector3 = _bone_pos(v,c,["GroundMuzzleR","CannonSlideR","BlasterR","ArmR"],start+frame_v.x*1.4+frame_v.z*1.4)
				if t<.62:
					var jet_alpha := fade*(1.-smoothstep(.38,.62,t))
					for w_pt in [wing_lv,wing_rv]:
						v.paint = Color("54eeff",jet_alpha)
						v.line(w_pt,w_pt-dir*9.5)
						v.trace(w_pt,w_pt-dir*6.5)
						v.paint = Color("ff9e3d",jet_alpha*.95)
						v.arc(w_pt,w_pt-dir*7.2,.42)
						v.ring(w_pt-dir*.6,x*.95,up*.95)
					# Vệt gió lướt (slipstream) dọc quỹ đạo giật lùi.
					var slip_start: Vector3 = v.sim.terrain.surface(origin,3.6)
					for s_idx in [-1.,0.,1.]:
						v.paint = Color(Color.WHITE,jet_alpha*.55)
						v.line(slip_start+x*s_idx*2.4,start+x*s_idx*1.8)
				# 6 vệt micro-rocket cong gọn từ song pháo cẳng tay nổ liên hoàn xuống vị trí cũ.
				for i in 6:
					var launch_t := .08+i*.09
					if t<launch_t:
						continue
					var u := clampf((t-launch_t)/.28,0.,1.)
					var src_m: Vector3 = muz_l if i%2==0 else muz_r
					var ang_i := i*TAU/6.+.4
					var land_pt: Vector3 = old_ground+(x*cos(ang_i)+dir*sin(ang_i))*3.2
					if u<1.:
						var prev_m := src_m
						var tail_start := maxf(0.,u-.45)
						for seg in range(1,8):
							var fu := lerpf(tail_start,u,seg/7.)
							var arc_pt := src_m.lerp(land_pt,fu)+(up*6.2+x*(i-2.5)*1.1)*sin(fu*PI)
							if seg>1:
								v.paint = Color("ff9e3d",fade*(seg/7.))
								v.line(prev_m,arc_pt)
								v.paint = Color("6cf7ff",fade*(seg/7.)*.85)
								v.line(prev_m+up*.1,arc_pt+up*.1)
							prev_m = arc_pt
						v.paint = Color(Color.WHITE,fade)
						v.ring(prev_m,x*.42,up*.42)
					else:
						var pop_age := t-(launch_t+.28)
						if pop_age<.36:
							var pu := pop_age/.36
							var pop_r := 1.2+4.6*pu
							var pop_a := fade*(1.-pu)
							v.paint = Color("ffb357",pop_a)
							v.ring(land_pt+origin*.3,x*pop_r,dir*pop_r)
							v.paint = Color("54eeff",pop_a*.9)
							v.ring(land_pt+origin*.5,x*(pop_r*.68),up*(pop_r*.68))
				burst = int(e.count)
				r = radius_e*(.35+.65*clampf((t-.32)/.55,0.,1.))
				if burst>0:
					v.paint = Color("54eeff",fade*.65)
					v._surface_ring(origin,r,.42,40)

		root.global_transform = Transform3D(S.frame(q.normalized(),dir),q)
		(root.get_node("Disk") as Node3D).scale = Vector3(maxf(.01,r),1.,maxf(.01,r))
		var disk_mat := a.mat as ShaderMaterial
		disk_mat.set_shader_parameter("age",t)
		disk_mat.set_shader_parameter("strength",fade*rise)
		if burst>0 and burst!=int(a.n):
			sparks.restart()
			a.n = burst
