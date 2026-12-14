import unreal as u,os,json
B=u.BlueprintEditorLibrary;E=u.EditorAssetLibrary;A=u.AssetToolsHelpers.get_asset_tools();ROOT='/Game/REEarth/Valley/Blueprints'
bp=E.load_asset(ROOT+'/BP_RESaveGame')
if not bp:
 f=u.BlueprintFactory();f.set_editor_property('parent_class',u.SaveGame);bp=A.create_asset('BP_RESaveGame',ROOT,u.Blueprint,f)
 for name,kind in [('FloodDone','bool'),('GridDone','bool'),('HabitatDone','bool'),('SchemaVersion','int')]:assert B.add_member_variable(bp,name,B.get_basic_type_by_name(kind))
 assert B.compile_blueprint(bp);u.get_default_object(bp.generated_class()).set_editor_property('SchemaVersion',1);E.save_loaded_asset(bp,False)
f=u.BlueprintFactory();f.set_editor_property('parent_class',u.Actor);probe=A.create_asset('BP_GridAPIProbe',ROOT,u.Blueprint,f);g=B.find_event_graph(probe);r={}
for ref in ['cast '+bp.generated_class().get_path_name(),'GameplayStatics.CreateSaveGameObject','GameplayStatics.LoadGameFromSlot','GameplayStatics.DoesSaveGameExist','GameplayStatics.SaveGameToSlot','KismetMathLibrary.FMod','Actor.SetActorTickInterval']:
 try:
  n=B.create_node_from_reference(g,ref,u.Vector2D(0,0));r[ref]=[str(u.BlueprintGraphPinLibrary.get_pin_name(p)) for p in B.list_all_pins(n)] if n else None
 except Exception as e:r[ref]=str(e)
r['pin_methods']=[k for k in dir(u.BlueprintGraphPinLibrary) if any(x in k for x in ['link','connect','owner','node'])]
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/grid-api.json'),'w') as f:json.dump(r,f,indent=2)
u.log('RE_GRID_API READY')
