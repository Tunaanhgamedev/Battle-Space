extends RefCounted
## Simulation-time effects shared by the historical skill slots.
const Sphere = preload("res://scripts/simulation.gd")
const PULSE := 0.25
signal burst(code: String, origin: Vector3, point: Vector3, radius: float, life: float, tint: Color, target: int, caster: int)
signal arrow_fired(caster: int, point: Vector3, tint: Color)
const VOLLEYS := {
	"damage_per_beam":"beams_count", "damage_per_shot":"turret_shots",
	"damage_per_strike":"strike_count", "damage_per_shell":"shells_count",
	"damage_per_bullet":"bullets_count", "damage_per_missile":"missiles_count",
	"damage_per_arrow":"arrows_count", "damage_per_rocket":"rockets_count",
	"damage_per_weapon":"weapons_count", "damage_per_hit":"hits",
	"damage_per_slash":"slashes_count",
}
var events: Array[Dictionary] = []
var scarabs := [{},{}]
var charges: Dictionary = {}
var dashes: Dictionary = {}
var mines: Array[Dictionary] = []
var summons: Array[Dictionary] = []
var ravens: Dictionary = {}

func cast(sim, unit, data: Dictionary, point: Vector3) -> String:
	if not sim.is_player_controlled(unit) or unit.hp <= 0 or sim.winner >= 0:
		return "Kỹ năng độc quyền chỉ dành cho người chơi."
	if data.has("charge") and data.has("lightning_dash"):
		return _storm_charge(sim,unit,data,point)
	if data.has("sword_strike"):
		for phase in ["sword_strike","shockwave"]:
			var part := data.duplicate()
			part.erase("sword_strike")
			part.erase("shockwave")
			part.merge(data[phase],true)
			cast(sim,unit,part,point)
		return ""
	var targeting: String = data.targeting
	if targeting != "self_instant" and (not point.is_finite() or point.is_zero_approx()):
		return "Hãy chọn một điểm trên hành tinh."
	var center: Vector3 = unit.up if targeting == "self_instant" else point.normalized()
	var reach := 0.0 if str(data.get("range","")) == "global" else float(data.get("range",data.get("dash_range",0)))
	if reach > 0 and sim.Rules.dist(unit.up,center) > reach + 0.05:
		return "Ngoài tầm dùng kỹ năng."
	var event := {
		"unit":unit.id, "team":unit.team, "origin":unit.up, "point":center,
		"forward":unit.forward, "data":data, "start":sim.time,
		"target":-1, "hits":0, "pulse":0.0,
	}
	if targeting == "single_target":
		var best := INF
		for enemy in sim.bodies.values():
			if not _enemy(enemy,unit.team):
				continue
			if reach > 0 and sim.Rules.dist(unit.up,enemy.up) > reach:
				continue
			var distance: float = sim.Rules.dist(center,enemy.up)
			if distance < best and distance <= enemy.radius + 4.5:
				event.target = enemy.id
				best = distance
		if event.target < 0:
			return "Chọn mục tiêu địch trong tầm."
	var duration := float(data.get("duration",data.get("guard_duration",0)))
	if data.has("raven_count"):
		var targets: Array[int] = []
		targets.resize(int(data.raven_count))
		targets.fill(-1)
		ravens[unit.id] = {"targets":targets,"data":data,"start":sim.time,"end":sim.time+duration,"next":sim.time+PULSE}
		burst.emit(data.vfx_preset,unit.up,unit.up,float(data.radius),duration,Color(data.vfx_color),-1,unit.id)
		return ""
	if data.has("spread_deg") and data.has("damage_per_arrow"):
		_arrow_spread(sim,unit,data,center)
		return ""
	var volley := _volley(data)
	var delay := float(data.get("delay_sec",0))
	event.start += delay
	event.next_hit = event.start
	event.next_pulse = event.start + PULSE
	event.hit_count = maxi(1,int(volley.y))
	event.hit_interval = float(data.get("strike_interval",duration / float(event.hit_count)))
	event.hit_damage = volley.x
	event.end = event.start + duration
	event.applied = {}
	event.next_discrete_pulse = event.start+float(data.get("damage_interval",1.0))
	if data.has("explosion_damage"):
		event.orb_finish = center
		event.point = unit.up
		event.data = data.duplicate()
		event.data.targeting = "ground_aoe"
	if data.has("counter_damage"):
		event.counter_point = center
		event.point = unit.up
		event.data = data.duplicate()
		event.data.targeting = "self_instant"
	if data.has("mines_dropped"):
		var start: Vector3 = unit.up
		_move_unit(sim,unit,center)
		for i in int(data.mines_dropped):
			var location := start.slerp(center,float(i+1)/float(data.mines_dropped))
			mines.append({"origin":start,"point":location,"unit":unit.id,"team":unit.team,
				"data":data,"armed":sim.time+PULSE,"end":sim.time,"applied":{}})
	if data.get("id","") in ["ares_berserker_charge","guanyu_mounted_qua_ngu_quan"]:
		if sim.nav.clear(unit.layer,unit.up,center) and not sim.occupied(center,unit.radius,unit.id):
			_move_unit(sim,unit,center)
	if data.has("summon_scarabs"):
		var hp: float = sim.Rules.historical.titans.cleopatra.passive_companions.hp_per_scarab
		for i in int(data.summon_scarabs):
			var offset: Vector3 = Sphere.tangent(center,unit.up).rotated(center,i*TAU/float(data.summon_scarabs))
			var location := Sphere.point_on_sphere(center,offset*float(data.radius)*0.5)
			var id: int = sim.spawn_historical_companion(unit.team,location,hp)
			summons.append({"id":id,"center":center,"offset":offset,"next":sim.time+1.0,"end":event.end,"data":data})
	if data.get("ignores_terrain_during_dash",false) or data.get("ignores_terrain_during_leap",false):
		_move_unit(sim,unit,center)
	if data.get("self_root",false):
		unit.lock_until = maxf(unit.lock_until,event.end)
	if data.get("cleanse_cc",false):
		unit.stunned = minf(unit.stunned,sim.time)
		unit.rooted = minf(unit.rooted,sim.time)
		unit.slow = minf(unit.slow,sim.time)
		unit.historical_modifiers.erase("slow")
	var bonus_hp := float(data.get("health_buff_plus",0))
	if bonus_hp > 0:
		unit.historical_bonus_hp = bonus_hp
		unit.historical_bonus_max = bonus_hp
		unit.historical_bonus_end = event.end
		unit.hp += bonus_hp
		unit.maximum += bonus_hp
	if data.get("stealth",false):
		unit.historical_stealth = true
		unit.set_historical_modifier("stealth",1.0,event.end)
		unit.historical_next_shot = float(data.get("next_shot_damage_mult",1.0))
	_update_scarabs(sim,unit.team)
	var swarm: Dictionary = scarabs[unit.team]
	if not swarm.is_empty():
		if data.get("focus_companions_on_target",false):
			swarm.focus = event.target
			swarm.focus_end = event.end
			swarm.fire_bonus = float(data.get("companion_fire_rate_buff",0))
		if data.get("instant_respawn_all_companions",false):
			if swarm.ids.size() == int(swarm.config.max_count):
				event.hit_damage = float(data.get("burst_damage_full_max",event.hit_damage))
			_fill_scarabs(sim,unit,swarm,int(swarm.config.max_count))
			swarm.bonus_damage = float(data.get("companion_bonus_damage_per_shot",0))
			swarm.bonus_end = event.end
	events.append(event)
	burst.emit(String(data.vfx_preset),unit.up,center,maxf(2,float(data.get("radius",0))),
		maxf(0.5,duration+delay),Color(data.vfx_color),event.target,unit.id)
	_advance_event(sim,event)
	return ""

