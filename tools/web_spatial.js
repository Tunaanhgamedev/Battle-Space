// Same 20-float snapshot and cell traversal as game/battle/spatial.gd.
// Godot Web can transfer the result in one typed-array copy.
window.BattleGrid = {
    scan(encoded, radius) {
        const bytes = battleBytes(encoded);
        const a = new Float32Array(bytes.buffer);
        const f = Math.fround;
        const cell = x => Math.floor(f(x / 24));
        const grid = new Map();
        const columns = new Map();
        for (let i = 0; i < a.length; i += 20) {
            a[i+14] = a[i+15] = a[i+16] = 0;
            a[i+17] = a[i+18] = a[i+19] = -1;
            if (a[i+8] === 3) continue;
            const x = cell(a[i]), y = cell(a[i+1]), z = cell(a[i+2]);
            const key = (x * 256 + y) * 256 + z;
            let bin = grid.get(key);
            if (!bin) {
                bin = {y, z, ids: []};
                grid.set(key, bin);
                if (!columns.has(x)) columns.set(x, []);
                columns.get(x).push(bin);
            }
            bin.ids.push(i);
        }
        for (const col of columns.values()) col.sort((a,b) => a.y-b.y || a.z-b.z);
        const diameter = 2 * radius;
        for (let i = 0; i < a.length; i += 20) {
            const ground = a[i+9], air = a[i+10], vision = a[i+12], filter = a[i+13];
            const span = Math.max(10,ground,air,vision);
            const px = a[i], py = a[i+1], pz = a[i+2];
            const x1 = cell(f(px+span)), y0 = cell(f(py-span)), y1 = cell(f(py+span));
            const z0 = cell(f(pz-span)), z1 = cell(f(pz+span));
            const best = [Infinity,Infinity,Infinity];
            for (let x = cell(f(px-span)); x <= x1; ++x) {
                const col = columns.get(x);
                if (!col) continue;
                for (const bin of col) {
                    if (bin.y<y0 || bin.y>y1 || bin.z<z0 || bin.z>z1) continue;
                    for (const j of bin.ids) {
                        const layer = a[j+4], mobile = a[i+7], other = a[j+7];
                        const push = j>i && a[i+8]!==3 && a[i+4]===layer && (mobile || other);
                        const enemy = a[i+5]!==a[j+5];
                        if (!push && !enemy) continue;
                        const dx=f(px-a[j]), dy=f(py-a[j+1]), dz=f(pz-a[j+2]);
                        const d2=f(f(f(dx*dx)+f(dy*dy))+f(dz*dz));
                        if (push) {
                            const limit = (a[i+3]+a[j+3])*.91;
                            if (d2 < limit*limit) {
                                const d = Math.sqrt(d2);
                                const scale = f((limit-d)*(mobile===other ? .5 : 1)/(d<.0001 ? 1 : d));
                                const axis = Math.abs(px)<radius*.85 ? 0 : 2;
                                for (let k = 0; k < 3; ++k) {
                                    const v = d<.0001 ? Number(k===axis) : f(a[i+k]-a[j+k]);
                                    const force = f(v*scale);
                                    if (mobile && (!other || mobile<=other)) a[i+14+k] += force;
                                    if (other && (!mobile || other<=mobile)) a[j+14+k] -= force;
                                }
                            }
                        }
                        if (!enemy || (filter===-2 && a[j+8]===2)) continue;
                        if (filter>=0 && (filter!==layer || (filter===1 && !other))) continue;
                        const reach = layer===2 ? air : Math.max(vision,ground);
                        if (!reach || d2>reach*reach) continue;
                        const distance = diameter*Math.asin(Math.sqrt(d2)/diameter);
                        if (distance>reach) continue;
                        const id = a[j+6];
                        const score = id===a[i+11] ? -1 : distance+(a[j+8]===1 ? 35 : 0);
                        const slot = layer===2 ? 1 : distance<=ground ? 0 : 2;
                        if (score<best[slot] || (score===best[slot] && id<a[i+17+slot])) {
                            best[slot] = score;
                            a[i+17+slot] = id;
                        }
                    }
                }
            }
            if (vision>0 && a[i+17]>=0) a[i+19]=a[i+17];
        }
        return bytes;
    }
};

