"""Export meshes with Blender and encode only the animated glTF channels.

The same keys drive Blender's editable reel and the separate GLB clips.
Sparse per-part clips keep fire independent of locomotion and gameplay aim.
"""
import json
import struct
from studio import *
from forge import CLIPS

def chunk(tag,raw):
    raw+= (b' ' if tag==b'JSON' else b'\0') * (-len(raw)%4)
    return struct.pack('<I4s',len(raw),tag)+raw

def attach_clips(path,m,material_limit=4):
    raw=path.read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size])
    buf=bytearray(raw[28+size:])
    assert len(doc['buffers'])==1
    names={n['name']:i for i,n in enumerate(doc['nodes'])}
    assert set(names)==set(m.parts),set(m.parts)-set(names)
    def accessor(values,kind):
        offset=len(buf)
        for v in values: buf.extend(struct.pack('<'+'f'*len(v),*v))
        view=len(doc['bufferViews'])
        doc['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(buf)-offset})
        acc={'bufferView':view,'componentType':5126,'count':len(values),'type':kind}
        if kind=='SCALAR':
            acc.update(min=values[0],max=values[-1])
        doc['accessors'].append(acc)
        return len(doc['accessors'])-1
    clips=[]
    for clip,(_,duration) in CLIPS.items():
        channels,samplers=[],[]
        times={}
        for p in m.parts.values():
            for (action,axis),values in p.anim.items():
                if clip!=action: continue
                keys=tuple(t for t,v in values)
                assert keys[0]==0 and keys[-1]==1 and all(b>a for a,b in zip(keys,keys[1:]))
                if keys not in times:
                    times[keys]=accessor([[t*duration/24] for t in keys],'SCALAR')
                rotation=axis.startswith('r')
                target='rotation' if rotation else 'translation'
                idx='xyz'.index(axis[-1])
                packed=[]
                for _,v in values:
                    if rotation:
                        e=Euler((radians(getattr(p,'rest_angle',0)),0,0))
                        e[idx]+=radians(v)
                        q=e.to_quaternion()
                        vec=[q.x,q.z,-q.y,q.w]
                        if packed and sum(a*b for a,b in zip(packed[-1],vec))<0:
                            vec=[-c for c in vec]
                    else:
                        vec=list(diff(p.pos,p.parent.pos))
                        vec[idx]+=v
                        vec=[vec[0],vec[2],-vec[1]]
                    packed.append(vec)
                channel={'node':names[p.name],'path':target}
                assert all(c['target']!=channel for c in channels)
                channels.append({'sampler':len(samplers),'target':channel})
                samplers.append({'input':times[keys],'output':accessor(packed,'VEC4' if rotation else 'VEC3'),
                                 'interpolation':'LINEAR'})
        if channels: clips.append({'name':clip,'channels':channels,'samplers':samplers})
    doc['animations']=clips
    doc['buffers'][0]['byteLength']=len(buf)
    materials=doc['materials']
    # Team panels and lamps must take their tint solely from their own material.
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            attrs=prim['attributes']
            if materials[prim['material']]['name']=='BS_Alloy':
                assert 'COLOR_0' in attrs, mesh['name']
            else:
                attrs.pop('COLOR_0',None)
    triangles=sum(doc['accessors'][prim['indices']]['count']//3
                  for mesh in doc['meshes'] for prim in mesh['primitives'])
    assert triangles==m.tri() and 0<len(materials)<=material_limit
    payload=chunk(b'JSON',json.dumps(doc,separators=(',',':')).encode())+chunk(b'BIN\0',bytes(buf))
    path.write_bytes(struct.pack('<4sII',b'glTF',2,12+len(payload))+payload)
    print(path.name,triangles,'triangles,',len(materials),'materials,',[clip['name'] for clip in clips])

def export_assets(indices,model,hero=False):
    for index in indices:
        counts=[]
        for lod in range(3):
            init_scene()
            m=model(index,lod)
            coll=collection('Export')
            objects=assemble(m,create_materials(),coll)
            folder=ROOT/'game'/'assets'/'robots'/m.name.lower()
            folder.mkdir(exist_ok=True,parents=True)
            path=folder/f'{m.name.lower()}_lod{lod}.glb'
            bpy.context.view_layer.update()
            result=bpy.ops.export_scene.gltf(filepath=str(path),check_existing=False,
                    export_format='GLB',export_animations=False,export_yup=True,
                    export_vertex_color='MATERIAL',export_cameras=False,export_lights=False,
                    export_materials='EXPORT',export_apply=False)
            assert 'FINISHED' in result
            attach_clips(path,m)
            counts.append(m.tri())
        if hero:
            assert counts[0]>counts[1]>counts[2]>0
            continue
        assert 2000<=counts[0]<=5000 and counts[1]<=counts[0]*.5 and counts[2]<=counts[0]*.25