func _move_unit(sim,unit,point: Vector3) -> void:
	unit.up = point
	unit.goal = point
	if unit.layer != sim.Rules.AIR:
		unit.altitude = sim.terrain.sample(point).y
	unit.path.clear()
	unit.mode = sim.Rules.HOLD

func _storm_charge(sim,unit,data: Dictionary,point: Vector3) -> String:
	if not charges.has(unit.id):
		var charge: Dictionary = data.charge
		var duration := float(charge.charge_duration)
		charges[unit.id] = {"ready":sim.time+duration,"data":data,"skill":sim.sides[unit.team].titan_skill,
			"ring":false,"next":sim.time,"interval":duration/maxf(1.0,float(charge.orb_count)),"count":0}
		return ""
	var pending: Dictionary = charges[unit.id]
	if not pending.ring or point.is_zero_approx() or not point.is_finite():
		return "Chờ đủ điện tích rồi chọn điểm đáp."
	var dash: Dictionary = data.lightning_dash
	var target := point.normalized()
	var distance: float = sim.Rules.dist(unit.up,target)
	if distance > float(dash.range) or not sim.nav.valid(sim.Rules.LAND,target):
		return "Chọn điểm đáp trên đất liền trong tầm."
	pending.skill.mode = pending.skill.Mode.INSTANT
	charges.erase(unit.id)
	var span := maxf(0.01,distance / float(dash.dash_speed))
	unit.lock_until = sim.time + span
	dashes[unit.id] = {"from":unit.up,"to":target,"begin":sim.time,"end":sim.time+span,"data":data}
	return ""

