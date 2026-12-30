// Godot 4.8, standard precision, Windows x64. No Godot objects are retained.
// scan_v2: same snapshot, cell order and scoring as game/battle/spatial.gd.
// xyz (metres), radius, layer, team, ID, mobile, type (1 building, 2 high aircraft), ground/air range,
// focus, vision, layer filter, 3 push components, ground/air locks, sighting.
#include "gdextension_interface.h"
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
#include <array>
using namespace std;
constexpr int N=20, PUSH=14, GROUND=17, AIR=18, SPOTTED=19;
constexpr auto ARRAY=GDEXTENSION_VARIANT_TYPE_PACKED_FLOAT32_ARRAY;
static GDExtensionInterfaceGetProcAddress lookup;
static GDExtensionClassLibraryPtr library;
static GDExtensionPtrBuiltInMethod array_size;
static GDExtensionInterfacePackedFloat32ArrayOperatorIndex write_array;
static GDExtensionTypeFromVariantConstructorFunc unpack;
static GDExtensionVariantFromTypeConstructorFunc pack;
static GDExtensionPtrDestructor destroy;
#define API(T,n) reinterpret_cast<GDExtensionInterface##T>(lookup(n))

#include "battle_motion.h"

static bool solve(float *p,int count) {
    // Index only the occupied bounds. Reverse insertion keeps the same ID
    // traversal and floating-point accumulation order as the script grid.
    const auto cell=[](float t){return int(floorf(t/24.f));};
    // Keep bounds only for occupied cells. Empty space between opposing
    // bases does not need a roster, and most cells have only one layer.
    struct Bucket {
        int first=-1,last=-1;
        unsigned ground=0,air=0,layers=0;
        float largest=0;
        float low[3]={2001,2001,2001},high[3]={-2001,-2001,-2001};
    };
    const auto team_bit=[](float team){return team==0.f?1u:(team==1.f?2u:4u);};
    const auto layer_bit=[](float layer){return layer==0.f?1u:(layer==1.f?2u:4u);};
    int lo[3]={84,84,84},hi[3]={-84,-84,-84};
    for(int i=0;i<count;i++){
        auto a=p+i*N;
        for(int k=0;k<PUSH;k++) if(!isfinite(a[k]) || fabsf(a[k])>1000000) return false;
        if(fabsf(a[0])>2000||fabsf(a[1])>2000||fabsf(a[2])>2000||a[9]>200||a[10]>200||a[12]>200) return false;
        if(a[3]<0 || a[3]>2000)return false;
        for(int k=0;k<3;k++){
            int c=cell(a[k]);
            lo[k]=min(lo[k],c);
            hi[k]=max(hi[k],c);
        }
        a[PUSH]=a[PUSH+1]=a[PUSH+2]=0;
        a[GROUND]=a[AIR]=a[SPOTTED]=-1;
    }
    const int nz=hi[2]-lo[2]+1, ny=hi[1]-lo[1]+1;
    const auto key=[&](int x,int y,int z){return ((x-lo[0])*ny+y-lo[1])*nz+z-lo[2];};
    vector<int> heads((hi[0]-lo[0]+1)*ny*nz,-1), next(count);
    vector<Bucket> occupied;
    occupied.reserve(count);
    for(int i=count-1;i>=0;i--){
        const float *a=p+i*N;
        // Type 3 can query visible targets but never enters their candidate lists.
        if(a[8]==3)continue;
        int &head=heads[key(cell(a[0]),cell(a[1]),cell(a[2]))];
        if(head<0){
            head=int(occupied.size());
            occupied.emplace_back();
            occupied.back().last=i;
        }
        auto &bin=occupied[head];
        next[i]=bin.first;
        bin.first=i;
        (a[4]==2?bin.air:bin.ground)|=team_bit(a[5]);
        bin.layers|=layer_bit(a[4]);
        bin.largest=max(bin.largest,a[3]);
        for(int axis=0;axis<3;axis++){
            bin.low[axis]=min(bin.low[axis],a[axis]);
            bin.high[axis]=max(bin.high[axis],a[axis]);
        }
    }
    for(int i=0;i<count;i++){
        float *a=p+i*N;
        double best[3]={1e10,1e10,1e10};
        const float radius=max(max(10.f,a[12]),max(a[9],a[10]));
        const int x1=min(hi[0],cell(a[0]+radius)), y1=min(hi[1],cell(a[1]+radius)), z1=min(hi[2],cell(a[2]+radius));
        const int y0=max(lo[1],cell(a[1]-radius)), z0=max(lo[2],cell(a[2]-radius));
        const unsigned opponents=a[5]==0.f?6u:(a[5]==1.f?5u:7u);
        const unsigned layer=layer_bit(a[4]);
        const double ground_range=max(a[9],a[12]);
        for(int x=max(lo[0],cell(a[0]-radius));x<=x1;x++)
        for(int y=y0;y<=y1;y++){
          for(int z=z0;z<=z1;z++){
            const int index=heads[key(x,y,z)];
            if(index<0)continue;
            const auto &bin=occupied[index];
            // A later same-layer body may still need separation, even if
            // this cell contains no target. Never prune an explicit focus.
            const bool push=bin.last>i && a[8]!=3 && (bin.layers&layer);
            const bool land=(bin.ground&opponents) && ground_range>0;
            const bool air=(bin.air&opponents) && a[10]>0;
            if(!push && !land && !air)continue;
            if(a[11]<0 || !(land || air)){
                double cutoff=push?.91*(double(a[3])+bin.largest):0.;
                if(land){
                    double ground=a[GROUND]>=0?best[0]:max(double(a[9]),best[2]);
                    cutoff=max(cutoff,min(ground_range,ground));
                }
                if(air)cutoff=max(cutoff,min(double(a[10]),best[1]));
                const auto gap=[&](int k){return max(0.f,max(bin.low[k]-a[k],a[k]-bin.high[k]));};
                float dx=gap(0),dy=gap(1),dz=gap(2);
                cutoff+=.001;
                if(dx*dx+dy*dy+dz*dz>cutoff*cutoff)continue;
            }
            for(int j=bin.first;j!=-1;j=next[j]){
                float *b=p+j*N;
                if(a==b)continue;
                float dx=a[0]-b[0],dy=a[1]-b[1],dz=a[2]-b[2];
                float d2=dx*dx+dy*dy+dz*dz;
                if(b>a && a[8]!=3 && a[4]==b[4] && (a[7]||b[7])){
                    double threshold=(double(a[3])+b[3])*.91;
                    if(d2<threshold*threshold){
                        double d=sqrt(double(d2));
                        if(d<.0001){dx=fabsf(a[0])<850.f?1.f:0.f;dy=0;dz=1.f-dx;}
                        // 0 = fixed, 1 = mobile, 2 = titan. Smaller units yield.
                        float f=float((threshold-d)*(a[7]==b[7]?.5:1.)/(d<.0001?1.:d));
                        if(a[7] && (!b[7] || a[7]<=b[7])){a[PUSH]+=dx*f;a[PUSH+1]+=dy*f;a[PUSH+2]+=dz*f;}
                        if(b[7] && (!a[7] || b[7]<=a[7])){b[PUSH]-=dx*f;b[PUSH+1]-=dy*f;b[PUSH+2]-=dz*f;}
                    }
                }
                if(a[5]==b[5])continue;
                // 0 = land only (sword), 1 = mobile ships only (torpedo).
                if(a[13]==-2 && b[8]==2)continue;
                if(a[13]>=0 && (a[13]!=b[4] || (a[13]==1 && !b[7])))continue;
                bool air=b[4]==2;
                double reach=air?a[10]:max(a[9],a[12]);
                if(reach<=0 || d2>reach*reach)continue;
                // Chord length never exceeds the arc. Skip the inverse sine
                // only if even the lower bound cannot beat the current lock.
                // Always evaluate focus targets and ties in the original order.
                const double penalty=b[8]==1?35.:0.;
                if(a[11]!=b[6]){
                    double bound=air?best[1]:best[0];
                    if(!air && a[12]>a[9] && a[GROUND]<0)bound=max(bound,best[2]);
                    bound-=penalty;
                    if(bound<0 || d2>bound*bound+1e-8)continue;
                }
                double d=2000.*asin(sqrt(double(d2))/2000.);
                if(d>reach)continue;
                int c=air?1:(d<=a[9]?0:2);
                double score=a[11]==b[6]?-1.:d+penalty;
                if(score<best[c] || (score==best[c] && b[6]<a[GROUND+c])){
                    best[c]=score;
                    a[GROUND+c]=b[6];
                }
            }
          }
        }
        if(a[12]>0 && a[GROUND]>=0)a[SPOTTED]=a[GROUND];
    }
    return true;
}
static void scan(void*,void*,const GDExtensionConstVariantPtr* args,GDExtensionInt argc,void* ret,GDExtensionCallError* error){
    if(argc!=1 || API(VariantGetType,"variant_get_type")(args[0])!=ARRAY){
        error->error=GDEXTENSION_CALL_ERROR_INVALID_ARGUMENT;
        error->argument=0;error->expected=ARRAY;
        return;
    }
    alignas(8) unsigned char arr[16];
    unpack(arr,const_cast<void*>(args[0]));
    int64_t n=0;
    array_size(arr,nullptr,&n,0);
    if(n>0){
        float *data=write_array(arr,0);
        if(n%N!=0 || n>N*50000 || !solve(data,int(n/N)))data[0]=NAN;
    }
    API(VariantDestroy,"variant_destroy")(ret);
    pack(ret,arr);
    destroy(arr);
    error->error=GDEXTENSION_CALL_OK;
}
static void init(void*,GDExtensionInitializationLevel level){
    if(level!=GDEXTENSION_INITIALIZATION_SCENE)return;
    auto name=API(StringNameNewWithLatin1Chars,"string_name_new_with_latin1_chars");
    auto drop=API(VariantGetPtrDestructor,"variant_get_ptr_destructor")(GDEXTENSION_VARIANT_TYPE_STRING_NAME);
    void *cls,*parent,*method,*arg,*size,*empty=nullptr;
    name(&cls,"BattleSpatial",false); name(&parent,"Object",false);
    name(&method,"scan_v2",false); name(&arg,"units",false); name(&size,"size",false);
    array_size=API(VariantGetPtrBuiltinMethod,"variant_get_ptr_builtin_method")(ARRAY,&size,3173160232LL);
    unpack=API(GetVariantToTypeConstructor,"get_variant_to_type_constructor")(ARRAY);
    pack=API(GetVariantFromTypeConstructor,"get_variant_from_type_constructor")(ARRAY);
    write_array=API(PackedFloat32ArrayOperatorIndex,"packed_float32_array_operator_index");
    destroy=API(VariantGetPtrDestructor,"variant_get_ptr_destructor")(ARRAY);
    GDExtensionClassCreationInfo6 info{};
    info.is_abstract=true; info.is_exposed=true;
    info.free_instance_func=[](void*,void*){};
    API(ClassdbRegisterExtensionClass6,"classdb_register_extension_class6")(library,&cls,&parent,&info);
    GDExtensionClassMethodInfo m{};
    m.name=&method;m.call_func=scan;
    m.method_flags=GDEXTENSION_METHOD_FLAG_NORMAL|GDEXTENSION_METHOD_FLAG_STATIC;
    GDExtensionPropertyInfo prop{ARRAY,&arg,&empty,0,&empty,6};
    auto meta=GDEXTENSION_METHOD_ARGUMENT_METADATA_NONE;
    m.argument_count=1;m.arguments_info=&prop;m.arguments_metadata=&meta;
    m.has_return_value=true;m.return_value_info=&prop;
    API(ClassdbRegisterExtensionClassMethod,"classdb_register_extension_class_method")(library,&cls,&m);
    drop(&method);
    name(&method,"scan_v3",false);
    API(ClassdbRegisterExtensionClassMethod,"classdb_register_extension_class_method")(library,&cls,&m);
    motion::init(&cls);
    drop(&cls);drop(&parent);drop(&method);drop(&arg);drop(&size);
}
static void deinit(void*,GDExtensionInitializationLevel level){
    if(level!=GDEXTENSION_INITIALIZATION_SCENE)return;
    void *cls;
    API(StringNameNewWithLatin1Chars,"string_name_new_with_latin1_chars")(&cls,"BattleSpatial",false);
    API(ClassdbUnregisterExtensionClass,"classdb_unregister_extension_class")(library,&cls);
    API(VariantGetPtrDestructor,"variant_get_ptr_destructor")(GDEXTENSION_VARIANT_TYPE_STRING_NAME)(&cls);
}
extern "C" __declspec(dllexport) GDExtensionBool battle_init(GDExtensionInterfaceGetProcAddress get,GDExtensionClassLibraryPtr lib,GDExtensionInitialization *out){
    lookup=get;library=lib;
    if(!get("classdb_register_extension_class6"))return false;
    out->minimum_initialization_level=GDEXTENSION_INITIALIZATION_SCENE;
    out->initialize=init;out->deinitialize=deinit;out->userdata=nullptr;
    return true;
}
