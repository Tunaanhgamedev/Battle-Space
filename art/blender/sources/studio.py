"""Blender-only materials, rig assembly, animation and studio lights."""
from pathlib import Path
from math import radians, pi
import bpy
from mathutils import Vector, Euler
from forge import PALETTE, TEAM, LAMP, CLIPS, diff

ROOT=Path(__file__).resolve().parents[3]
ART=ROOT/'art'
OUT=ART/'renders'
BLEND=ART/'blender'/'BattleSpace_Robots.blend'

def material(name,color,metal=.22,rough=.36,emission=0,vertex=False):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=(*color,1)
    nodes=mat.node_tree.nodes
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    if vertex:
        v=nodes.new('ShaderNodeVertexColor')
        v.layer_name='Tint'
        v.location=(-310,270)
        mat.node_tree.links.new(v.outputs['Color'],bs.inputs['Base Color'])
    if emission:
        bs.inputs['Emission Color'].default_value=(*color,1)
        bs.inputs['Emission Strength'].default_value=emission
    return mat

def create_materials():
    return [material('BS_Alloy',(.6,.65,.72),.32,.37,vertex=True),
            material('BS_Team',PALETTE[TEAM],.29,.28),
            material('BS_Optic',PALETTE[LAMP],.08,.27,2.6)]

def collection(name):
    c=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

def assemble(m,materials,coll,prefix=''):
    objects={}
    for p in m.parts.values():
        name=prefix+p.name
        mesh=None
        if p.verts:
            mesh=bpy.data.meshes.new(name+'_Mesh')
            mesh.from_pydata(p.verts,[],p.faces)
            assert not mesh.validate(verbose=True)
            used=sorted(set(max(0,i-4) for i in p.mats))
            for k in used: mesh.materials.append(materials[k])
            attr=mesh.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
            for face,mat in zip(mesh.polygons,p.mats):
                group=max(0,mat-4)
                face.material_index=used.index(group)
                for i in face.vertices:
                    attr.data[i].color=(*PALETTE[mat],1)
            mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        coll.objects.link(obj)
        if not mesh: obj.empty_display_size=.16
        if p.parent:
            obj.parent=objects[p.parent.name]
            obj.location=diff(p.pos,p.parent.pos)
        obj.rotation_euler.x=radians(getattr(p,'rest_angle',0))
        objects[p.name]=obj
    return objects

def animate(m,objects):
    # The editable reel has labelled intervals, with a short reset between each.
    for p in m.parts.values():
        obj=objects[p.name]
        for (clip,axis),values in p.anim.items():
            start,duration=CLIPS[clip]
            rotation=axis.startswith('r')
            prop='rotation_euler' if rotation else 'location'
            idx='xyz'.index(axis[-1])
            data=getattr(obj,prop)
            rest=data[idx]
            for frame,value in [(start-1,0)]+[(start+duration*t,v) for t,v in values]+[(start+duration+1,0)]:
                data[idx]=rest+(radians(value) if rotation else value)
                obj.keyframe_insert(data_path=prop,index=idx,frame=frame,group=clip)
            data[idx]=rest
        if p.anim:
            act=obj.animation_data.action
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for point in fc.keyframe_points: point.interpolation='LINEAR'

def init_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='Battle Space'
    sc.render.engine='CYCLES'
    sc.cycles.samples=6
    sc.render.threads_mode='FIXED'
    sc.render.threads=5
    sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=2
    sc.cycles.use_denoising=True
    sc.cycles.use_adaptive_sampling=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=137
    sc.frame_set(1)
    for name,(start,duration) in CLIPS.items():
        sc.timeline_markers.new(name,frame=start)
    sc.world=bpy.data.worlds.new('Hangar fill')
    sc.world.use_nodes=True
    bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs['Color'].default_value=(.44,.54,.72,1)
    bg.inputs['Strength'].default_value=.57
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.87
    return sc

def camera(sc,coll):
    cam=bpy.data.objects.new('Flight deck • orthographic',bpy.data.cameras.new('Orthographic'))
    coll.objects.link(cam)
    cam.data.type='ORTHO'
    sc.camera=cam
    return cam

def lamp(coll,name,vec,power,size,color):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    data.color=color
    obj=bpy.data.objects.new(name,data)
    coll.objects.link(obj)
    obj.location=vec
    obj.rotation_euler=(-Vector(vec)).to_track_quat('-Z','Y').to_euler()

def lights(coll,scale=1):
    for name,vec,power,size,color in [
        ('Key',(-4,-5,8),1000,5.5,(1,.90,.77)),
        ('Fill',(5,-3,5),610,4,(.59,.76,1)),
        ('Rim',(1,4,6),1360,3,(.69,.88,1)),
        ('Edge',(-5,1,2.5),390,3,(.41,.66,1))]:
        lamp(coll,name,Vector(vec)*scale,power*scale**2,size*scale,color)

def fit(cam,objects,direction,padding=1.19):
    rot=(-Vector(direction)).to_track_quat('-Z','Y') if direction[:2]!=(0,0) else Euler().to_quaternion()
    cam.rotation_euler=rot.to_euler()
    bpy.context.view_layer.update()
    pts=[rot.inverted() @ (o.matrix_world @ v.co) for o in objects if o.type=='MESH' for v in o.data.vertices]
    lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)))
    hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
    cam.location=rot @ ((lo+hi)*.5 + Vector((0,0,20)))
    cam.data.ortho_scale=max((hi-lo).xy)*padding

def render(sc,path,w,h,samples):
    path.parent.mkdir(exist_ok=True,parents=True)
    sc.cycles.samples=samples
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)

def portrait(sc,cam,objects,slug,size,samples,top=True):
    folder=OUT/'individual' if size>=2048 else ROOT/'.work'
    fit(cam,objects.values(),(.70,-1,.59))
    render(sc,folder/(slug+'.png'),size,size,samples)
    if top:
        fit(cam,objects.values(),(0,0,1),1.15)
        # The nose points toward the top of the tactical view.
        cam.rotation_euler.z=pi
        render(sc,folder/(slug+'_top.png'),size,size,samples)
