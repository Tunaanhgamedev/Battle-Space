// Freestanding wasm32. The caller owns the atlas and the batch buffers.
// Keep Vector3 operations in float and GDScript scalar math in double.
#define API(name) __attribute__((export_name(#name)))
#define MATH(name) __attribute__((import_module("math"), import_name(#name)))
MATH(sin) double sine(double);
MATH(cos) double cosine(double);
MATH(atan2) double angle(double,double);
MATH(asin) double arc(double);

typedef struct { float x, y, z; } Vec;
typedef struct { float x,y; } Field;
typedef struct { const Field *fields; int n; float r; } Atlas;
static Atlas map;
API(init) void init(Field *fields, int n, float radius) {
    map = (Atlas){fields, n, radius};
}
static float dot(Vec a, Vec b) { return a.x*b.x+a.y*b.y+a.z*b.z; }
static float length(Vec v) { return __builtin_sqrtf(dot(v,v)); }
static Vec add(Vec a,Vec b) { return (Vec){a.x+b.x,a.y+b.y,a.z+b.z}; }
static Vec sub(Vec a,Vec b) { return (Vec){a.x-b.x,a.y-b.y,a.z-b.z}; }
static Vec mul(Vec a,float k) { return (Vec){a.x*k,a.y*k,a.z*k}; }
static Vec divide(Vec a,float k) { return (Vec){a.x/k,a.y/k,a.z/k}; }
static Vec cross(Vec a,Vec b) {
    return (Vec){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};
}
static double positive(float x) { return x>0?x:0; }

// Atlas.sample rounds UV coordinates to float before interpolating the triangle.
static int sample(Vec p, int layer, Vec *out) {
    float x=__builtin_fabsf(p.x), y=__builtin_fabsf(p.y), z=__builtin_fabsf(p.z), s,t;
    int face;
    if (z>=x && z>=y) { face=p.z>0?0:1; s=p.x/p.z; t=p.y/z; }
    else if (x>=y) { face=p.x>0?2:3; s=-p.z/p.x; t=p.y/x; }
    else { face=p.y>0?4:5; s=p.x/y; t=-p.z/p.y; }
    int n=map.n, side=n+1;
    double u=(float)((s+1.)*(n/2.)), v=(float)((t+1.)*(n/2.));
    if (!(u>=0 && u<=n && v>=0 && v<=n)) return 0;
    int i=u<n?(int)u:n-1, j=v<n?(int)v:n-1;
    int offset=(face*side+j)*side+i;
    u-=i; v-=j;
    const Field *tile=map.fields+offset;
    Field a=tile[u+v>1?side+1:0], b=tile[1], c=tile[side];
    if (u+v>1) { double old=u; u=1-v; v=1-old; }
    double k=1-u-v;
    float height=a.x*k+b.x*u+c.x*v, slope=a.y*k+b.y*u+c.y*v;
    if ((layer==0 && (height<0 || slope>=.76)) || (layer==1 && height>=0)) return 0;
    *out=(Vec){height,positive(a.x)*k+positive(b.x)*u+positive(c.x)*v,slope};
    return 1;
}

static Vec rotate(Vec p, Vec a, float radians) {
    float c=cosine(radians), s=sine(radians), k=1-c;
    float x=a.x, y=a.y, z=a.z;
    Vec row0={x*x+c*(1-x*x),x*y*k-z*s,x*z*k+y*s};
    Vec row1={x*y*k+z*s,y*y+c*(1-y*y),y*z*k-x*s};
    Vec row2={x*z*k-y*s,y*z*k+x*s,z*z+c*(1-z*z)};
    return (Vec){dot(row0,p),dot(row1,p),dot(row2,p)};
}

// pack_march supplies four vectors per unit. Zero means Body.advance must
// resolve waypoint arrival, a near-degenerate route or a terrain obstruction.
static void march(Vec *rows, int count) {
    for (int i=0;i<count;i++,rows+=4) {
        Vec up=rows[0], forward=rows[1], delta=mul(sub(rows[2],up),map.r);
        rows[0]=(Vec){0};
        float step=rows[3].x, d=length(delta);
        if (step<=.001 || d<step+.01 || d<(rows[3].z>0?2.61:.13)) continue;
        Vec dir=sub(delta,mul(up,dot(up,delta)));
        float norm=length(dir);
        if (norm<.001) continue;
        rows[1]=divide(dir,norm);
        Vec offset=mul(rows[1],step), axis=cross(up,offset);
        float l=length(axis);
        if (!l) continue;
        Vec p=rotate(up,divide(axis,l),length(offset)/map.r);
        p=divide(p,length(p));
        if (!sample(p,(int)rows[3].y,&rows[2])) continue;
        rows[0]=p;
        float cap=__builtin_fabsf(rows[3].z);
        rows[3]=(Vec){length(sub(p,up)),0,0};
        // Only rotate when the turn limit decides the exact angle. Inside
        // the limit Godot's signed_angle_to retains its own float rounding.
        Vec normal=cross(forward,rows[1]);
        if (angle(length(normal),dot(forward,rows[1]))>cap+.00001) {
            Vec facing=rotate(forward,up,dot(normal,up)<0?-cap:cap);
            Vec side=sub(facing,mul(p,dot(facing,p)));
            if (dot(side,side)>=.0000001) {
                rows[1]=divide(side,length(side));
                rows[3].y=1;
            }
        }
    }
}

