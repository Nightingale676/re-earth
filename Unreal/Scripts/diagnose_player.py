import unreal as u,json,os
B=u.BlueprintEditorLibrary
bp=u.load_asset('/Game/REEarth/Valley/Blueprints/BP_ValleyExplorer')
c=u.get_default_object(bp.generated_class())
r={'cdo':{}}
for p in ['skeletal_mesh_asset','relative_location','relative_scale3d','relative_rotation','visible','hidden_in_game','owner_no_see','only_owner_see','anim_class','bounds_scale']:
 try:r['cdo'][p]=str(c.mesh.get_editor_property(p))
 except Exception as e:r['cdo'][p]=str(e)
r['templates']=[]
s=u.get_engine_subsystem(u.SubobjectDataSubsystem)
for h in s.k2_gather_subobject_data_for_blueprint(bp):
 o=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
 if isinstance(o,(u.SkeletalMeshComponent,u.SpringArmComponent,u.CameraComponent)):
  props=['relative_location','relative_scale3d','relative_rotation']+(['skeletal_mesh_asset','visible','hidden_in_game','owner_no_see'] if isinstance(o,u.SkeletalMeshComponent) else [])
  d={'name':o.get_name(),'class':o.get_class().get_name()}
  for p in props:
   try:d[p]=str(o.get_editor_property(p))
   except:pass
  r['templates'].append(d)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);L.load_level('/Game/REEarth/Maps/NewDawnValley')
a=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(bp.generated_class(),u.Vector(-8200,6150,870))
r['instance_mesh']=str(a.mesh.get_editor_property('skeletal_mesh_asset'));r['bounds']=str(u.SystemLibrary.get_component_bounds(a.mesh));r['actor_bounds']=str(a.get_actor_bounds(False))
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/visibility-diagnostic.json'),'w') as f:json.dump(r,f,indent=2)
u.log('RE_DIAGNOSTIC '+json.dumps(r))