func _storm_tick(sim) -> void:
	for id: int in charges.keys():
		var charge: Dictionary = charges[id]
		var unit = sim.bodies.get(id)
		if not unit or not unit.titan or unit.hp <= 0 or not sim.is_player_controlled(unit):
			charge.skill.mode = charge.skill.Mode.INSTANT
			charges.erase(id)
			continue
		var config: Dictionary = charge.data.charge
		while charge.count < int(config.orb_count) and sim.time >= charge.next:
			burst.emit(config.vfx_preset,unit.up,unit.up,2.0,charge.interval,Color(charge.data.vfx_color),-1,unit.id)
			charge.count += 1
			charge.next += charge.interval
		if not charge.ring and sim.time >= charge.ready:
			var ring: Dictionary = charge.data.storm_ring.duplicate()
			ring.vfx_color = charge.data.vfx_color
			cast(sim,unit,ring,unit.up)
			charge.ring = true
			charge.skill.mode = charge.skill.Mode.POINT
			charge.skill.ready_at = sim.time
	for id: int in dashes.keys():
		var dash: Dictionary = dashes[id]
		var unit = sim.bodies.get(id)
		if not unit or not unit.titan or unit.hp <= 0 or unit.stunned > sim.time or not sim.is_player_controlled(unit):
			dashes.erase(id)
			continue
		_move_unit(sim,unit,dash.from.slerp(dash.to,clampf((sim.time-dash.begin)/(dash.end-dash.begin),0,1)))
		if sim.time >= dash.end:
			dashes.erase(id)
			var dash_cfg: Dictionary = dash.data.get("lightning_dash",{})
			if dash_cfg.has("arrival_vfx"):
				burst.emit(String(dash_cfg.arrival_vfx),dash.from,dash.to,18.0,0.75,Color(dash.data.vfx_color),-1,unit.id)
			var execution: Dictionary = dash.data.eightfold_execution
			var end: float = sim.time+float(execution.invulnerability.duration)
			unit.set_historical_modifier("invulnerable",1.0,end)
			unit.set_historical_modifier("cc_immune",1.0,end)
			unit.set_historical_modifier("stealth",1.0,end)
			unit.historical_stealth = true
			unit.lock_until = end
			cast(sim,unit,execution,unit.up)

func _volley(data: Dictionary) -> Vector2:
	for damage: String in VOLLEYS:
		if data.has(damage) and data.has(VOLLEYS[damage]):
			return Vector2(float(data[damage]),float(data[VOLLEYS[damage]]))
	return Vector2(float(data.get("impact_damage",data.get("damage",data.get("burst_damage",0))))*float(data.get("crit_multiplier",1.0)),1)

func _enemy(body, team: int) -> bool:
	return body.team != team and body.hp > 0 and body.riding < 0 and not body.hidden