// One record per platform: two selector bits per bank, then the clock
// and the absolute reload deadlines. The third component gives the earliest
// time an excluded bank could join the mask. Godot rechecks included banks.
API(step) int step(Vec *paths, int count, const double *clocks, int size,
                   double dt, Vec *plans, int platforms) {
    int at=0, active=0, banks=0;
    for (int i=0;i<platforms;i++) {
        if (at+2>size) return 0;
        // A vacant slot stores the negative bank count. Keep the record
        // offsets stable until a new unit reuses it.
        if (clocks[at]<0) {
            int vacant=-(int)clocks[at];
            if (vacant<1 || vacant>16) return 0;
            at+=2+vacant;
            plans[i]=(Vec){0};
            continue;
        }
        active++;
        unsigned selectors=(unsigned)clocks[at++];
        double threshold=(clocks[at++]+dt)+.00001;
        double next=__builtin_inf();
        unsigned ground=0, air=0;
        for (unsigned bit=1;selectors;selectors>>=2,bit<<=1) {
            if (at>=size) return 0;
            banks++;
            double due=clocks[at++];
            if (due>threshold) {
                if (due<next) next=due;
                continue;
            }
            if (selectors&1) ground|=bit;
            if (selectors&2) air|=bit;
        }
        // Never round a deadline up when returning float32 to Godot.
        float until=(float)next;
        if (until>next) until=(float)(next-next*0.00000012);
        plans[i]=(Vec){ground,air,until};
    }
    if (at!=size) return 0;
    march(paths,count);
    // Reserve zero for invalid input. Two 16-bit counters cover both armies.
    return ((unsigned)banks<<16) | (active+1);
}

typedef struct {
    Vec pos;
    float radius,layer,team,id,mobile,kind,ground,air,focus,vision,filter;
    Vec shift;
    float lock[3];
} Row;
_Static_assert(sizeof(Row)==80,"Spatial.STRIDE");
typedef struct { Vec up,flags; } Pose;

// Check auras only after every valid push has been applied.
API(settle) void settle(Pose *poses, Row *rows, int count, double reach, int *sources) {
    int n=0;
    for (int i=0;i<count;i++) {
        Pose *p=poses+i;
        Vec flags=p->flags, shift=rows[i].shift;
        if (flags.y) sources[n++]=i;
        p->flags=(Vec){0,0,-flags.z};
        if (!flags.x || (__builtin_fabsf(shift.x)<.00001f && __builtin_fabsf(shift.y)<.00001f && __builtin_fabsf(shift.z)<.00001f)) continue;
        float l=length(shift);
        if (l>rows[i].radius) shift=mul(divide(shift,l),rows[i].radius);
        Vec up=add(p->up,divide(shift,map.r)), h;
        up=divide(up,length(up));
        if (sample(up,rows[i].layer,&h)) {
            p->up=up;
            p->flags=(Vec){h.y,h.z,flags.z?-3:2};
        }
    }
    double bound=reach/map.r+.000001;
    for (int i=0;i<count;i++) {
        Pose *p=poses+i;
        if (p->flags.z>=0) continue;
        p->flags.z=p->flags.z==-3?2:0;
        for (int k=0;k<n;k++) {
            int j=sources[k];
            if (i==j || rows[i].team!=rows[j].team) continue;
            Vec a=p->up, b=poses[j].up, delta=sub(a,b);
            if (dot(delta,delta)>bound*bound) continue;
            if ((double)(float)angle(length(cross(a,b)),dot(a,b))*map.r<=reach) {
                p->flags.z+=1;
                break;
            }
        }
    }
}

// Return offsets and candidates in spawn order. Godot rechecks each hit
// before applying damage. Zero asks the caller to grow the output or fall back.
API(blasts) int blasts(Vec *units, int count, int requests, int *hits, int capacity) {
    int used=requests+1;
    if (used>capacity) return 0;
    Vec *q=units+count;
    for (int i=0;i<requests;i++,q+=2) {
        hits[i]=used;
        if (!(q[1].x>0)) continue;
        double limit=q[1].x+.0001;
        for (int j=0;j<count;j++) {
            Vec d=sub(units[j],q[0]);
            if ((double)dot(d,d)*map.r*map.r<limit*limit) {
                if (used==capacity) return 0;
                hits[used++]=j;
            }
        }
    }
    hits[requests]=used;
    return used;
}

