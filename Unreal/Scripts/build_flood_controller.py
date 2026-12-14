"""Author the flood puzzle as a reusable, runtime-only Blueprint actor. No runtime Python."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic
import flood_layout as layout
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley';PATH=ROOT+'/Blueprints/BP_FloodController'
bp=E.load_asset(PATH)
if bp and E.get_metadata_tag(bp,'REEarth.FloodBuilt')=='1':u.log('RE_FLOOD_CONTROLLER ALREADY_BUILT');raise SystemExit
if not bp:
 f=u.BlueprintFactory();f.set_editor_property('parent_class',u.Actor);bp=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_FloodController',ROOT+'/Blueprints',u.Blueprint,f)
defaults={'CourtyardLitres':120000.,'StreetLitres':0.,'StoredLitres':0.,'WetlandLitres':0.,'RoadFlow':0.,'WetlandFlow':0.,'StreetRecovery':0.,'PumpCourtyardFlow':0.,'PumpWetlandFlow':0.,'StoredFlow':0.,'DrainInspected':False,'DrainCleared':False,'IsComplete':False,'Outlet':0,'Message':'A monsoon has flooded New Dawn. Inspect the courtyard intake, then trace the three outlet pipes.','HUDStatus':'Courtyard flooded | Street dry | Rainwater storage empty'}
for name,value in defaults.items():
 kind='bool' if isinstance(value,bool) else 'int' if isinstance(value,int) else 'float' if isinstance(value,float) else 'string'
 assert B.add_member_variable(bp,name,B.get_basic_type_by_name(kind)),name
ic.component(bp,u.SceneComponent,'FloodRoot')
meshes=layout.meshes()
for key,(x,y,w,d,factor,offset) in layout.BASINS.items():
 c=ic.component(bp,u.StaticMeshComponent,key+'Water');c.set_static_mesh(meshes[key+'Water']);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False);c.set_editor_property('relative_location',layout.relative(x,y,offset+(120000/factor if key=='Courtyard' else 0)));c.set_material(0,meshes[key+'Water'].get_material(0))
c=ic.component(bp,u.StaticMeshComponent,'CourtyardPaving');c.set_static_mesh(meshes['Floor']);c.set_collision_profile_name('BlockAll');c.set_material(0,meshes['Floor'].get_material(0))
for name,meshkey in [('Debris','Debris'),('IntakeGrate','Grate')]:
 c=ic.component(bp,u.StaticMeshComponent,name);c.set_static_mesh(meshes[meshkey]);c.set_collision_profile_name('NoCollision');c.set_editor_property('relative_location',layout.relative(*layout.POINTS['Drain'],15));c.set_material(0,meshes[meshkey].get_material(0))
for mode in ['Street','Wetland','Storage']:
 c=ic.component(bp,u.StaticMeshComponent,mode+'Wheel');c.set_static_mesh(meshes['Wheel']);c.set_collision_profile_name('NoCollision');c.set_editor_property('relative_location',layout.relative(*layout.POINTS[mode],0));c.set_material(0,meshes['Wheel'].get_material(0))
c=ic.component(bp,u.TextRenderComponent,'StatusDisplay');c.set_editor_property('relative_location',u.Vector(-1216,310,390));c.set_editor_property('relative_rotation',u.Rotator(pitch=0,yaw=180,roll=0));c.set_text('MONSOON CONTROL\nDry the courtyard. Protect the shops.\nStore 6,000 L for the dry season.\nInspect the intake before routing water.');c.set_world_size(21)
g=B.find_event_graph(bp);idx=0

def n(ref):
 global idx
 idx+=1;return b.node(g,ref,(idx%9)*280,(idx//9)*230)
def get(name):return n('self.'+name)
def lit(value):
 q=n('KismetMathLibrary.SelectFloat');b.value(q,'A',float(value));b.value(q,'bPickA','true');return q
def out(q):return q[0],q[1] if isinstance(q,tuple) else 'ReturnValue'
def con(q,node,pin):
 if isinstance(q,tuple):b.connect(q[0],q[1],node,pin)
 else:b.connect(q,'ReturnValue',node,pin)
def vr(name):return (get(name),name)
def math(ref,a,bb):
 q=n('KismetMathLibrary.'+ref);con(a,q,'A');con(bb,q,'B');return q
def add(a,bb):return math('Add_DoubleDouble',a,bb)
def sub(a,bb):return math('Subtract_DoubleDouble',a,bb)
def mul(a,bb):return math('Multiply_DoubleDouble',a,bb)
def minimum(a,bb):return math('FMin',a,bb)
def equal(mode):
 q=n('KismetMathLibrary.EqualEqual_IntInt');con(vr('Outlet'),q,'A');b.value(q,'B',mode);return q
def both(a,bb):return math('BooleanAND',a,bb)
def choose(condition,a,bb):
 q=n('KismetMathLibrary.SelectFloat');con(condition,q,'bPickA');con(a,q,'A');con(bb,q,'B');return q
def setter(prev,name,expr=None,value=None):
 q=n('set self.'+name);b.connect(prev,'then',q,'execute')
 if expr is not None:con(expr,q,name)
 else:b.value(q,name,str(value).lower() if isinstance(value,bool) else value)
 return q
def branch(prev,condition,output='then'):
 q=n('|IfThenElse');b.connect(prev,output,q,'execute');con(condition,q,'Condition');return q
def frombranch(q,arm):
 # A no-op setter makes all helper chains use the ordinary 'then' exec pin.
 z=n('set self.Message');b.connect(q,arm,z,'execute');con(vr('Message'),z,'Message');return z
def say(prev,text):
 q=setter(prev,'Message',value=text);log=n('KismetSystemLibrary.PrintString');b.connect(q,'then',log,'execute');b.value(log,'InString','FLOOD: '+text);b.value(log,'bPrintToScreen','false');return log
def visible(prev,name,condition=None,value=True):
 q=n('SceneComponent.SetVisibility');con((get(name),name),q,'self');b.connect(prev,'then',q,'execute')
 if condition is None:b.value(q,'bNewVisibility',str(value).lower())
 else:con(condition,q,'bNewVisibility')
 return q
entries={name:b.entry(g,'Custom|'+name) for name in ['InteractDrain','SelectStreet','SelectWetland','SelectStorage','ResetFlood']}
assert B.compile_blueprint(bp)
cdo=u.get_default_object(bp.generated_class())
for name,value in defaults.items():cdo.set_editor_property(name,value)
cdo.set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0)
# Diagnosis must precede clearing. Opening a valve alone never removes a blockage.
e=entries['InteractDrain'];already=branch(e,vr('DrainCleared'));say(frombranch(already,'then'),'The intake is clear. Watch the downstream street and the stepwell capacity while choosing an outlet.')
inspect=branch(frombranch(already,'else'),vr('DrainInspected'))
clear=setter(frombranch(inspect,'then'),'DrainCleared',value=True);clear=visible(clear,'Debris',value=False);say(clear,'Blockage cleared. The street shortcut floods the shops. Retain rainwater in the stepwell, then use the planted wetland.')
first=setter(frombranch(inspect,'else'),'DrainInspected',value=True);say(first,'DIAGNOSIS: debris blocks this intake. E again clears it. The blue pipe reaches the wetland; the pump has limited storage.')
for name,mode,text in [('SelectStreet',1,'STREET OUTLET: fast drainage sends the flood to neighbouring shops. Switch to the wetland to relieve that street.'),('SelectWetland',2,'WETLAND OUTLET: water is routed to the planted basin. The return drain also relieves the flooded street.'),('SelectStorage',3,'STEPWELL PUMP: retain rainwater for irrigation. Capacity is 16,000 L; excess spills back to the street. E again closes the pump.')]:
 check=branch(entries[name],vr('IsComplete'));say(frombranch(check,'then'),'New Dawn is safe. Rainwater is stored for irrigation. Explore the remaining problems.')
 start=frombranch(check,'else');toggle=choose(equal(mode),lit(0),lit(mode));setgate=setter(start,'Outlet',expr=toggle);say(setgate,text)
resetcheck=branch(entries['ResetFlood'],vr('IsComplete'));say(frombranch(resetcheck,'then'),'Flood restored. Restart the game to repeat this experiment; the other regions remain explorable.')
reset=frombranch(resetcheck,'else')
for name,value in defaults.items():
 if name not in ['Message','HUDStatus']:reset=setter(reset,name,value=value)
reset=visible(reset,'Debris',value=True);say(reset,'Flood experiment reset. Inspect the intake and compare the three routes. Your other repairs are unchanged.')
assert B.compile_blueprint(bp)
# E selects a nearby physical control. The main controller never consumes the other repair sites' input.
e=b.entry(g,'Key|E');e.set_editor_property('consume_input',False);pawn=n('GameplayStatics.GetPlayerPawn');playerpos=n('Actor.K2_GetActorLocation');con(pawn,playerpos,'self');last=n('set self.Message');b.connect(e,'Pressed',last,'execute');con(vr('Message'),last,'Message')
for point,event in [('Drain','InteractDrain'),('Street','SelectStreet'),('Wetland','SelectWetland'),('Storage','SelectStorage')]:
 x,y=layout.POINTS[point];v=n('KismetMathLibrary.MakeVector');b.value(v,'X',x);b.value(v,'Y',y);b.value(v,'Z',layout.ground(x,y)+75)
 d=n('KismetMathLibrary.Vector_Distance');con(playerpos,d,'V1');con(v,d,'V2');near=math('Less_DoubleDouble',d,lit(330));q=branch(last,near)
 call=n('self.'+event);b.connect(q,'then',call,'execute');last=frombranch(q,'else')
t=b.entry(g,'Key|T');t.set_editor_property('consume_input',False);dist=n('self.GetDistanceTo');con(pawn,dist,'OtherActor');near=math('Less_DoubleDouble',dist,lit(4500));q=branch(t,near,'Pressed');call=n('self.ResetFlood');b.connect(q,'then',call,'execute')
# Conserved-volume solver. Every transfer is snapshotted before any basin volume changes.
tick=b.entry(g,'self.ReceiveTick');dt=minimum((tick,'DeltaSeconds'),lit(.25));notdone=n('KismetMathLibrary.Not_PreBool');con(vr('IsComplete'),notdone,'A');enabled=both(vr('DrainCleared'),notdone);dt=choose(enabled,dt,lit(0));prev=tick
road=choose(equal(1),minimum(vr('CourtyardLitres'),mul(dt,lit(5000))),lit(0));prev=setter(prev,'RoadFlow',expr=road)
wet=choose(equal(2),minimum(vr('CourtyardLitres'),mul(dt,lit(3000))),lit(0));prev=setter(prev,'WetlandFlow',expr=wet)
relief=choose(equal(2),minimum(vr('StreetLitres'),mul(dt,lit(2000))),lit(0));prev=setter(prev,'StreetRecovery',expr=relief)
has_source=math('Greater_DoubleDouble',vr('CourtyardLitres'),lit(0));pump=minimum(vr('CourtyardLitres'),mul(dt,lit(1000)));prev=setter(prev,'PumpCourtyardFlow',expr=choose(equal(3),pump,lit(0)))
not_source=n('KismetMathLibrary.Not_PreBool');con(has_source,not_source,'A');pumpwet=minimum(vr('WetlandLitres'),mul(dt,lit(1000)));prev=setter(prev,'PumpWetlandFlow',expr=choose(both(equal(3),not_source),pumpwet,lit(0)))
pumptotal=add(vr('PumpCourtyardFlow'),vr('PumpWetlandFlow'));capacity=math('FMax',sub(lit(16000),vr('StoredLitres')),lit(0));prev=setter(prev,'StoredFlow',expr=minimum(pumptotal,capacity))
prev=setter(prev,'CourtyardLitres',expr=sub(sub(sub(vr('CourtyardLitres'),vr('RoadFlow')),vr('WetlandFlow')),vr('PumpCourtyardFlow')))
overflow=sub(add(vr('PumpCourtyardFlow'),vr('PumpWetlandFlow')),vr('StoredFlow'));prev=setter(prev,'StreetLitres',expr=sub(add(add(vr('StreetLitres'),vr('RoadFlow')),overflow),vr('StreetRecovery')))
prev=setter(prev,'StoredLitres',expr=add(vr('StoredLitres'),vr('StoredFlow')));prev=setter(prev,'WetlandLitres',expr=sub(add(add(vr('WetlandLitres'),vr('WetlandFlow')),vr('StreetRecovery')),vr('PumpWetlandFlow')))
# Visible levels are derived from litres and actual basin footprint areas (litres per cm).
for key,volume in [('Courtyard','CourtyardLitres'),('Street','StreetLitres'),('Wetland','WetlandLitres'),('Storage','StoredLitres')]:
 x,y,w,d,factor,offset=layout.BASINS[key];z=add(mul(vr(volume),lit(1/factor)),lit(layout.ground(x,y)-layout.BASE[2]+offset));vector=n('KismetMathLibrary.MakeVector');b.value(vector,'X',x-layout.BASE[0]);b.value(vector,'Y',y-layout.BASE[1]);con(z,vector,'Z')
 move=n('SceneComponent.K2_SetRelativeLocation');con((get(key+'Water'),key+'Water'),move,'self');con(vector,move,'NewLocation');b.connect(prev,'then',move,'execute');prev=move
 if key in ['Courtyard','Street']:prev=visible(prev,key+'Water',math('Greater_DoubleDouble',vr(volume),lit(1000)))
# Gate wheels rotate to make their selected state visible.
for key,mode in [('Street',1),('Wetland',2),('Storage',3)]:
 rot=n('KismetMathLibrary.MakeRotator');con(choose(equal(mode),lit(90),lit(0)),rot,'Roll');turn=n('SceneComponent.K2_SetRelativeRotation');con((get(key+'Wheel'),key+'Wheel'),turn,'self');con(rot,turn,'NewRotation');b.connect(prev,'then',turn,'execute');prev=turn
# Persistent readable progress, shared by the world board and the HUD.
def string(text):
 q=n('KismetStringLibrary.Concat_StrStr');b.value(q,'A',text);return q
def concat(a,bb):
 q=n('KismetStringLibrary.Concat_StrStr');con(a,q,'A');con(bb,q,'B');return q
def num(name):
 q=n('KismetMathLibrary.FTrunc');con(vr(name),q,'A');s=n('KismetStringLibrary.Conv_IntToString');con(q,s,'InInt');return s
status=concat(string('Courtyard: '),num('CourtyardLitres'));status=concat(status,string(' L | Street: '));status=concat(status,num('StreetLitres'));status=concat(status,string(' L | Stored: '));status=concat(status,num('StoredLitres'));status=concat(status,string(' / 6,000 L'))
prev=setter(prev,'HUDStatus',expr=status)
# Avoid a new quest framework: completion simply resolves this environmental problem marker.
dry=both(math('LessEqual_DoubleDouble',vr('CourtyardLitres'),lit(1000)),math('LessEqual_DoubleDouble',vr('StreetLitres'),lit(1000)));saved=math('GreaterEqual_DoubleDouble',vr('StoredLitres'),lit(6000));finished=both(both(dry,saved),notdone);finish=branch(prev,finished)
won=setter(frombranch(finish,'then'),'IsComplete',value=True);won=setter(won,'Outlet',value=0);won=say(won,'RESTORED: courtyard and street are safe, with rainwater retained for irrigation. The flood marker is now green.')
markers=n('GameplayStatics.GetAllActorsWithTag');b.value(markers,'Tag','FloodProblem');b.connect(won,'then',markers,'execute');length=n('KismetArrayLibrary.Array_Length');con((markers,'OutActors'),length,'TargetArray');positive=n('KismetMathLibrary.Greater_IntInt');con(length,positive,'A');b.value(positive,'B',0);hasmarker=branch(markers,positive)
item=n('KismetArrayLibrary.Array_Get');con((markers,'OutActors'),item,'TargetArray');b.value(item,'Index',0);destroy=n('Actor.K2_DestroyActor');con((item,'Item'),destroy,'self');b.connect(hasmarker,'then',destroy,'execute')
# Update the world board independently of whether completion changed this frame.
board_text=concat(concat(vr('HUDStatus'),string('\n')),vr('Message'));to_text=n('KismetTextLibrary.Conv_StringToText');con(board_text,to_text,'InString');board=n('TextRenderComponent.K2_SetText');con((get('StatusDisplay'),'StatusDisplay'),board,'self');con(to_text,board,'Value');b.connect(finish,'else',board,'execute');b.connect(destroy,'then',board,'execute')
assert B.compile_blueprint(bp),'Flood controller failed compilation'
# Defaults must be applied after the final class reinstancing as well.
cdo=u.get_default_object(bp.generated_class());cdo.set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0)
for name,value in defaults.items():cdo.set_editor_property(name,value)
E.set_metadata_tag(bp,'REEarth.FloodBuilt','1');E.save_loaded_asset(bp,False)
u.log('RE_FLOOD_CONTROLLER SUCCESS nodes='+str(idx))


