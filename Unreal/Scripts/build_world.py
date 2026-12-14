"""Bake a deterministic 200 x 200 metre world into normal Unreal assets."""
import math, random, sys, os, json
import unreal as u
sys.path.insert(0,os.path.dirname(__file__))
import blueprints
R='/Game/REEarth'
rng=random.Random(2047)
assets=u.AssetToolsHelpers.get_asset_tools()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
materials={}
meshes={}
count=0

def river(y): return math.sin(y*0.00035)*850

def height(x,y):
    d=abs(x-river(y))
    t=max(0,min(1,(d-340)/850))
    t=t*t*(3-2*t)
    hills=180+math.sin(x*.00043)*180+math.cos(y*.00047)*140+math.sin((x+y)*.0008)*65
    return -170*(1-t)+hills*t

def material(name,color):
    path=R+'/Materials/M_'+name
    mat=u.load_asset(path)
    if not mat:
        mat=assets.create_asset('M_'+name,R+'/Materials',u.Material,u.MaterialFactoryNew())
        rgb=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionConstant3Vector,-300,0)
        rgb.set_editor_property('constant',u.LinearColor(*color,1))
        u.MaterialEditingLibrary.connect_material_property(rgb,'',u.MaterialProperty.MP_BASE_COLOR)
        rough=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionConstant,-300,150)
        rough.set_editor_property('r',.88)
        u.MaterialEditingLibrary.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
        # Shaders compile when the rendered editor/game first loads the material.
        u.EditorAssetLibrary.save_loaded_asset(mat)
    materials[name]=mat
    return mat

def mesh_asset(name,verts,tris,collision=True):
    path=R+'/Meshes/SM_'+name
    old=u.load_asset(path)
    if old:return old
    dm=u.DynamicMesh()
    buf=u.GeometryScriptSimpleMeshBuffers()
    buf.vertices=[u.Vector(*v) for v in verts]
    buf.triangles=[u.IntVector(*t) for t in tris]
    buf.uv0=[u.Vector2D(v[0]/1000,v[1]/1000) for v in verts]
    u.GeometryScript_MeshEdits.append_buffers_to_mesh(dm,buf)
    u.GeometryScript_Normals.set_per_face_normals(dm)
    selection=u.GeometryScript_MeshSelection.create_select_all_mesh_selection(dm)[1]
    u.GeometryScript_Normals.flip_triangle_selection_normals(dm,selection,True,False)
    opts=u.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.enable_collision=collision
    opts.collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
    result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts)
    result=result[0] if isinstance(result,tuple) else result
    assert result, 'Mesh creation failed '+name
    result.set_editor_property('generate_mesh_distance_field',False)
    if collision:
        sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
        if sm is not None:sm.enable_section_collision(result,True,0,0)
        result.get_editor_property('body_setup').set_editor_property('double_sided_geometry',True)
        if sm is not None:sm.set_collision_complexity(result,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    u.EditorAssetLibrary.set_metadata_tag(result,'REEarth.WindingFixed','1')
    u.EditorAssetLibrary.save_loaded_asset(result)
    return result

def radial(name,top):
    verts=[]
    n=7
    for z,r in [(0,50),(100,top)]:
        for i in range(n):
            a=math.tau*i/n
            verts.append((math.cos(a)*r,math.sin(a)*r,z))
    verts.extend([(0,0,0),(0,0,100)])
    tris=[]
    for i in range(n):
        j=(i+1)%n
        tris.extend([(i,j,n+i),(j,n+j,n+i),(2*n,j,i),(2*n+1,n+i,n+j)])
    return mesh_asset(name,verts,tris)

def spawn(mesh,pos,scale,mat,label,folder='Landscape',rotation=0,collision=True):
    global count
    a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),u.Rotator(pitch=0,yaw=rotation,roll=0))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    c=a.static_mesh_component
    c.set_static_mesh(mesh)
    c.set_material(0,materials[mat])
    a.set_actor_scale3d(u.Vector(*scale))
    c.set_collision_profile_name('BlockAll' if collision else 'NoCollision')
    c.set_editor_property('ld_max_draw_distance',18000 if folder=='Forest' else 0)
    if not collision:c.set_cast_shadow(False)
    count+=1
    return a

def box(pos,size,mat,label,folder='Landscape',rotation=0,collision=True):
    return spawn(meshes['Cube'],pos,[s/100 for s in size],mat,label,folder,rotation,collision)

