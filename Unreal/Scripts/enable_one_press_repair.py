"""Keep nearest-target E selection, but complete its entire restoration in one press."""
import unreal as u, os, sys, json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary; B=u.BlueprintEditorLibrary; P=u.BlueprintGraphPinLibrary
ROOT='/Game/REEarth/Valley/Blueprints'
manager=E.load_asset(ROOT+'/BP_REProgressManager').generated_class()
results=[]
for name,actions,restore in [
 ('BP_FloodController',['InteractDrain','SelectStreet','SelectWetland','SelectPoweredStorage'],'RestoreCompleted'),
 ('BP_MicrogridController',['InteractBreaker','TurnA','TurnB','TurnC','TogglePump','ToggleLamps','ToggleCold'],'RestoreCommissioned')]:
 bp=E.load_asset(ROOT+'/'+name);q=Graph(bp)
 if E.get_metadata_tag(bp,'REEarth.OnePressRepair')!='1':
  entry=q.entry('QuickRepair');assert B.compile_blueprint(bp)
  restored=q.call(entry,restore)
  actor=q.actor(restored,manager)
  call=q.ed.add_call_function_node(manager.get_path_name()+':RefreshProgress');q.go(actor,call);q.con(actor,call,'self')
  for action in actions:
   matches=[n for n in q.ed.list_all_nodes() if B.get_node_reference(n)=='self.'+action]
   assert len(matches)==1,(action,len(matches))
   target=matches[0];incoming=P.list_connected_pins(b.pin(target,'execute'));assert len(incoming)==1
   source=incoming[0];P.break_pin_links(b.pin(target,'execute'))
   q.call((P.get_owning_node(source),str(P.get_pin_name(source))),'QuickRepair')
  q.save(tag='REEarth.OnePressRepair')
 for action in actions:
  target=next(n for n in q.ed.list_all_nodes() if B.get_node_reference(n)=='self.'+action)
  assert not P.list_connected_pins(b.pin(target,'execute'))
 results.append({'controller':name,'input_actions_redirected':len(actions)})
# Change only the nearby E prompt; keep the HUD, world and all other systems intact.
bp=E.load_asset(ROOT+'/BP_REExperience');q=Graph(bp)
for node in q.ed.list_all_nodes():
 for pin in B.list_all_pins(node):
  value=P.get_pin_value(pin)
  if isinstance(value,str) and value.startswith('E - ') and any(word in value.lower() for word in ['intake','outlet','storage pump','microgrid breaker','selector','feeder','access lights','cold storage']):
   assert P.set_pin_value(pin,'E - Repair this site')
q.save(tag='REEarth.OnePressRepair')
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
cdo=u.get_default_object(manager); cdo.set_editor_property('SaveEnabled',False);cdo.set_editor_property('HasLoaded',True)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
# Disable disk writes while exercising real compiled events in the editor world.
progress=next(a for a in A.get_all_level_actors() if a.get_class()==manager)
assert not progress.get_editor_property('SaveEnabled') and progress.get_editor_property('HasLoaded')
for name in ['BP_FloodController','BP_MicrogridController']:
 cls=E.load_asset(ROOT+'/'+name).generated_class();a=next(a for a in A.get_all_level_actors() if a.get_class()==cls)
 assert not a.get_editor_property('IsComplete')
 a.call_method('QuickRepair');assert a.get_editor_property('IsComplete')
 field='CachedFlood' if name=='BP_FloodController' else 'CachedGrid'
 assert progress.get_editor_property(field),field
 a.call_method('QuickRepair');assert a.get_editor_property('IsComplete')
 results.append({'controller':name,'one_press_complete':True,'minimap_cached_flag':True,'repeat_safe':True})
# Discard the test world; no saved checkpoint or level-instance defaults are changed.
assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
json.dump({'result':'PASS','cases':results},open(os.path.join(os.path.dirname(__file__),'../Validation/art/one-press-repair.json'),'w'),indent=2)
u.log('RE_ONE_PRESS_REPAIR SUCCESS')
