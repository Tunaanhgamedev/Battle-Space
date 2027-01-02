class_name BattleRadar
extends RefCounted
## Reveals concealed aircraft during the battle's spatial scan.

const Rules = preload("res://battle/rules.gd")
const State = preload("res://battle/state.gd")

var _origins := PackedVector3Array()
var _ranges_squared := PackedFloat64Array()

func sweep(sim: State) -> void:
	for team in 2:
		_origins.clear()
		_ranges_squared.clear()
		for id in sim.sides[team].buildings:
			var tower: State.Body = sim.bodies[id]
			if tower.kind != Rules.FLAK or not tower.complete() or tower.demolishing:
				continue
			if not tower.stunned <= sim.time or not tower.installation:
				continue
			_origins.append(tower.installation.radar_origin(tower, sim.time))
			_ranges_squared.append(pow(tower.guns.air[0] + 2., 2.))
		for id in sim.sides[1 - team].units:
			var plane: State.Body = sim.bodies[id]
			if plane.layer != Rules.AIR:
				continue
			plane.radar_revealed = false
			if not plane.hidden or _origins.is_empty():
				continue
			var center := plane.center()
			for index in _origins.size():
				if _origins[index].distance_squared_to(center) <= _ranges_squared[index]:
					plane.radar_revealed = true
					sim.radar_contacts += 1
					break
