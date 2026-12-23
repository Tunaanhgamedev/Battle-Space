"""Battle Space | parametric, rigid part construction in Blender space (metres)."""
from math import cos, sin, pi, sqrt, radians, atan2, acos

# Surface values are linear. Coloured metal panels share a vertex-colour shader.
INK, DARK, STEEL, SILVER, BONE, TEAM, LAMP = range(7)
PALETTE = [(0.014,0.021,0.037), (.051,.079,.127), (.17,.235,.31),
           (.39,.49,.58), (.79,.845,.89), (.014,.165,.85), (.025,.92,.86)]
CLIPS = {'idle_loop':(1,48), 'move_loop':(61,24), 'fire_ground':(97,12), 'fire_air':(121,16)}

def diff(a,b):
    return tuple(x-y for x,y in zip(a,b))

def cross(a,b):
    x,y,z=a
    i,j,k=b
    return (y*k-z*j,z*i-x*k,x*j-y*i)

def unit(v):
    d=sqrt(sum(a*a for a in v))
    return tuple(a/d for a in v)

def corners(w,h,c):
    a,b=w/2,h/2
    c=min(c,a*.94,b*.94)
    if c<=0:
        return [(-a,-b),(a,-b),(a,b),(-a,b)]
    return [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]

class Part:
    def __init__(self, name, parent, pos, lod):
        self.name,self.parent,self.pos,self.lod=name,parent,pos,lod
        self.verts,self.faces,self.mats=[],[],[]
        self.anim={}

    def motion(self,clip,axis,values):
        # Location keys are offsets from rest. Rotation keys are degrees.
        self.anim[clip,axis]=values
        return self

    def solid(self,rings,m,cap=None):
        # A convex cross section swept in winding order. Each closed piece
        # keeps its own edges, so it is easy to select with linked selection.
        start=len(self.verts)
        n=len(rings[0])
        for ring in rings:
            assert n==len(ring)
            self.verts.extend(diff(p,self.pos) for p in ring)
        self.faces.append(tuple(reversed(range(start,start+n))))
        self.mats.append(m)
        for j in range(len(rings)-1):
            for i in range(n):
                a=start+j*n+i
                b=start+j*n+(i+1)%n
                self.faces.append((a,b,b+n,a+n))
                self.mats.append(m)
        last=start+(len(rings)-1)*n
        self.faces.append(tuple(range(last,last+n)))
        self.mats.append(m if cap is None else cap)

    def box(self,m,p,size,c=0,level=2,tilt=0,yaw=0,bevel=0):
        if self.lod>level: return
        x,y,z=p
        w,d,h=size
        if self.lod==2 or (self.lod==1 and min(w,d)<.8): c=0
        bevel=0 if self.lod else min(bevel,.3*min(w,d,h))
        sections=[(-h/2,bevel),(h/2,bevel)]
        if bevel: sections[1:1]=[(-h/2+bevel,0),(h/2-bevel,0)]
        u,v=radians(tilt),radians(yaw)
        def place(a,b,k):
            t=b*cos(u)-k*sin(u)
            return x+a*cos(v)-t*sin(v),y+a*sin(v)+t*cos(v),z+b*sin(u)+k*cos(u)
        rings=[[place(a,b,k) for a,b in corners(w-2*e,d-2*e,max(c-e*.55,.001) if c else 0)]
               for k,e in sections]
        self.solid(rings,m)

    def shell(self,m,sections,cut=.18,level=2):
        # Each section is (y, center x, center z, width, height), nose first.
        if self.lod>level: return
        if self.lod==2 and len(sections)>3:
            sections=[sections[0],max(sections[1:-1],key=lambda s:s[3]*s[4]),sections[-1]]
        if self.lod==1 and max(s[4] for s in sections)<.605: cut=0
        rings=[]
        for y,x,z,w,h in sections:
            c=cut*min(w,h) if self.lod!=2 else 0
            rings.append([(x+a,y,z-b) for a,b in corners(w,h,c)])
        self.solid(rings,m)

    def plate(self,m,points,z,h,level=2,inset=0):
        if self.lod>level: return
        if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))<0:
            points=list(reversed(points))
        x=sum(p[0] for p in points)/len(points)
        y=sum(p[1] for p in points)/len(points)
        self.solid([[(a,b,z) for a,b in points],
                    [(a+(x-a)*inset,b+(y-b)*inset,z+h) for a,b in points]],m)

    def rod(self,m,a,b,r,n=8,end=None,level=2,cap=None):
        if self.lod>level: return
        d=unit(diff(b,a))
        u=unit(cross(d,(0,0,1) if abs(d[2])<.92 else (0,1,0)))
        v=cross(d,u)
        n=[n,max(4,round(n*.54)),max(4,round(n*.45))][self.lod]
        def ring(center,radius):
            return [tuple(c+radius*(e*cos(t)+f*sin(t)) for c,e,f in zip(center,u,v))
                    for t in ((k+.5)*2*pi/n for k in range(n))]
        self.solid([ring(a,r),ring(b,end if end is not None else r)],m,cap)

    def hub(self,x,y,z,r,s,level=2):
        for mat,a,b,k,l in [(INK,-.16,.075,1,level),(STEEL,.07,.105,.76,1),
                             (TEAM,.10,.13,.52,1),(LAMP,.13,.142,.20,0)]:
            self.rod(mat,(x+s*a,y,z),(x+s*b,y,z),r*k,10,level=min(level,l))

    def mark(self,x,y,z,w,mat=BONE,level=1):
        for s in [-1,1]:
            self.plate(mat,[(x,y-w*.26),(x+s*w*.5,y),(x+s*w*.5,y+w*.16),(x,y-w*.10)],
                       z,.014,level)

    def slits(self,x,y,z,w,count=3,step=.10,mat=INK,level=0):
        for j in range(count):
            self.box(mat,(x,y+(j-(count-1)*.5)*step,z),(w,step*.55,.022),level=level)

