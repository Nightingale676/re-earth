"""Use the checkpoint manager as one source of truth for counter and marker status."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints'
hud=E.load_asset(ROOT+'/BP_ValleyHUD');q=Graph(hud);nodes=q.ed.list_all_nodes();manager=E.load_asset(ROOT+'/BP_REProgressManager').generated_class()
if E.get_metadata_tag(hud,'REEarth.UnifiedRepairStatus')!='1':
 frame=next(n for n in nodes if B.get_node_reference(n)=='self.DrawRect' and float(P.get_pin_value(b.pin(n,'ScreenY')))==22);old=P.list_connected_pins(b.pin(frame,'execute'));assert len(old)==1;prev=(P.get_owning_node(old[0]),str(P.get_pin_name(old[0])));P.break_pin_links(b.pin(frame,'execute'));query=q.actor(prev,manager);q.go(query,frame)
 flags={key:q.external(key,manager,query) for key in ['CachedFlood','CachedGrid','CachedHabitat']}
 for label,key in [('FLOOD','CachedFlood'),('POWER','CachedGrid'),('HABITAT','CachedHabitat')]:
  text=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and P.get_pin_value(b.pin(n,'Text'))==label);dot=P.get_owning_node(P.list_connected_pins(b.pin(text,'execute'))[0]);assert B.get_node_reference(dot)=='self.DrawRect';color=P.get_owning_node(P.list_connected_pins(b.pin(dot,'RectColor'))[0]);assert B.get_node_reference(color)=='KismetMathLibrary.SelectColor';P.break_pin_links(b.pin(color,'bPickA'));q.con(q.neg(flags[key]),color,'bPickA');b.value(color,'A','(R=1,G=0.02,B=0.01,A=1)');b.value(color,'B','(R=0.12,G=0.8,B=0.26,A=1)');b.value(dot,'ScreenW',10);b.value(dot,'ScreenH',10)
  b.value(text,'Text','');q.con(q.ss(flags[key],label+' DONE',label+' !'),text,'Text');q.con(color,text,'TextColor');b.value(text,'Scale',.75)
 count=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and float(P.get_pin_value(b.pin(n,'ScreenY')))==66);completed=None
 for f in flags.values():
  amount=q.select(f,q.lit(1),q.lit(0));completed=amount if completed is None else q.add(completed,amount)
 P.break_pin_links(b.pin(count,'Text'));q.con(q.cat('Damaged sites remaining: ',q.integer(q.sub(q.lit(3),completed))),count,'Text')
 legend=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and P.get_pin_value(b.pin(n,'Text'))=='RED repair | GREEN restored');b.value(legend,'Text','! / RED = REPAIR | GREEN = DONE');b.value(legend,'Scale',.72)
 assert B.compile_blueprint(hud);E.set_metadata_tag(hud,'REEarth.UnifiedRepairStatus','1');assert E.save_loaded_asset(hud,False)
# Compile/save the real game mode too, then audit the class used by the normal map.
gamemode=E.load_asset(ROOT+'/BP_ValleyGameMode');assert B.compile_blueprint(gamemode);assert E.save_loaded_asset(gamemode,False)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();mode=world.get_world_settings().get_editor_property('default_game_mode');actual=u.get_default_object(mode).get_editor_property('hud_class');assert actual==hud.generated_class(),actual.get_path_name()
json.dump({'result':'PASS','map':'NewDawnValley','hud_class':actual.get_path_name(),'source_of_truth':'BP_REProgressManager CachedFlood/CachedGrid/CachedHabitat','explicit_marker_labels':True},open(os.path.join(os.path.dirname(__file__),'../Validation/art/unified-repair-status.json'),'w'),indent=2);u.log('RE_UNIFIED_STATUS SUCCESS '+actual.get_path_name())
