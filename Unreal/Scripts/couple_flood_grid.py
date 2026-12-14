"""Couple only the electric pump to grid power; gravity drainage remains usable offline."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary
bp=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_FloodController')
if E.get_metadata_tag(bp,'REEarth.GridCoupled')=='1':u.log('RE_FLOOD_GRID ALREADY_COUPLED');raise SystemExit
assert B.add_member_variable(bp,'PumpPowerAvailable',B.get_basic_type_by_name('bool'));assert B.compile_blueprint(bp)
q=Graph(bp);nodes=q.ed.list_all_nodes();count=0
for node in nodes:
 if B.get_node_reference(node) not in ['set self.PumpCourtyardFlow','set self.PumpWetlandFlow']:continue
 name='PumpCourtyardFlow' if B.get_node_reference(node).endswith('PumpCourtyardFlow') else 'PumpWetlandFlow';p=b.pin(node,name);links=P.list_connected_pins(p)
 if not links:continue
 source=links[0];owner=P.get_owning_node(source);output=str(P.get_pin_name(source));gate=q.select(q.var('PumpPowerAvailable'),(owner,output),q.lit(0));P.break_pin_links(p);q.con(gate,node,name);count+=1
assert count==2,count
restore=q.entry('RestoreCompleted');prev=restore
for name,value in {'DrainInspected':True,'DrainCleared':True,'IsComplete':True,'Outlet':0,'CourtyardLitres':0.,'StreetLitres':0.,'StoredLitres':6000.,'WetlandLitres':114000.}.items():prev=q.set(prev,name,value=value)
prev=q.visible(prev,'Debris',q.neg(q.var('IsComplete')));prev=q.say(prev,'Saved restoration: New Dawn is dry, with rainwater retained for irrigation.','FLOOD');q.destroy_tag(prev,'FloodProblem')
powered=q.entry('SelectPoweredStorage');check=q.branch(powered,q.either(q.var('PumpPowerAvailable'),q.var('IsComplete')));q.call((check,'then'),'SelectStorage');q.say(q.arm(check,'else'),'PUMP OFFLINE: restore the POWER microgrid and enable its irrigation feeder. Gravity drainage to the wetland still works.','FLOOD')
assert B.compile_blueprint(bp)
for node in nodes:
 if B.get_node_reference(node)!='self.SelectStorage':continue
 links=P.list_connected_pins(b.pin(node,'execute'))
 if not links:continue
 src=links[0];P.break_pin_links(b.pin(node,'execute'));call=q.n('self.SelectPoweredStorage');b.connect(P.get_owning_node(src),str(P.get_pin_name(src)),call,'execute')
q.save(tag='REEarth.GridCoupled')
u.log('RE_FLOOD_GRID SUCCESS')