class Model:
    def __init__(self,name,number,lod):
        self.name,self.number,self.lod=name,number,lod
        self.parts={}
        self.root=self.part(name,None,(0,0,0))

    def part(self,name,parent,pos):
        assert name not in self.parts
        p=self.parts[name]=Part(name,parent,pos,self.lod)
        return p

    def gun(self,parent,kind,pos):
        yaw=self.part(kind+'Yaw',parent,pos)
        return yaw,self.part(kind+'Pitch',yaw,pos)

    def tri(self):
        return sum(len(f)-2 for p in self.parts.values() for f in p.faces)

def waves(p,clip,axis,amp,phase=0,cycles=1,steps=16):
    p.motion(clip,axis,[(i/steps,amp*sin(phase+cycles*2*pi*i/steps)) for i in range(steps+1)])

def recoil(p,depth,axis='y',kind='ground'):
    p.motion('fire_'+kind,axis,[(0,0),(.10,depth),(.25,depth*.86),(.62,depth*.24),(1,0)])

def leg(model,parent,side,hip,knee,foot,label,phase,amplitude,quad=False):
    """Two-link inverse kinematics. Keep the sole horizontal during stance."""
    x,y,z=hip
    i,j,k=knee
    a,b,c=foot
    f=.84 if quad else 1
    thigh=model.part('Thigh'+label,parent,hip)
    shin=model.part('Shin'+label,thigh,knee)
    sole=model.part('Foot'+label,shin,foot)
    s=side
    thigh.rod(DARK,hip,knee,.25*f,8,.19*f)
    thigh.rod(STEEL,(x+s*.14,y,z-.04),(i+s*.14,j,k),.107*f,6,level=1)
    thigh.hub(x+s*.16,y,z,.255*f,s,1)
    shin.rod(INK,knee,foot,.204*f,8,.15*f)
    shin.hub(i+s*.16,j,k,.26*f,s)
    # Angular, forward-swept greave. The ankle piston shows behind the shield.
    shin.rod(TEAM,(i,j-.085,k-.065),(a,b-.105,c+.105),.252*f,6,.175*f)
    shin.rod(BONE,(i,j-.225,k-.12),(a,b-.21,c+.16),.155*f,6,.109*f,1)
    shin.rod(SILVER,(i,j+.14,k-.03),(a,b+.135,c),.07*f,6,level=0)
    sole.box(INK,(a,b-.10,.076),(.59*f,.93*f,.15),.10)
    sole.shell(BONE,[(b-.56*f,a,.157,.42*f,.13),(b-.19*f,a,.24,.58*f,.275),
                     (b+.22*f,a,.21,.47*f,.20)],level=1)
    sole.hub(a+s*.135,b,c,.147,s,1)
    sole.box(TEAM,(a,b-.49*f,.195),(.23,.16,.084),.02,0,tilt=10)
    # Legs rotate in the sagittal plane. The lateral splay is built into the links.
    d1,d2=((j-y)**2+(k-z)**2)**.5,((b-j)**2+(c-k)**2)**.5
    t1,t2=atan2(j-y,z-k),atan2(b-j,k-c)
    direction=1 if t1>t2 else -1
    keys=[[],[],[]]
    for n in range(25):
        t=n/24
        u=(t+phase)%1
        dy=b-y+amplitude*(4*u-1 if u<.5 else cos((u-.5)*2*pi))
        dz=z-c-(.155*f*sin((u-.5)*2*pi)**2 if u>.5 else 0)
        dist=sqrt(dy*dy+dz*dz)
        def angle(length,other):
            return acos(max(-1,min(1,(length**2+dist**2-other**2)/(2*dist*length))))
        q1=atan2(dy,dz)+direction*angle(d1,d2)-t1
        q2=atan2(dy,dz)-direction*angle(d2,d1)-t2
        for store,val in zip(keys,(q1,q2-q1,-q2)): store.append((t,val*180/pi))
    for p,values in zip([thigh,shin,sole],keys): p.motion('move_loop','rx',values)