func _inside(sim, body, event: Dictionary) -> bool:
	var data: Dictionary = event.data
	if data.targeting == "single_target":
		return body.id == event.target
	if data.targeting != "line_skillshot":
		var fallback_r := float(data.get("range",0)) if data.targeting == "self_instant" else 0.0
		if fallback_r <= 0.0 and data.targeting == "self_instant" and data.has("rail_turret_dps"):
			fallback_r = 42.0
		var radius := float(data.get("radius",data.get("orb_radius",fallback_r)))
		return sim.Rules.dist(event.point,body.up) <= radius if radius > 0 else body.id == event.unit
	var distance: float = sim.Rules.dist(event.origin,body.up)
	var reach := float(data.get("range",data.get("dash_range",0)))
	if distance > reach:
		return false
	if distance <= 0.01:
		return true
	var forward: Vector3 = event.forward if event.origin.is_equal_approx(event.point) else Sphere.tangent(event.origin,event.point)
	var direction := Sphere.tangent(event.origin,body.up)
	var angle := forward.angle_to(direction)
	var arc := float(data.get("arc_deg",data.get("cone_deg",0)))
	if arc > 0:
		return angle <= deg_to_rad(arc * 0.5)
	return angle < PI * 0.5 and sin(angle) * distance <= float(data.get("width",body.radius * 2.0)) * 0.5

