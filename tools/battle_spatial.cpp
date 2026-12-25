// Godot 4.8, standard precision, Windows x64. No Godot objects are retained.
// Each record is 17 floats: position (metres), radius, layer, team, ID,
// mobile, building, ground/air range, focus, then 3 push and 2 lock outputs.
#include "gdextension_interface.h"
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
#include <array>
#include <unordered_map>
using namespace std;
constexpr int N=17;
constexpr auto ARRAY=GDEXTENSION_VARIANT_TYPE_PACKED_FLOAT32_ARRAY;
static GDExtensionInterfaceGetProcAddress lookup;
static GDExtensionClassLibraryPtr library;
static GDExtensionPtrBuiltInMethod array_size;
static GDExtensionInterfacePackedFloat32ArrayOperatorIndex write_array;
static GDExtensionTypeFromVariantConstructorFunc unpack;
static GDExtensionVariantFromTypeConstructorFunc pack;
static GDExtensionPtrDestructor destroy;
#define API(T,n) reinterpret_cast<GDExtensionInterface##T>(lookup(n))

static void solve(float *p,int count) {
    // Sparse buckets. Collisions are handled once per pair.
    unordered_map<int, vector<float*>> cells;
    const auto cell=[](float t){return int(floorf(t/24.f));};
    const auto key=[](int x,int y,int z){return ((x+128)*256+y+128)*256+z+128;};
    for(int i=0;i<count;i++){
        auto a=p+i*N;
        for(int k=0;k<12;k++) if(!isfinite(a[k]) || fabsf(a[k])>1000000) return;
        if(fabsf(a[0])>2000||fabsf(a[1])>2000||fabsf(a[2])>2000||a[9]>200||a[10]>200) return;
        cells[key(cell(a[0]),cell(a[1]),cell(a[2]))].push_back(a);
        a[12]=a[13]=a[14]=0;
        a[15]=a[16]=-1;
    }
    for(int i=0;i<count;i++){
        float *a=p+i*N;
        float best[2]={1e10f,1e10f};
        float radius=max(10.f,max(a[9],a[10]));
        for(int x=cell(a[0]-radius);x<=cell(a[0]+radius);x++)
        for(int y=cell(a[1]-radius);y<=cell(a[1]+radius);y++)
        for(int z=cell(a[2]-radius);z<=cell(a[2]+radius);z++){
            auto iter=cells.find(key(x,y,z));
            if(iter==cells.end())continue;
            for(auto b:iter->second){
                if(a==b)continue;
                float dx=a[0]-b[0],dy=a[1]-b[1],dz=a[2]-b[2];
                float d2=dx*dx+dy*dy+dz*dz;
                if(b>a && a[4]==b[4] && (a[7]||b[7])){
                    float threshold=(a[3]+b[3])*.91f;
                    if(d2<threshold*threshold){
                        float d=sqrtf(d2);
                        if(d<.0001f){dx=1;dy=dz=0;}
                        float f=(threshold-d)*(a[7]&&b[7]?.5f:1.f)/(d<.0001f?1.f:d);
                        if(a[7]){a[12]+=dx*f;a[13]+=dy*f;a[14]+=dz*f;}
                        if(b[7]){b[12]-=dx*f;b[13]-=dy*f;b[14]-=dz*f;}
                    }
                }
                if(a[5]==b[5])continue;
                int c=b[4]==2;
                float range=a[9+c];
                if(range<=0 || d2>range*range)continue;
                float d=2000.f*asinf(sqrtf(d2)*.0005f);
                if(d>range)continue;
                d+=a[11]==b[6]?-200.f:(b[8]?35.f:0.f);
                if(d<best[c] || (d==best[c] && b[6]<a[15+c])){
                    best[c]=d;
                    a[15+c]=b[6];
                }
            }
        }
    }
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
    if(n>0 && n%N==0 && n<=N*50000) solve(write_array(arr,0),int(n/N));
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
    name(&method,"scan",false); name(&arg,"units",false); name(&size,"size",false);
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
