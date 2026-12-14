"""Compile trained CART models to a runtime Blueprint environmental advisor.
No Python, external service or ML runtime is needed while playing.
"""
import unreal as u,sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph,blueprint
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints';MODEL=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/AI'))
defaults={'Advice':'Press H for local environmental advice.','Prediction':-1,'ModelConfidence':0.,'AdviceSource':'','Message':'','NextAskTime':0.}
bp=blueprint('BP_ECHOAdvisor',u.Actor,defaults)
if E.get_metadata_tag(bp,'REEarth.AdvisorBuilt')!='1':
 q=Graph(bp);entries={n:q.entry(n) for n in ['EvaluateWater','EvaluateGrid','AskAdvisor','PublishAdvice']};assert B.compile_blueprint(bp)
 floodcls=E.load_asset(ROOT+'/BP_FloodController').generated_class();gridcls=E.load_asset(ROOT+'/BP_MicrogridController').generated_class();managercls=E.load_asset(ROOT+'/BP_REProgressManager').generated_class()
 bools={'FloodDone','DrainInspected','DrainCleared','PumpPowerAvailable','IsComplete','Diagnosed','GridConnected','WiringCorrect','LoadPump','LoadCold','LoadLamps','Cloudy'}
 for kind,event,cls in [('water','EvaluateWater',floodcls),('grid','EvaluateGrid',gridcls)]:
  model=json.load(open(os.path.join(MODEL,kind+'_advisor.json')));query=q.actor(entries[event],cls);valid=q.n('KismetSystemLibrary.IsValid');q.con(query,valid,'Object');check=q.branch(query,valid);q.set((check,'else'),'Advice',value='ECHO cannot read this repair system yet.\nMove closer and try H again.');features=[]
  for name in model['features']:
   if name=='WiringCorrect':expr=q.both(q.eq(q.external('SelectorA',cls,query),1),q.both(q.eq(q.external('SelectorB',cls,query),2),q.eq(q.external('SelectorC',cls,query),1)))
   else:expr=q.external('IsComplete' if name=='FloodDone' else name,cls,query)
   features.append(q.select(expr,q.lit(1),q.lit(0)) if name in bools else expr)
  start=q.set((check,'then'),'AdviceSource',value=kind+' CART model v1')
  def export(t,prev):
   if 'feature' in t:
    test=q.branch(prev,q.op('LessEqual_DoubleDouble',features[t['feature']],q.lit(t['threshold'])));export(t['left'],(test,'then'));export(t['right'],(test,'else'))
   else:
    leaf=q.set(prev,'Prediction',value=t['prediction']);leaf=q.set(leaf,'ModelConfidence',value=t['confidence']);q.set(leaf,'Advice',value=model['hints'][t['prediction']])
  export(model['tree'],start)
 # Query on demand only, with a short repeat guard. No per-frame ML inference.
 ask=entries['AskAdvisor'];clock=q.n('GameplayStatics.GetTimeSeconds');ready=q.branch(ask,q.op('GreaterEqual_DoubleDouble',clock,q.var('NextAskTime')));prev=q.set((ready,'then'),'NextAskTime',expr=q.add(clock,q.lit(1)));flood=q.actor(prev,floodcls);grid=q.actor(flood,gridcls);pawn=q.n('GameplayStatics.GetPlayerPawn');valid=q.n('KismetSystemLibrary.IsValid');q.con(pawn,valid,'Object');check=q.branch(grid,valid);pos=q.n('Actor.K2_GetActorLocation');q.con(pawn,pos,'self')
 def distance(x,y,z=250):
  p=q.n('KismetMathLibrary.MakeVector');b.value(p,'X',x);b.value(p,'Y',y);b.value(p,'Z',z);d=q.n('KismetMathLibrary.Vector_Distance');q.con(pos,d,'V1');q.con(p,d,'V2');return d
 flooddone=q.external('IsComplete',floodcls,flood);griddone=q.external('IsComplete',gridcls,grid);bothdone=q.both(flooddone,griddone);complete=q.branch((check,'then'),bothdone);prev=q.set((complete,'then'),'Prediction',value=-1);prev=q.set(prev,'AdviceSource',value='authored habitat guidance');prev=q.set(prev,'Advice',value='Water and power are restored. Follow HABITAT if it is\nstill marked red; protect native plants and clear waste.');q.call(prev,'PublishAdvice')
 # Prefer the unfinished system; otherwise choose the closer one.
 choosegrid=q.either(q.both(flooddone,q.neg(griddone)),q.both(q.neg(griddone),q.op('Less_DoubleDouble',distance(-4800,-3200),distance(-4600,2000))));choice=q.branch((complete,'else'),choosegrid)
 for arm,event in [('then','EvaluateGrid'),('else','EvaluateWater')]:prev=q.call((choice,arm),event);q.call(prev,'PublishAdvice')
 publish=entries['PublishAdvice'];manager=q.actor(publish,managercls);valid=q.n('KismetSystemLibrary.IsValid');q.con(manager,valid,'Object');check=q.branch(manager,valid);prev=q.set_external((check,'then'),'NoticeText',managercls,manager,expr=q.cat('ECHO | Local AI advisor\n',q.var('Advice')));q.set_external(prev,'NoticeUntil',managercls,manager,expr=q.add(clock,q.lit(12)))
 h=q.event('Key|H');h.set_editor_property('consume_input',False);q.call((h,'Pressed'),'AskAdvisor');q.save(defaults,tag='REEarth.AdvisorBuilt');u.get_default_object(bp.generated_class()).set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0);E.save_loaded_asset(bp,False)
# Discoverability stays within the existing header; advice shares the single timed notice card.
hud=E.load_asset(ROOT+'/BP_ValleyHUD')
if E.get_metadata_tag(hud,'REEarth.AdvisorHelp')!='1':
 q=Graph(hud);nodes=q.ed.list_all_nodes();save=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and float(P.get_pin_value(b.pin(n,'ScreenY')))==94);old=P.list_connected_pins(b.pin(save,'then'));assert len(old)==1;nextnode=P.get_owning_node(old[0]);nextpin=str(P.get_pin_name(old[0]));P.break_pin_links(b.pin(save,'then'));text=q.n('self.DrawText');q.go(save,text)
 for k,v in [('Text','H  Ask ECHO  |  Local AI environmental advisor'),('ScreenX',38),('ScreenY',112),('Scale',.7),('TextColor','(R=0.65,G=0.88,B=0.75,A=1)')]:b.value(text,k,v)
 b.connect(text,'then',nextnode,nextpin)
 for n in nodes:
  if B.get_node_reference(n)=='self.DrawRect' and float(P.get_pin_value(b.pin(n,'ScreenY')))==22:b.value(n,'ScreenH',105)
 q.save(tag='REEarth.AdvisorHelp')
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
if not any(a.get_class()==bp.generated_class() for a in A.get_all_level_actors()):a=A.spawn_actor_from_class(bp.generated_class(),u.Vector());a.set_actor_label('ECHO - local trained environmental advisor')
assert L.save_current_level();u.log('RE_ECHO_ADVISOR SUCCESS')
