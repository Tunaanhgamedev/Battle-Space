"""Blender background build for the expansion. Local -Y is forward."""
import bpy, math
from pathlib import Path
from mathutils import Vector, Euler
from math import sin,cos,pi
out=Path(__file__).resolve().parents[3]/'game/assets/expansion'
names='silo missileworks airbase mortar artillery flak battery depot shield repair truck tank heavyjet interceptor rocketjet gunship cruiser ferry carrier sub achilles anubis hades poseidon vigilante thor wukong zeus'.split()
bpy.ops.wm.read_factory_settings(use_empty=True)
mats=[]
for name,color in zip(['Armor','Team','Graphite','Glass','Arc','Gold'],[(.73,.83,.94),(.035,.23,.89),(.043,.075,.12),(.01,.19,.29),(.07,.92,1.),(.96,.44,.06)]):
 m=bpy.data.materials.new(name); m.use_nodes=True
 node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 node.inputs['Base Color'].default_value=(*color,1)
 node.inputs['Metallic'].default_value=.45;node.inputs['Roughness'].default_value=.32
 if name=='Arc':
  node.inputs['Emission Color'].default_value=(*color,1);node.inputs['Emission Strength'].default_value=1.6
 mats.append(m)
def part(x,y,z,w,d,h,c=0,n=0,t=1,r=(0,0,0),detail=2):
 if lod>detail:return
 rot=Euler(r).to_matrix()
 if n:
  n=max(5,n//(1+lod))
  ring=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
 elif lod<2:
  ring=[(-.75,-1),(.75,-1),(1,-.75),(1,.75),(.75,1),(-.75,1),(-1,.75),(-1,-.75)]
 else:ring=[(-1,-1),(1,-1),(1,1),(-1,1)]
 a=len(v); k=len(ring)
 for l,mul in ((-1,1),(1,t)):
  for u,b in ring:v.append(rot@Vector((u*w*.5*mul,b*d*.5*mul,l*h*.5))+Vector((x,y,z)))
 f.append(tuple(reversed(range(a,a+k))));f.append(tuple(range(a+k,a+2*k)))
 for i in range(k):
  j=(i+1)%k;f.append((a+i,a+j,a+j+k,a+i+k))
 colors.extend([c]*(k+2))
def gun(x,y,z,length,angle=0,width=.14):
 for u,l,w,c in [(0,.84,1,2),(.38,.28,1.4,1),(.49,.11,1.25,4)]:
  part(x,y-u*length*cos(angle),z+u*length*sin(angle),width*w,width*w,l*length,c,12,r=(pi/2-angle,0,0))
def building(i):
 part(0,0,.1,2,2,.2,2,20);part(0,0,.24,1.9,1.9,.14,1,20,.91)
 part(0,0,.32,1.65,1.65,.09,0,20)
 for j in range(8):
  a=j*pi/4
  part(.85*cos(a),.85*sin(a),.3,.32,.2,.3,0,r=(0,0,a),detail=1)
  part(.87*cos(a),.87*sin(a),.46,.15,.09,.03,4,r=(0,0,a),detail=0)
 if i==0:
  part(0,0,.92,.41,.41,1.12,0,16)
  part(0,0,1.62,.41,.41,.32,1,16,.08)
  for s in [-1,1]:
   part(s*.44,0,.89,.18,.24,1.06,2);part(s*.44,0,1.39,.26,.29,.15,4)
   part(s*.26,0,.57,.14,.42,.45,1,t=.15)
 elif i in [1,2,7]:
  part(0,.12,.65,1.42,1.32,.64,2)
  part(0,-.55,.62,1,.05,.4,3)
  for s in [-1,1]:
   part(s*.65,0,.72,.26,1.52,.84,0,t=.82)
   part(s*.63,-.62,.72,.12,.32,.64,1)
   for j in range(5):part(s*.65,j*.22-.46,1.15,.16,.08,.035,2,detail=0)
  part(0,0,1.04,1.26,1.35,.16,1)
  if i==2:
   part(0,-.81,.38,1,.68,.04,2)
   for s in [-1,1]:part(s*.38,-.84,.41,.04,.62,.02,4)
  if i==7:
   for j in range(3):
    for l in range(2):part((j-1)*.38,-.66,.49+l*.25,.34,.35,.23,j%2)
  else:
   part(.26,.4,1.27,.36,.36,.45,0)
   part(.26,.4,1.49,.51,.45,.16,3)
   part(.26,.4,1.59,.54,.49,.06,0)
   for j in range(3 if i==1 else 1):part(-.34+j*.24,-.11,1.22,.18,.18,.24,4,10)
 elif i in [3,4,5]:
  part(0,0,.57,1.06,.95,.47,2,12)
  for s in [-1,1]:
   part(s*.44,.04,.85,.34,.88,.56,0,t=.72)
   part(s*.46,-.41,.84,.18,.08,.23,1)
  if i==3:gun(0,-.26,1.26,1.27,.95,.41)
  else:
   for s in [-1,1]:
    for j in range(2 if i==5 else 1):gun(s*.23,-.49,.85+j*.23,1.58 if i==4 else 1.14,.13 if i==4 else .58,.16)
   part(0,.32,1.24,.38,.15,.19,3)
 elif i==6:
  for j in range(4):
   x,y=.41*cos(j*pi/2),.41*sin(j*pi/2)
   part(x,y,.91,.5,.5,1.13,0,16)
   for z in [.55,.9,1.25]:part(x,y,z,.54,.54,.15,4,16)
  part(0,0,1.51,.42,.42,.25,1,12)
 else:
  part(0,0,.8,.55,.55,.91,3,16)
  for z in [.45,.75,1.08,1.29]:part(0,0,z,.65,.65,.1,4,16)
  if i==8:
   for j in range(6):
    a=j*pi/3
    for k in range(4):
     t=(k+.5)*pi/8
     part(.9*cos(t)*cos(a),.9*cos(t)*sin(a),.44+.94*sin(t),.39,.04,.04,4,r=(0,t-pi/2,a),detail=1)
  else:
   part(0,0,1.29,1.16,1.16,.21,0,16)
   for s in [-1,1]:
    part(.68*s,0,1.03,.18,.21,.82,1,r=(0,-s*.62,0))
    part(.92*s,0,.73,.28,.28,.22,4,8)
def vehicle(i):
 if i<12:
  part(0,0,.47,1.45,2.12,.51,1,t=.87)
  for s in [-1,1]:
   part(s*.66,0,.55,.41,2.18,.26,0)
   if i==11:part(s*.64,0,.28,.4,2.27,.46,2)
   for j in range(4):
    part(s*.69,.54*j-.8,.27,.54,.54,.39,2,12,r=(0,pi/2,0),detail=1 if i==11 else 2)
    part(s*.89,.54*j-.8,.27,.29,.29,.04,0,10,r=(0,pi/2,0),detail=1)
  if i==10:
   part(0,-.64,.87,1.31,.85,.57,0,t=.77);part(0,-1,.91,.93,.11,.23,3)
   for j in range(3):part(0,.03+.39*j,.8,1.08,.28,.28,2)
  else:
   part(0,.11,.94,1.15,1.19,.53,0,t=.72)
   part(0,.18,1.21,.35,1,.05,1);gun(0,-.95,1.03,1.65,0,.16)
 elif i<16:
  part(0,0,.27,.61,2.17,.42,0,t=.57)
  part(0,-.53,.52,.37,.85,.28,3,t=.46)
  for s in [-1,1]:
   part(s*.61,.11,.28,1.43,.58 if i!=15 else 1.08,.12,1,r=(0,0,s*.46))
   part(s*.46,.29,.34,.33,1.42,.36,0)
   part(s*.46,1,.34,.28,.28,.18,4,10,r=(pi/2,0,0))
   part(s*.47,.76,.61,.09,.55,.58,1,t=.65,r=(0,s*.42,0))
   if i==15:
    part(s*1,0,.34,.55,1.95,.68,0)
    part(s*1,-.97,.34,.39,.1,.32,4)
   if i==14:
    for j in [.67,.89]:gun(s*j,0,.14,.95,0,.12)
   if i==12:gun(s*.39,-.58,.2,1.3)
   if i==13:part(.39*s,-.58,.26,.75,.29,.09,0,r=(0,0,-s*.52))
 else:
  part(0,0,.1,1.04,2.56,.47,2,t=1.12)
  part(0,0,.37,1.13,2.62,.19,1,t=.94)
  if i==19:
   part(0,0,.45,.85,2.47,.42,0,t=.51)
   part(0,.26,.79,.25,.54,.46,3)
   part(0,.93,.51,1.64,.32,.09,1)
  else:
   part(0,0,.49,1.4 if i==18 else 1.1,2.59,.13,0)
   x=.44 if i==18 else 0
   for z,w,c in [(.71,.61,2),(.9,.5,0),(1.04,.45,3),(1.16,.49,0),(1.37,.09,4)]:part(x,.73,z,w,w,.22,c)
   if i==16:
    for j in range(4):
     for s in [-1,1]:part(.22*s,-.9+.33*j,.63,.33,.26,.19,2)
    gun(0,-1,.74,.79)
   if i==17:
    for s in [-1,1]:part(s*.54,-.33,.79,.2,1.74,.51,1)
    part(0,-1.32,.36,.95,.56,.08,2,r=(.5,0,0))
   if i==18:
    part(-.21,0,.57,.77,2.57,.04,2)
    for s in [-1,1]:part(-.21+.36*s,0,.61,.04,2.49,.04,4)
    for j in range(3):
     part(-.2,.6*j-.89,.65,.15,.45,.11,0)
     part(-.2,.6*j-.86,.67,.55,.16,.06,1)
def titan(i):
 part(0,0,.97,.72,.56,.85,2)
 part(0,0,1.38,.85,.69,.54,0,t=1.3)
 part(0,-.36,1.42,.41,.16,.39,1,t=1.3)
 part(0,-.46,1.42,.2,.09,.2,4,8,r=(pi/2,0,0))
 part(0,0,1.88,.48,.51,.53,0,t=.77)
 part(0,-.25,1.91,.43,.13,.14,3)
 part(0,-.33,1.9,.34,.05,.055,4)
 for s in [-1,1]:
  part(s*.31,0,.59,.38,.42,.98,1,r=(0,-s*.15,0))
  part(s*.35,-.03,.39,.47,.53,.56,0,t=.79)
  part(s*.36,-.13,.14,.5,.71,.26,2)
  part(s*.36,-.21,.75,.35,.23,.31,2)
  part(s*.74,0,1.57,.52,.71,.46,0,t=.72,r=(0,s*.29,0))
  part(s*.72,-.36,1.55,.29,.07,.25,1)
  part(s*.82,-.1,1.21,.33,.4,.69,2)
  part(s*.83,-.26,1.02,.44,.53,.52,0,t=.76)
  part(s*.82,-.49,.96,.31,.19,.22,1)
  if i in [21,22,26]:part(s*.2,0,2.27,.21,.33,.6,1,6,.04,r=(0,s*.23,0))
  if i in [24,27]:
   for j in range(3):part(s*(.56+.18*j),.36,1.86-j*.15,.24,.29,1.39,1 if j==1 else 0,t=.28,r=(0,s*.78,0))
  if i==25:part(s*.83,-.52,1.1,.38,.24,.33,4)
 if i in [20,27]:
  for y,w,c in [(-.64,1.,1),(-.71,.84,0),(-.77,.51,4),(-.83,.36,2)]:part(.85,y,1,w,w,.12,c,16,r=(pi/2,0,0))
 part(-.84,-.56,1.08,.1,.1,2.15 if i!=26 else 3.6,5,10,r=(0,1.08 if i==26 else 0,0))
 if i==25:
  part(-.84,-.56,2,.94,.55,.51,2)
  for s in [-1,1]:part(-.84+s*.39,-.56,2,.2,.66,.6,4)
 elif i==21:
  for j in range(5):part(-.84-j*.14,-.56,2.32-.03*j*j,.25,.16,.27,4,t=.48)
 elif i==26:
  for s in [-1,1]:part(-.84+1.45*s,-.56,1.08+.78*s,.22,.22,.36,4,10,r=(0,1.08,0))
 else:
  for j in ([-1,0,1] if i in [22,23] else [0]):part(-.84+j*.21,-.56,2.27,.22,.23,.75-abs(j)*.23,4,6,.01,r=(0,j*(.6 if i==22 else .12),0))
  if i==24:
   for s in [-1,1]:gun(s*.84,-.8,1,.9)
def trim(i):
 # Top-facing detail for the overhead camera. Omit on strategic meshes.
 if lod==2:return
 for sign in (-1,1):
  if i in (1,2,7):
   part(.47*sign,0,1.13,.13,1.29,.06,2)
   for j in range(5):
    part(.47*sign,-.49+j*.24,1.17,.085,.16,.025,4 if j%2 else 0)
   if i==7:
    for j in range(3):
     part(.21*sign,-.42+j*.42,1.17,.37,.35,.14,0)
     part(.21*sign,-.42+j*.42,1.25,.26,.24,.035,5)
   if i==2:
    part(.19*sign,-.38,1.16,.31,.07,.03,0,r=(0,0,-sign*.54))
   if i==1:
    part(.26*sign,-.46,1.18,.32,.32,.12,2,12)
    part(.26*sign,-.46,1.25,.22,.22,.06,5,12)
  if i in (3,4,5):
   for j in range(4):
    part(.44*sign,j*.125-.17,1.143,.19,.075,.04,2)
   part(.44*sign,.39,1.16,.13,.11,.11,4)
  if i==6:
   part(.41*sign,0,1.49,.33,.33,.05,2,12)
   part(.41*sign,0,1.53,.19,.19,.03,4,12)
  if i in (10,11):
   for j in range(7):
    part(.67*sign,.29*j-.84,.708,.26,.19,.055,2)
   part(.69*sign,-1.03,.71,.2,.13,.065,4)
   if i==11:
    part(.33*sign,.26,1.22,.26,.26,.06,2,12)
    part(.33*sign,.26,1.269,.17,.17,.05,1,12)
  if 12<=i<16:
   part(sign*.46,.32,.535,.24,.86,.05,2)
   for j in range(5):part(sign*.46,.035+.14*j,.568,.18,.068,.03,4 if j==4 else 1)
   part(sign*.94,.21,.36,.095,.39,.08,4,r=(0,0,sign*.46))
  if 16<=i<=19:
   for j in range(6):
    part(sign*.51,.4*j-1,.555 if i!=19 else .47,.06,.18,.05,4 if j%3==0 else 2)
   if i==16:
    for j in range(4):part(sign*.22,-.9+j*.33,.73,.17,.17,.04,5,10)
   if i==17:
    for j in range(6):part(sign*.54,-1+j*.26,1.06,.15,.16,.052,2)
   if i==18:
    for j in range(7):part(-.21+sign*.22,-1.03+j*.32,.601,.035,.13,.02,0)
   if i==19:
    part(sign*.155,.23,1.04,.045,.045,.28,4,8)
  if i>=20:
   part(sign*.38,.35,1.48,.34,.42,.85,2,10)
   part(sign*.38,.35,1.92,.32,.35,.12,1,10)
   part(sign*.38,.35,1.99,.21,.24,.06,4,10)
   part(sign*.74,0,1.79,.29,.57,.11,1,r=(0,sign*.29,0))
   for j in range(4):
    part(sign*.75,-.18+.12*j,1.855,.19,.051,.035,4 if j==0 else 2,r=(0,sign*.29,0))
   part(sign*.25,0,1.94,.13,.32,.29,5 if i in (20,21,26) else 1)
   part(sign*.94,-.24,1.09,.25,.53,.14,1)
   part(sign*.35,-.23,.57,.29,.21,.2,1)
   if i==20:
    part(sign*.055,0,2.21,.1,.57,.27,1,t=.62)
   elif i==21:
    part(sign*.15,-.34,1.81,.18,.39,.17,2,t=.76)
    for j in range(3):part(sign*(.3+.13*j),-.29,1.62-.1*j,.13,.23,.12,5)
   elif i==22:
    part(sign*.45,0,2.02,.2,.3,.96,2,t=.05,r=(0,sign*.47,0))
   elif i==23:
    for j in range(3):part(sign*(.17+.09*j),0,2.17-.04*j,.084,.21,.44,4,t=.12,r=(0,sign*.35,0))
   elif i==25:
    part(sign*.25,.03,2.08,.29,.13,.47,1,t=.12,r=(0,sign*.78,0))
   elif i==26:
    for j in range(4):part(sign*(.14+j*.08),j*.21,2.38+.1*j-.039*j*j,.095,.27,.095,5)
   elif i==27:
    for j in range(5):
     a=(j+.5)*pi/5
     part(.56*cos(a),.23,1.97+sign*.56*sin(a),.39,.085,.065,4,r=(0,-sign*(a+pi/2),0))
if __name__=="__main__":
 for lod in [2,1,0]:
  for i,name in enumerate(names):
   v=[];f=[];colors=[]
   (building if i<10 else vehicle if i<20 else titan)(i)
   trim(i)
   mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f)
   for m in mats:mesh.materials.append(m)
   for poly,c in zip(mesh.polygons,colors):poly.material_index=c
   obj=bpy.data.objects.new(name,mesh)
   bpy.context.collection.objects.link(obj)
   obj.select_set(True);bpy.context.view_layer.objects.active=obj
   bpy.ops.export_scene.gltf(filepath=str(out/f'{name}_{lod}.glb'),export_format='GLB',use_selection=True,export_animations=False)
   obj.select_set(False)
   if lod:bpy.data.objects.remove(obj,do_unlink=True)
   else:obj.location=((i%5)*4,(i//5)*4,0)
 bpy.ops.wm.save_as_mainfile(filepath=str(out.parents[2]/'art/blender/BattleSpace_Expansion.blend'))