// Flight records are also the rollback snapshot in State._web_shots. Keep the
// timer and damage in double. A body row contains up, ID, centre radius and
// team + 2 for aircraft. IDs increase in spawn order, even after removals.
typedef struct {
    double target, source, flags, damage, left, blast, launched;
    double origin[3], point[3];
} Shot;
typedef struct { Vec up; float id, height, group; } Unit;
typedef struct { Vec center; float team, active, unused; } Dome;
_Static_assert(sizeof(Shot)==13*8 && sizeof(Unit)==24 && sizeof(Dome)==24,"flight ABI");

static int lookup(const Unit *units, int n, double id) {
    int lo=0, hi=n;
    while (lo<hi) {
        int mid=(lo+hi)/2;
        if (units[mid].id<id) lo=mid+1;
        else hi=mid;
    }
    return lo<n && units[lo].id==id ? lo : -1;
}

// Match Installation.intercept, including the first crossing that arms a
// ready shield. Subsequent shots in this tick see WARN, not READY.
static int intercepted(Shot *shot, Vec target, double dt, Dome *domes,
                       int count, double radius, double *events) {
    Vec from={shot->point[0],shot->point[1],shot->point[2]};
    double t=dt/(shot->left>.00001?shot->left:.00001);
    Vec dest=add(from,mul(sub(target,from),t<1?t:1)),delta=sub(dest,from);
    double a=dot(delta,delta);
    if (a<.000001) a=.000001;
    int team=((int)shot->flags>>2)&1;
    int tracked=0;
    for (int i=0;i<count;i++) {
        Dome dome=domes[i];
        if (dome.team==team) continue;
        tracked=1;
        double *event=events+i*4;
        if (dome.active<0 || event[0]==1) continue;
        double r=radius+(dome.active?0:6);
        Vec offset=sub(from,dome.center);
        double q=dot(offset,delta), c=dot(offset,offset)-r*r, disc=q*q-a*c;
        if (disc<0 || (c>0 && (q>=0 || -q-__builtin_sqrt(disc)>a))) continue;
        if (!dome.active) {
            event[0]=1;
            continue;
        }
        Vec normal=add(offset,mul(delta,positive((-q-__builtin_sqrt(disc))/a)));
        float l=length(normal);
        Vec contact=l?add(dome.center,mul(divide(normal,l),r)):dome.center;
        event[0]=2; event[1]=contact.x; event[2]=contact.y; event[3]=contact.z;
        return 1;
    }
    if (tracked) {
        shot->point[0]=dest.x; shot->point[1]=dest.y; shot->point[2]=dest.z;
    }
    return 0;
}

// Output: counts, shield events, live shots, arrivals, arrival offsets, then
// (unit index, unarmoured damage) pairs. No state is committed on overflow.
API(flights) int flights(Shot *shots, int n, Unit *units, int count, int shields,
                         double dt, double shield_radius, double splash_sq,
                         double *out, int capacity) {
    int header=3+4*shields;
    if (capacity<header+14*n+1) return 0;
    for (int i=0;i<shields;i++) out[3+i*4]=0;
    Dome *domes=(Dome *)(units+count);
    Shot *live=(Shot *)(out+header);
    int kept=0, arrived=0, blocked=0;
    for (int i=0;i<n;i++) {
        Shot *s=shots+i;
        if (shields && ((int)s->flags&3)==1) {
            int j=lookup(units,count,s->target);
            if (j>=0 && intercepted(s,mul(units[j].up,units[j].height),dt,
                                    domes,shields,shield_radius,out+3)) {
                blocked++;
                continue;
            }
        }
        s->left-=dt;
        if (s->left>0) live[kept++]=*s;
        else shots[arrived++]=*s;
    }
    out[0]=kept; out[1]=arrived; out[2]=blocked;
    int table=header+13*(kept+arrived), used=table+arrived+1;
    for (int i=0;i<arrived;i++) {
        Shot s=shots[i];
        live[kept+i]=s;
        out[table+i]=used;
        int mortar=(int)s.flags&32;
        if (!mortar && s.blast<=0) continue;
        int target=lookup(units,count,s.target);
        if (target<0) continue;
        Unit victim=units[target];
        for (int j=0;j<count;j++) {
            Unit other=units[j];
            if (j==target || (((int)other.group^(int)victim.group)&1)) continue;
            Vec d=sub(other.up,victim.up);
            double d2=dot(d,d), damage;
            if (mortar) {
                if (other.group>=2 || d2>=splash_sq) continue;
                damage=s.damage*.45;
            } else {
                d2=d2*map.r*map.r;
                if (d2>=s.blast*s.blast) continue;
                damage=s.damage*.65*(1.-__builtin_sqrt(d2)/s.blast);
            }
            if (used+2>capacity) return 0;
            out[used++]=j;
            out[used++]=damage;
        }
    }
    out[table+arrived]=used;
    return used;
}

