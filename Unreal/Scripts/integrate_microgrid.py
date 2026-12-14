"""Place the microgrid, replace the simple POWER repair and switch the HUD by region."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import grid_layout as layout,blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley';L=u.get_editor_subsystem(u.LevelEditorSubsystem);ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
grid=E.load_asset(ROOT+'/Blueprints/BP_MicrogridController');manager=E.load_asset(ROOT+'/Blueprints/BP_REProgressManager');assert grid and manager
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');layout.static_scene()
for bp,label,location in [(grid,'Silent Grid microgrid controller',u.Vector(*layout.BASE)),(manager,'Restoration checkpoint manager',u.Vector(0,0,0))]:
 if not any(a.get_class()==bp.generated_class() for a in ACT.get_all_level_actors()):a=ACT.spawn_actor_from_class(bp.generated_class(),location);a.set_actor_label(label)
for a in ACT.get_all_level_actors():
 if a.get_class().get_name()=='BP_RestorationSite_C':
  outcome=str(a.get_editor_property('Outcome'))
  if 'MICROGRID RESTORED' in outcome:ACT.destroy_actor(a)
  elif 'HABITAT RESTORED' in outcome:a.set_editor_property('tags',[u.Name('HabitatProblem')])
 if isinstance(a,u.TextRenderActor) and a.get_actor_label()=='FloodPuzzle: Storage sign':a.text_render.set_text('STEPWELL ELECTRIC PUMP\nPOWER FEED: SILENT GRID\n16,000 L LIMIT - WATCH OVERFLOW')
if not any(u.Name('GridProblem') in a.tags for a in ACT.get_all_level_actors()):
 x,y=layout.POINTS['Breaker'];marker=ACT.spawn_actor_from_class(E.load_asset(ROOT+'/Blueprints/BP_RestorationSite').generated_class(),u.Vector(x,y,layout.ground(x,y)+10));marker.set_actor_label('PROBLEM: Silent Grid outage');marker.set_editor_property('tags',[u.Name('GridProblem')]);marker.set_editor_property('auto_receive_input',u.AutoReceiveInput.DISABLED);marker.set_actor_hidden_in_game(True);marker.set_actor_enable_collision(False)
assert L.save_current_level()
hud=E.load_asset(ROOT+'/Blueprints/BP_ValleyHUD');q=Graph(hud);nodes=q.ed.list_all_nodes();event=next(n for n in nodes if any(str(P.get_pin_name(p))=='SizeX' for p in B.list_all_pins(n)))
x,y=layout.POINTS['Breaker'];sy=50+(10000-x)*230.4/20000;offset=(y+10000)*230.4/20000
for node in nodes:
 ref=B.get_node_reference(node)
 if ref=='KismetMathLibrary.MakeVector':
  try:
   if abs(float(P.get_pin_value(b.pin(node,'X')))+5700)<.01 and abs(float(P.get_pin_value(b.pin(node,'Y')))+3500)<.01:b.value(node,'X',x);b.value(node,'Y',y);b.value(node,'Z',layout.ground(x,y)+10)
  except:pass
 if ref not in ['self.DrawRect','self.DrawText']:continue
 try:old=float(P.get_pin_value(b.pin(node,'ScreenY')))
 except:continue
 isdot=ref=='self.DrawRect' and abs(old-(50+15700*230.4/20000-4))<.01
 islabel=ref=='self.DrawText' and P.get_pin_value(b.pin(node,'Text'))=='POWER'
 if isdot or islabel:
  position=q.n('KismetMathLibrary.MapRangeUnclamped');q.con((event,'SizeX'),position,'Value');off=offset-(4 if isdot else 28)
  for k,v in [('InRangeA',0),('InRangeB',10000),('OutRangeA',off-260),('OutRangeB',10000+off-260)]:b.value(position,k,v)
  q.con(position,node,'ScreenX');b.value(node,'ScreenY',sy-(4 if isdot else 17))
if E.get_metadata_tag(hud,'REEarth.MicrogridHUD')!='1':
 legend=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and P.get_pin_value(b.pin(n,'Text'))=='RED repair | GREEN restored');floodframe=next(n for n in nodes if B.get_node_reference(n)=='self.DrawRect' and float(P.get_pin_value(b.pin(n,'ScreenY')))==540)
 P.break_pin_links(b.pin(legend,'then'));progress=q.actor(legend,manager.generated_class());notice=q.external('Message',manager.generated_class(),progress);save_text=q.n('self.DrawText');q.go(progress,save_text)
 for k,v in [('ScreenX',38),('ScreenY',120),('Scale',.68),('TextColor','(R=0.55,G=0.85,B=0.75,A=1)')]:b.value(save_text,k,v)
 q.con(notice,save_text,'Text');actor=q.actor(save_text,grid.generated_class());pawn=q.n('GameplayStatics.GetPlayerPawn');distance=q.n('Actor.GetDistanceTo');q.con(actor,distance,'self');q.con(pawn,distance,'OtherActor');check=q.branch(actor,q.op('Less_DoubleDouble',distance,q.lit(3600)));q.go((check,'else'),floodframe)
 frame=q.n('self.DrawRect');q.go((check,'then'),frame)
 for k,v in [('ScreenX',22),('ScreenY',540),('ScreenW',940),('ScreenH',166),('RectColor','(R=0.015,G=0.04,B=0.055,A=0.96)')]:b.value(frame,k,v)
 def data(name):return q.external(name,grid.generated_class(),actor)
 def draw(prev,text,y,scale=.9):
  n=q.n('self.DrawText');q.go(prev,n)
  for k,v in [('ScreenX',38),('ScreenY',y),('Scale',scale),('TextColor','(R=0.88,G=0.96,B=0.86,A=1)')]:b.value(n,k,v)
  if isinstance(text,str):b.value(n,'Text',text)
  else:q.con(text,n,'Text')
  return n
 title=q.ss(data('IsComplete'),'MICROGRID COMMISSIONED',q.ss(data('GridConnected'),'SILENT GRID | BUS LIVE','SILENT GRID | BREAKER ISOLATED'));row=draw(frame,title,550,1.05)
 row=draw(row,q.ss(data('GridConnected'),data('HUDStatus'),'Isolated: wire the safe path and return to the breaker before any service can receive power.'),575,.9);row=draw(row,data('ServiceStatus'),597,.87)
 for i in [0,1]:
  cut=q.n('KismetStringLibrary.GetSubstring');q.con(data('Message'),cut,'SourceString');b.value(cut,'StartIndex',112*i);b.value(cut,'Length',112);row=draw(row,cut,619+i*19,.83)
 row=draw(row,'E nearby: breaker / selectors / load switches | Y: reset unfinished grid | F5: save',661,.83)
 draw(row,'GOAL: keep pump + food powered through 23s of cloud. Protect food below 5 C; shed lamps.',684,.85)
 E.set_metadata_tag(hud,'REEarth.MicrogridHUD','1')
q.save();u.log('RE_MICROGRID_WORLD SUCCESS')
