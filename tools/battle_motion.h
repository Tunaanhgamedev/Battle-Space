// Pure functions for Godot 4.8 (single precision). All packed-array views
// expire at the end of the call. No scene objects or terrain pointers retained.
namespace motion {
using Type = GDExtensionVariantType;
constexpr Type V3=GDEXTENSION_VARIANT_TYPE_VECTOR3;
constexpr Type POINTS=GDEXTENSION_VARIANT_TYPE_PACKED_VECTOR3_ARRAY;
constexpr Type CELLS=GDEXTENSION_VARIANT_TYPE_PACKED_INT32_ARRAY;
constexpr Type NUMBER=GDEXTENSION_VARIANT_TYPE_FLOAT;
constexpr double R=1000.;
constexpr int RES=288,SIDE=RES+1;
struct V { float x,y,z; };
static_assert(sizeof(V)==12);

static GDExtensionInterfaceVariantGetType type;
static GDExtensionInterfaceVariantDestroy free_variant;
static GDExtensionInterfacePackedInt32ArrayOperatorIndexConst cell_view;
static GDExtensionInterfacePackedVector3ArrayOperatorIndexConst field_view;
static GDExtensionInterfacePackedVector3ArrayOperatorIndex edit_points;
static GDExtensionInterfacePackedFloat32ArrayOperatorIndexConst row_view;
static GDExtensionTypeFromVariantConstructorFunc from_variant[GDEXTENSION_VARIANT_TYPE_VARIANT_MAX];
static GDExtensionVariantFromTypeConstructorFunc to_variant[GDEXTENSION_VARIANT_TYPE_VARIANT_MAX];
static GDExtensionPtrDestructor destruct[GDEXTENSION_VARIANT_TYPE_VARIANT_MAX];
static GDExtensionPtrBuiltInMethod sizes[GDEXTENSION_VARIANT_TYPE_VARIANT_MAX];
static GDExtensionPtrBuiltInMethod normalize,slide,cross,rotate,signed_angle,length,angle,limit;

struct Buffer {
    alignas(8) unsigned char storage[16];
    Type kind;
    int64_t count=0;
    explicit Buffer(GDExtensionConstVariantPtr arg):kind(type(arg)){
        from_variant[kind](storage,const_cast<void*>(arg));
        sizes[kind](storage,nullptr,&count,0);
    }
    ~Buffer(){destruct[kind](storage);}
    Buffer(const Buffer&)=delete;
};
template<class T,class... Args>
T call(GDExtensionPtrBuiltInMethod fn,V v,const Args&... args){
    T out{};
    const void* argv[]={&args...,nullptr};
    fn(&v,argv,&out,sizeof...(args));
    return out;
}
static V tangent(V up,V dir){
    V v=call<V>(slide,dir,up);
    if(v.x*v.x+v.y*v.y+v.z*v.z<1.e-7){
        v=call<V>(slide,fabsf(up.x)<.85f?V{1,0,0}:V{0,0,1},up);
    }
    return call<V>(normalize,v);
}

// Same face selection, triangle and rounding as Atlas.sample. Check all
// indices before dereferencing even if a caller passes a different atlas.
struct Terrain {
    Buffer cells,fields;
    const int32_t *index=nullptr;
    const V *field=nullptr;
    Terrain(const void *a,const void *b):cells(a),fields(b){
        if(cells.count==6*SIDE*SIDE && fields.count>0){
            index=cell_view(cells.storage,0);
            field=static_cast<const V*>(field_view(fields.storage,0));
        }
    }
    bool sample(V p,V &surface) const {
        if(!index || !field)return false;
        float x=fabsf(p.x),y=fabsf(p.y),z=fabsf(p.z),s,t;
        int face;
        if(z>=x && z>=y){face=p.z>0?0:1;s=p.x/p.z;t=p.y/z;}
        else if(x>=y){face=p.x>0?2:3;s=-p.z/p.x;t=p.y/x;}
        else{face=p.y>0?4:5;s=p.x/y;t=-p.z/p.y;}
        const float u0=float((double(s)+1.)*(RES/2)),v0=float((double(t)+1.)*(RES/2));
        if(!(u0>=0 && u0<=RES && v0>=0 && v0<=RES))return false;
        int i=min(int(u0),RES-1),j=min(int(v0),RES-1);
        int offset=(face*SIDE+j)*SIDE+i;
        double u=double(u0)-i,v=double(v0)-j;
        int ia=index[offset+(u+v<=1.?0:SIDE+1)],ib=index[offset+1],ic=index[offset+SIDE];
        if(ia<0||ib<0||ic<0||max(ia,max(ib,ic))>=fields.count)return false;
        if(u+v>1.){double old=u;u=1.-v;v=1.-old;}
        double k=1.-u-v;
        const V a=field[ia],b=field[ib],c=field[ic];
        surface={float(a.x*k+b.x*u+c.x*v),
                 float(max(a.x,0.f)*k+max(b.x,0.f)*u+max(c.x,0.f)*v),
                 float(a.y*k+b.y*u+c.y*v)};
        return true;
    }
};
static bool valid(Type *types,int n,const GDExtensionConstVariantPtr *args,GDExtensionInt argc,GDExtensionCallError* err){
    if(argc!=n){
        err->error=argc<n?GDEXTENSION_CALL_ERROR_TOO_FEW_ARGUMENTS:GDEXTENSION_CALL_ERROR_TOO_MANY_ARGUMENTS;
        err->expected=n;
        return false;
    }
    for(int i=0;i<n;i++)if(type(args[i])!=types[i]){
        err->error=GDEXTENSION_CALL_ERROR_INVALID_ARGUMENT;
        err->argument=i;err->expected=types[i];
        return false;
    }
    err->error=GDEXTENSION_CALL_OK;
    return true;
}
static Type walk_types[]={POINTS,CELLS,POINTS,NUMBER};
static Type push_types[]={POINTS,ARRAY,CELLS,POINTS,NUMBER};
// Each eligible marcher contributes its normal, heading, waypoint and
// (step length, layer, can skip waypoint). Only propose movement here.
// The simulation applies the proposals in its original combat order.
template<bool IndividualTurn>
static void march(void*,void*,const GDExtensionConstVariantPtr *args,GDExtensionInt argc,void* ret,GDExtensionCallError* error){
    if(!valid(walk_types,4,args,argc,error))return;
    Buffer motion(args[0]);
    Terrain map(args[1],args[2]);
    double turn;
    from_variant[NUMBER](&turn,const_cast<void*>(args[3]));
    if(!map.index||!map.field||motion.count<=0||motion.count%4||motion.count>200000||!isfinite(turn)||turn<=0.){
        free_variant(ret);
        API(VariantNewNil,"variant_new_nil")(ret);
        return;
    }
    V *data=static_cast<V*>(edit_points(motion.storage,0));
    for(int64_t i=0;i<motion.count;i+=4){
        const V up=data[i],forward=data[i+1],target=data[i+2],params=data[i+3];
        data[i]={}; // Invalid, near a waypoint or blocked: use normal path handling.
        const double distance=call<double>(angle,up,target)*R;
        if(distance<.12 || (params.z>0 && distance<2.6) || !(params.x>0 && params.x<=R))continue;
        const V d={(target.x-up.x)*1000.f,(target.y-up.y)*1000.f,(target.z-up.z)*1000.f};
        const V dir=tangent(up,d);
        const float step=min(float(distance),params.x);
        const V offset={dir.x*step,dir.y*step,dir.z*step};
        V axis=call<V>(normalize,call<V>(cross,up,offset));
        if(!(call<double>(length,axis)>.99))continue;
        V p=call<V>(normalize,call<V>(rotate,up,axis,call<double>(length,offset)/R));
        V h;
        if(!map.sample(p,h))continue;
        if(params.y==0 && (h.x<0 || double(h.z)>=.76))continue;
        if(params.y==1 && h.x>=0)continue;
        const double a=call<double>(signed_angle,forward,dir,up);
        // v2 packs signed turn rate in z. Positive means an intermediate waypoint.
        const double cap=IndividualTurn?abs(double(params.z))*turn:turn;
        if(!isfinite(cap))continue;
        const V heading=call<V>(rotate,forward,up,clamp(a,-cap,cap));
        data[i]=p;
        data[i+1]=tangent(p,heading);
        data[i+2]=h;
    }
    free_variant(ret);
    to_variant[POINTS](ret,motion.storage);
}

// Per unit, the first vector is the unit normal and the second carries
// push eligibility, radar source and radar receiver flags. Resolve all
// pushes first, as a unit may leave an aura during the same scan.
static void settle(void*,void*,const GDExtensionConstVariantPtr *args,GDExtensionInt argc,void *ret,GDExtensionCallError *error){
    if(!valid(push_types,5,args,argc,error))return;
    Buffer points(args[0]),rows(args[1]);
    Terrain map(args[2],args[3]);
    double reach;
    from_variant[NUMBER](&reach,const_cast<void*>(args[4]));
    const int64_t count=points.count/2;
    if(count<1||count>50000||count*2!=points.count||rows.count!=count*N||!map.index||!(reach>0 && reach<=200)){
        free_variant(ret);
        API(VariantNewNil,"variant_new_nil")(ret);
        return;
    }
    auto *data=static_cast<V*>(edit_points(points.storage,0));
    const float *row=row_view(rows.storage,0);
    vector<int> radar[2];
    for(int i=0;i<count;i++){
        V &up=data[i*2],flags=data[i*2+1];
        const auto *a=row+i*N;
        V delta={a[PUSH],a[PUSH+1],a[PUSH+2]};
        V output={0,0,flags.z>0?-1.f:0.f};
        if(flags.x>0 && (fabsf(delta.x)>=.00001f || fabsf(delta.y)>=.00001f || fabsf(delta.z)>=.00001f)){
            delta=call<V>(limit,delta,double(a[3]));
            V p=call<V>(normalize,V{up.x+delta.x/1000.f,up.y+delta.y/1000.f,up.z+delta.z/1000.f});
            V surface;
            if(!map.sample(p,surface)){
                free_variant(ret);
                API(VariantNewNil,"variant_new_nil")(ret);
                return;
            }
            if(a[4]==2 || (a[4]==1?surface.x<0:surface.x>=0 && double(surface.z)<.76)){
                up=p;
                output.x=surface.y;
                output.y=surface.z;
                // Bit 1 indicates a valid terrain update. Bit 0 is set below.
                output.z=flags.z>0?-3.f:2.f;
            }
        }
        if(flags.y>0)radar[a[5]==1].push_back(i);
        data[i*2+1]=output;
    }
    const double bound=reach/R+1.e-6;
    for(int i=0;i<count;i++){
        V &out=data[i*2+1];
        if(out.z>=0)continue;
        out.z=out.z==-3?2.f:0.f;
        V p=data[i*2];
        for(int j:radar[row[i*N+5]==1]){
            if(i==j)continue;
            V q=data[j*2];
            double x=p.x-q.x,y=p.y-q.y,z=p.z-q.z;
            if(x*x+y*y+z*z>bound*bound)continue;
            if(call<double>(angle,p,q)*R<=reach){
                out.z+=1.f;
                break;
            }
        }
    }
    free_variant(ret);
    to_variant[POINTS](ret,points.storage);
}

static void init(void *cls) {
    type=API(VariantGetType,"variant_get_type");
    free_variant=API(VariantDestroy,"variant_destroy");
    field_view=API(PackedVector3ArrayOperatorIndexConst,"packed_vector3_array_operator_index_const");
    cell_view=API(PackedInt32ArrayOperatorIndexConst,"packed_int32_array_operator_index_const");
    row_view=API(PackedFloat32ArrayOperatorIndexConst,"packed_float32_array_operator_index_const");
    edit_points=API(PackedVector3ArrayOperatorIndex,"packed_vector3_array_operator_index");
    auto name=API(StringNameNewWithLatin1Chars,"string_name_new_with_latin1_chars");
    auto drop=API(VariantGetPtrDestructor,"variant_get_ptr_destructor")(GDEXTENSION_VARIANT_TYPE_STRING_NAME);
    auto method=[&](Type t,const char *n,int64_t hash){
        void *key;
        name(&key,n,false);
        auto fn=API(VariantGetPtrBuiltinMethod,"variant_get_ptr_builtin_method")(t,&key,hash);
        drop(&key);
        return fn;
    };
    for(Type t:{POINTS,ARRAY,CELLS,V3,NUMBER}){
        from_variant[t]=API(GetVariantToTypeConstructor,"get_variant_to_type_constructor")(t);
        to_variant[t]=API(GetVariantFromTypeConstructor,"get_variant_from_type_constructor")(t);
    }
    for(Type t:{POINTS,ARRAY,CELLS}){
        destruct[t]=API(VariantGetPtrDestructor,"variant_get_ptr_destructor")(t);
        sizes[t]=method(t,"size",3173160232LL);
        if(!sizes[t] || !destruct[t])return;
    }
    // Use the engine's vector operators so rotation and normalization round
    // exactly like GDScript. Hashes from Godot 4.8 extension_api.json.
    normalize=method(V3,"normalized",1776574132);
    slide=method(V3,"slide",2923479887LL);
    cross=method(V3,"cross",2923479887LL);
    rotate=method(V3,"rotated",1682608829);
    signed_angle=method(V3,"signed_angle_to",2781412522LL);
    length=method(V3,"length",466405837);
    angle=method(V3,"angle_to",1047977935);
    limit=method(V3,"limit_length",514930144);
    if(!normalize||!slide||!cross||!rotate||!signed_angle||!length||!angle||!limit)return;
    auto bind_static=[&](const char *label,GDExtensionClassMethodCall fn,Type result,Type *types,initializer_list<const char*> params){
        void *key,*empty=nullptr,*names[7];
        name(&key,label,false);
        GDExtensionPropertyInfo info[7]{},out={result,&empty,&empty,0,&empty,6};
        GDExtensionClassMethodArgumentMetadata meta[7]{};
        int i=0;
        for(auto param:params){
            name(&names[i],param,false);
            info[i]={types[i],&names[i],&empty,0,&empty,6};
            i++;
        }
        GDExtensionClassMethodInfo m{};
        m.name=&key;m.call_func=fn;
        m.method_flags=GDEXTENSION_METHOD_FLAG_NORMAL|GDEXTENSION_METHOD_FLAG_STATIC;
        m.argument_count=i;m.arguments_info=info;m.arguments_metadata=meta;
        m.has_return_value=true;m.return_value_info=&out;
        API(ClassdbRegisterExtensionClassMethod,"classdb_register_extension_class_method")(library,cls,&m);
        drop(&key);
        for(int j=0;j<i;j++)drop(&names[j]);
    };
    bind_static("march_v1",march<false>,POINTS,walk_types,{"paths","cells","fields","turn"});
    bind_static("march_v2",march<true>,POINTS,walk_types,{"paths","cells","fields","dt"});
    bind_static("settle_v1",settle,POINTS,push_types,{"points","rows","cells","fields","reach"});
}
} // namespace motion
