"""One proximity selector plus lightweight, state-driven game audio."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic,grid_layout,flood_layout
from blueprint_runtime_tools import Graph,blueprint
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;ROOT='/Game/REEarth/Valley';L=u.get_editor_subsystem(u.LevelEditorSubsystem);ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
# Stable per-instance identities let the E handlers agree with the single displayed prompt.
for path in ['/Game/REEarth/Blueprints/BP_FieldMarker',ROOT+'/Blueprints/BP_RestorationSite']:
 bp=E.load_asset(path)
 if E.get_metadata_tag(bp,'REEarth.HintIdentity')!='1':
  assert B.add_member_variable(bp,'HintId',B.get_basic_type_by_name('int'));B.set_blueprint_variable_instance_editable(bp,'HintId',True);assert B.compile_blueprint(bp);u.get_default_object(bp.generated_class()).set_editor_property('HintId',-1);E.set_metadata_tag(bp,'REEarth.HintIdentity','1');E.save_loaded_asset(bp,False)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');notes=[]
for a in sorted(ACT.get_all_level_actors(),key=lambda a:a.get_name()):
 if a.get_class().get_name()=='BP_FieldMarker_C':
  ident=300+len(notes);a.set_editor_property('HintId',ident);p=a.get_actor_location();title=str(a.get_editor_property('FieldNote')).split('\n')[0].title();notes.append((ident,(p.x,p.y,p.z),'E - Read '+title+' note'))
 elif a.get_class().get_name()=='BP_RestorationSite_C' and u.Name('HabitatProblem') in a.tags:a.set_editor_property('HintId',400)
assert L.save_current_level()
defaults={'CurrentTargetId':-1,'PreviousTargetId':-1,'BestDistance':999999.,'PromptText':'','SoundEnabled':True,'Initialized':False,'StepTimer':0.,'WasGrounded':False,'PreviousVerticalSpeed':0.,'FloodDone':False,'GridDone':False,'HabitatDone':False,'PreviousFloodDone':False,'PreviousGridDone':False,'PreviousHabitatDone':False,'CourtyardWet':False,'StreetWet':False,'FloodFlowing':False,'PumpRunning':False,'GridRunning':False,'ColdRunning':False,'Message':''}
bp=blueprint('BP_REExperience',u.Actor,defaults)
if E.get_metadata_tag(bp,'REEarth.ExperienceBuilt')=='1':u.log('RE_EXPERIENCE ALREADY_BUILT');raise SystemExit
ic.component(bp,u.SceneComponent,'ExperienceRoot')
loops={'Wind':('WindLoop',(0,0,0),0,0),'River':('WaterLoop',(0,0,-65),250,2300),'Forest':('ForestLoop',(5800,3500,600),300,6500),'Flood':('WaterLoop',flood_layout.BASE,100,2100),'Pump':('MachineLoop',(*flood_layout.POINTS['Storage'],350),100,1600),'Grid':('MachineLoop',grid_layout.BASE,100,1900),'Cold':('MachineLoop',(*grid_layout.POINTS['Cold'],350),100,1300)}
def sound(name):
 asset=E.load_asset(ROOT+'/Audio/S_'+name);assert asset,name;return asset
for key,(name,position,radius,falloff) in loops.items():
 c=ic.component(bp,u.AudioComponent,key+'Audio');c.set_sound(sound(name));c.set_editor_property('auto_activate',False);c.set_editor_property('absolute_location',True);c.set_editor_property('relative_location',u.Vector(*position));c.set_volume_multiplier(0)
 if key=='Wind':
  settings=u.SoundAttenuationSettings();settings.set_editor_property('attenuate',False);settings.set_editor_property('spatialize',False)
 else:
  settings=u.SoundAttenuationSettings();settings.set_editor_property('attenuate',True);settings.set_editor_property('spatialize',True);settings.set_editor_property('attenuation_shape',u.AttenuationShape.SPHERE);settings.set_editor_property('attenuation_shape_extents',u.Vector(radius,0,0));settings.set_editor_property('falloff_distance',falloff)
 c.set_editor_property('override_attenuation',True);c.set_editor_property('attenuation_overrides',settings)
c=ic.component(bp,u.AudioComponent,'FootstepAudio');c.set_sound(sound('StepGrass'));c.set_editor_property('auto_activate',False);c.set_editor_property('absolute_location',True);settings=u.SoundAttenuationSettings();settings.set_editor_property('attenuate',True);settings.set_editor_property('spatialize',True);settings.set_editor_property('attenuation_shape_extents',u.Vector(100,0,0));settings.set_editor_property('falloff_distance',1200);c.set_editor_property('override_attenuation',True);c.set_editor_property('attenuation_overrides',settings);c.set_volume_multiplier(.22)
q=Graph(bp);evaluate=q.entry('EvaluateTargets');update=q.entry('UpdateExperience');assert B.compile_blueprint(bp)
floodcls=E.load_asset(ROOT+'/Blueprints/BP_FloodController').generated_class();gridcls=E.load_asset(ROOT+'/Blueprints/BP_MicrogridController').generated_class();flood=q.actor(evaluate,floodcls);grid=q.actor(flood,gridcls)
def f(name):return q.external(name,floodcls,flood)
def g(name):return q.external(name,gridcls,grid)
markers=q.n('GameplayStatics.GetAllActorsWithTag');b.value(markers,'Tag','HabitatProblem');q.go(grid,markers);length=q.n('KismetArrayLibrary.Array_Length');q.con((markers,'OutActors'),length,'TargetArray');has_hab=q.n('KismetMathLibrary.Greater_IntInt');q.con(length,has_hab,'A');b.value(has_hab,'B',0)
prev=q.set(markers,'PreviousTargetId',expr=q.var('CurrentTargetId'));prev=q.set(prev,'CurrentTargetId',value=-1);prev=q.set(prev,'BestDistance',value=999999.);prev=q.set(prev,'PromptText',value='')
for name,expr in [('FloodDone',f('IsComplete')),('GridDone',g('IsComplete')),('HabitatDone',q.neg(has_hab)),('CourtyardWet',q.op('Greater_DoubleDouble',f('CourtyardLitres'),q.lit(1000))),('StreetWet',q.op('Greater_DoubleDouble',f('StreetLitres'),q.lit(1000))),('GridRunning',q.both(g('GridConnected'),g('SupplyAvailable'))),('ColdRunning',g('ColdPowered'))]:prev=q.set(prev,name,expr=expr)
pumping=q.both(f('PumpPowerAvailable'),q.both(q.eq(f('Outlet'),3),q.neg(f('IsComplete'))));prev=q.set(prev,'PumpRunning',expr=pumping);flows=q.add(q.add(f('RoadFlow'),f('WetlandFlow')),q.add(f('PumpCourtyardFlow'),f('PumpWetlandFlow')));prev=q.set(prev,'FloodFlowing',expr=q.op('Greater_DoubleDouble',flows,q.lit(.1)))
selfpos=q.n('self.K2_GetActorLocation');candidates=[]
drain=q.ss(f('DrainCleared'),'E - Check cleared intake',q.ss(f('DrainInspected'),'E - Clear intake debris','E - Inspect blocked intake'))
for ident,key,text in [(100,'Drain',drain),(101,'Street',q.ss(q.eq(f('Outlet'),1),'E - Close street outlet','E - Open street outlet (flood risk)')),(102,'Wetland',q.ss(q.eq(f('Outlet'),2),'E - Close wetland outlet','E - Open wetland outlet')),(103,'Storage',q.ss(f('PumpPowerAvailable'),q.ss(q.eq(f('Outlet'),3),'E - Stop storage pump','E - Start storage pump'),'E - Check storage pump power'))]:
 x,y=flood_layout.POINTS[key];candidates.append((ident,(x,y,flood_layout.ground(x,y)+75),330,text,q.neg(f('IsComplete'))))
for ident,key,text,active in [(200,'Breaker',q.ss(g('Diagnosed'),q.ss(g('GridConnected'),'E - Isolate microgrid breaker','E - Energize microgrid breaker'),'E - Inspect microgrid breaker'),q.neg(g('IsComplete'))),(201,'SelectorA','E - Rotate solar selector (A)',q.neg(g('IsComplete'))),(202,'SelectorB','E - Rotate charger selector (B)',q.neg(g('IsComplete'))),(203,'SelectorC','E - Rotate battery selector (C)',q.neg(g('IsComplete'))),(204,'Pump',q.ss(g('LoadPump'),'E - Disable irrigation feeder (3 kW)','E - Enable irrigation feeder (3 kW)'),None),(205,'Lamps',q.ss(g('LoadLamps'),'E - Turn off access lights (1 kW)','E - Turn on access lights (1 kW)'),None),(206,'Cold',q.ss(g('LoadCold'),'E - Disable cold storage (2 kW)','E - Enable cold storage (2 kW)'),None)]:
 x,y=grid_layout.POINTS[key];candidates.append((ident,(x,y,grid_layout.ground(x,y)+90),330,text,active))
for ident,p,text in notes:candidates.append((ident,p,450,text,None))
candidates.append((400,(2400,3300,flood_layout.ground(2400,3300)+8),350,'E - Restore native habitat',has_hab))
for ident,(x,y,z),radius,text,active in candidates:
 point=q.n('KismetMathLibrary.MakeVector');b.value(point,'X',x);b.value(point,'Y',y);b.value(point,'Z',z);distance=q.n('KismetMathLibrary.Vector_Distance');q.con(selfpos,distance,'V1');q.con(point,distance,'V2');score=q.sub(distance,q.select(q.eq(q.var('PreviousTargetId'),ident),q.lit(15),q.lit(0)));valid=q.both(q.op('Less_DoubleDouble',distance,q.lit(radius)),q.op('Less_DoubleDouble',score,q.var('BestDistance')))
 if active is not None:valid=q.both(valid,active)
 check=q.branch(prev,valid);selected=q.set((check,'then'),'BestDistance',expr=score);selected=q.set(selected,'CurrentTargetId',value=ident);selected=q.set(selected,'PromptText',value=text) if isinstance(text,str) else q.set(selected,'PromptText',expr=text);merge=q.arm(check,'else');q.go(selected,merge);prev=merge
# Runtime actor follows the player; absolute audio sources remain in their world locations.
pawn=q.n('GameplayStatics.GetPlayerCharacter');pos=q.n('Actor.K2_GetActorLocation');q.con(pawn,pos,'self');valid=q.n('KismetSystemLibrary.IsValid');q.con(pawn,valid,'Object');check=q.branch(update,valid);move=q.n('self.K2_SetActorLocation');q.go((check,'then'),move);q.con(pos,move,'NewLocation');b.value(move,'bTeleport','true');prev=q.call(move,'EvaluateTargets')
split=q.n('KismetMathLibrary.BreakVector');q.con(pos,split,'InVec');riverx=q.n('KismetMathLibrary.Sin');q.con(q.mul((split,'Y'),q.lit(.00033)),riverx,'A');riverx=q.mul(riverx,q.lit(720));riverloc=q.n('KismetMathLibrary.MakeVector');q.con(riverx,riverloc,'X');q.con((split,'Y'),riverloc,'Y');b.value(riverloc,'Z',-65)
def location(prev,name,vector):
 n=q.n('SceneComponent.K2_SetWorldLocation');q.go(prev,n);q.con(q.var(name),n,'self');q.con(vector,n,'NewLocation');return n
prev=location(prev,'RiverAudio',riverloc);footpos=q.n('KismetMathLibrary.MakeVector');q.con((split,'X'),footpos,'X');q.con((split,'Y'),footpos,'Y');q.con(q.sub((split,'Z'),q.lit(90)),footpos,'Z');prev=location(prev,'FootstepAudio',footpos)
for key,amount,condition in [('Wind',.7,None),('River',.22,None),('Forest',.45,None),('Flood',.12,q.var('FloodFlowing')),('Pump',.25,q.var('PumpRunning')),('Grid',.16,q.var('GridRunning')),('Cold',.12,q.var('ColdRunning')),('Footstep',.22,None)]:
 enabled=q.var('SoundEnabled') if condition is None else q.both(q.var('SoundEnabled'),condition);volume=q.select(enabled,q.lit(amount),q.lit(0));n=q.n('AudioComponent.SetVolumeMultiplier');q.go(prev,n);q.con(q.var(key+'Audio'),n,'self');q.con(volume,n,'NewVolumeMultiplier');prev=n
# Success is edge-triggered and suppressed during checkpoint restoration on the first sample.
changed=q.either(q.both(q.var('FloodDone'),q.neg(q.var('PreviousFloodDone'))),q.either(q.both(q.var('GridDone'),q.neg(q.var('PreviousGridDone'))),q.both(q.var('HabitatDone'),q.neg(q.var('PreviousHabitatDone')))));celebrate=q.branch(prev,q.both(q.var('Initialized'),q.both(q.var('SoundEnabled'),changed)));bell=q.n('GameplayStatics.PlaySound2D');q.go((celebrate,'then'),bell);b.value(bell,'Sound',sound('Success').get_path_name());b.value(bell,'VolumeMultiplier',.22);merge=q.arm(celebrate,'else');q.go(bell,merge);prev=merge
for name,other in [('PreviousFloodDone','FloodDone'),('PreviousGridDone','GridDone'),('PreviousHabitatDone','HabitatDone')]:prev=q.set(prev,name,expr=q.var(other))
prev=q.set(prev,'Initialized',value=True)
# Grounded cadence and surface cues, with slight pitch variation to avoid mechanical repetition.
velocity=q.n('Actor.GetVelocity');q.con(pawn,velocity,'self');speed=q.n('KismetMathLibrary.VSizeXY');q.con(velocity,speed,'A');movement=q.external('CharacterMovement',u.Character.static_class(),pawn);grounded=q.n('CharacterMovementComponent.IsMovingOnGround');q.con(movement,grounded,'self');moving=q.both(grounded,q.op('Greater_DoubleDouble',speed,q.lit(80)))
prev=q.set(prev,'StepTimer',expr=q.select(moving,q.add(q.var('StepTimer'),q.lit(.1)),q.lit(0)));interval=q.select(q.op('Greater_DoubleDouble',speed,q.lit(650)),q.lit(.28),q.lit(.44));step=q.branch(prev,q.both(moving,q.op('GreaterEqual_DoubleDouble',q.var('StepTimer'),interval)));start=q.set((step,'then'),'StepTimer',value=0.);enabled=q.branch(start,q.var('SoundEnabled'))
def between(expr,a,bb):return q.both(q.op('Greater_DoubleDouble',expr,q.lit(a)),q.op('Less_DoubleDouble',expr,q.lit(bb)))
water=q.both(q.both(q.op('Greater_DoubleDouble',(split,'X'),q.sub(riverx,q.lit(360))),q.op('Less_DoubleDouble',(split,'X'),q.add(riverx,q.lit(360)))),q.op('Less_DoubleDouble',(split,'Z'),q.lit(150)))
water=q.either(water,q.both(q.var('CourtyardWet'),q.both(between((split,'X'),-5500,-3700),between((split,'Y'),1400,2600))));water=q.either(water,q.both(q.var('StreetWet'),q.both(between((split,'X'),-4850,-3950),between((split,'Y'),350,1250))))
hard=q.either(q.both(between((split,'X'),-8500,-3000),between((split,'Y'),-8500,-1000)),q.both(between((split,'X'),-6500,-3500),between((split,'Y'),1000,4000)))
wet=q.branch((enabled,'then'),water);dry=q.branch((wet,'else'),hard)
for prev,name in [((wet,'then'),'StepWater'),((dry,'then'),'StepStone'),((dry,'else'),'StepGrass')]:
 set_sound=q.n('AudioComponent.SetSound');q.go(prev,set_sound);q.con(q.var('FootstepAudio'),set_sound,'self');b.value(set_sound,'NewSound',sound(name).get_path_name());pitch=q.n('AudioComponent.SetPitchMultiplier');q.go(set_sound,pitch);q.con(q.var('FootstepAudio'),pitch,'self');rnd=q.n('KismetMathLibrary.RandomFloatInRange');b.value(rnd,'Min',.92);b.value(rnd,'Max',1.08);q.con(rnd,pitch,'NewPitchMultiplier');play=q.n('AudioComponent.Play');q.go(pitch,play);q.con(q.var('FootstepAudio'),play,'self')
# Input feedback never consumes E, and M only changes this game's generated audio.
e=q.event('Key|E');e.set_editor_property('consume_input',False);has=q.n('KismetMathLibrary.GreaterEqual_IntInt');q.con(q.var('CurrentTargetId'),has,'A');b.value(has,'B',0);click=q.branch((e,'Pressed'),q.both(has,q.var('SoundEnabled')));play=q.n('GameplayStatics.PlaySound2D');q.go((click,'then'),play);b.value(play,'Sound',sound('Interact').get_path_name());b.value(play,'VolumeMultiplier',.18)
m=q.event('Key|M');m.set_editor_property('consume_input',False);q.set((m,'Pressed'),'SoundEnabled',expr=q.neg(q.var('SoundEnabled')))
begin=q.event('self.ReceiveBeginPlay');prev=begin
for key in loops:
 play=q.n('AudioComponent.Play');q.go(prev,play);q.con(q.var(key+'Audio'),play,'self');prev=play
interval=q.n('Actor.SetActorTickInterval');q.go(prev,interval);b.value(interval,'TickInterval',.1);q.call(interval,'UpdateExperience');tick=q.event('self.ReceiveTick');q.call(tick,'UpdateExperience')
q.save(defaults,tag='REEarth.ExperienceBuilt');u.get_default_object(bp.generated_class()).set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0);E.save_loaded_asset(bp,False)
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/experience-targets.json'),'w') as f:json.dump([{'id':i,'position':list(p),'radius':r} for i,p,r,_,_ in candidates],f,indent=2)
u.log('RE_EXPERIENCE SUCCESS nodes='+str(q.i))


