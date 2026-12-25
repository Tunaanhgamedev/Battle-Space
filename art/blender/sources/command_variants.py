"""Build only the new HQ variants, keeping the original Zeus and Titan assets."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import fleet
from commander_hq import *

names=['achilles','anubis','hades','poseidon','vigilante','thor','wukong']
lamps=[(1,.73,.19),(.06,.9,1),(1,.18,.045),(.05,1,.7),(.64,.39,1),(.42,.83,1),(1,.52,.04)]
def create(lod):
    if idx==7:return fleet.model(4,lod)
    m=build_commander_hq(lod)
    for label in ['L','R']:
        wing=m.parts['Wing'+label]
        coil=m.parts['Coil'+label]
        for p in (wing,coil):
            p.verts.clear();p.mats.clear();p.faces.clear()
        x,y,z=wing.pos
        s=1 if x>0 else -1
        def pt(a,h):return (x+s*a,y,z+h)
        def bar(a,h,b,k,r,c=BONE,end=None):
            wing.rod(c,pt(a,h),pt(b,k),r,8,end if end else r)
        coil.rod(STEEL,coil.pos,(coil.pos[0],coil.pos[1],3.45),.15,10,.12)
        coil.rod(LAMP,(coil.pos[0],coil.pos[1],3.45),(coil.pos[0],coil.pos[1],3.57),.14,10)
        bar(0,0,.65,.05,.17,DARK)
        if idx==0:
            for j,c in enumerate([TEAM,BONE,STEEL,LAMP]):
                wing.rod(c,pt(.74,0),(x+s*.74,y-.24-j*.1,z),.8-j*.19,12,.78-j*.19)
            for j in range(5):bar(.48+j*.12,.58,.48+j*.12,1.15-.08*abs(j-2),.085,ACCENT)
        elif idx==1:
            for j in range(4):
                bar(.28+.27*j,-.26,.44+.31*j,1.65-.26*j,.2,DARK,.025)
                bar(.31+.27*j,.1,.35+.29*j,.23,.185,LAMP,.16)
        elif idx==2:
            bar(.36,0,1.28,.6,.31,TEAM,.22)
            bar(1.28,.6,1.64,1.62,.23,DARK,.02)
            for j in range(3):bar(.59+.31*j,.04,.74+.33*j,.72+.18*j,.13,LAMP,.03)
        elif idx==3:
            bar(.66,-.46,.66,1.55,.11,TEAM,.03)
            bar(.23,.42,1.09,.42,.1)
            for j in [.23,.66,1.09]:bar(j,.42,j,1.28+(.43 if j==.66 else 0),.13,LAMP,.016)
        elif idx==4:
            for j in range(3):bar(.26,-.22+j*.26,1.96-j*.26,.35+j*.51,.22,DARK,.024)
            bar(.36,.41,1.16,1.07,.055,LAMP)
        elif idx==5:
            bar(.63,-.52,.63,1.1,.105,STEEL)
            wing.box(DARK,pt(.63,.81),(1.24,.78,.72),.14)
            for j in [.08,1.18]:wing.box(LAMP,pt(j,.81),(.17,.7,.62),.05)
        else:
            bar(.36,-.36,1.36,1.37,.1,ACCENT)
            for j in range(7):
                bar(.24+j*.24,.2+.24*sin(j*.54),.48+j*.24,.2+.24*sin((j+1)*.54),.09,LAMP)
    return m

for idx,slug in enumerate(['hq_'+s for s in names]+['classic']):
    register_commander_clips()
    theme=dict(THEME)
    if idx<7:theme['lamp']=lamps[idx]
    export_unit(slug,create,theme,ACCENT_CFG)
    sc=init_scene()
    lighting=collection('Lights')
    cam=camera(sc,lighting)
    lights(lighting,2.8)
    model=create(0)
    objs=assemble(model,build_materials(theme,ACCENT_CFG),collection(slug))
    fit(cam,objs.values(),(.62,-1,.52),1.12)
    render(sc,ROOT/'game/assets/portraits'/(slug+'.png'),384,384,5)