func _apply(sim, event: Dictionary, damage: float, period: float) -> void:
	var data: Dictionary = event.data
	var duration := float(data.get("duration",0))
	var targets: Array = sim.bodies.values().filter(func(body): return _inside(sim,body,event))
	targets.sort_custom(func(a,b): return a.up.distance_squared_to(event.point)<b.up.distance_squared_to(event.point))
	var hits := 0
	for body in targets:
		if body.team == event.team:
			var end: float = event.end
			body.set_historical_modifier("damage",float(data.get("ally_damage_buff",0)),end)
			body.set_historical_modifier("fire_rate",float(data.get("ally_fire_rate_buff",data.get("ally_shootspeed_buff",0))),end)
			body.set_historical_modifier("speed",float(data.get("ally_speed_buff",0)),end)
			body.set_historical_modifier("damage_reduction",float(data.get("ally_damage_reduction",data.get("ally_armor_buff",0))),end)
			if data.get("stun_immune",false):
				body.set_historical_modifier("cc_immune",1.0,end)
			if not event.applied.has(body.id):
				event.applied[body.id] = true
				var default_sanctuary := 1500.0 if data.has("shield_break_explosion") else 0.0
				var shield := float(data.get("ally_shield_hp",data.get("shield_absorb_hp",default_sanctuary)))
				if shield > 0:
					body.historical_shield = shield
					body.historical_shield_end = end
				if data.has("shield_break_explosion") and body.historical_shield > 0:
					body.historical_shield_break = data.get("shield_break_explosion",{})
					event.sanctuary_armed = true
			var healing := float(data.get("ally_heal_per_sec",data.get("ally_repair",{}).get("heal_per_sec",0)))
			if body.id == event.unit:
				healing += float(data.get("self_heal_per_sec",0))
				body.set_historical_modifier("damage",float(data.get("fire_damage_buff",data.get("melee_damage_buff",0))),end)
				body.set_historical_modifier("fire_rate",float(data.get("attack_speed_buff",data.get("fire_rate_buff",0))),end)
				body.set_historical_modifier("speed",float(data.get("self_speed_buff",data.get("speed_buff",0))),end)
				body.set_historical_modifier("damage_reduction",float(data.get("damage_reduction",0)),end)
				body.set_historical_modifier("frontal_guard",float(data.get("frontal_damage_reduction",0)),end)
				body.set_historical_modifier("range",float(data.get("range_buff",0)),end)
				if data.get("cc_immune",false):
					body.set_historical_modifier("cc_immune",1.0,end)
				if period == 0 and data.has("self_shield_restore"):
					body.historical_shield += float(data.self_shield_restore)
					body.historical_shield_end = maxf(body.historical_shield_end,sim.time+float(data.cooldown))
			body.hp = minf(body.maximum,body.hp + healing * period * body.healing_scale(sim.time))
			continue
		if not _enemy(body,event.team):
			continue
		var cap := int(data.get("max_targets",2 if data.has("turret_shots") else 2147483647))
		if hits >= cap:
			continue
		hits += 1
		if period == 0 and data.get("strip_enemy_shields",false):
			body.historical_shield = 0.0
			if body.team == 0 and body.titan:
				sim.powers.shield = 0.0
		var immune: bool = body.historical_modifier("cc_immune",sim.time)>0
		var final_hit := not data.has("stun_duration") or int(event.get("hits",0)) + 1 >= int(event.get("hit_count",1))
		var stun := float(data.get("stun_sec",data.get("stun_duration",0) if final_hit else 0))
		if stun <= 0.0 and data.has("knockup_sec"):
			stun = float(data.get("knockup_sec",0))
		if period == 0 and stun > 0 and not immune:
			body.stunned = maxf(body.stunned,sim.time + stun)
		var root := float(data.get("root_sec",0))
		if period == 0 and root > 0 and not immune:
			body.rooted = maxf(body.rooted,sim.time + root)
		if not immune:
			body.set_historical_modifier("slow",float(data.get("slow_pct",data.get("enemy_slow_pct",data.get("enemy_slow",0)))),
				sim.time+float(data.get("slow_duration",duration)))
			var force := float(data.get("knockback_force",0))-float(data.get("pull_force",0))
			if force != 0 and (period == 0 or data.has("pull_force")):
				sim._push(body,-Sphere.tangent(body.up,event.point)*force*(period if period>0 else 1.0)/Sphere.R)
		var shred := float(data.get("armor_shred",data.get("enemy_armor_reduction",0)))
		var debuff: Dictionary = data.get("debuff",{})
		if debuff.get("type") == "armor_reduction":
			shred = float(debuff.value)
		if body.structure:
			shred = maxf(shred,float(data.get("building_armor_shred",0)))
		body.set_historical_modifier("anti_heal",float(data.get("anti_heal_pct",data.get("enemy_accuracy_debuff",0))),event.end)
		var emp := float(data.get("enemy_production_and_fire_debuff",0))
		body.set_historical_modifier("production_penalty",emp,event.end)
		body.set_historical_modifier("fire_penalty",float(data.get("emp_fire_rate_debuff",emp)),event.end)
		body.set_historical_modifier("range_penalty",float(data.get("enemy_range_debuff",0)),event.end)
		var penetration := clampf(float(data.get("armor_penetration",0)),0,1)
		var true_ratio := clampf(float(data.get("true_damage_ratio",0)),0,1)
		var bypass := true_ratio + (1.0 - true_ratio) * penetration
		var amount := damage * (float(data.get("building_damage_mult",1)) if body.structure else 1.0)
		var defense: Dictionary = data.get("enemy_defense_system",{})
		if not defense.is_empty() and (not body.structure or defense.get("affects_buildings",false)):
			amount += float(defense.damage_per_sec)*period
			if not immune and not event.applied.has(body.id):
				event.applied[body.id] = true
				body.stunned = maxf(body.stunned,sim.time+float(defense.stun_duration))
		if body.layer == sim.Rules.AIR:
			amount *= float(data.get("air_bonus_mult",1.0))
		if body.titan:
			amount *= 1.0+float(data.get("shells_damage_buff",0.0))
		if amount > 0 and bypass < 1:
			sim._impact(body,amount * (1 - bypass),false,false,Vector3.ZERO,event.origin)
		if amount > 0 and bypass > 0 and sim.bodies.has(body.id):
			sim._impact(body,amount * bypass,true,false,Vector3.ZERO,event.origin)
		if body.hp > 0:
			body.set_historical_modifier("armor_shred",shred,sim.time+float(debuff.get("duration",data.get("debuff_duration",duration))))
			body.set_historical_modifier("vulnerability",float(data.get("enemy_damage_taken_amp",data.get("mark_damage_amp",0))),event.end)
		elif data.has("kill_cooldown_refund"):
			var skill = sim.sides[event.team].historical_top
			if skill and skill.code == data.id:
				skill.ready_at = maxf(sim.time,skill.ready_at-float(data.kill_cooldown_refund))

func tick(sim) -> void:
	_storm_tick(sim)
	_tick_ravens(sim)
	_tick_summons(sim)
	_tick_mines(sim)
	for team in [0,1]:
		_update_scarabs(sim,team)
		var leader = sim.commander(team)
		expire_bonus(leader,sim.time)
		if leader.historical_stealth and leader.historical_modifier("stealth",sim.time)<=0:
			leader.historical_stealth = false
			leader.historical_next_shot = 1.0
	for event in events.duplicate():
		if sim.winner >= 0:
			events.clear()
			return
		_advance_event(sim,event)

