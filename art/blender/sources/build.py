"""Run with Blender --background --factory-startup --python-exit-code 1 --python build.py -- [options]."""
from pathlib import Path
import sys
import argparse
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from forge import Model
from walkers import vanguard,earthbreaker

from flight import skyguard,gemini,falcon
UNITS=[vanguard,skyguard,earthbreaker,gemini,falcon]
def model(index,lod):
    fn=UNITS[index-1]
    name=fn.__name__.capitalize()
    return fn(Model(name,index,lod))

def portraits(indices,size,samples):
    sc=init_scene()
    rig=collection('Studio')
    cam=camera(sc,rig)
    lights(rig)
    mats=create_materials()
    for index in indices:
        m=model(index,0)
        coll=collection(m.name)
        objects=assemble(m,mats,coll)
        portrait(sc,cam,objects,m.name.lower(),size,samples)
        coll.hide_render=True

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--units',default='12345')
    parser.add_argument('--size',type=int,default=512)
    parser.add_argument('--samples',type=int,default=3)
    parser.add_argument('--mode',default='portraits')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    indices=[int(i) for i in args.units]
    if args.mode=='portraits': portraits(indices,args.size,args.samples)
    elif args.mode=='export':
        from export import export_assets
        export_assets(indices,model)
    elif args.mode in ('deck','save','lineup'):
        from hangar import gallery
        gallery(model,args.mode=='deck',args.size,args.samples,args.mode=='lineup')
    else:
        parser.error('Choose portraits, export, deck, save or lineup.')
