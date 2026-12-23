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

func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    sim = State.new(1,clampi(int(args[0]),0,3) if not args.is_empty() else 0)
    sim.message.connect(func(text):print(text))
    print("Battle Space / ",R.PLANETS[sim.planet],"   help for commands")
    var commands := args[1].split("|") if args.size()>1 else PackedStringArray()
    var cursor := 0
    while true:
        var line: String = commands[cursor] if cursor<commands.size() else OS.read_string_from_stdin()
        cursor += 1
        if line.is_empty() or line.strip_edges()=="quit":
            break
        var parts := line.strip_edges().split(" ",false)
        var op := parts[0]
        var arg := parts[1].to_float() if parts.size()>1 else 0.
        var id := int(arg)
        var base := sim.sides[team]
        var c := sim.commander(team)
        match op:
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
            "coast": point = sim.terrain.points[sim.terrain.ports[sim.terrain.dock(point)]]
            "build": print(sim.construct(team,id,point,selected))
            "assist": print(sim.assist(team,selected,id)," assigned")
            "upgrade": print(sim.upgrade(team,id))
            "cancel": sim.cancel(team,id)
            "train": print(sim.train(team,id,int(parts[2])))
            "move": print(sim.order(team,selected,R.TRAVEL,point)," moving")
            "stop": sim.order(team,selected,R.HOLD)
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
                    if sim.winner>=0:
                        break
            "list":
                for b: State.Body in sim.bodies.values():
                    if b.team==team:
                        print("%d %s hp %.2f built %.3f workers %s site %d queue %s dist %.1f sea %s" % [b.id,R.NAMES[b.kind],b.hp,b.built,b.builders,b.site,b.jobs,R.dist(b.up,R.HOMES[team]),sim.terrain.sample(b.up).x<0])
            "status":
                print("t %.2f team %d metal %.3f income %.1f grid %.2f in %.2f out %.2f rate %.3f" % [sim.time,team,base.metal,base.income,base.power,base.generation,base.drain,base.rate])
                print("L%d charge %.4f titan %s HP %.2f/%.0f range %.1f damage %.1f missile %.2f change %.2f winner %d" % [c.level,c.charge,c.titan,c.hp,c.maximum,c.guns.ground[0],c.guns.ground[2],maxf(0.,c.missile-sim.time),maxf(0.,c.cooldown-sim.time),sim.winner])
            _:
                print("team ID, select IDs, point ID, point X Y, ore ID, coast, build KIND, assist ID, upgrade ID, cancel ID, train ID KIND, move, stop, fire, form, pause, bot, hit ID DMG, time SECONDS, list, status, quit")
    quit()
