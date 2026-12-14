"""Bind ECHO to the possessed explorer's input stack and explicitly enable advisor input."""
import unreal as u,sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;ROOT='/Game/REEarth/Valley/Blueprints';advisor=E.load_asset(ROOT+'/BP_ECHOAdvisor');pawn=E.load_asset(ROOT+'/BP_ValleyExplorer')
if E.get_metadata_tag(pawn,'REEarth.ECHOKey')!='1':
 q=Graph(pawn);h=q.event('Key|H');h.set_editor_property('consume_input',False);actor=q.actor((h,'Pressed'),advisor.generated_class());valid=q.n('KismetSystemLibrary.IsValid');q.con(actor,valid,'Object');test=q.branch(actor,valid);call=q.ed.add_call_function_node(advisor.generated_class().get_path_name()+':AskAdvisor');q.go((test,'then'),call);q.con(actor,call,'self');q.save(tag='REEarth.ECHOKey');assert E.save_loaded_asset(pawn,False)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');ad=next(a for a in A.get_all_level_actors() if a.get_class()==advisor.generated_class());ad.set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0);assert L.save_current_level();mode=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_world_settings().get_editor_property('default_game_mode');assert u.get_default_object(mode).get_editor_property('default_pawn_class')==pawn.generated_class()
json.dump({'result':'PASS','binding':'possessed BP_ValleyExplorer H key -> BP_ECHOAdvisor.AskAdvisor','advisor_auto_input':str(ad.get_editor_property('auto_receive_input'))},open(os.path.join(os.path.dirname(__file__),'../Validation/art/echo-input.json'),'w'),indent=2)
# Regenerate the separate grid feedback view from the final input-enabled main map.
import grid_layout
start=next(a for a in A.get_all_level_actors() if isinstance(a,u.PlayerStart));x,y=grid_layout.POINTS['Breaker'];start.set_actor_location(u.Vector(x-170,y,grid_layout.ground(x,y)+140),False,True);A.spawn_actor_from_class(E.load_asset(ROOT+'/BP_FreshStartCapture').generated_class(),u.Vector());assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/GridFeedbackValidation');u.log('RE_ECHO_INPUT SUCCESS')
