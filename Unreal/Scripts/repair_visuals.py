import unreal as u
A=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
for path in A.list_assets('/Game/REEarth/Meshes',True,False):
    mesh=u.load_asset(path)
    if not isinstance(mesh,u.StaticMesh) or A.get_metadata_tag(mesh,'REEarth.WindingFixed')=='1':continue
    dm=u.DynamicMesh()
    u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(mesh,dm,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
    assert dm.get_triangle_count()>0,mesh.get_name()
    result=u.GeometryScript_MeshSelection.create_select_all_mesh_selection(dm)
    selection=next(x for x in result if isinstance(x,u.GeometryScriptMeshSelection)) if isinstance(result,tuple) else result
    u.GeometryScript_Normals.flip_triangle_selection_normals(dm,selection,True,False)
    u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,mesh,u.GeometryScriptCopyMeshToAssetOptions(),u.GeometryScriptMeshWriteLOD())
    mesh.set_editor_property('generate_mesh_distance_field',False)
    A.set_metadata_tag(mesh,'REEarth.WindingFixed','1')
    A.save_loaded_asset(mesh,False)
    u.log('RE_VISUAL corrected '+mesh.get_name())
assert L.load_level('/Game/REEarth/Maps/REEarth')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if A.get_metadata_tag(world,'REEarth.RotationFixed')!='1':
    titles=['NEEM COURTYARD','OLD TEXTILE WORKS','ARANYA FOREST','WATERSHED OUTLOOK']
    for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        r=a.get_actor_rotation()
        if abs(r.roll)>.01:
            a.set_actor_rotation(u.Rotator(pitch=r.pitch,yaw=r.roll,roll=0),False)
        if isinstance(a,u.StaticMeshActor) and a.get_actor_label() in titles:
            a.set_actor_scale3d(u.Vector(x=.18,y=2.2,z=1))
        if isinstance(a,u.TextRenderActor):
            p=a.get_actor_location()
            a.set_actor_location(u.Vector(x=p.x+102,y=p.y,z=p.z),False,False)
    A.set_metadata_tag(world,'REEarth.RotationFixed','1')
L.save_current_level()
u.log('RE_VISUAL SUCCESS')
