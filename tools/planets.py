"""Bake the six seamless cube faces, navigable edges, coasts and ore candidates.
Run from project root with Python, NumPy and SciPy, then bake.gd with Godot.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

OUT = Path(__file__).resolve().parents[1]/'.range_work'
OUT.mkdir(exist_ok=True)
N, R = 288, 1000
# Evaluate terrain in the original coordinate system except around base sites.
SCALE = R/500
homes = np.array([[0.,1.,0.],[0.,-.5,-np.sqrt(.75)]])
def norm(p):
    return p/np.linalg.norm(p,axis=-1,keepdims=True)

v,u = np.mgrid[-N:N+1:2,-N:N+1:2]
w = np.full_like(u,N)
cube = np.stack([(u,v,w),(-u,v,-w),(w,v,-u),(-w,v,u),(u,w,-v),(u,-w,v)],axis=-1)
cube = cube.transpose(3,1,2,0)
raw,inv = np.unique(cube.reshape(-1,3),axis=0,return_inverse=True)
ids = inv.reshape(cube.shape[:3])
p = norm(raw)
x,y,z = p.T
arc = np.arctan2(-z,y)
near = R*np.arccos(np.clip(np.max(p@homes.T,axis=1),-1,1))
# Connected lane from both capitals, beside a parallel deep strait.
t = np.clip(arc,0,2*np.pi/3)
past_end = (arc-t)*R/SCALE
grid = ids[:,::2,::2]
src,dst = [],[]
for a,b in [(grid[:,:,:-1],grid[:,:,1:]),(grid[:,:-1],grid[:,1:]),
            (grid[:,:-1,:-1],grid[:,1:,1:]),(grid[:,1:,:-1],grid[:,:-1,1:])]:
    src.append(a.ravel())
    dst.append(b.ravel())
a,b = np.concatenate(src),np.concatenate(dst)
tree = cKDTree(p)
mids = tree.query(norm(p[a]+p[b]))[1]
area = 1/np.linalg.norm(raw/N,axis=1)**3
def smooth(f):
    k=np.clip(f,0,1)
    return k*k*(3-2*k)

def make(index,seed,water):
    rng = np.random.default_rng(seed)
    def noise(scale):
        n = int(np.ceil(scale*2))+10
        return map_coordinates(rng.normal(size=(n,n,n)),p.T*scale+n/2,order=3)
    relief = noise([3.1,2.95,2.5,3.8][index])+.38*noise(8)+.15*noise(17)
    ridge = noise(7)+.25*noise(16)
    detail = noise(21)
    # Vary the widths, bends and ends of the peninsula and its shipping lane.
    # Their centre lines remain separated even through the narrowest bend.
    bend = (52*np.sin(6.1*t+index)+31*np.cos(11*t-index)+15*np.sin(24*t+index))*smooth(np.minimum(t,2*np.pi/3-t)*6)
    lane = 64+12*np.sin(t*10)*np.sin(t*1.5)
    local_scale = 1+(SCALE-1)*smooth((near-50)/100)
    port = local_scale/SCALE
    land = np.hypot(x*R/SCALE-bend,past_end*.65)
    channel = np.hypot(x*R/SCALE-bend-lane*port,past_end*.53)
    irregular = np.tanh(ridge*.7+detail*.45)
    def field(level):
        h = relief-level
        h=np.maximum(h,(31+11*irregular-land/port)/23)
        h=np.minimum(h,(channel/port-24+8*irregular)/18)
        return h*(smooth((near-29)/13)) + .56*(1-smooth((near-31)/9))
    lo,hi=-4.,4.
    for _ in range(18):
        m=(lo+hi)/2
        if np.average(field(m)<0,weights=area)<water: lo=m
        else: hi=m
    field_h=field(m)
    height = np.minimum(field_h*2.6,3.8)
    hills = np.maximum(ridge-.32,0)**1.54 * [7,6,11,9][index]
    if index==2:
        # Volcanic calderas with raised rims and sunken interiors.
        for c in rng.choice(p[field_h>1.1],16,replace=False):
            d = R/SCALE*np.linalg.norm(p-c,axis=1)
            hills += 14*np.exp(-((d-31)/8)**2)-7*np.exp(-(d/21)**2)
    if index==3:
        hills += 5*smooth((ridge-.07)*6.)
    hills += np.maximum(-ridge-.95,0)*-2.7 + .32*detail
    hills = np.clip(hills,-3,33)*smooth(field_h/.95)*smooth((land-12)/18)
    height += hills
    height = np.where(field_h>0,np.maximum(.07,height),height)
    height=height*local_scale*smooth((near-25)/11)+1.45*(1-smooth((near-25)/11))
    # Worst gradient at each node, including the four sides of each seam.
    slope = np.zeros(len(p))
    for i in [1,2]:
        g = np.diff(ids,axis=i)
        f = ids[:,:,:-1] if i==2 else ids[:,:-1,:]
        h = f+g
        s = np.abs(np.maximum(height[f],0)-np.maximum(height[h],0))/np.linalg.norm((p[f]-p[h])*R,axis=3)
        np.maximum.at(slope,f,s)
        np.maximum.at(slope,h,s)
    nodes = np.unique(grid)
    domain=np.where(height<0,1,np.where(slope<.76,0,-1))
    good=(domain[a]>=0)&(domain[a]==domain[b])&(domain[a]==domain[mids])
    # Keep routes clear of headlands and steep edges.
    for k in [.25,.75]:
        mid=tree.query(norm(p[a]*(1-k)+p[b]*k))[1]
        good &= domain[mid]==domain[a]
    edges=np.stack((a[good],b[good]),axis=1)
    graph=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(p),len(p)))
    _,components=connected_components(graph,directed=False)
    homepath=cKDTree(p[nodes]).query(homes)[1]
    mainland=components[nodes[homepath[0]]]
    assert mainland==components[nodes[homepath[1]]]
    ocean=np.argmax(np.bincount(components[nodes[domain[nodes]==1]]))
    def nearest(mask):
        ix=nodes[mask[nodes]]
        d,j=cKDTree(p[ix]).query(p)
        return d*R,ix[j]
    ds,sea_node=nearest(components==ocean)
    dl,land_node=nearest(components==mainland)
    assert max(ds[nodes[homepath]])<72
    # Shipyard pairs are a beach position and a guaranteed floating launch.
    d_sea=cKDTree(p[height<0]).query(p)[0]*R
    d_land=cKDTree(p[height>=0]).query(p)[0]*R
    shore=np.flatnonzero((height>=0)&(height<2.4)&(slope<.45)&(d_sea<7)&(ds<15)&(dl<13))
    launch=sea_node[shore]
    ok=(ds[shore]>=7)&(d_land[launch]>4)
    shore,launch=shore[ok],launch[ok]
    assert max(cKDTree(p[shore]).query(homes)[0])*R<85
    flat=(height>.18)&(slope<.38)&(near>61)
    groups=[flat&(d_sea>20),flat&(d_sea>=5)&(d_sea<=20),
            (d_land>21)&(near>61)]
    # Select well-separated candidates on all sides. Small random subsets vary by match.
    candidates=[]
    used=np.empty((0,3))
    for mask,n in zip([groups[1],groups[2],groups[0]],[100,108,284]):
        available=np.flatnonzero(mask)
        order=rng.permutation(available)
        start=len(candidates)
        for k in order:
            if len(used) and np.min(np.sum((used-p[k])**2,axis=1)) < (42.1/R)**2:
                continue
            candidates.append(k)
            used=np.vstack([used,p[k]])
            if len(candidates)-start==n: break
        assert len(candidates)-start==n,(index,len(candidates)-start,n)
    print(index,'ocean',round(np.average(height<0,weights=area)*100,2),'%  docks',len(shore),
          'edges',len(edges),'ores',len(used),'elevation',round(max(height),2),flush=True)
    # Adjacent cube faces share graph vertex IDs. Rendering keeps duplicated seams.
    with (OUT/f'planet{index}.raw').open('wb') as out:
        def emit(arr,kind='f'):
            data=np.asarray(arr,dtype='<'+kind+'4').tobytes()
            out.write(len(data).to_bytes(4,'little'))
            out.write(data)
        emit(p)
        emit(ids,'i')
        emit(np.stack([height,slope,detail],axis=1))
        emit(edges,'i')
        emit(shore,'i')
        emit(launch,'i')
        emit(candidates,'i')
        emit(land_node,'i')
        emit(sea_node,'i')
        # Precompute the vertex normals for seamless lighting.
        pos=p*(R+np.maximum(0,height[:,None]))
        normals=np.zeros_like(p)
        for a1,b1,c1 in [(ids[:,:-1,:-1],ids[:,:-1,1:],ids[:,1:,:-1]),
                          (ids[:,1:,1:],ids[:,1:,:-1],ids[:,:-1,1:])]:
            normal=np.cross(pos[b1]-pos[a1],pos[c1]-pos[a1])
            for corner in (a1,b1,c1): np.add.at(normals,corner,normal)
        emit(norm(normals))

if __name__=='__main__':
    for i,(seed,water) in enumerate([(284,.35),(582,.65),(803,.25),(3452,.45)]):
        make(i,seed,water)
