"""An orthographic turntable deck and editable lineup for the five units."""
from studio import *
from math import sin, cos

# Screen-space layout for the presentation only. Game exports stay in metres.
BAYS={1:(-5.96,-2.05,-29,4.48,3.60),2:(-.60,-2.05,-31,4.61,3.60),
      3:(-1.11,2.57,-38,5.22,3.36),4:(5.13,-2.04,-31,5.45,3.42),
      5:(5.11,2.57,-31,5.70,3.36)}

def ink(name,color):
    mat=material(name,color)
    nodes=mat.node_tree.nodes
    out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
    emit=nodes.new('ShaderNodeEmission')
    emit.inputs['Color'].default_value=(*color,1)
    mat.node_tree.links.new(emit.outputs['Emission'],out.inputs['Surface'])
    mat.use_backface_culling=False
    return mat

def deck_material(name,color):
    mat=material(name,color,0,.85)
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Specular IOR Level'].default_value=.042
    return mat

def surface(coll,name,mat,verts,faces):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    mesh.materials.append(mat)
    tint=mesh.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
    for d in tint.data: d.color=mat.diffuse_color
    o=bpy.data.objects.new(name,mesh)
    coll.objects.link(o)
    return o

def arc(coll,material,x,y,z,r,width,t0=0,t1=360):
    n=max(2,int((t1-t0)/2.5))
    verts=[(x+k*cos(t),y+k*sin(t),z) for i in range(n+1)
           for t in [radians(t0+(t1-t0)*i/n)] for k in [r,r-width]]
    return surface(coll,'Deck inlay',material,verts,[(j,j+2,j+3,j+1) for j in range(0,n*2,2)])

def layout(objects,index,cam,deck,mats):
    cx,cy,angle,w,h=BAYS[index]
    root=next(iter(objects.values()))
    root.rotation_euler.z=radians(angle)
    bpy.context.view_layer.update()
    rot=cam.rotation_euler.to_quaternion()
    pts=[rot.inverted() @ (o.matrix_world @ v.co) for o in objects.values() if o.type=='MESH' for v in o.data.vertices]
    xlo,xhi=min(p.x for p in pts),max(p.x for p in pts)
    ylo,yhi=min(p.y for p in pts),max(p.y for p in pts)
    scale=min(w/(xhi-xlo),h/(yhi-ylo))
    z=.26 if index==5 else 0
    x=cx-(xlo+xhi)*scale/2
    y=(cy-(ylo+yhi)*scale/2-z*sin(cam.rotation_euler.x))/cos(cam.rotation_euler.x)
    root.location=(x,y,z)
    root.scale=(scale,)*3
    base,line,teal=mats
    # Centre the inlay on the footprint and leave the ID lettering unobstructed.
    y+=[0,.35,.18,0,.05,.38][index]
    r=[0,1.68,1.78,2.39,2.02,2.04][index]
    arc(deck,base,x,y,-.009,r,r*.998)
    arc(deck,line,x,y,-.006,r+.038,.016)
    arc(deck,line,x,y,-.006,r-.144,.01)
    for j in [0,90,180,270]:
        arc(deck,teal,x,y,-.002,r+.053,.043,j-7,j+7)
        arc(deck,line,x,y,-.003,r-.099,.094,j-.6,j+.6)

def graphics(coll,cam):
    bright=ink('Lettering • Ice',(3.94,4.8,6.15))
    mint=ink('Lettering • Signal',(.05,3.55,3.87))
    slate=ink('Lettering • Steel',(.59,.92,1.42))
    blue=ink('Lettering • Ion',(.057,.82,4.29))
    def plane(o,x=0,y=0):
        o.parent=cam
        o.location=(x,y,-9)
        o.visible_shadow=False
        o.visible_diffuse=False
        o.visible_glossy=False
    def poly(mat,pts):
        o=surface(coll,'Stencil',mat,[(x,y,0) for x,y in pts],[tuple(range(len(pts)))])
        plane(o)
    def line(mat,x,y,w,h):
        poly(mat,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
    def label(string,x,y,h,mat,space=1.08,slant=0,center=False):
        curve=bpy.data.curves.new(string,'FONT')
        curve.body=string
        curve.size=h
        curve.space_character=space
        curve.shear=slant
        if center: curve.align_x='CENTER'
        o=bpy.data.objects.new(string,curve)
        coll.objects.link(o)
        curve.materials.append(mat)
        plane(o,x,y)
    # Double split-chevron insignia.
    for j,mat in enumerate([blue,mint]):
        for s in [-1,1]:
            x=-7.89
            y=4.28-.256*j
            poly(mat,[(x,y),(x+s*.435,y-.188),(x+s*.435,y-.357),(x,y-.17)])
    label('BS    /    01',-7.116,3.882,.272,mint,1.20)
    label('BATTLE',-8.42,2.571,1.046,bright,1.007,.145)
    label('SPACE',-8.409,1.63,1.146,bright,1.058,.145)
    line(blue,-8.328,1.247,3.724,.056)
    label('ROBOT   DIVISION',-8.323,.767,.246,slate,1.28)
    for i,title in enumerate(['VANGUARD','SKYGUARD','EARTHBREAKER','GEMINI','FALCON'],1):
        x,_,_,_,_=BAYS[i]
        y=.226 if i in (3,5) else -4.426
        label('BS-0'+str(i),x,y+.165,.176,mint,1.26,center=True)
        label(title,x,y-.187,.298,bright,1.148,center=True)
        line(slate,x-.884,y+.201,.419,.012)
        line(slate,x+.465,y+.201,.419,.012)

def gallery(model,preview=False,width=1280,samples=3,final=False):
    sc=init_scene()
    studio=collection('00 • Camera and lights')
    cam=camera(sc,studio)
    cam.data.ortho_scale=18
    cam.rotation_euler=(radians(55),0,0)
    cam.location=cam.rotation_euler.to_matrix() @ Vector((0,0,34))
    lights(studio,3.2)
    deck=collection('06 • Hangar')
    dark=deck_material('Basalt',(.012,.021,.042))
    surface(deck,'Hangar deck',dark,[(-35,-32,-.013),(35,-32,-.013),(35,31,-.013),(-35,31,-.013)],[(0,1,2,3)])
    ring=[deck_material('Landing pad',(.025,.047,.084)),ink('Bay outline',(.13,.29,.52)),
          ink('Guidance',(.015,1.55,2.88))]
    mats=create_materials()
    for i in range(1,6):
        m=model(i,0)
        coll=collection('BS-0'+str(i)+' • '+m.name)
        objects=assemble(m,mats,coll,'BS0'+str(i)+'_')
        layout(objects,i,cam,deck,ring)
        animate(m,objects)
    graphics(collection('07 • Lettering'),cam)
    sc.frame_set(1)
    sc.render.resolution_x=3840
    sc.render.resolution_y=2160
    sc.render.film_transparent=False
    sc.render.filepath='//../renders/BattleSpace_Lineup.png'
    sc.cycles.samples=10
    sc.render.use_persistent_data=False
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                space=a.spaces.active
                space.overlay.show_overlays=False
                space.shading.type='SOLID'
                space.shading.color_type='VERTEX'
                space.shading.show_cavity=True
                space.shading.cavity_type='WORLD'
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=13
    bpy.context.preferences.filepaths.save_version=0
    if not preview:
        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND),compress=True)
    if final or preview:
        path=OUT/'BattleSpace_Lineup.png' if final else ROOT/'.work'/'deck.png'
        render(sc,path,width,round(width*9/16),samples)
