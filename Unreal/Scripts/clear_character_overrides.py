import unreal as u,os,json,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary
p=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_ValleyExplorer');s=u.get_engine_subsystem(u.SubobjectDataSubsystem)
report={}
for h in s.k2_gather_subobject_data_for_blueprint(p):
 c=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
 if isinstance(c,u.SkeletalMeshComponent):
  report['previous_overrides']=[str(x) for x in c.get_editor_property('override_materials')]
  c.set_editor_property('override_materials',[])
  mesh=c.get_editor_property('skeletal_mesh_asset')
  report['mesh_materials']=[str(x.get_editor_property('material_interface')) for x in mesh.get_editor_property('materials')]
assert B.compile_blueprint(p);E.save_loaded_asset(p,False)
# Keep temporary interaction messages clear of the objective panel.
for name in ['BP_FieldMarker','BP_RestorationSite']:
 path='/Game/REEarth/Blueprints/'+name if name=='BP_FieldMarker' else '/Game/REEarth/Valley/Blueprints/'+name
 bp=E.load_asset(path)
 for n in u.BlueprintGraphEditor.get_graph_editor(B.find_event_graph(bp)).list_all_nodes():
  if B.get_node_reference(n)=='KismetSystemLibrary.PrintString':b.value(n,'Duration',7)
 assert B.compile_blueprint(bp);E.save_loaded_asset(bp,False)
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/material-overrides.json'),'w') as f:json.dump(report,f,indent=2)
u.log('RE_MATERIAL_OVERRIDES '+json.dumps(report))
