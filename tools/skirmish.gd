extends SceneTree
## Local, turn-by-turn access to the offline battle simulator for tuning stats.
## Run with the console build of Godot. No match is saved.
const State = preload("res://battle/state.gd")
const R = preload("res://battle/rules.gd")
var team := 0
var sim: State
var point := Vector3.UP
var selected := []
var opponent := false

# Chỉ dựng cảnh khi người vận hành yêu cầu xem rig ở điểm đang trỏ.
var renderer
var orbit
func _view(distance: float) -> void:
    if not renderer:
        var camera := Camera3D.new()
        var units := Node3D.new()
        var effects := Node3D.new()
        root.add_child(camera)
        root.add_child(units)
        root.add_child(effects)
        orbit = load("res://scripts/orbit.gd").new(camera)
        var audio = load("res://scripts/sound.gd").new(root)
        renderer = load("res://battle/presentation_ext.gd").new(sim,units,effects,audio,orbit)
    orbit.axes = R.Sphere.frame(point,Vector3.BACK)
    orbit.distance = clampf(distance,13.,400.)
    orbit.desired = orbit.distance
    orbit.update(0.)
    renderer.update(0.,selected,-1,1.)

# Quan sát trực tiếp trạng thái GLB, các bộ phát và chi tiết đang hiện.
func _inspect_rig(id: int) -> void:
    if not renderer or not renderer.models.has(id):
        print("Dùng view tại vị trí đơn vị trước khi xem rig.")
        return
    var model: Node3D = renderer.models[id].node
    var body: State.Body = sim.bodies[id]
    if body.kind==R.DOCK:
        var marker := model.find_child("DeployExit",true,false) as Node3D
        if marker:
            var actual := marker.global_position.normalized()
            var launch := State.Harbor.pos(body.up,body.forward,State.Harbor.LAUNCH)
            print("Dock %d exit=%.3fm offset=%.4fm" % [id,R.dist(body.up,actual),R.dist(launch,actual)])
    var clips := []
    var visible_parts := []
    var emitting := []
    for node in model.find_children("*","",true,false):
        if node is AnimationPlayer and node.is_playing():
            clips.append(node.current_animation)
        elif node is GPUParticles3D or node is CPUParticles3D:
            if node.emitting:
                emitting.append(node.get_parent().name)
        elif node is Node3D and node.is_visible_in_tree():
            var tag := String(node.name)
            if tag in ["WeldArc","AssemblyStage","AssemblyJet","LaunchJet","HangarJet","JetPlume","LaunchPlume","MissileRoot","ExhaustPlume","OutputMissile","RearMissile","RadarPulseRing"] or tag.begins_with("FwdMissile") or tag.begins_with("AftMissile") or tag.begins_with("FwdPlume"):
                visible_parts.append(tag)
    print("RIG %.2f id=%d clips=%s visible=%s emit=%s" % [sim.time,id,clips,visible_parts,emitting])

# Không đổi điểm chọn hoặc đội quân khi đối số sai. Một lệnh lỗi trong chuỗi
# không được ngăn các lệnh sau (kể cả quit) chạy.
func _valid_command(parts: PackedStringArray) -> bool:
    var op := parts[0]
    var count := parts.size()-1
    match op:
        "launch":
            return count in [1,2] and parts[1].is_valid_int() and (count==1 or parts[2] in ["1","2","3","4"])
        "rig", "focus", "team", "ore", "gate", "preview", "build", "repair", "service", "assist", "ammo", "dive", "radar", "load", "unload", "upgrade", "cancel", "hold", "release":
            if count!=1 or not parts[1].is_valid_int():
                return false
            var id := parts[1].to_int()
            if op=="ore":
                return id>=0 and id<sim.deposits.size()
            return id>=0
        "train":
            return count==2 and parts[1].is_valid_int() and parts[2].is_valid_int()
        "hit":
            return count==2 and parts[1].is_valid_int() and _number(parts[2]) and parts[2].to_float()>=0.
        "point":
            if count==1:
                return parts[1].is_valid_int() and sim.bodies.has(parts[1].to_int())
            return count==2 and _number(parts[1]) and _number(parts[2])
        "view":
            return count==0 or (count==1 and _number(parts[1]))
        "mine":
            return count==0
        "time":
            return count==1 and _number(parts[1]) and parts[1].to_float()>=0.
        "secondary":
            return count==0 or (count==1 and parts[1].is_valid_int())
        "select":
            for i in range(1,parts.size()):
                if not parts[i].is_valid_int():
                    return false
    return true

func _number(value: String) -> bool:
    return value.is_valid_float() and is_finite(value.to_float())

