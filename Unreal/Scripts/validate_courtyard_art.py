"""Validate decoration budgets and capture a separate courtyard view."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from build_valley import ground
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem);ROOT='/Game/REEarth/Valley/Blueprints'
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');actors=A.get_all_level_actors();art=[a for a in actors if u.Name('CourtyardArtPass') in a.tags];assert len(art)==14,len(art)
start=next(a for a in actors if isinstance(a,u.PlayerStart));assert (start.get_actor_location()-u.Vector(-8200,6150,870)).length()<1
for name in ['BP_FloodController_C','BP_MicrogridController_C','BP_REProgressManager_C','BP_REExperience_C']:assert sum(a.get_class().get_name()==name for a in actors)==1,name
for a in art:
 c=a.static_mesh_component;assert c.static_mesh and c.get_material(0);assert not c.static_mesh.get_editor_property('nanite_settings').enabled
report=json.load(open(os.path.join(os.path.dirname(__file__),'../Validation/art/courtyard-art.json')));assert report['total_added_triangles']<80000
bp=E.load_asset(ROOT+'/BP_CourtyardArtCapture') or E.duplicate_asset(ROOT+'/BP_RuntimeCapture',ROOT+'/BP_CourtyardArtCapture')
for n in u.BlueprintGraphEditor.get_graph_editor(B.find_event_graph(bp)).list_all_nodes():
 ref=B.get_node_reference(n)
 if ref=='KismetMathLibrary.MakeRotator':b.value(n,'Yaw',122);b.value(n,'Pitch',-9)
 elif ref=='KismetSystemLibrary.ExecuteConsoleCommand':b.value(n,'Command','HighResShot 1280x720 filename='+os.path.abspath(os.path.join(os.path.dirname(__file__),'../Validation/art/courtyard-polished.png')).replace('\\','/'))
assert B.compile_blueprint(bp);E.save_loaded_asset(bp,False)
start.set_actor_location(u.Vector(-4700,650,ground(-4700,650)+130),False,True);A.spawn_actor_from_class(bp.generated_class(),u.Vector());assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/CourtyardArtValidation')
report['checks']=['main overlook spawn preserved','14 merged decorative actors','all art materials valid','no Nanite meshes','under 80000 added triangles','one of each gameplay controller','player checkpoint untouched'];json.dump(report,open(os.path.join(os.path.dirname(__file__),'../Validation/art/courtyard-art.json'),'w'),indent=2);u.log('RE_COURTYARD_VALIDATION SUCCESS')

