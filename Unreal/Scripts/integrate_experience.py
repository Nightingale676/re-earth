"""Connect the one nearest target to input and a compact HUD prompt."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints'
experience=E.load_asset(ROOT+'/BP_REExperience');assert experience;cls=experience.generated_class()
def guard(q,target,ident=None):
 incoming=P.list_connected_pins(b.pin(target,'execute'));assert len(incoming)==1
 source=incoming[0];prev=(P.get_owning_node(source),str(P.get_pin_name(source)));P.break_pin_links(b.pin(target,'execute'))
 actor=q.actor(prev,cls);selected=q.external('CurrentTargetId',cls,actor)
 if ident is None:
  equal=q.n('KismetMathLibrary.EqualEqual_IntInt');q.con(selected,equal,'A');q.con(q.var('HintId'),equal,'B')
  # Identity -1 is never usable; positive IDs are assigned in the map.
  positive=q.n('KismetMathLibrary.GreaterEqual_IntInt');q.con(q.var('HintId'),positive,'A');b.value(positive,'B',0);condition=q.both(equal,positive)
 else:condition=q.eq(selected,ident)
 check=q.branch(actor,condition);q.go((check,'then'),target)
for name,actions in [('BP_FloodController',{'InteractDrain':100,'SelectStreet':101,'SelectWetland':102,'SelectPoweredStorage':103}),('BP_MicrogridController',{'InteractBreaker':200,'TurnA':201,'TurnB':202,'TurnC':203,'TogglePump':204,'ToggleLamps':205,'ToggleCold':206})]:
 bp=E.load_asset(ROOT+'/'+name)
 if E.get_metadata_tag(bp,'REEarth.NearestInput')=='1':continue
 q=Graph(bp)
 for action,ident in actions.items():
  matches=[n for n in q.ed.list_all_nodes() if B.get_node_reference(n)=='self.'+action];assert len(matches)==1,(action,len(matches));guard(q,matches[0],ident)
 q.save(tag='REEarth.NearestInput')
for path in ['/Game/REEarth/Blueprints/BP_FieldMarker',ROOT+'/BP_RestorationSite']:
 bp=E.load_asset(path)
 if E.get_metadata_tag(bp,'REEarth.NearestInput')=='1':continue
 q=Graph(bp);show=next(n for n in q.ed.list_all_nodes() if B.get_node_reference(n).endswith('.PrintString'));guard(q,show);q.save(tag='REEarth.NearestInput')
hud=E.load_asset(ROOT+'/BP_ValleyHUD')
if E.get_metadata_tag(hud,'REEarth.NearbyPrompt')!='1':
 q=Graph(hud);nodes=q.ed.list_all_nodes();save=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and float(P.get_pin_value(b.pin(n,'ScreenY')))==94);following=P.list_connected_pins(b.pin(save,'then'));assert len(following)==1;nextnode=P.get_owning_node(following[0]);nextpin=str(P.get_pin_name(following[0]));P.break_pin_links(b.pin(save,'then'));actor=q.actor(save,cls);ident=q.external('CurrentTargetId',cls,actor);active=q.n('KismetMathLibrary.GreaterEqual_IntInt');q.con(ident,active,'A');b.value(active,'B',0);check=q.branch(actor,active);b.connect(check,'else',nextnode,nextpin)
 event=next(n for n in nodes if B.get_node_reference(n).endswith('.ReceiveDrawHUD'));width=q.n('KismetMathLibrary.Conv_IntToDouble');q.con((event,'SizeX'),width,'InInt');left=q.sub(q.mul(width,q.lit(.5)),q.lit(230));frame=q.n('self.DrawRect');q.go((check,'then'),frame);q.con(left,frame,'ScreenX')
 for k,v in [('ScreenY',486),('ScreenW',460),('ScreenH',38),('RectColor','(R=0.018,G=0.055,B=0.05,A=0.94)')]:b.value(frame,k,v)
 text=q.n('self.DrawText');q.go(frame,text);q.con(q.add(left,q.lit(15)),text,'ScreenX');q.con(q.external('PromptText',cls,actor),text,'Text')
 for k,v in [('ScreenY',497),('Scale',.95),('TextColor','(R=0.95,G=0.97,B=0.9,A=1)')]:b.value(text,k,v)
 b.connect(text,'then',nextnode,nextpin);q.save(tag='REEarth.NearbyPrompt')
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
if not any(a.get_class()==cls for a in A.get_all_level_actors()):
 a=A.spawn_actor_from_class(cls,u.Vector());a.set_actor_label('RE Experience - proximity and audio')
assert L.save_current_level();u.log('RE_EXPERIENCE_INTEGRATION SUCCESS')


