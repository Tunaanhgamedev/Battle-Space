"""Original surface combatants and folding mobile citadel. Blender 5, metres."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from forge import *
from flight import launcher
from export import export_assets

CLIPS['deploy']=(145,36)
CLIPS['fold']=(190,36)

def cannon(m,hull,y,z,heavy=False,twin=False):
    yaw,pitch=m.gun(hull,'Ground',(0,y,z))
    r=.62 if heavy else .45
    yaw.rod(INK,(0,y,z-.50),(0,y,z-.18),r,12,r*.89)
    yaw.box(TEAM,(0,y,z), (r*2,r*1.78,.54),.14,bevel=.05)
    yaw.box(BONE,(0,y,z+.24),(r*2.07,r*1.63,.2),.12,bevel=.035)
    yaw.mark(0,y,z+.35,r,TEAM)
    for side in [-1,1]:
        yaw.hub(side*r,y,z,.22,side)
    for j in ([-1,1] if twin else [0]):
        x=j*r*.44
        length=2.32 if heavy else 1.26
        b=m.part('BoreSlide'+str(j),pitch,(x,y,z))
        b.rod(INK,(x,y,z),(x,y-length,z),.128,10,.094)
        b.rod(STEEL,(x,y-.34,z),(x,y-.81,z),.165,10,.145,1)
        b.rod(BONE,(x,y-length+.42,z),(x,y-length,z),.152,8,.175)
        b.rod(DARK,(x,y-length,z),(x,y-length-.05,z),.135,8,cap=LAMP)
        for k in range(3):
            b.rod(LAMP,(x,y-.82-.09*k,z),(x,y-.85-.09*k,z),.136,8,level=0)
        m.part('GroundMuzzle'+str(j),b,(x,y-length-.06,z))
        recoil(b,.26 if heavy else .15)

def naval(m,k):
    length=[2.1,2.26,3.1,2.6][k]
    width=[1.33,1.65,2.12,1.94][k]
    hull=m.part('Keel',m.root,(0,0,.36))
    waves(hull,'idle_loop','ry',2.6)
    waves(hull,'move_loop','z',.055)
    hull.shell(DARK,[(-length,0,.31,.18,.31),(-length*.56,0,.14,width*.91,.85),
                      (length*.51,0,.09,width,.95),(length,0,.17,width*.73,.65)])
    hull.shell(BONE,[(-length-.05,0,.56,.19,.13),(-length*.52,0,.49,width,.43),
                     (length*.51,0,.45,width*1.06,.44),(length,0,.41,width*.72,.25)])
    hull.plate(TEAM,[(0,-length),(.38,-length*.58),(-.38,-length*.58)],.69,.055)
    hull.mark(0,-length*.66,.75,.49)
    hull.box(TEAM,(0,length*.36,.76),(width*.84,length*.76,.58),.19,bevel=.076)
    hull.box(INK,(0,.44,1.03),(width*.75,.86,.52),.17)
    hull.box(LAMP,(0,.44,1.16),(width*.768,.88,.12),.18)
    hull.box(BONE,(0,.44,1.32),(width*.83,.97,.20),.17,bevel=.04)
    for s in [-1,1]:
        x=s*width*.58
        # Side float profiles vary from sharp hydrofoils to armoured sponsons.
        front=[-.4,-.83,-.66,-1.01][k]*length
        hull.shell(TEAM,[(front,x,.57,.11,.14),(front+.66,x,.26,.51,.81),
                         (length*.78,x,.24,.62,.88),(length*.95,x,.27,.47,.56)])
        hull.box(BONE,(x,length*.49,.69),(.56,.88,.17),.106,bevel=.045)
        hull.slits(x,length*.48,.78,.34,5,.124)
        hull.rod(INK,(x,length*.9,.24),(x,length*1.04,.24),.242,10,.21,cap=LAMP)
        hull.box(LAMP,(x+s*.263,front+.81,.35),(.04,.43,.085),level=1)
        for j in range(5):
            hull.box(STEEL,(x*.65,length*.46+.16*j,1.055),(.18,.09,.049),level=0)
        if k in [0,2]:
            hull.box(DARK,(s*.37,.87,1.52),(.21,.42,.61),.05,tilt=-15)
            hull.rod(STEEL,(s*.37,.95,1.66),(s*.37,1.04,1.99),.038,6,cap=LAMP)
    if k!=1:
        cannon(m,hull,-length*.33,1.04,k==2,k in [2,3])
    if k in (1,3):
        y=.69 if k==3 else -.31
        z=1.82 if k==3 else 1.38
        yaw,pitch=m.gun(hull,'Air',(0,y,z))
        yaw.rod(DARK,(0,y,.6),(0,y,z+.23),.3,10,.25,cap=LAMP)
        for s,label in [(-1,'L'),(1,'R')]:
            launcher(m,pitch,s*.58,y,z,s,label,k==3)
        if k==1:
            mast=m.part('Array',hull,(0,1.14,1.79))
            mast.rod(INK,(0,1.14,.9),(0,1.14,1.8),.115)
            mast.box(BONE,(0,1.14,1.89),(1.38,.26,.52),.11)
            mast.box(TEAM,(0,1.,1.89),(1.11,.075,.34),.05)
            waves(mast,'idle_loop','rz',62)
            waves(mast,'move_loop','rz',36)
    return m

def citadel(m,folded):
    hips=m.part('CrownLift',m.root,(0,0,1.43))
    hips.box(INK,(0,0,1.42),(1.75,.94,.47),.21)
    hips.rod(TEAM,(0,0,1.48),(0,0,2.14),.63,12,.72)
    yaw,pitch=m.gun(hips,'Ground',(0,0,2.31))
    yaw.shell(DARK,[(-.94,0,2.26,.62,.34),(-.34,0,2.35,1.77,1.06),
                    (.61,0,2.35,1.66,1.13),(.87,0,2.28,1.26,.68)])
    yaw.shell(BONE,[(-1.,0,2.57,.62,.14),(-.45,0,2.68,1.76,.55),(.51,0,2.69,1.82,.59)])
    yaw.box(TEAM,(0,-.66,2.63),(.61,.58,.49),.085,tilt=26,bevel=.042)
    yaw.rod(INK,(0,-.76,2.37),(0,-1.02,2.37),.26,12,.22,cap=LAMP)
    head=m.part('Sentinel',yaw,(0,-.22,2.92))
    head.box(DARK,(0,-.32,3.10),(.88,.78,.53),.15)
    head.box(LAMP,(0,-.73,3.13),(.66,.10,.11),.05)
    head.box(TEAM,(0,-.34,3.37),(1.,.94,.23),.15,bevel=.045)
    head.mark(0,-.4,3.49,.66)
    waves(head,'idle_loop','rz',17)
    waves(head,'move_loop','z',.028,0,2)
    aa,rack=m.gun(hips,'Air',(0,.71,3.23))
    aa.rod(INK,(0,.71,2.61),(0,.71,3.28),.47,10,.33,cap=LAMP)
    # Fold both two-link legs into the foundation and telescope the shoulder pylons.
    def fold(part,axis,value):
        if folded:
            if axis=='rx': part.rest_angle=value
            else: part.pos=tuple(a+(value if i==2 else 0) for i,a in enumerate(part.pos))
        values=[(0,0),(.16,.08),(.66,.87),(1,1)]
        part.motion('deploy' if folded else 'fold',axis,[(t,f*value*(-1 if folded else 1)) for t,f in values])
    for s,label in [(-1,'L'),(1,'R')]:
        leg(m,hips,s,(s*.65,0,1.43),(s*.71,.326,.83),(s*.78,0,.23),label,0 if s==1 else .5,.32)
        shin=m.parts['Shin'+label]
        shin.box(BONE,(s*.77,.02,.57),(.64,.37,.67),.079,tilt=-24,bevel=.039)
        foot=m.parts['Foot'+label]
        foot.box(TEAM,(s*.77,-.076,.11),(.76,1.21,.21),.11)
        for part,angle in [('Thigh',45),('Shin',-90),('Foot',45)]:
            fold(m.parts[part+label],'rx',angle)
        x=s*1.19
        yaw.box(INK,(x,0,2.49),(.78,1.04,.88),.11)
        yaw.shell(TEAM,[(-.86,x,2.72,.72,.32),(-.48,x,2.87,.97,.75),
                        (.61,x,2.86,.91,.81),(.91,x,2.73,.74,.46)])
        yaw.box(BONE,(x,-.29,3.235),(.93,.87,.16),.12,bevel=.042)
        yaw.slits(x,-.32,3.317,.61,4,.16)
        yaw.box(LAMP,(x,-.86,2.71),(.54,.067,.093),.018)
        yaw.hub(x+s*.36,0,2.35,.31,s)
        pitch.box(DARK,(x,-.31,2.165),(.87,1.53,.82),.16)
        pitch.box(BONE,(x+s*.335,-.47,2.23),(.26,1.34,.74),.092,tilt=-9)
        slide=m.part('RailSlide'+label,pitch,(x,-.81,2.17))
        for dz in [-.18,.18]:
            z=2.15+dz
            slide.rod(STEEL,(x,-.86,z),(x,-1.91,z),.181,10,.147)
            slide.rod(TEAM,(x,-1.42,z),(x,-1.97,z),.197,8,.18)
            slide.rod(INK,(x,-1.97,z),(x,-2.015,z),.14,8,cap=LAMP)
            for j in range(3):
                slide.rod(LAMP,(x,-1.14-.08*j,z),(x,-1.17-.08*j,z),.172,8,level=1)
        m.part('GroundMuzzle'+label,slide,(x,-2.04,2.18))
        recoil(slide,.23)
        launcher(m,rack,s*.56,.89,3.49,s,label,True)
        fin=m.part('Pylon'+label,yaw,(s*1.44,.55,3.))
        fin.box(BONE,(s*1.44,.61,3.41),(.203,.33,1.05),.065,tilt=-11)
        fin.box(LAMP,(s*1.44,.70,3.99),(.18,.26,.21),.045)
        fold(fin,'rx',-58)
    # Translate the complete subassembly without changing relative joint origins.
    delta=2*(.326*sin(pi/4)+.6*cos(pi/4)-.6)
    drop=2*(.6-(.6-.326)*cos(pi/4))
    if folded:
        for part in m.parts.values():
            if part not in (hips,m.root):
                part.pos=tuple(v-(drop if j==2 else 0) for j,v in enumerate(part.pos))
    fold(hips,'z',-drop)
    return m

NAMES=['Barracuda','Manta','Leviathan','Kraken','Commander','Titan']
def model(i,lod):
    m=Model(NAMES[i],i+6,lod)
    return naval(m,i) if i<4 else citadel(m,i==4)

if __name__=='__main__':
    export_assets(range(6),model,hero=True)
    sc=init_scene()
    sc.frame_end=227
    rig=collection('Lighting')
    cam=camera(sc,rig)
    lights(rig,2)
    mats=create_materials()
    all_units=[]
    for i,name in enumerate(NAMES):
        m=model(i,0)
        coll=collection(name)
        objs=assemble(m,mats,coll,name+'_')
        fit(cam,objs.values(),(.67,-1,.62),1.11)
        render(sc,ROOT/'game'/'assets'/'portraits'/(name.lower()+'.png'),256,256,5)
        animate(m,objs)
        objs[name].location=((i%3-1)*6.4, (i//3-.5)*6.8,0)
        all_units.extend(objs.values())
        coll.hide_render=True
    for name in NAMES: bpy.data.collections[name].hide_render=False
    sc.frame_set(1)
    fit(cam,all_units,(.36,-1,.69),1.035)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ART/'blender'/'BattleSpace_Fleet.blend'),compress=True)
    render(sc,OUT/'fleet.png',1250,1250,8)
