import unreal as u
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
assert L.load_level('/Game/REEarth/Maps/REEarth')
for path in u.EditorAssetLibrary.list_assets('/Game/REEarth/Meshes',True,False):
    mesh=u.load_asset(path)
    if not isinstance(mesh,u.StaticMesh):continue
    mesh.set_editor_property('generate_mesh_distance_field',False)
    if S is not None and any(x in mesh.get_name() for x in ['Terrain','Cylinder','Ramp']):
        u.log('RE_COLLISION before '+mesh.get_name()+' section='+str(S.is_section_collision_enabled(mesh,0,0)))
        S.enable_section_collision(mesh,True,0,0)
        mesh.get_editor_property('body_setup').set_editor_property('double_sided_geometry',True)
        assert S.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        u.log('RE_COLLISION rebuilt '+mesh.get_name())
    u.EditorAssetLibrary.save_loaded_asset(mesh,False)
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a,u.StaticMeshActor):
        c=a.static_mesh_component
        if c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION:
            c.set_collision_profile_name('BlockAll')
L.save_current_level()
u.log('RE_COLLISION DONE')