// One immutable atlas per match. Keep float32 boundaries in sync with Godot's
// Vector3 operations. Scalar interpolation in Atlas.sample uses doubles.
function battleBytes(encoded) {
    if (Uint8Array.fromBase64) return Uint8Array.fromBase64(encoded);
    const raw = atob(encoded);
    const bytes = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; ++i) bytes[i] = raw.charCodeAt(i);
    return bytes;
}

window.BattleGrid.createMotion = function(cellCount, fieldCount, n, radius) {
    if (typeof battleWasmBlob === "string" && radius === 1000 &&
        new URLSearchParams(window.location?.search).get("motion") !== "js") {
        try {
            return wasmMotion(cellCount, fieldCount, n, radius);
        } catch (error) {
            console.warn("Falling back to JS motion", error);
        }
    }
    window.BattleGrid.backend = "js";
    const cells = new Int32Array(cellCount);
    const fields = new Float32Array(3*fieldCount);
    // Bound the temporary base64 strings on both sides of the Web bridge.
    function upload(isField, offset, encoded) {
        const dest = new Uint8Array(isField ? fields.buffer : cells.buffer);
        const part = battleBytes(encoded);
        dest.set(part, offset);
        return part.length;
    }
    const side = n + 1, f = Math.fround;
    if (cells.length !== 6*side*side || !fields.length) return null;

    function sample(x,y,z,layer,out,i) {
        const ax=Math.abs(x), ay=Math.abs(y), az=Math.abs(z);
        let face,s,t;
        if (az>=ax && az>=ay) { face=z>0?0:1; s=x/z; t=y/az; }
        else if (ax>=ay) { face=x>0?2:3; s=-z/x; t=y/ax; }
        else { face=y>0?4:5; s=x/ay; t=-z/y; }
        let u=f((f(s)+1)*(n/2)), v=f((f(t)+1)*(n/2));
        const col=Math.min(Math.floor(u),n-1), row=Math.min(Math.floor(v),n-1);
        const at=(face*side+row)*side+col;
        u-=col; v-=row;
        const a=3*cells[at+(u+v>1 ? side+1 : 0)], b=3*cells[at+1], c=3*cells[at+side];
        if (u+v>1) { const old=u; u=1-v; v=1-old; }
        const k=1-u-v;
        const h=f(fields[a]*k+fields[b]*u+fields[c]*v);
        const slope=f(fields[a+1]*k+fields[b+1]*u+fields[c+1]*v);
        if (layer===0 && (h<0 || slope>=.76) || layer===1 && h>=0) return false;
        out[i]=h;
        out[i+1]=Math.max(0,fields[a])*k+Math.max(0,fields[b])*u+Math.max(0,fields[c])*v;
        out[i+2]=slope;
        return true;
    }
    function dot(x,y,z,a,b,c) {
        return f(f(f(x*a)+f(y*b))+f(z*c));
    }
    function length(x,y,z) {
        return f(Math.sqrt(dot(x,y,z,x,y,z)));
    }
    function cross(x,y,a,b) {
        return f(f(x*b)-f(y*a));
    }
    // Basis(axis, angle) times up, one row at a time.
    function rotate(x,y,z,a,b,c,cos,sin,row) {
        const aa=f(a*a), k=f(1-cos);
        const d=f(aa+f(cos*f(1-aa))), e=f(f(f(a*b)*k)-f(c*sin)), g=f(f(f(a*c)*k)+f(b*sin));
        if (row===1) return dot(z,x,y,g,d,e);
        if (row===2) return dot(y,z,x,e,g,d);
        return dot(x,y,z,d,e,g);
    }
    function march(encoded) {
        const bytes=battleBytes(encoded), a=new Float32Array(bytes.buffer);
        // Same four-vector slots as pack_march. Zero routes special cases
        // back to Body.advance, including waypoint changes and invalid slopes.
        for (let i=0;i<a.length;i+=12) {
            const x=a[i], y=a[i+1], z=a[i+2], step=a[i+9];
            a[i]=a[i+1]=a[i+2]=0;
            let dx=f(f(a[i+6]-x)*radius), dy=f(f(a[i+7]-y)*radius), dz=f(f(a[i+8]-z)*radius);
            if (!(step>.001) || length(dx,dy,dz)<Math.max(step+.01,a[i+11]>0?2.61:.13)) continue;
            const proj=dot(x,y,z,dx,dy,dz);
            dx=f(dx-f(proj*x)); dy=f(dy-f(proj*y)); dz=f(dz-f(proj*z));
            const norm=length(dx,dy,dz);
            if (norm<.001) continue;
            a[i+3]=f(dx/norm); a[i+4]=f(dy/norm); a[i+5]=f(dz/norm);
            dx=f(a[i+3]*step); dy=f(a[i+4]*step); dz=f(a[i+5]*step);
            let u=cross(y,z,dy,dz), v=cross(z,x,dz,dx), w=cross(x,y,dx,dy);
            const l=length(u,v,w);
            if (!l) continue;
            u=f(u/l); v=f(v/l); w=f(w/l);
            const angle=f(length(dx,dy,dz)/radius), cos=f(Math.cos(angle)), sin=f(Math.sin(angle));
            const px=rotate(x,y,z,u,v,w,cos,sin);
            const py=rotate(y,z,x,v,w,u,cos,sin,1);
            const pz=rotate(z,x,y,w,u,v,cos,sin,2);
            const size=length(px,py,pz);
            const nx=f(px/size), ny=f(py/size), nz=f(pz/size);
            if (!sample(nx,ny,nz,a[i+10],a,i+6)) continue;
            a[i]=nx; a[i+1]=ny; a[i+2]=nz;
        }
        return bytes;
    }
    // Resolve separation before checking auras. IDs and weapon locks remain
    // those of the original pre-push scan, just as in State._spatial_tick.
    function settle(encoded,scanBytes,reach) {
        const bytes=battleBytes(encoded), poses=new Float32Array(bytes.buffer);
        const rows=new Float32Array(scanBytes.buffer), sources=[[],[]];
        if (poses.length*20!==rows.length*6) return null;
        for (let i=0,j=0;i<poses.length;i+=6,j+=20) {
            let dx=rows[j+14],dy=rows[j+15],dz=rows[j+16];
            const free=poses[i+3], r=rows[j+3];
            if (poses[i+4]) sources[rows[j+5]].push(i);
            poses[i+3]=poses[i+4]=0;
            poses[i+5]=-poses[i+5];
            if (!free || Math.max(Math.abs(dx),Math.abs(dy),Math.abs(dz))<f(.00001)) continue;
            const l=length(dx,dy,dz);
            if (l>r) {
                dx=f(f(dx/l)*r); dy=f(f(dy/l)*r); dz=f(f(dz/l)*r);
            }
            const x=f(poses[i]+f(dx/radius)), y=f(poses[i+1]+f(dy/radius)), z=f(poses[i+2]+f(dz/radius));
            const size=length(x,y,z), nx=f(x/size), ny=f(y/size), nz=f(z/size);
            const receiver=poses[i+5];
            if (!sample(nx,ny,nz,rows[j+4],poses,i+3)) continue;
            poses[i]=nx; poses[i+1]=ny; poses[i+2]=nz;
            poses[i+3]=poses[i+4]; poses[i+4]=poses[i+5];
            poses[i+5]=receiver ? -3 : 2;
        }
        for (let i=0,j=0;i<poses.length;i+=6,j+=20) {
            if (poses[i+5]>=0) continue;
            poses[i+5]=poses[i+5]===-3?2:0;
            const x=poses[i], y=poses[i+1], z=poses[i+2];
            for (const k of sources[rows[j+5]]) {
                if (i===k) continue;
                const a=poses[k],b=poses[k+1],c=poses[k+2];
                if (Math.abs(x-a)>reach/radius+.000001 || Math.abs(y-b)>reach/radius+.000001 || Math.abs(z-c)>reach/radius+.000001) continue;
                const sine=length(cross(y,z,b,c),cross(z,x,c,a),cross(x,y,a,b));
                if (f(Math.atan2(sine,dot(x,y,z,a,b,c)))*radius<=reach) {
                    poses[i+5]++;
                    break;
                }
            }
        }
        return bytes;
    }
    // Return offsets followed by body indices in spawn order. The simulation
    // rechecks health, team, visibility and exact falloff at impact time.
    function blasts(encoded,count) {
        const p=new Float32Array(battleBytes(encoded).buffer);
        const requests=(p.length-count*3)/6;
        const hits=new Array(requests+1);
        for (let i=0,k=count*3;i<requests;i++,k+=6) {
            hits[i]=hits.length;
            if (!(p[k+3]>0)) continue;
            const limit=(p[k+3]+.0001)**2;
            for (let j=0;j<count*3;j+=3) {
                const dx=f(p[j]-p[k]),dy=f(p[j+1]-p[k+1]),dz=f(p[j+2]-p[k+2]);
                if (dot(dx,dy,dz,dx,dy,dz)*radius*radius<limit) hits.push(j/3);
            }
        }
        hits[requests]=hits.length;
        return new Uint8Array(Int32Array.from(hits).buffer);
    }
    return {upload,march,settle,blasts,scan:window.BattleGrid.scan};
};

