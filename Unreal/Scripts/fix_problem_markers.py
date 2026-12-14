"""Repair problem-marker transforms and derive minimap colour from live tags."""
import unreal as u,sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic,flood_layout,grid_layout
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem);ROOT='/Game/REEarth/Valley/Blueprints'
site=E.load_asset(ROOT+'/BP_RestorationSite');ic.component(site,u.SceneComponent,'ProblemRoot');assert B.compile_blueprint(site);assert E.save_loaded_asset(site,False)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');locations={'FloodProblem':(*flood_layout.POINTS['Drain'],flood_layout.ground(*flood_layout.POINTS['Drain'])+10),'GridProblem':(*grid_layout.POINTS['Breaker'],grid_layout.ground(*grid_layout.POINTS['Breaker'])+10),'HabitatProblem':(2400,3300,flood_layout.ground(2400,3300)+8)};rows=[]
for a in A.get_all_level_actors():
 for tag,pos in locations.items():
  if u.Name(tag) in a.tags:
   old=a.get_actor_location();assert a.root_component,tag;a.root_component.set_mobility(u.ComponentMobility.MOVABLE);a.set_actor_location(u.Vector(*pos),False,True);assert (a.get_actor_location()-u.Vector(*pos)).length()<1,tag;rows.append({'tag':tag,'old':[old.x,old.y,old.z],'new':list(pos)})
assert L.save_current_level()
hud=E.load_asset(ROOT+'/BP_ValleyHUD')
if E.get_metadata_tag(hud,'REEarth.TagMarkerColors')!='1':
 q=Graph(hud);nodes=q.ed.list_all_nodes()
 for label,tag in [('FLOOD','FloodProblem'),('POWER','GridProblem'),('HABITAT','HabitatProblem')]:
  text=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and P.get_pin_value(b.pin(n,'Text'))==label);dot=P.get_owning_node(P.list_connected_pins(b.pin(text,'execute'))[0]);assert B.get_node_reference(dot)=='self.DrawRect';color=P.get_owning_node(P.list_connected_pins(b.pin(dot,'RectColor'))[0]);assert B.get_node_reference(color)=='KismetMathLibrary.SelectColor'
  old=P.list_connected_pins(b.pin(dot,'execute'));assert len(old)==1;prev=(P.get_owning_node(old[0]),str(P.get_pin_name(old[0])));P.break_pin_links(b.pin(dot,'execute'));query=q.n('GameplayStatics.GetAllActorsWithTag');b.value(query,'Tag',tag);q.go(prev,query);q.go(query,dot);length=q.n('KismetArrayLibrary.Array_Length');q.con((query,'OutActors'),length,'TargetArray');active=q.n('KismetMathLibrary.Greater_IntInt');q.con(length,active,'A');b.value(active,'B',0);P.break_pin_links(b.pin(color,'bPickA'));q.con(active,color,'bPickA');b.value(color,'A','(R=1,G=0.06,B=0.015,A=1)');b.value(color,'B','(R=0.15,G=0.9,B=0.35,A=1)')
 q.save(tag='REEarth.TagMarkerColors')
json.dump({'result':'PASS','marker_positions':rows,'color_source':'existence of unresolved problem tag'},open(os.path.join(os.path.dirname(__file__),'../Validation/art/fresh-markers.json'),'w'),indent=2);u.log('RE_FRESH_MARKERS SUCCESS '+json.dumps(rows))

import prepare_fresh_start_validation