func _advance_event(sim,event: Dictionary) -> void:
	var data: Dictionary = event.data
	if data.targeting == "self_instant" and not event.has("counter_point"):
		var owner_body = sim.bodies.get(event.unit)
		if owner_body and owner_body.hp > 0:
			event.origin = owner_body.up
			event.point = owner_body.up
	while event.hits < event.hit_count and sim.time >= event.next_hit:
		_apply(sim,event,event.hit_damage,0)
		event.hits += 1
		event.next_hit += event.hit_interval
	var dps := float(data.get("dot_dps",data.get("bleed_dps",data.get("rail_turret_dps",0))))
	if data.has("pulse_damage"):
		while event.next_discrete_pulse <= minf(sim.time,event.end):
			_apply(sim,event,float(data.pulse_damage),0.0)
			event.next_discrete_pulse += maxf(PULSE,float(data.damage_interval))
	while event.next_pulse <= minf(sim.time,event.end):
		if event.has("orb_finish"):
			event.point = event.origin.slerp(event.orb_finish,clampf((event.next_pulse-event.start)/(event.end-event.start),0,1))
		_apply(sim,event,dps * PULSE,PULSE)
		event.next_pulse += PULSE
	if sim.time >= event.end and event.hits >= event.hit_count:
		if event.has("orb_finish"):
			event.point = event.orb_finish
			_apply(sim,event,float(data.explosion_damage),0.0)
		if data.has("shield_break_explosion") and not event.get("sanctuary_exploded",false):
			var effect: Dictionary = data.shield_break_explosion
			if effect.get("enabled",false):
				event.sanctuary_exploded = true
				var exp_r := float(effect.get("explosion_radius",float(data.get("radius",50.0))*1.5))
				burst.emit(String(effect.vfx_preset),event.point,event.point,exp_r,0.85,Color(effect.get("vfx_color",data.get("vfx_color","#38E4FF"))),-1,event.unit)
				var exp_ev := {"team":event.team,"unit":event.unit,"origin":event.point,"point":event.point,
					"end":sim.time,"applied":{},"data":{"targeting":"ground_aoe","radius":exp_r,"armor_penetration":effect.get("armor_penetration",0.0)}}
				_apply(sim,exp_ev,float(effect.get("damage",0.0)),0.0)
		if event.has("counter_point"):
			var unit = sim.bodies.get(event.unit)
			if unit and unit.titan and unit.hp>0 and unit.stunned<=sim.time and sim.nav.clear(unit.layer,unit.up,event.counter_point):
				_move_unit(sim,unit,event.counter_point)
				event.point = event.counter_point
				data.targeting = "line_skillshot"
				_apply(sim,event,float(data.counter_damage),0.0)
		events.erase(event)

func _tick_ravens(sim) -> void:
	for id: int in ravens.keys():
		var unit = sim.bodies.get(id)
		var swarm: Dictionary = ravens[id]
		if not unit or not unit.titan or not sim.is_player_controlled(unit) or unit.hp <= 0 or sim.winner >= 0:
			ravens.erase(id)
			continue
		var data: Dictionary = swarm.data
		var candidates: Array = sim.bodies.values().filter(func(body):
			return _enemy(body,unit.team) and sim.Rules.dist(unit.up,body.up)<=float(data.radius))
		candidates.sort_custom(func(a,b):
			var a_dist: float = unit.up.distance_squared_to(a.up)
			var b_dist: float = unit.up.distance_squared_to(b.up)
			return a.id<b.id if is_equal_approx(a_dist,b_dist) else a_dist<b_dist)
		while swarm.next <= minf(sim.time,swarm.end)+0.00001:
			for i in swarm.targets.size():
				swarm.targets[i] = -1
				if candidates.is_empty():
					continue
				var target = candidates[i%candidates.size()]
				if target.hp <= 0:
					continue
				swarm.targets[i] = target.id
				sim._impact(target,float(data.raven_dps)*PULSE/swarm.targets.size(),false,false,Vector3.ZERO,unit.up)
				target.set_historical_modifier("vulnerability",float(data.mark_damage_amp),swarm.end)
			swarm.next += PULSE
		if sim.time >= swarm.end:
			ravens.erase(id)