def text(pos,content,size=42,rotation=180,folder='Landmarks'):
    a=actors.spawn_actor_from_class(u.TextRenderActor,u.Vector(*pos),u.Rotator(pitch=0,yaw=rotation,roll=0))
    a.set_folder_path(folder)
    c=a.text_render
    c.set_text(content)
    c.set_world_size(size)
    c.set_text_render_color(u.Color(246,222,166,255))
    c.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
    return a

def terrain():
    verts=[];tris=[]
    n=100
    for j in range(n+1):
        for i in range(n+1):
            x=-10000+i*200;y=-10000+j*200
            verts.append((x,y,height(x,y)))
    for j in range(n):
        for i in range(n):
            a=j*(n+1)+i
            tris.extend([(a,a+1,a+n+1),(a+1,a+n+2,a+n+1)])
    ground=mesh_asset('Terrain',verts,tris)
    spawn(ground,(0,0,0),(1,1,1),'Grass','200m procedural terrain')
    verts=[];tris=[]
    for y in range(-10000,10001,200):
        verts.extend([(river(y)-365,y,-70),(river(y)+365,y,-70)])
    for i in range(100):
        a=i*2;tris.extend([(a,a+1,a+2),(a+1,a+3,a+2)])
    water=mesh_asset('River',verts,tris,False)
    spawn(water,(0,0,0),(1,1,1),'Water','River corridor','River',collision=False)
    # Separate sand ribbon just outside the water edge, following the river bank.
    for side in [-1,1]:
        v=[];t=[]
        for y in range(-10000,10001,200):
            for d in [370,810]:
                x=river(y)+side*d
                v.append((x,y,height(x,y)+3))
        for i in range(100):
            a=i*2;t.extend([(a,a+1,a+2),(a+1,a+3,a+2)] if side==1 else [(a+2,a+1,a),(a+2,a+3,a+1)])
        sand=mesh_asset('Bank'+str(side).replace('-','N'),v,t,False)
        spawn(sand,(0,0,0),(1,1,1),'Sand','Sandy riverbank','River',collision=False)
    for y in [-3500,3000]:
        cx=river(y)
        deck=max(height(cx-1500,y),height(cx+1500,y))+65
        box((cx,y,deck),(2400,400,45),'Wood','Reclaimed timber bridge','River')
        for side in [-1,1]:
            # Sloping ramp mesh links ground to deck without a step.
            x0=cx+side*1200;x1=cx+side*1900
            z1=height(x1,y)+12
            v=[(x0,y-200,deck+22),(x0,y+200,deck+22),(x1,y-200,z1),(x1,y+200,z1)]
            t=[(0,2,1),(1,2,3)] if side>0 else [(0,1,2),(1,3,2)]
            ramp=mesh_asset('Ramp'+str(y)+str(side),v,t)
            spawn(ramp,(0,0,0),(1,1,1),'Wood','Bridge access ramp','River')
        for side in [-1,1]:
            box((cx,y+side*190,deck+115),(2400,14,14),'Wood','Bridge rail','River',collision=False)
            for dx in range(-1100,1101,400):
                box((cx+dx,y+side*190,deck+65),(15,15,130),'Wood','Bridge post','River')

