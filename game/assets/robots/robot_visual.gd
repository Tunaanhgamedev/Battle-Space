class_name BattleSpaceRobotVisual
extends RefCounted
## Presentation adapter for one Battle Space GLB. No targeting or combat logic.
##
## var unit = BattleSpaceRobotVisual.new(preload("res://assets/robots/gemini/gemini_lod0.glb"))
## add_child(unit.model)
## unit.set_team_color(Color("ea4133"))
## unit.set_moving(true)
## unit.fire(&"ground")
## unit.fire(&"air")

var model: Node3D
const Anim = preload("res://scripts/action_anim.gd")
var controller: Anim
var motion: AnimationPlayer
var weapons: Dictionary = {}

func _init(asset: PackedScene) -> void:
    model = asset.instantiate()
    motion = Anim.prepare(model)
    var source := motion.get_animation_library(&"")
    motion.remove_animation_library(&"")
    var locomotion := AnimationLibrary.new()
    for original in source.get_animation_list():
        var name := String(original).trim_suffix("_loop")
        var clip: Animation = source.get_animation(original).duplicate()
        var shot := name.begins_with("fire_")
        # Godot inserts single-key rest tracks into otherwise sparse clips.
        # Keep the leg resets on idle, but never let a shot reset another layer.
        for i in range(clip.get_track_count() - 1, -1, -1):
            var target := String(clip.track_get_path(i)).get_file()
            if shot:
                if clip.track_get_key_count(i) <= 1:
                    clip.remove_track(i)
            elif target.contains("Slide") or target.begins_with("MissileRack"):
                clip.remove_track(i)
        if shot:
            var gun := AnimationPlayer.new()
            gun.name = name
            motion.get_parent().add_child(gun)
            gun.root_node = motion.root_node
            var library := AnimationLibrary.new()
            library.add_animation(StringName(name), clip)
            gun.add_animation_library(&"", library)
            weapons[StringName(name.trim_prefix("fire_"))] = Anim.new(gun,false)
        elif name == "deploy" or name == "fold":
            locomotion.add_animation(StringName(name),clip)
        elif name == "idle" or name == "move":
            locomotion.add_animation(StringName(name+"_loop"), clip)
    motion.add_animation_library(&"", locomotion)
    controller = Anim.new(motion,false)
    set_moving(false)

func set_moving(moving: bool,rate:=1.) -> void:
    controller.run("move_loop" if moving else "idle_loop",rate,.08)

func fire(channel: StringName) -> bool:
    if not weapons.has(channel):
        return false
    var gun: Anim = weapons[channel]
    gun.trigger("fire_"+String(channel),gun.player.speed_scale)
    return true

func set_team_color(color: Color) -> void:
    var paint: StandardMaterial3D
    for part in model.find_children("*", "MeshInstance3D", true, false):
        for i in part.mesh.get_surface_count():
            var mat: Material = part.mesh.surface_get_material(i)
            if mat.resource_name == "BS_Team":
                if paint == null:
                    paint = mat.duplicate()
                    paint.albedo_color = color
                part.set_surface_override_material(i, paint)
