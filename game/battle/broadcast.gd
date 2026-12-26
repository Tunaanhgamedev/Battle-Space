extends SceneTree
## Offline AI league for balancing the four skirmish arenas without rendering.
## godot --headless --path game -s res://battle/broadcast.gd -- [arena] [seconds] [difficulty] [reserves]
const State = preload("res://battle/state.gd")
const Rules = preload("res://battle/rules.gd")
const Opponent = preload("res://battle/opponent.gd")

var clock := 0.
var produced := {}
var vessels := [0.,0.]
var captures := [0,0]
var first_owner := {}
var builders := [0,0]
var rates := [1.,1.]
var offshore := [0,0]
var started := {}

func _survey(game: State) -> void:
	var nearest := INF
	for i in game.deposits.size():
		for j in i:
			if i>=6:
				nearest = minf(nearest,Rules.dist(game.deposits[i],game.deposits[j]))
	var lengths := []
	for layer in [Rules.LAND,Rules.WATER]:
		var ends := Rules.HOMES.duplicate()
		if layer==Rules.WATER:
			for side in 2:
				var berth := game.harbor.suggest(game,ends[side],true)
				if not berth.is_empty():
					ends[side] = game.Harbor.pos(berth.point,berth.forward,game.Harbor.LAUNCH)
		var route := game.nav.path(layer,ends[0],ends[1])
		var d := 0.
		for j in range(1,route.size()):
			d += Rules.dist(route[j-1],route[j])
		lengths.append(roundi(d))
	print("Spacing (excluding home trios) ",snappedf(nearest,.01)," m. Routes land/sea ",lengths," m")

func _report(game: State) -> void:
	for b: State.Body in game.bodies.values():
		var team := b.team
		if b.layer==Rules.WATER and b.mobile():
			vessels[team] = maxf(vessels[team],Rules.dist(b.up,Rules.HOMES[team]))
		if b.builders.size()>builders[team]:
			builders[team] = b.builders.size()
		if b.ore>=0 and b.complete():
			if not first_owner.has(b.ore):
				first_owner[b.ore] = team
			elif first_owner[b.ore]!=team:
				first_owner[b.ore] = team
				captures[team] += 1
		if not started.has(b.id):
			started[b.id] = clock
			var title: String = Rules.NAMES[b.kind]
			produced[title] = produced.get(title,0)+1
			if b.kind==Rules.MINE and b.layer==Rules.WATER:
				offshore[team] += 1
		rates[team] = minf(rates[team],game.sides[team].rate)

func _initialize() -> void:
	var options := OS.get_cmdline_user_args()
	var map_id := clampi(int(options[0]),0,3) if options.size()>0 else 0
	var duration := int(options[1]) if options.size()>1 else 900
	var difficulty := clampi(int(options[2]),0,2) if options.size()>2 else 1
	var game := State.new(difficulty,map_id)
	if "--titans" in options:
		game.sides[0].variant = map_id*2
		game.sides[1].variant = map_id*2+1
	if options.size()>3 and options[3].is_valid_int():
		for team in 2:
			game.deploy_reserves(team,int(options[3]))
			print("P",team," starting units ",game.sides[team].units.size(),"/",Rules.LIMIT)
	var blue := Opponent.new()
	blue.start(difficulty,0)
	print(Rules.PLANETS[map_id],"   R ",Rules.Sphere.R,"   ",game.deposits.size()," deposits")
	_survey(game)
	game.message.connect(func(event):
		if "cấp" in event or "lửa" in event:
			print(clock," s ",event))
	game.changed.connect(func(id): print(clock," s Transform ",id))
	var before := Time.get_ticks_msec()
	for second in duration:
		for step in 20:
			clock = snappedf(game.time,.05)
			blue.think(game)
			game.tick(.05)
			if game.winner>=0:
				break
		_report(game)
		if (second+1)%60==0 or game.winner>=0:
			var line := "%03ds" % [second+1]
			for team in 2:
				var cmd := game.commander(team)
				var base := game.sides[team]
				var ships := 0
				for id in base.units:
					if game.bodies[id].layer==Rules.WATER:
						ships += 1
				line += " | P%d HP %d L%d army %d fleet %d ore %d kills %d dist %d" % [team,cmd.hp,cmd.level,base.units.size(),ships,game.building_ids(team,Rules.MINE).size(),base.kills,Rules.dist(cmd.up,Rules.HOMES[team])]
			print(line,"   ",Time.get_ticks_msec()-before," ms")
		if game.winner>=0:
			break
	print("Construction and production ",produced)
	print("Peak assigned workers ",builders," min production rates ",rates)
	print("Sea rig orders ",offshore," captures ",captures," fleet reach ",vessels)
	print("Result ",["blue","red","time limit"][game.winner if game.winner>=0 else 2])
	quit()
