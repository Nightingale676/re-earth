"""Give legacy field-note actors a real transform and repair their authored positions."""
import unreal as u,sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic
from build_valley import ground
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
bp=E.load_asset('/Game/REEarth/Blueprints/BP_FieldMarker')
if E.get_metadata_tag(bp,'REEarth.RealRoot')!='1':
 ic.component(bp,u.SceneComponent,'MarkerRoot');assert B.compile_blueprint(bp);E.set_metadata_tag(bp,'REEarth.RealRoot','1');E.save_loaded_asset(bp,False)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');coords={'RESEARCH OVERLOOK':(-7850,6150),'NEW DAWN COURTYARD':(-3900,2300),'THE SILENT GRID':(-4200,-3900),'FORGOTTEN FOREST':(5800,3100)};positions={}
for a in A.get_all_level_actors():
 if a.get_class().get_name()=='BP_FieldMarker_C':
  title=str(a.get_editor_property('FieldNote')).split('\n')[0];x,y=coords[title];p=(x,y,ground(x,y)+80);a.set_actor_location(u.Vector(*p),False,True);positions[a.get_editor_property('HintId')]=p
assert L.save_current_level()
exp=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_REExperience');nodes=u.BlueprintGraphEditor.get_graph_editor(B.find_event_graph(exp)).list_all_nodes()
def source(n,p):return P.get_owning_node(P.list_connected_pins(b.pin(n,p))[0])
for n in nodes:
 if B.get_node_reference(n)=='set self.CurrentTargetId':
  ident=int(P.get_pin_value(b.pin(n,'CurrentTargetId')))
  if ident in positions:
   best=source(n,'execute');score=source(best,'BestDistance');distance=source(score,'A');point=source(distance,'V2')
   for key,val in zip(['X','Y','Z'],positions[ident]):b.value(point,key,val)
assert B.compile_blueprint(exp);E.save_loaded_asset(exp,False)
path=os.path.join(os.path.dirname(__file__),'../Validation/art/experience-targets.json');data=json.load(open(path))
for d in data:
 if d['id'] in positions:d['position']=positions[d['id']]
json.dump(data,open(path,'w'),indent=2);u.log('RE_MARKER_ROOT SUCCESS')
