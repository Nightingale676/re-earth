"""Small procedural mesh toolkit. All dimensions are Unreal centimetres."""
import math,random
import unreal as u
ROOT='/Game/REEarth/Valley'
A=u.AssetToolsHelpers.get_asset_tools()
ACT=u.get_editor_subsystem(u.EditorActorSubsystem)

def vertex_material(name='M_ValleyPalette',skeletal=False):
    path=ROOT+'/Materials/'+name
    mat=u.load_asset(path)
    if mat:return mat
    mat=A.create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
    vc=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionVertexColor,-500,0)
    u.MaterialEditingLibrary.connect_material_property(vc,'RGB',u.MaterialProperty.MP_BASE_COLOR)
    rough=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionConstant,-300,160)
    rough.set_editor_property('r',.82)
    u.MaterialEditingLibrary.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
    mul=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionMultiply,-250,300)
    u.MaterialEditingLibrary.connect_material_expressions(vc,'RGB',mul,'A')
    u.MaterialEditingLibrary.connect_material_expressions(vc,'A',mul,'B')
    u.MaterialEditingLibrary.connect_material_property(mul,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    if skeletal:mat.set_editor_property('used_with_skeletal_mesh',True)
    u.EditorAssetLibrary.save_loaded_asset(mat,False)
    return mat

def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def scale(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):return scale(a,1/max(1e-9,math.sqrt(dot(a,a))))

class Mesh:
    def __init__(self):self.v=[];self.t=[];self.colors=[]
    def add(self,verts,tris,color):
        n=len(self.v);self.v.extend(verts);self.t.extend([tuple(n+i for i in f) for f in tris]);self.colors.extend([tuple(color)+(0,) if len(color)==3 else tuple(color)]*len(verts))
    def box(self,p,size,color,yaw=0):
        a=math.radians(yaw);c=math.cos(a);s=math.sin(a)
        v=[]
        for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
            x*=size[0]/2;y*=size[1]/2;z*=size[2]/2;v.append((p[0]+x*c-y*s,p[1]+x*s+y*c,p[2]+z))
        quads=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        self.add(v,[(q[0],q[1],q[2]) for q in quads]+[(q[0],q[2],q[3]) for q in quads],color)
    def tube(self,a,b,r0,r1,color,n=8):
        d=unit(sub(b,a));x=cross(d,(0,0,1))
        if dot(x,x)<.01:x=(1,0,0)
        x=unit(x);y=unit(cross(d,x));v=[];t=[]
        for p,r in [(a,r0),(b,r1)]:
            for i in range(n):v.append(add(p,add(scale(x,r*math.cos(i*math.tau/n)),scale(y,r*math.sin(i*math.tau/n)))))
        for i in range(n):j=(i+1)%n;t.extend([(i,j,n+i),(j,n+j,n+i)])
        v.extend([a,b])
        for i in range(n):j=(i+1)%n;t.extend([(2*n,j,i),(2*n+1,n+i,n+j)])
        self.add(v,t,color)
    def ellipsoid(self,p,r,color,detail=1):
        q=(1+math.sqrt(5))/2
        v=[(-1,q,0),(1,q,0),(-1,-q,0),(1,-q,0),(0,-1,q),(0,1,q),(0,-1,-q),(0,1,-q),(q,0,-1),(q,0,1),(-q,0,-1),(-q,0,1)]
        v=[unit(a) for a in v]
        t=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
        for k in range(detail):
            cache={};nt=[]
            def midpoint(a,b):
                key=tuple(sorted((a,b)))
                if key not in cache:cache[key]=len(v);v.append(unit(add(v[a],v[b])))
                return cache[key]
            for a,b,c in t:
                ab=midpoint(a,b);bc=midpoint(b,c);ca=midpoint(c,a);nt.extend([(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)])
            t=nt
        self.add([(p[0]+a[0]*r[0],p[1]+a[1]*r[1],p[2]+a[2]*r[2]) for a in v],t,color)
    def ribbon(self,points,width,color):
        v=[];t=[]
        for i,p in enumerate(points):
            direction=sub(points[min(i+1,len(points)-1)],points[max(i-1,0)])
            side=unit((-direction[1],direction[0],0))
            v.extend([add(p,scale(side,width/2)),add(p,scale(side,-width/2))])
        for i in range(len(points)-1):a=i*2;t.extend([(a,a+1,a+2),(a+1,a+3,a+2)])
        self.add(v,t,color)
    def arch(self,p,width,height,thickness,color):
        x,y,z=p;r=width/2
        self.box((x-r-35,y,z+(height-r)/2),(70,thickness,height-r),color)
        self.box((x+r+35,y,z+(height-r)/2),(70,thickness,height-r),color)
        v=[];t=[]
        for yy in [-thickness/2,thickness/2]:
            for radius in [r,r+70]:
                for i in range(13):
                    a=i*math.pi/12;v.append((x+math.cos(a)*radius,y+yy,z+height-r+math.sin(a)*radius))
        for i in range(12):
            for a,b,c,d in [(i,i+1,13+i+1,13+i),(26+i,39+i,39+i+1,26+i+1),(i,26+i,26+i+1,i+1),(13+i,13+i+1,39+i+1,39+i)]:t.extend([(a,b,c),(a,c,d)])
        self.add(v,[(a,c,b) for a,b,c in t],color)
    def asset(self,name,collision=False,smooth=False,replace=False):
        path=ROOT+'/Meshes/SM_'+name
        existing=u.load_asset(path)
        if existing and not replace:return existing
        dm=u.DynamicMesh();buf=u.GeometryScriptSimpleMeshBuffers()
        buf.vertices=[u.Vector(*p) for p in self.v];buf.triangles=[u.IntVector(*t) for t in self.t];buf.vertex_colors=[u.LinearColor(*c) for c in self.colors];buf.uv0=[u.Vector2D(p[0]/500,p[1]/500) for p in self.v]
        u.GeometryScript_MeshEdits.append_buffers_to_mesh(dm,buf)
        if smooth:u.GeometryScript_Normals.set_per_vertex_normals(dm)
        else:u.GeometryScript_Normals.set_per_face_normals(dm)
        selection=u.GeometryScript_MeshSelection.create_select_all_mesh_selection(dm)[1]
        u.GeometryScript_Normals.flip_triangle_selection_normals(dm,selection,True,False)
        opts=u.GeometryScriptCreateNewStaticMeshAssetOptions();opts.enable_collision=collision;opts.collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        if existing:
            u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,existing,u.GeometryScriptCopyMeshToAssetOptions(),u.GeometryScriptMeshWriteLOD())
            asset=existing
        else:
            result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts)
            asset=result[0] if isinstance(result,tuple) else result
        assert asset,name
        asset.set_editor_property('generate_mesh_distance_field',False)
        if collision:asset.get_editor_property('body_setup').set_editor_property('double_sided_geometry',True)
        asset.set_material(0,vertex_material())
        u.EditorAssetLibrary.save_loaded_asset(asset,False)
        return asset

def place(mesh,p=(0,0,0),size=(1,1,1),yaw=0,label='Valley prop',folder='World',collision=False,shadow=True):
    actor=ACT.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*p),u.Rotator(pitch=0,yaw=yaw,roll=0))
    actor.set_actor_label(label);actor.set_folder_path(folder);actor.set_actor_scale3d(u.Vector(*size))
    c=actor.static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,vertex_material());c.set_collision_profile_name('BlockAll' if collision else 'NoCollision');c.set_cast_shadow(shadow)
    if folder.startswith('Forest'):c.set_editor_property('ld_max_draw_distance',16500)
    return actor

