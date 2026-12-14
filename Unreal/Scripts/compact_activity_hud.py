"""Keep full instructions only for nearby unfinished activities."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints';hud=E.load_asset(ROOT+'/BP_ValleyHUD')
if E.get_metadata_tag(hud,'REEarth.CompactActivities')!='1':
 q=Graph(hud);nodes=q.ed.list_all_nodes();flood=next(n for n in nodes if B.get_node_reference(n)=='GameplayStatics.GetActorOfClass' and 'BP_FloodController' in P.get_pin_value(b.pin(n,'ActorClass')));grid=next(n for n in nodes if B.get_node_reference(n)=='GameplayStatics.GetActorOfClass' and 'BP_MicrogridController' in P.get_pin_value(b.pin(n,'ActorClass')))
 floodframe=P.get_owning_node(P.list_connected_pins(b.pin(flood,'execute'))[0]);assert B.get_node_reference(floodframe)=='self.DrawRect'
 incoming=P.list_connected_pins(b.pin(floodframe,'execute'));following=P.list_connected_pins(b.pin(flood,'then'));assert incoming and following
 for node,pin in [(floodframe,'execute'),(floodframe,'then'),(flood,'execute'),(flood,'then')]:P.break_pin_links(b.pin(node,pin))
 for pin in incoming:b.connect(P.get_owning_node(pin),str(P.get_pin_name(pin)),flood,'execute')
 floodcls=E.load_asset(ROOT+'/BP_FloodController').generated_class();done=q.external('IsComplete',floodcls,flood);pawn=q.n('GameplayStatics.GetPlayerPawn');distance=q.n('Actor.GetDistanceTo');q.con(flood,distance,'self');q.con(pawn,distance,'OtherActor');near=q.op('Less_DoubleDouble',distance,q.lit(4000));check=q.branch(flood,q.both(q.neg(done),near));q.go((check,'then'),floodframe)
 for pin in following:b.connect(floodframe,'then',P.get_owning_node(pin),str(P.get_pin_name(pin)))
 gridcls=E.load_asset(ROOT+'/BP_MicrogridController').generated_class();gdone=q.external('IsComplete',gridcls,grid)
 frames=[n for n in nodes if B.get_node_reference(n)=='self.DrawRect' and float(P.get_pin_value(b.pin(n,'ScreenY')))==540 and n!=floodframe];assert len(frames)==1
 q.con(q.select(gdone,q.lit(88),q.lit(166)),frames[0],'ScreenH')
 service=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and float(P.get_pin_value(b.pin(n,'ScreenY')))==597);nextpins=P.list_connected_pins(b.pin(service,'then'));assert len(nextpins)==1;P.break_pin_links(b.pin(service,'then'));more=q.branch(service,q.neg(gdone));b.connect(more,'then',P.get_owning_node(nextpins[0]),str(P.get_pin_name(nextpins[0])))
 q.save(tag='REEarth.CompactActivities')
u.log('RE_COMPACT_HUD SUCCESS')