def regions(marker_bp):
    for x,y in [(-5400,1500),(-7100,2800),(-5100,4800),(-7600,5300)]:
        h=height(x,y);folder='Neem Courtyard'
        box((x,y,h+15),(1050,900,50),'Stone','House plinth',folder)
        for dx in [-470,470]:box((x+dx,y,h+225),(40,820,400),'Plaster','Shaded house wall',folder)
        box((x,y+400,h+225),(950,40,400),'Plaster','Rear wall',folder)
        for dx in [-320,320]:box((x+dx,y-400,h+225),(300,40,400),'Plaster','Open doorway',folder)
        box((x,y,h+445),(1100,1000,40),'Terracotta','Terracotta roof',folder)
        box((x,y-500,h+330),(600,200,22),'Wood','Veranda shade',folder)
        for dx in [-270,270]:box((x+dx,y-550,h+160),(20,20,320),'Wood','Veranda column',folder)
        # Rooftop solar placeholder panels.
        for dx in [-240,0,240]:box((x+dx,y+80,h+477),(210,370,12),'Solar','Reclaimed solar panel',folder)
    # A stepped rainwater tank in the courtyard.
    x=-6000;y=3500;h=height(x,y)
    for dx,dy,sx,sy in [(0,-350,750,80),(0,350,750,80),(-350,0,80,700),(350,0,80,700)]:
        box((x+dx,y+dy,h+60),(sx,sy,120),'Stone','Rainwater tank rim','Neem Courtyard')
    box((x,y,h+25),(620,620,15),'Water','Collected rainwater','Neem Courtyard',collision=False)
    for x,y in [(-5500,-4500),(-7700,-6200)]:
        h=height(x,y);folder='Textile Works'
        box((x,y,h+300),(1550,1100,600),'Metal','Textile workshop',folder)
        box((x,y,h+620),(1650,1200,35),'Rust','Factory roof',folder)
        for dx in [-500,0,500]:box((x+dx,y+556,h+360),(300,12,180),'Glass','High workshop windows',folder,collision=False)
        spawn(meshes['Cylinder'],(x+500,y-200,h),(2.3,2.3,13),'Rust','Silent chimney',folder)
        box((x,y+563,h+150),(260,18,300),'Wood','Workshop shutter',folder)
    for x in [-3500,-2800]:
        spawn(meshes['Cylinder'],(x,-6100,height(x,-6100)),(5,5,6),'Stone','Water treatment tank','Textile Works')
    markers=[(-3900,2900,'NEEM COURTYARD','Rainwater channels and shaded verandas once cooled this neighbourhood.'),(-3900,-3600,'OLD TEXTILE WORKS','Silent looms and empty tanks. The river could be clean again.'),(3400,3000,'ARANYA FOREST','Native trees are returning. Roots hold the soil and shelter new life.'),(6500,-5200,'WATERSHED OUTLOOK','One river connects all three regions. Upstream choices leave downstream traces.')]
    for x,y,title,note in markers:
        z=height(x,y)
        box((x,y,z+85),(18,18,170),'Wood','Field marker post','Landmarks')
        box((x,y,z+170),(18,220,100),'Gold',title,'Landmarks')
        text((x-13,y,z+215),title+'\n[E] READ',28,180)
        a=actors.spawn_actor_from_class(marker_bp.generated_class(),u.Vector(x,y,z+80))
        a.set_editor_property('FieldNote',title+'\n'+note)
        a.set_actor_label('Read '+title)
        a.set_folder_path('Landmarks')
    for i in range(86):
        a=i/86*math.tau;x=math.cos(a)*5200;y=math.sin(a)*3900
        if abs(x-river(y))>1500:
            box((x,y,height(x,y)+10),(200,160,18),'Sand','Loop path stone','Paths',math.degrees(a),False)

def nature():
    # Repeated trees and rocks use identical mesh/material assets for engine batching.
    for i in range(230):
        x=rng.uniform(-9600,9600);y=rng.uniform(-9600,9600)
        if abs(x-river(y))<1400 or (x<0 and abs(y)<7800):continue
        if abs(math.hypot(x/5200,y/3900)-1)<.12:continue
        h=height(x,y);s=rng.uniform(.8,1.45)
        spawn(meshes['Cylinder'],(x,y,h),(.65*s,.65*s,4*s),'Wood','Tree trunk','Forest')
        spawn(meshes['Cone'],(x,y,h+220*s),(5.5*s,5.5*s,4.4*s),'Leaf','Tree canopy','Forest',collision=False)
        spawn(meshes['Cone'],(x,y,h+470*s),(4*s,4*s,3.4*s),'LeafLight','Tree crown','Forest',collision=False)
    for i in range(85):
        x=rng.uniform(-9600,9600);y=rng.uniform(-9600,9600)
        if abs(x-river(y))<1000:continue
        spawn(meshes['Rock'],(x,y,height(x,y)),(rng.uniform(1,3),rng.uniform(1,2.4),rng.uniform(.8,2)),'Stone','Weathered rock','Forest',rng.uniform(0,360))
    # Combine all grass into a single lightweight static mesh, no collision/shadows.
    v=[];t=[]
    for i in range(2000):
        x=rng.uniform(-9800,9800);y=rng.uniform(-9800,9800)
        if abs(x-river(y))<1050:continue
        h=height(x,y);size=rng.uniform(25,55)
        base=len(v)
        for dx,dy,z in [(-18,0,0),(18,0,0),(0,0,size),(0,-18,0),(0,18,0),(0,0,size)]:v.append((x+dx,y+dy,h+z))
        t.extend([(base,base+1,base+2),(base+2,base+1,base),(base+3,base+4,base+5),(base+5,base+4,base+3)])
    grass=mesh_asset('GrassTufts',v,t,False)
    spawn(grass,(0,0,0),(1,1,1),'LeafLight','Meadow grass','Forest',collision=False)