func _arrow_spread(sim,unit,data: Dictionary,point: Vector3) -> void:
	var forward: Vector3 = unit.forward if unit.up.is_equal_approx(point) else Sphere.tangent(unit.up,point)
	var reach := float(data.range)
	var count := int(data.arrows_count)
	var spread := deg_to_rad(float(data.spread_deg))
	for i in count:
		var direction := forward.rotated(unit.up,spread*(float(i)/maxi(1,count-1)-0.5) if count>1 else 0.0)
		var nearest := reach
		var target = null
		for body in sim.bodies.values():
			if not _enemy(body,unit.team):
				continue
			var offset: Vector3 = Sphere.tangent(unit.up,body.up)*sim.Rules.dist(unit.up,body.up)
			var depth := offset.dot(direction)
			if depth < 0 or depth > nearest or (offset-direction*depth).length() > body.radius:
				continue
			if depth == nearest and target and body.id > target.id:
				continue
			target = body
			nearest = depth
		arrow_fired.emit(unit.id,Sphere.point_on_sphere(unit.up,direction*nearest),Color(data.vfx_color))
		if target:
			sim._impact(target,float(data.damage_per_arrow),false,false,Vector3.ZERO,unit.up)
			if target.historical_modifier("cc_immune",sim.time) <= 0:
				target.set_historical_modifier("slow",float(data.slow_pct),sim.time+float(data.duration))

func _tick_mines(sim) -> void:
	for mine in mines.duplicate():
		if sim.time < mine.armed:
			continue
		for body in sim.bodies.values():
			if not _enemy(body,mine.team) or sim.Rules.dist(body.up,mine.point)>float(mine.data.mine_radius):
				continue
			var data: Dictionary = mine.data
			mine.data = {"targeting":"ground_aoe","radius":data.mine_radius}
			_apply(sim,mine,float(data.mine_damage),0.0)
			burst.emit(data.vfx_preset,mine.origin,mine.point,float(data.mine_radius),0.5,Color(data.vfx_color),-1,mine.unit)
			mines.erase(mine)
			break

func _tick_summons(sim) -> void:
	for summon in summons.duplicate():
		var drone = sim.bodies.get(summon.id)
		if not drone or sim.time >= summon.end:
			if drone:
				sim._erase(drone,false)
			summons.erase(summon)
			continue
		var config: Dictionary = summon.data
		var offset: Vector3 = summon.offset.rotated(summon.center,sim.time*0.8)*float(config.radius)*0.5
		drone.up = Sphere.point_on_sphere(summon.center,offset)
		drone.forward = Sphere.tangent(drone.up,summon.center)
		drone.altitude = sim.terrain.sample(drone.up).y+4.0
		if sim.time < summon.next or drone.stunned > sim.time:
			continue
		var reach := float(config.radius)
		var target = null
		for enemy in sim.bodies.values():
			if _enemy(enemy,drone.team) and sim.Rules.dist(summon.center,enemy.up)<=float(config.radius) and sim.Rules.dist(drone.up,enemy.up)<reach:
				reach = sim.Rules.dist(drone.up,enemy.up)
				target = enemy
		if target:
			summon.next = sim.time+1.0
			sim.projectile(drone,target,float(config.scarab_dps),0.18,false)
			sim.fired.emit(drone.id,target.channel(),target.id,0.18)

func expire_bonus(body,now: float,force := false) -> void:
	if body.historical_bonus_end <= 0 or (not force and body.historical_bonus_end > now):
		return
	body.maximum = maxf(1.0,body.maximum-body.historical_bonus_max)
	if body.hp > 0:
		body.hp = clampf(body.hp-body.historical_bonus_hp,1.0,body.maximum)
	body.historical_bonus_hp = 0.0
	body.historical_bonus_max = 0.0
	body.historical_bonus_end = 0.0

