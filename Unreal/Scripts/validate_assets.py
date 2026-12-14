import unreal as u,json,os
B=u.BlueprintEditorLibrary
R='/Game/REEarth'
for name in ['BP_Explorer','BP_REHUD','BP_FieldMarker','BP_REGameMode']:
    bp=u.load_asset(R+'/Blueprints/'+name)
    assert bp is not None,name
    assert B.compile_blueprint(bp),name
    u.log('RE_VALIDATE Blueprint '+name+' PASS')
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(R+'/Maps/REEarth')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
all_actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
markers=[a for a in all_actors if a.get_class().get_name()=='BP_FieldMarker_C']
assert len(markers)==4
assert len([a for a in all_actors if isinstance(a,u.PlayerStart)])==1
assert len([a for a in all_actors if isinstance(a,u.StaticMeshActor)])>250
pawn=u.get_default_object(u.load_class(None,R+'/Blueprints/BP_Explorer.BP_Explorer_C'))
assert abs(pawn.character_movement.max_walk_speed-550)<1
assert abs(pawn.character_movement.jump_z_velocity-650)<1
arm_found=False
sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
for handle in sub.k2_gather_subobject_data_for_blueprint(u.load_asset(R+'/Blueprints/BP_Explorer')):
    obj=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(handle))
    if isinstance(obj,u.SpringArmComponent):
        assert obj.do_collision_test and obj.enable_camera_lag
        arm_found=True
assert arm_found
terrain=u.load_asset(R+'/Meshes/SM_Terrain')
assert terrain is not None
assert terrain.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
assert world.get_world_settings().default_game_mode==u.load_class(None,R+'/Blueprints/BP_REGameMode.BP_REGameMode_C')
report={'blueprints_compiled':4,'landmarks':4,'actors':len(all_actors),'terrain_collision':'complex as simple','camera_collision_and_lag':True,'result':'PASS'}
with open(os.path.join(os.path.dirname(__file__),'../Validation/assets.json'),'w') as f:json.dump(report,f,indent=2)
u.log('RE_VALIDATE SUCCESS '+json.dumps(report))