def lighting():
    sun=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,3000),u.Rotator(pitch=-38,yaw=-35,roll=0))
    sun.set_actor_label('Warm afternoon sunlight')
    sun.light_component.set_intensity(3.5)
    sun.light_component.set_light_color(u.LinearColor(1,.87,.69))
    sun.light_component.set_editor_property('atmosphere_sun_light',True)
    sun.light_component.set_editor_property('dynamic_shadow_distance_movable_light',6500)
    fill=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,3000),u.Rotator(pitch=-48,yaw=145,roll=0))
    fill.set_actor_label('Soft sky fill')
    fill.light_component.set_intensity(.85)
    fill.light_component.set_light_color(u.LinearColor(.55,.72,1.0))
    fill.light_component.set_editor_property('cast_shadows',False)
    sky=actors.spawn_actor_from_class(u.SkyAtmosphere,u.Vector(0,0,0))
    sky.set_actor_label('Atmosphere')
    light=actors.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,2000))
    light.light_component.set_mobility(u.ComponentMobility.MOVABLE)
    light.light_component.set_editor_property('real_time_capture',True)
    light.light_component.set_intensity(.65)
    fog=actors.spawn_actor_from_class(u.ExponentialHeightFog,u.Vector(0,0,0))
    fog.component.set_editor_property('fog_density',.008)
    fog.component.set_editor_property('start_distance',2500)
    # Use the engine atmospheric fog color.
    for x,y in [(-10100,0),(10100,0),(0,-10100),(0,10100)]:
        wall=box((x,y,1000),(200,20400,5000) if x else (20400,200,5000),'Stone','World boundary','Boundary')
        wall.set_actor_hidden_in_game(True)

def main():
    u.log('RE_BUILD START')
    for name,color in {'Grass':(.23,.36,.17),'Sand':(.54,.44,.28),'Water':(.075,.33,.36),'Wood':(.21,.12,.07),'Leaf':(.065,.23,.12),'LeafLight':(.19,.37,.15),'Stone':(.3,.34,.32),'Plaster':(.66,.48,.29),'Terracotta':(.43,.18,.10),'Metal':(.18,.28,.29),'Rust':(.42,.21,.12),'Gold':(.8,.48,.13),'Solar':(.035,.10,.17),'Glass':(.27,.50,.49)}.items():material(name,color)
    meshes['Cube']=u.load_asset('/Engine/BasicShapes/Cube')
    meshes['Cylinder']=radial('LowPolyCylinder',50)
    meshes['Cone']=radial('LowPolyCone',0)
    meshes['Rock']=u.load_asset('/Engine/BasicShapes/Sphere')
    spawn=(-4300,3200,height(-4300,3200)+130)
    gm,marker=blueprints.build(spawn)
    if u.EditorAssetLibrary.does_asset_exist(R+'/Maps/REEarth'):
        levels.load_level(R+'/Maps/REEarth')
        for old_actor in actors.get_all_level_actors():
            if not isinstance(old_actor,u.WorldSettings):actors.destroy_actor(old_actor)
    else:
        assert levels.new_level(R+'/Maps/REEarth')
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property('default_game_mode',gm.generated_class())
    terrain();regions(marker);nature();lighting()
    start=actors.spawn_actor_from_class(u.PlayerStart,u.Vector(*spawn),u.Rotator(pitch=0,yaw=20,roll=0))
    start.set_actor_label('Courtyard spawn')
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(-5200,1000,1500),u.Rotator(pitch=-15,yaw=55,roll=0))
    assert levels.save_current_level()
    u.EditorAssetLibrary.save_directory(R,False,True)
    stats={'seed':2047,'size_metres':[200,200],'static_mesh_actors':count,'landmarks':4,'map':R+'/Maps/REEarth','spawn_cm':spawn}
    with open(os.path.join(os.path.dirname(__file__),'../Validation/world.json'),'w') as f:json.dump(stats,f,indent=2)
    u.log('RE_BUILD SUCCESS '+json.dumps(stats))

main()