// Stable radix sort by 24 m cell, then insertion order. An axis fits in a
// signed byte for this 1000 m sphere. The order affects accumulated pushes.
typedef struct { int key,id; } Entry;
static int cell(float x) { return (int)__builtin_floorf(x/24.f); }
static int key(Vec p) {
    return ((cell(p.x)+128)*256+cell(p.y)+128)*256+cell(p.z)+128;
}
static void sort_cells(Entry *from, Entry *to, int n, int bits) {
    int counts[256];
    for (int i=0;i<256;i++) counts[i]=0;
    for (int i=0;i<n;i++) counts[(from[i].key>>bits)&255]++;
    int sum=0;
    for (int i=0;i<256;i++) {
        int v=counts[i];
        counts[i]=sum;
        sum+=v;
    }
    for (int i=0;i<n;i++) to[counts[(from[i].key>>bits)&255]++]=from[i];
}

static void pair(Row *a, Row *b, double best[3]) {
    int push=b>a && a->kind!=3 && a->layer==b->layer && (a->mobile || b->mobile);
    if (!push && a->team==b->team) return;
    Vec delta=sub(a->pos,b->pos);
    double d2=dot(delta,delta);
    if (push) {
        double limit=((double)a->radius+b->radius)*.91;
        if (d2<limit*limit) {
            double d=__builtin_sqrt(d2);
            float scale=(limit-d)*(a->mobile==b->mobile?.5:1)/(d<.0001?1:d);
            if (d<.0001) delta=__builtin_fabsf(a->pos.x)<map.r*.85?(Vec){1,0,0}:(Vec){0,0,1};
            Vec force=mul(delta,scale);
            if (a->mobile && (!b->mobile || a->mobile<=b->mobile)) a->shift=add(a->shift,force);
            if (b->mobile && (!a->mobile || b->mobile<=a->mobile)) b->shift=sub(b->shift,force);
        }
    }
    if (a->team==b->team || (a->filter==-2 && b->kind==2)) return;
    if (a->filter>=0 && (a->filter!=b->layer || (a->filter==1 && !b->mobile))) return;
    double reach=b->layer==2?a->air:(a->ground>a->vision?a->ground:a->vision);
    if (!reach || d2>reach*reach) return;
    double diameter=2.*map.r, distance=diameter*arc(__builtin_sqrt(d2)/diameter);
    if (distance>reach) return;
    int slot=b->layer==2?1:(distance<=a->ground?0:2);
    double score=b->id==a->focus?-1:distance+(b->kind==1?35:0);
    if (score<best[slot] || (score==best[slot] && b->id<a->lock[slot])) {
        best[slot]=score;
        a->lock[slot]=b->id;
    }
}

API(scan) void scan(Row *rows, int count, Entry *scratch) {
    Entry *sorted=scratch+count;
    int n=0;
    for (int i=0;i<count;i++) {
        Row *a=rows+i;
        a->shift=(Vec){0};
        a->lock[0]=a->lock[1]=a->lock[2]=-1;
        if (a->kind!=3) scratch[n++]=(Entry){key(a->pos),i};
    }
    sort_cells(scratch,sorted,n,0);
    sort_cells(sorted,scratch,n,8);
    sort_cells(scratch,sorted,n,16);
    int bins=0;
    for (int i=0;i<n;i++)
        if (!i || sorted[i].key!=sorted[i-1].key)
            scratch[bins++]=(Entry){sorted[i].key,i};
    for (int i=0;i<count;i++) {
        Row *a=rows+i;
        float s=10;
        if (a->ground>s) s=a->ground;
        if (a->air>s) s=a->air;
        if (a->vision>s) s=a->vision;
        Vec pos=a->pos;
        int lo=cell(pos.x-s)+128, hi=cell(pos.x+s)+128;
        int y0=cell(pos.y-s)+128, y1=cell(pos.y+s)+128;
        int z0=cell(pos.z-s)+128, z1=cell(pos.z+s)+128;
        double best[3]={1e30,1e30,1e30};
        for (int k=0;k<bins;k++) {
            int v=scratch[k].key, x=v>>16, y=(v>>8)&255, z=v&255;
            if (x>hi) break;
            if (x<lo || y<y0 || y>y1 || z<z0 || z>z1) continue;
            int end=k+1<bins?scratch[k+1].id:n;
            for (int j=scratch[k].id;j<end;j++) pair(a,rows+sorted[j].id,best);
        }
        if (a->vision>0 && a->lock[0]>=0) a->lock[2]=a->lock[0];
    }
}
