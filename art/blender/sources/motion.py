"""Build rigid joints and an editable 24 fps animation reel for the expansion."""
import sys, math
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).parent))
import expansion as e
from export import attach_clips, CLIPS
from mathutils import Vector
import bpy

folder=e.out/'motion'
folder.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.render.fps=24
CLIPS.clear()
CLIPS.update(idle_loop=(1,48),move_loop=(55,24),fire_ground=(86,12),deploy=(105,18),fold=(130,18))
scene.frame_end=148
for action,(start,length) in CLIPS.items():
    scene.timeline_markers.new(action,frame=start)
original=e.part
e.lod=0

def group(x,y,z,w,d,h,c=0,n=0,t=1,r=(0,0,0),detail=2):
    side='R' if x>0 else 'L'
    if i>=20:
        if z<.9 and abs(x)<.61: return 'Leg'+side
        if abs(x)>.57 or (x<-.41 and (y<-.48 or c==5)): return 'Arm'+side
        if z>=1.8: return 'Head'
    elif i<12:
        if z<.35 and n: return 'Wheel'+side+str(round((y+.8)/.54))
        if z>.73 and abs(x)<.57: return 'Turret'
    elif i<16:
        if abs(x)>.58: return 'Wing'+side
        if abs(x)>.25: return 'Engine'+side
    else:
        if i==16 and z>.55 and y<.4: return 'Rack'
        if i==17 and y<-1: return 'Ramp'
        if i==18 and z>.62 and x<0: return 'Jet'
        if z>.57: return 'Bridge'
    return 'Core'

def split(*args,**kwargs):
    key=group(*args,**kwargs)
    e.v,e.f,e.colors=geometry.setdefault(key,([],[],[]))
    original(*args,**kwargs)
e.part=split

def animate(p,clip,axis,keys):
    p.anim[clip,axis]=keys
    start,duration=CLIPS[clip]
    rot=axis.startswith('r')
    channel='rotation_euler' if rot else 'location'
    k='xyz'.index(axis[-1])
    obj=objects[p.name]
    rest=0 if rot else p.pos[k]-p.parent.pos[k]
    for frame in (start-1,start+duration+1):
        getattr(obj,channel)[k]=rest
        obj.keyframe_insert(data_path=channel,index=k,frame=frame)
    for t,value in keys:
        getattr(obj,channel)[k]=math.radians(value) if rot else p.pos[k]-p.parent.pos[k]+value
        obj.keyframe_insert(data_path=channel,index=k,frame=start+t*duration)
    getattr(obj,channel)[k]=0 if rot else p.pos[k]-p.parent.pos[k]

def cycle(p,axis,amplitude,clip='move_loop'):
    animate(p,clip,axis,[(k/8,amplitude*math.sin(k*math.pi/4)) for k in range(9)])

def deploy(p,axis,amount):
    keys=[(0,amount),(.15,amount),(.8,-amount*.045),(1,0)]
    animate(p,'deploy',axis,keys)
    animate(p,'fold',axis,[(1-t,v) for t,v in reversed(keys)])

def fire(p,axis,amount):
    animate(p,'fire_ground',axis,[(0,0),(.17,amount),(.4,amount*.62),(.82,-amount*.06),(1,0)])

for i in range(10,28):
    name=e.names[i]
    geometry={}
    (e.vehicle if i<20 else e.titan)(i)
    e.trim(i)
    parts={}
    objects={}
    tris=0
    anchor=SimpleNamespace(pos=Vector((0,0,0)))
    for key in ['Core']+[k for k in geometry if k!='Core']:
        v,f,colors=geometry[key]
        sign=1 if 'R' in key else -1
        pivot=Vector((0,0,0))
        if key.startswith('Leg'):pivot=Vector((sign*.3,0,.91))
        if key.startswith('Arm'):pivot=Vector((sign*.68,0,1.57))
        if key.startswith('Wheel'):pivot=Vector((sign*.69,.54*int(key[-1])-.8,.27))
        if key.startswith('Wing'):pivot=Vector((sign*.36,0,.28))
        if key=='Head':pivot.z=1.7
        if key=='Ramp':pivot=Vector((0,-1.06,.46))
        if key in ['Bridge','Turret','Rack']:pivot.z=.55
        mesh=bpy.data.meshes.new(name+'_'+key)
        mesh.from_pydata([a-pivot for a in v],[],f)
        for mat in e.mats:mesh.materials.append(mat)
        for poly,c in zip(mesh.polygons,colors):poly.material_index=c
        tris+=sum(len(face)-2 for face in f)
        obj=bpy.data.objects.new(name+'_'+key,mesh)
        scene.collection.objects.link(obj)
        objects[obj.name]=obj
        if key!='Core':obj.parent=objects[name+'_Core']
        obj.location=pivot
        p=SimpleNamespace(name=obj.name,pos=pivot,parent=anchor,anim={})
        parts[p.name]=p
        if key=='Core':
            cycle(p,'z',.014 if i>=20 else .005,'idle_loop')
            if i>=20:
                animate(p,'move_loop','z',[(k/8,.065*abs(math.sin(k*math.pi/4))) for k in range(9)])
                deploy(p,'z',-.44)
            else:
                cycle(p,'ry',2 if i>=16 else 7 if i>=12 else .7)
                deploy(p,'z',-.09)
            if i not in [10,17]:fire(p,'y',.075 if i>=20 else .048)
        elif key.startswith('Leg'):
            cycle(p,'rx',sign*22)
            animate(p,'move_loop','z',[(k/8,.105*max(0,sign*math.cos(k*math.pi/4))) for k in range(9)])
            deploy(p,'rx',-65)
        elif key.startswith('Arm'):
            cycle(p,'rx',-sign*13)
            deploy(p,'ry',-sign*76)
            fire(p,'rx',-([50,62,75,64,46,88,68,80][i-20] if sign<0 else 30))
        elif key=='Head':
            cycle(p,'rz',6,'idle_loop')
            deploy(p,'z',-.38)
        elif key.startswith('Wheel'):
            animate(p,'move_loop','rx',[(k/8,360*k/8) for k in range(9)])
            deploy(p,'z',.16)
        elif key.startswith('Wing'):
            deploy(p,'ry',-sign*71)
            cycle(p,'ry',sign*4)
            fire(p,'y',.14)
        elif key.startswith('Engine'):
            cycle(p,'y',.04)
            deploy(p,'x',-.14*sign)
        elif key=='Ramp':deploy(p,'rx',-70)
        elif key=='Jet':
            deploy(p,'z',-.16)
            cycle(p,'y',.09)
        else:
            deploy(p,'z',-.26)
            cycle(p,'rz',5,'idle_loop')
            if i!=10:fire(p,'rx',-21 if key=='Rack' else -7)
        obj.select_set(True)
    scene.frame_set(0)
    bpy.context.view_layer.update()
    path=folder/(name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=False)
    attach_clips(path,SimpleNamespace(parts=parts,tri=lambda:tris),material_limit=6)
    for obj in objects.values():obj.select_set(False)
    # Parent the reel only after exporting the origin-centred model.
    grid=bpy.data.objects.new(name,None)
    scene.collection.objects.link(grid)
    grid.location=((i-10)%5*4,(i-10)//5*4,0)
    objects[name+'_Core'].parent=grid
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(e.out.parents[2]/'art/blender/BattleSpace_Motion.blend'))
