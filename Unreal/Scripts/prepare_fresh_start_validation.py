import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');actors=A.get_all_level_actors()
for cls in ['BP_FloodController_C','BP_MicrogridController_C']:assert not next(a for a in actors if a.get_class().get_name()==cls).get_editor_property('IsComplete')
for tag in ['FloodProblem','GridProblem','HabitatProblem']:assert sum(u.Name(tag) in a.tags for a in actors)==1,tag

for tag,x,y in [('FloodProblem',-5000,1700),('GridProblem',-4800,-3200),('HabitatProblem',2400,3300)]:
 a=next(a for a in actors if u.Name(tag) in a.tags);p=a.get_actor_location();assert abs(p.x-x)<1 and abs(p.y-y)<1,(tag,p)
path='/Game/REEarth/Valley/Blueprints/BP_FreshStartCapture';bp=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/REEarth/Valley/Blueprints/BP_RuntimeCapture',path)
for n in u.BlueprintGraphEditor.get_graph_editor(B.find_event_graph(bp)).list_all_nodes():
 if B.get_node_reference(n)=='KismetSystemLibrary.ExecuteConsoleCommand':b.value(n,'Command','HighResShot 1280x720 filename='+os.path.abspath(os.path.join(os.path.dirname(__file__),'../Validation/art/fresh-start-preview.png')).replace('\\','/'))
assert B.compile_blueprint(bp);E.save_loaded_asset(bp,False);A.spawn_actor_from_class(bp.generated_class(),u.Vector());assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/FreshStartValidation');u.log('RE_FRESH_VALIDATION READY')