func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    if "--animation-log" in args:
        await process_frame
    sim = State.new(1,clampi(int(args[0]),0,3) if not args.is_empty() else 0)
    if args.size()>2 and args[2].is_valid_int():
        sim.sides[0].variant = clampi(int(args[2]),0,R.TITANS.size()-1)
    sim.message.connect(func(text):print(text))
    print("Battle Space / ",R.PLANETS[sim.planet],"   help for commands")
    var commands := args[1].split("|") if args.size()>1 else PackedStringArray()
    var cursor := 0
    while true:
        var line: String = commands[cursor] if cursor<commands.size() else OS.read_string_from_stdin()
        cursor += 1
        if line.is_empty() and cursor>commands.size():
            break
        line = line.strip_edges()
        if line=="quit":
            break
        if line.is_empty():
            continue
        var parts := line.split(" ",false)
        if not _valid_command(parts):
            print("Lệnh không hợp lệ: ",line)
            continue
        var op := parts[0]
        var arg := parts[1].to_float() if parts.size()>1 else 0.
        var id := parts[1].to_int() if parts.size()>1 else 0
        var base := sim.sides[team]
        var c := sim.commander(team)
        match op:
            "view":
                if "--animation-log" in args:
                    _view(arg if arg>0. else 55.)
            "rig": _inspect_rig(id)
            "mine": print(sim.mine_ore(team,selected,sim.nearest_ore(point)))
            "focus": print(sim.order(team,selected,R.FOCUS,point,id)," attacking")
            "team": team = clampi(id,0,1)
            "select":
                selected.clear()
                for i in range(1,parts.size()):
                    selected.append(int(parts[i]))
            "point":
                if parts.size()>2:
                    point = R.local(team,Vector2(arg,float(parts[2])))
                elif sim.bodies.has(id):
                    point = sim.bodies[id].up
            "ore": point = sim.deposits[id]
            "coast":
                var coast := sim.harbor.suggest(sim,point)
                if not coast.is_empty():
                    point = coast.point
                    print("Coast ",point," distance ",R.dist(sim.homes[team],point)," forward ",coast.forward)
                else:
                    print("No suitable shore")
            "gate":
                var yard: State.Body = sim.bodies.get(id)
                if yard and yard.kind==R.DOCK:
                    point = State.Harbor.pos(yard.up,yard.forward,State.Harbor.LAUNCH)
            "preview":
                print(sim.placement(team,id,point))
            "fleet":
                var fleet := []
                var gap := INF
                var waiting := 0
                var sailing := 0
                for uid in base.units:
                    var ship: State.Body = sim.bodies[uid]
                    if ship.layer!=R.WATER:
                        continue
                    if ship.platform:
                        var system := ship.platform
                        match ship.kind:
                            R.CRUISER:
                                print(uid," radar=",system.radar," tubes=",system.slots," reserve=",system.reserve," airborne=",sim.icbms.size())
                            R.FERRY:
                                print(uid," ramp=",system.ramp," cargo=",ship.cargo," weight=",system.loaded_weight)
                            R.SUB:
                                print(uid," dive=",system.dive," hidden=",ship.hidden)
                    if ship.launch_yard>=0:
                        var origin: State.Body = sim.bodies[ship.launch_yard]
                        print("Launch %d yard=%d dist=%.3fm" % [uid,origin.id,R.dist(origin.up,ship.up)])
                    if ship.staging>=0:
                        sailing += 1
                    if sim.harbor.reserved(sim,ship.up,ship.radius):
                        waiting += 1
                    for other in fleet:
                        gap = minf(gap,R.dist(ship.up,other.up)-ship.radius-other.radius)
                    fleet.append(ship)
                print("Fleet t=%.1f ships=%d staging=%d in_lane=%d gap=%.2f queued=%d" % [sim.time,fleet.size(),sailing,waiting,gap,base.queued])
                for flight in sim.icbms:
                    if flight.team!=team:
                        continue
                    var pos := State.MissilePad.flight_point(flight,flight.elapsed/flight.span)
                    var surface := sim.terrain.surface(pos.normalized())
                    print("ICBM %d source=%d altitude=%.1f m remaining=%.1f m ETA=%.2f s" % [flight.id,flight.pad_id,pos.length()-surface.length(),R.dist(pos.normalized(),flight.target_up),flight.due-sim.time])
                for uid in sim.harbor.yards:
                    var yard: State.Body = sim.bodies[uid]
                    var nearest := INF
                    var center := State.Harbor.center(yard.up,yard.forward)
                    for other in sim.harbor.yards:
                        if uid!=other:
                            var dock: State.Body = sim.bodies[other]
                            nearest = minf(nearest,R.dist(center,State.Harbor.center(dock.up,dock.forward)))
                    print("Yard %d spacing=%.2f built=%.1f progress=%.2f queue=%s" % [uid,nearest,yard.built,yard.progress,yard.jobs])
            "build": print(sim.construct(team,id,point,selected))
            "repair": print(sim.repair(team,selected,id)," assigned")
            "service": print(sim.direct_stations(team,selected,id))
            "jobs":
                for uid in sim.building_ids(team,R.REPAIR):
                    var tower: State.Body = sim.bodies[uid]
                    print("station ",uid," target ",tower.service_target," active ",tower.service_active)
                for uid in base.buildings:
                    var site: State.Body = sim.bodies[uid]
                    if site.upgrading or not site.complete():
                        print("site ",uid," built ",site.built," upgrade ",site.upgrade_progress," speed ",site.upgrade_speed)
            "assist": print(sim.assist(team,selected,id)," assigned")
            "ammo": print(sim.fabricate(team,id))
            "launch":
                if sim.bodies.has(id) and sim.bodies[id].kind==R.MISSILE_PAD:
                    print(sim.launch_icbm(team,id,point))
                else:
                    print(sim.fire_ammo(team,id,point,parts[2].to_int()-1 if parts.size()>2 else -1))
            "dive", "radar":
                var ship: State.Body = sim.bodies.get(id)
                if ship and ship.team==team and ship.kind==(R.SUB if op=="dive" else R.CRUISER):
                    sim.fleet.toggle(sim,ship)
            "upgradegroup": print(sim.upgrade_group(team,selected))
            "load": print(sim.load_troops(team,id,selected)," boarded")
            "unload": print(sim.unload(team,id,point)," unloading")
            "upgrade": print(sim.upgrade(team,id))
            "cancel": sim.cancel(team,id)
            "train": print(sim.train(team,id,int(parts[2])))
            "hold": print(sim.toggle_storage(team,id))
            "release": print(sim.release_support(team,id))
            "move": print(sim.order(team,selected,R.TRAVEL,point)," moving")
            "stop": sim.order(team,selected,R.HOLD)
            "skill": print(sim.use_skill(team,point))
            "tactical": print(sim.use_tactical(team,point))
            "secondary": print(sim.use_secondary(team,point,parts[1].to_int() if parts.size()>1 else -1))
            "fire": print(sim.launch(team,point))
            "form": print(sim.transform_commander(team))
            "pause": c.paused = not c.paused
            "bot": opponent = not opponent
            "hit":
                if sim.bodies.has(id):
                    sim._impact(sim.bodies[id],float(parts[2]))
            "time":
                for i in roundi(arg*20):
                    if not opponent:
                        sim.bot.next_think = sim.time+1.
                    sim.tick(.05)
                    if renderer:
                        renderer.update(.05,selected,-1,1.)
                        await process_frame
                    if sim.winner>=0:
                        break
            "list":
                for b: State.Body in sim.bodies.values():
                    if b.team==team:
                        print("%d %s hp %.2f built %.3f workers %s site %d queue %s dist %.1f sea %s" % [b.id,R.NAMES[b.kind],b.hp,b.built,b.builders,b.site,b.jobs,R.dist(b.up,R.HOMES[team]),sim.terrain.sample(b.up).x<0])
                        if b.kind==R.SUPPORT_FACTORY:
                            print("  hold=%s stored=%s/%d progress=%.3f" % [b.hold_output,b.stored,R.SUPPORT_CAPACITY,b.progress])
            "status":
                print(R.TITANS[base.variant]," / ",sim.primary(team).title)
                var sub := sim.tactical(team)
                if sub:
                    print("Tactical %s cooldown %.2f shield %.1f" % [sub.title,maxf(0.,sub.ready_at-sim.time),sim.powers.shield])
                var sec := sim.secondary(team)
                if sec:
                    print("Secondary %s cooldown %.2f" % [sec.title,maxf(0.,sec.ready_at-sim.time)])
                print("Capacity %d/%d ammo %d/%d units %d queued %d" % [base.metal_cap,base.power_cap,base.ammo,base.slots,base.units.size(),base.queued])
                print("t %.2f team %d metal %.3f income %.1f grid %.2f in %.2f out %.2f rate %.3f" % [sim.time,team,base.metal,base.income,base.power,base.generation,base.drain,base.rate])
                print("L%d charge %.4f titan %s HP %.2f/%.0f range %.1f damage %.1f skill %.2f change %.2f winner %d" % [c.level,c.charge,c.titan,c.hp,c.maximum,c.guns.ground[0],c.guns.ground[2],maxf(0.,(sim.primary(team).ready_at if sim.primary(team) is State.Forms else c.skill_time)-sim.time),maxf(0.,c.cooldown-sim.time),sim.winner])
            _:
                print("team ID, select IDs, point ID, point X Y, ore ID, coast, gate ID, preview KIND, fleet, build KIND, assist ID, repair ID, service ID, jobs, upgrade ID, upgradegroup, ammo ID, launch ID [1-4], dive ID, radar ID, load ID, unload ID, cancel ID, train ID KIND, hold ID, release ID, move, stop, mine, focus ID, view [METRES], rig ID (--animation-log), skill, tactical, fire, form, pause, bot, hit ID DMG, time SECONDS, list, status, quit")
    quit()