func soak(sim,body,damage: float) -> float:
	var absorbed := minf(body.historical_shield,damage)
	body.historical_shield -= absorbed
	if body.historical_shield <= 0 and not body.historical_shield_break.is_empty():
		var effect: Dictionary = body.historical_shield_break
		body.historical_shield_break = {}
		for ev in events:
			if ev.data.get("shield_break_explosion") == effect:
				ev.sanctuary_exploded = true
		var radius := float(effect.explosion_radius)
		burst.emit(effect.vfx_preset,body.up,body.up,radius,0.8,Color(effect.vfx_color),-1,body.id)
		var event := {"team":body.team,"unit":body.id,"origin":body.up,"point":body.up,
			"end":sim.time,"applied":{},"data":{"targeting":"ground_aoe","radius":radius,"armor_penetration":effect.armor_penetration}}
		_apply(sim,event,float(effect.damage),0)
	return damage-absorbed

func _fill_scarabs(sim,leader,swarm: Dictionary,count: int) -> void:
	var added := mini(count,int(swarm.config.max_count)-swarm.ids.size())
	for i in added:
		swarm.ids.append(sim.spawn_historical_companion(leader.team,leader.up,float(swarm.config.hp_per_scarab)))
	if added>0:
		var config: Dictionary = swarm.config
		burst.emit(config.vfx_preset,leader.up,leader.up,float(config.orbit_radius),0.65,Color(config.vfx_color),-1,leader.id)

func _update_scarabs(sim,team: int) -> void:
	var leader = sim.commander(team)
	var slug: String = sim.Rules.historical_slugs.get(sim.sides[team].variant,"")
	var data: Dictionary = sim.Rules.historical.titans.get(slug,{})
	var config: Dictionary = data.get("passive_companions",{})
	var swarm: Dictionary = scarabs[team]
	if not leader or not leader.titan or leader.hp <= 0 or config.is_empty():
		for id in swarm.get("ids",[]):
			if sim.bodies.has(id):
				sim._erase(sim.bodies[id],false)
		swarm.clear()
		return
	if swarm.is_empty():
		swarm.merge({"config":config,"ids":[],"respawn":INF,"focus":-1,"focus_end":0.0,
			"fire_bonus":0.0,"bonus_damage":0.0,"bonus_end":0.0})
		_fill_scarabs(sim,leader,swarm,int(config.max_count))
	for id in swarm.ids.duplicate():
		if not sim.bodies.has(id):
			swarm.ids.erase(id)
			swarm.respawn = minf(swarm.respawn,sim.time+float(config.respawn_time))
	if sim.time >= swarm.respawn:
		_fill_scarabs(sim,leader,swarm,int(config.respawn_count_per_cycle))
		swarm.respawn = sim.time+float(config.respawn_time) if swarm.ids.size() < int(config.max_count) else INF
	for i in swarm.ids.size():
		var drone = sim.bodies[swarm.ids[i]]
		var angle: float = sim.time + i * TAU / float(config.max_count)
		var offset: Vector3 = leader.forward.rotated(leader.up,angle)*float(config.orbit_radius)
		drone.up = Sphere.point_on_sphere(leader.up,offset)
		drone.forward = Sphere.tangent(drone.up,leader.up)
		drone.altitude = leader.altitude+4.0
		if drone.skill_time > sim.time or drone.stunned > sim.time:
			continue
		var target = sim.bodies.get(swarm.focus) if swarm.focus_end > sim.time else null
		var reach := float(config.attack_range)
		if not target or not _enemy(target,team) or sim.Rules.dist(drone.up,target.up)>reach:
			target = null
			for body in sim.bodies.values():
				if _enemy(body,team) and sim.Rules.dist(drone.up,body.up)<reach:
					target = body
					reach = sim.Rules.dist(drone.up,body.up)
		if target:
			var bonus: float = swarm.bonus_damage if swarm.bonus_end > sim.time else 0.0
			var rate: float = 1.0+swarm.fire_bonus if swarm.focus_end > sim.time else 1.0
			drone.skill_time = sim.time+float(config.fire_interval)/rate
			var channel: String = target.channel()
			sim.projectile(drone,target,float(config.damage_per_shot)+bonus,0.18,false)
			sim.fired.emit(drone.id,channel,target.id,0.18)
