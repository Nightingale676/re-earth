"""One readable story overlay, persistent chapter goal and objective-led minimap route."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints';hud=E.load_asset(ROOT+'/BP_ValleyHUD');campaign=E.load_asset(ROOT+'/BP_RECampaign');assert campaign
if E.get_metadata_tag(hud,'REEarth.CampaignHUD')!='1':
 for name in ['StoryScreenWidth','StoryScreenHeight']:assert B.add_member_variable(hud,name,B.get_basic_type_by_name('float'))
 assert B.compile_blueprint(hud);q=Graph(hud);nodes=q.ed.list_all_nodes();event=next(n for n in nodes if B.get_node_reference(n).endswith('.ReceiveDrawHUD'))
 # Find every reachable screen-draw exit so the story overlay always draws last.
 tails=[];seen=set();stack=[event]
 while stack:
  n=stack.pop();key=n.get_path_name()
  if key in seen:continue
  seen.add(key)
  for pin in B.list_all_pins(n):
   name=str(P.get_pin_name(pin))
   if name not in ['then','else','Then_0','Then_1']:continue
   linked=P.list_connected_pins(pin)
   if linked:
    for link in linked:stack.append(P.get_owning_node(link))
   else:tails.append((n,name))
 assert tails,'No HUD exits found'
 old=P.list_connected_pins(b.pin(event,'then'));assert len(old)==1;P.break_pin_links(b.pin(event,'then'));prev=q.set(event,'StoryScreenWidth',expr=(event,'SizeX'));prev=q.set(prev,'StoryScreenHeight',expr=(event,'SizeY'));b.connect(prev,'then',P.get_owning_node(old[0]),str(P.get_pin_name(old[0])))
 draw=q.entry('DrawCampaign');assert B.compile_blueprint(hud)
 for node,name in tails:q.call((node,name),'DrawCampaign')
 actor=q.actor(draw,campaign.generated_class());valid=q.n('KismetSystemLibrary.IsValid');q.con(actor,valid,'Object');exists=q.branch(actor,valid);opened=q.branch((exists,'then'),q.external('ShowBriefing',campaign.generated_class(),actor))
 def field(name):return q.external(name,campaign.generated_class(),actor)
 def rect(prev,x,y,w,h,color):
  n=q.n('self.DrawRect');q.go(prev,n)
  for key,value in [('ScreenX',x),('ScreenY',y),('ScreenW',w),('ScreenH',h)]:
   if isinstance(value,(int,float)):b.value(n,key,value)
   else:q.con(value,n,key)
  b.value(n,'RectColor',color);return n
 def text(prev,body,x,y,scale=1,color='(R=0.94,G=0.95,B=0.87,A=1)'):
  n=q.n('self.DrawText');q.go(prev,n)
  if isinstance(body,str):b.value(n,'Text',body)
  else:q.con(body,n,'Text')
  for key,value in [('ScreenX',x),('ScreenY',y)]:
   if isinstance(value,(int,float)):b.value(n,key,value)
   else:q.con(value,n,key)
  b.value(n,'Scale',scale);b.value(n,'TextColor',color);return n
 left=q.sub(q.mul(q.var('StoryScreenWidth'),q.lit(.5)),q.lit(440));top=q.sub(q.mul(q.var('StoryScreenHeight'),q.lit(.5)),q.lit(170))
 prev=rect((opened,'then'),0,0,q.var('StoryScreenWidth'),q.var('StoryScreenHeight'),'(R=0.006,G=0.013,B=0.017,A=0.9)');prev=rect(prev,left,top,880,340,'(R=0.022,G=0.061,B=0.061,A=1)');prev=rect(prev,left,top,5,340,'(R=0.75,G=0.57,B=0.27,A=1)');prev=text(prev,'PROJECT RE:EARTH  |  NEW DAWN',q.add(left,q.lit(30)),q.add(top,q.lit(22)),.8,'(R=0.73,G=0.8,B=0.65,A=1)');prev=text(prev,field('PageTitle'),q.add(left,q.lit(30)),q.add(top,q.lit(51)),1.6);prev=text(prev,field('PageBody'),q.add(left,q.lit(30)),q.add(top,q.lit(101)),1.05)
 footer=q.ss(q.op('Less_IntInt',field('PageIndex'),q.lit(2)),'ENTER: continue  |  N: skip briefing','ENTER: return to the valley  |  N: close journal');text(prev,footer,q.add(left,q.lit(30)),q.add(top,q.lit(298)),.9,'(R=0.91,G=0.73,B=0.37,A=1)')
 prev=rect((opened,'else'),22,246,650,70,'(R=0.018,G=0.045,B=0.047,A=0.94)');prev=text(prev,field('ChapterTitle'),38,257,.98,'(R=0.91,G=0.74,B=0.39,A=1)');text(prev,field('Objective'),38,282,.82)
 for n in nodes:
  if B.get_node_reference(n)=='self.DrawText':
   try:
    if float(P.get_pin_value(b.pin(n,'ScreenY')))==112:b.value(n,'Text','H: ECHO advice  |  N: story journal')
   except:pass
 q.save(tag='REEarth.CampaignHUD');assert E.save_loaded_asset(hud,False)
# Route to the current chapter objective, while all repairs remain freely accessible.
if E.get_metadata_tag(hud,'REEarth.StoryRoute')!='1':
 q=Graph(hud);nodes=q.ed.list_all_nodes();allsites=next(n for n in nodes if B.get_node_reference(n)=='GameplayStatics.GetAllActorsOfClass' and 'BP_RestorationSite' in P.get_pin_value(b.pin(n,'ActorClass')))
 old=P.list_connected_pins(b.pin(allsites,'then'));assert len(old)==1;P.break_pin_links(b.pin(allsites,'then'));story=q.actor(allsites,campaign.generated_class());query=q.n('GameplayStatics.GetAllActorsWithTag');q.go(story,query);name=q.n('KismetStringLibrary.Conv_StringToName');q.con(q.external('TargetTag',campaign.generated_class(),story),name,'InString');q.con(name,query,'Tag');b.connect(query,'then',P.get_owning_node(old[0]),str(P.get_pin_name(old[0])))
 route=None
 for n in nodes:
  if B.get_node_reference(n)=='GameplayStatics.FindNearestActor':
   origin=P.list_connected_pins(b.pin(n,'Origin'))
   if origin and B.get_node_reference(P.get_owning_node(origin[0])).endswith('.K2_GetActorLocation'):route=n;break
 assert route;P.break_pin_links(b.pin(route,'ActorsToCheck'));q.con((query,'OutActors'),route,'ActorsToCheck')
 length=next(n for n in nodes if B.get_node_reference(n)=='KismetArrayLibrary.Array_Length' and any(P.get_owning_node(p)==allsites for p in P.list_connected_pins(b.pin(n,'TargetArray'))));P.break_pin_links(b.pin(length,'TargetArray'));q.con((query,'OutActors'),length,'TargetArray')
 for n in nodes:
  if B.get_node_reference(n)=='KismetStringLibrary.Concat_StrStr' and P.get_pin_value(b.pin(n,'A'))=='Nearest repair: ':b.value(n,'A','Story destination: ')
 q.save(tag='REEarth.StoryRoute');assert E.save_loaded_asset(hud,False)
u.log('RE_CAMPAIGN_HUD SUCCESS')