// One instance per match. Godot consumes each borrowed view immediately.
// Only the scan must survive a second call, until settle reads its shifts.
let battleModule;
function wasmMotion(cellCount, fieldCount, n, radius) {
    if (cellCount !== 6*(n+1)**2 || !fieldCount) throw Error("Invalid atlas");
    battleModule ??= new WebAssembly.Module(battleBytes(battleWasmBlob));
    const api = new WebAssembly.Instance(battleModule, {math: Math}).exports;
    const fields = api.__heap_base.value;
    const base = fields + 8*cellCount;
    const stats = {scan:0, march:0, blasts:0, settle:0, flights:0, shots:0, blocked:0,
                   steps:0, platforms:0, banks:0, growths:0, bytes:0};
    let bytes;
    function reserve(end) {
        const missing = end - api.memory.buffer.byteLength;
        if (missing > 0) {
            api.memory.grow(Math.ceil(missing/65536));
            stats.growths++;
        }
        if (!bytes || !bytes.byteLength) {
            bytes = new Uint8Array(api.memory.buffer);
            stats.bytes = bytes.byteLength;
        }
    }
    // Per unit: 80-byte scan plus 24-byte pose and one radar source index.
    reserve(base + 108*2048);
    api.init(fields,n,radius);
    // Build the sampling grid once, in cell order. Several face edges may
    // reference one source vertex. Link them in the future height slots
    // until the second upload fills in their exact float bits.
    let heads = new Uint32Array(fieldCount), uploaded = 0;
    function size(text) {
        return text.length/4*3 - (text.endsWith("==") ? 2 : text.endsWith("=") ? 1 : 0);
    }
    function decode(text, offset, length) {
        const view = bytes.subarray(offset,offset+length);
        if (view.setFromBase64) {
            const {read,written} = view.setFromBase64(text);
            if (written !== length || read !== text.length) throw Error("Incomplete batch");
        } else {
            view.set(battleBytes(text));
        }
        return view;
    }
    function upload(isField, offset, text) {
        const length = size(text), stride = isField ? 12 : 4;
        const limit = stride * (isField ? fieldCount : cellCount);
        if (!heads || offset<0 || offset+length>limit || offset%stride || length%stride ||
            offset+(isField ? 4*cellCount : 0)!==uploaded) return 0;
        reserve(base+length);
        decode(text,base,length);
        const src=new Uint32Array(bytes.buffer,base,length/4);
        const dst=new Uint32Array(bytes.buffer,fields,2*cellCount);
        if (!isField) {
            for (let i=0,j=offset/4;i<src.length;i++,j++) {
                const vertex=src[i];
                if (vertex>=fieldCount) return 0;
                dst[2*j]=heads[vertex];
                heads[vertex]=j+1;
            }
        } else {
            for (let i=0,v=offset/12;i<src.length;i+=3,v++) {
                for (let link=heads[v];link;) {
                    const j=2*(link-1);
                    link=dst[j];
                    dst[j]=src[i];
                    dst[j+1]=src[i+1];
                }
            }
            if (offset+length===limit) heads=null;
        }
        uploaded+=length;
        return length;
    }
    function scan(text) {
        const length = size(text), count = length/80;
        if (!Number.isInteger(count)) return null;
        reserve(base + 108*count);
        const result = decode(text,base,length);
        api.scan(base,count,base+length);
        stats.scan++;
        return result;
    }
    function settle(text,rows,reach) {
        const length = size(text), count = length/24;
        if (!Number.isInteger(count) || rows.byteLength !== count*80) return null;
        const start = base+rows.byteLength;
        const result = decode(text,start,length);
        api.settle(start,base,count,reach,start+length);
        stats.settle++;
        return result;
    }
    function step(text, timers, dt, count) {
        const length=size(text), clockBytes=size(timers), clocks=base+length;
        if (length%48 || clockBytes%8 || count<0 || count*24>clockBytes) return null;
        const out=clocks+clockBytes;
        reserve(out+count*12);
        if (length) decode(text,base,length);
        if (clockBytes) decode(timers,clocks,clockBytes);
        const checked=api.step(base,length/48,clocks,clockBytes/8,dt,out,count);
        if (!checked) return null;
        // One borrowed view, four vectors per route then one per platform.
        if (count) bytes.copyWithin(clocks,out,out+count*12);
        if (length) stats.march++;
        stats.steps++;
        stats.platforms+=(checked&65535)-1;
        stats.banks+=checked>>>16;
        return bytes.subarray(base,clocks+count*12);
    }
    function blasts(text,count) {
        const length = size(text), requests = (length-12*count)/24;
        if (!Number.isInteger(requests) || requests<0) return null;
        const start = base+length;
        reserve(start + 4*(requests+1));
        decode(text,base,length);
        // Very dense overlapping explosions use the existing GDScript fallback
        // rather than retaining a quadratic allocation for the rest of the match.
        const used = api.blasts(base,count,requests,start,(bytes.length-start)/4);
        if (!used) return null;
        stats.blasts++;
        return bytes.subarray(start,start+4*used);
    }
    // Keep survivors here while the shared Wasm arena is used for movement.
    // Only newly fired shots cross the bridge on input, only impacts on output.
    let survivors = new Uint8Array(0), liveBytes = 0;
    function drain() {
        const pending = survivors.subarray(0,liveBytes);
        liveBytes = 0;
        return pending;
    }
    function flights(text, snapshot, count, dt, shieldRadius, splashSq) {
        const added=size(text), length=liveBytes+added, n=length/104, poses=size(snapshot);
        const shields=poses/24-count, start=base+length+poses;
        if (!Number.isInteger(n) || !Number.isInteger(shields) || shields<0) return null;
        reserve(start + 8*(4+4*shields+14*n+1024));
        bytes.set(survivors.subarray(0,liveBytes),base);
        if (added) decode(text,base+liveBytes,added);
        decode(snapshot,base+length,poses);
        const used=api.flights(base,n,base+length,count,shields,dt,shieldRadius,
                               splashSq,start,(bytes.length-start)/8);
        if (!used) return null;
        const result=new Float64Array(bytes.buffer,start,used);
        const [live,arrived,blocked]=result;
        const header=3+4*shields, skip=live*13;
        liveBytes=skip*8;
        if (survivors.length<liveBytes) survivors=new Uint8Array(Math.ceil(liveBytes/16384)*16384);
        const liveStart=start+header*8;
        survivors.set(bytes.subarray(liveStart,liveStart+liveBytes));
        // Slide the small header up to the arrivals and rebase the damage offsets.
        result.copyWithin(skip,0,header);
        const table=header+skip+arrived*13;
        for (let i=0;i<=arrived;i++) result[table+i]-=skip;
        stats.flights++;
        stats.shots+=arrived;
        stats.blocked+=blocked;
        return bytes.subarray(start+liveBytes,start+used*8);
    }
    window.BattleGrid.backend = "wasm";
    window.BattleGrid.stats = stats;
    return {upload,scan,settle,step,blasts,flights,drain};
}
