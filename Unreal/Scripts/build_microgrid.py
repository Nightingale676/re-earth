"""Author a circuit diagnosis and energy-allocation problem as a runtime Blueprint."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic,grid_layout as layout
from blueprint_runtime_tools import Graph,blueprint
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;ROOT='/Game/REEarth/Valley'
defaults={'Diagnosed':False,'GridConnected':False,'IsComplete':False,'SelectorA':0,'SelectorB':0,'SelectorC':0,'LoadPump':False,'LoadLamps':False,'LoadCold':False,'PumpPowered':False,'LampsPowered':False,'ColdPowered':False,'SupplyAvailable':False,'Cloudy':False,'SolarElapsed':0.,'PhaseSeconds':0.,'SolarKW':0.,'DemandKW':0.,'BatteryKWh':.12,'FoodTemperature':8.,'CloudRunSeconds':0.,'Message':'Inspect the breaker, trace the labelled safe wiring path, then allocate limited power.','HUDStatus':'Microgrid isolated','ServiceStatus':'Pump OFF | Lamps OFF | Cold store OFF'}
bp=blueprint('BP_MicrogridController',u.Actor,defaults)
if E.get_metadata_tag(bp,'REEarth.GridBuilt')=='1':u.log('RE_MICROGRID ALREADY_BUILT');raise SystemExit
ic.component(bp,u.SceneComponent,'GridRoot');assets=layout.meshes();wheel=E.load_asset(ROOT+'/Meshes/SM_Flood_ValveWheel')
for key,(x,y) in layout.POINTS.items():
 c=ic.component(bp,u.StaticMeshComponent,key+'Console');c.set_static_mesh(assets['Console']);c.set_collision_profile_name('NoCollision');c.set_editor_property('relative_location',layout.relative(x,y));c.set_material(0,assets['Console'].get_material(0))
 if key.startswith('Selector'):
  c=ic.component(bp,u.StaticMeshComponent,key+'Wheel');c.set_static_mesh(wheel);c.set_collision_profile_name('NoCollision');c.set_editor_property('relative_location',layout.relative(x-85,y,20));c.set_material(0,wheel.get_material(0))
for key,point,mesh in [('PumpLED','Pump','GreenLED'),('ColdLED','Cold','BlueLED')]:
 x,y=layout.POINTS[point];c=ic.component(bp,u.StaticMeshComponent,key);c.set_static_mesh(assets[mesh]);c.set_collision_profile_name('NoCollision');c.set_editor_property('relative_location',layout.relative(x-80,y,220));c.set_material(0,assets[mesh].get_material(0))
c=ic.component(bp,u.StaticMeshComponent,'ChargeBar');c.set_static_mesh(assets['ChargeBar']);c.set_collision_profile_name('NoCollision');c.set_editor_property('relative_location',u.Vector(-90,0,220));c.set_material(0,assets['ChargeBar'].get_material(0))
for i,(x,y) in enumerate([(-4400,-3200),(-4500,-4100),(-3900,-5200)]):
 for part,mesh,z in [('Post','LampPost',0),('Bulb','LampBulb',290)]:
  c=ic.component(bp,u.StaticMeshComponent,'Lamp'+str(i)+part);c.set_static_mesh(assets[mesh]);c.set_collision_profile_name('NoCollision');c.set_editor_property('relative_location',layout.relative(x+(70 if part=='Bulb' else 0),y,z));c.set_material(0,assets[mesh].get_material(0))
 c=ic.component(bp,u.PointLightComponent,'Lamp'+str(i)+'Light');c.set_editor_property('relative_location',layout.relative(x+70,y,280));c.set_intensity(700);c.set_editor_property('attenuation_radius',650);c.set_editor_property('cast_shadows',False);c.set_light_color(u.LinearColor(1,.78,.45))
x,y=layout.POINTS['Cold'];c=ic.component(bp,u.StaticMeshComponent,'ColdFan');c.set_static_mesh(assets['Fan']);c.set_collision_profile_name('NoCollision');c.set_editor_property('relative_location',layout.relative(x-40,y+140,350));c.set_material(0,assets['Fan'].get_material(0))
q=Graph(bp);entries={name:q.entry(name) for name in ['InteractBreaker','TurnA','TurnB','TurnC','TogglePump','ToggleLamps','ToggleCold','ResetGrid','RestoreCommissioned']};assert B.compile_blueprint(bp)
def correct():return q.both(q.both(q.eq(q.var('SelectorA'),1),q.eq(q.var('SelectorB'),2)),q.eq(q.var('SelectorC'),1))
e=entries['InteractBreaker'];done=q.branch(e,q.var('IsComplete'));q.say(q.arm(done,'then'),'Commissioned wiring is protected. Operate the load switches to keep critical services powered.')
known=q.branch(q.arm(done,'else'),q.var('Diagnosed'));first=q.set(q.arm(known,'else'),'Diagnosed',value=True);q.say(first,'DIAGNOSIS: restore SOLAR > CHARGER > BATTERY > FUSED BUS. Read selectors A/B/C, then return here to energize safely.')
live=q.branch(q.arm(known,'then'),q.var('GridConnected'));off=q.set(q.arm(live,'then'),'GridConnected',value=False);off=q.set(off,'SolarElapsed',value=0.);q.say(off,'Breaker isolated. Adjust the selectors, then return to re-energize.')
safe=q.branch(q.arm(live,'else'),correct());on=q.set(q.arm(safe,'then'),'GridConnected',value=True);on=q.set(on,'SolarElapsed',value=0.);q.say(on,'Bus energized. Charge the battery and protect pump + food storage through a cloud front. Lighting is nonessential during daylight.')
q.say(q.arm(safe,'else'),'SAFETY INTERLOCK: solar needs the charger, charger needs the battery, and battery needs the fused bus. Trace the diagram; no shortcut is safe.')
for name,var in [('TurnA','SelectorA'),('TurnB','SelectorB'),('TurnC','SelectorC')]:
 locked=q.branch(entries[name],q.var('IsComplete'));q.say(q.arm(locked,'then'),'Commissioned circuit selectors are locked. Use the service load switches.')
 start=q.arm(locked,'else');add=q.n('KismetMathLibrary.Add_IntInt');q.con(q.var(var),add,'A');b.value(add,'B',1);mod=q.n('KismetMathLibrary.Percent_IntInt');q.con(add,mod,'A');b.value(mod,'B',3);start=q.set(start,var,expr=mod);start=q.set(start,'GridConnected',value=False);start=q.set(start,'SolarElapsed',value=0.);q.say(start,var+' changed. Breaker isolated for safety; read the position and return to the breaker when wiring is correct.')
for event,var,label in [('TogglePump','LoadPump','IRRIGATION PUMP: 3 kW. This feeder powers the New Dawn storage pump.'),('ToggleLamps','LoadLamps','ACCESS LIGHTS: 1 kW. Shed this nonessential daytime load when reserve is tight.'),('ToggleCold','LoadCold','FOOD COLD STORE: 2 kW. Losing supply lets the store warm up.')]:
 prev=q.set(entries[event],var,expr=q.neg(q.var(var)));q.say(prev,label)
locked=q.branch(entries['ResetGrid'],q.var('IsComplete'));q.say(q.arm(locked,'then'),'Commissioned wiring is saved. You can still experiment with the service load switches.')
prev=q.arm(locked,'else')
for k,v in defaults.items():
 if k not in ['Message','HUDStatus','ServiceStatus']:prev=q.set(prev,k,value=v)
q.say(prev,'Microgrid reset. Diagnose the breaker, wire the safe path and balance services through the cloud front.')
prev=entries['RestoreCommissioned']
for k,v in {'Diagnosed':True,'GridConnected':True,'IsComplete':True,'SelectorA':1,'SelectorB':2,'SelectorC':1,'LoadPump':True,'LoadCold':True,'LoadLamps':False,'PumpPowered':True,'ColdPowered':True,'LampsPowered':False,'SupplyAvailable':True,'BatteryKWh':.25,'FoodTemperature':4.,'SolarElapsed':0.,'CloudRunSeconds':0.}.items():prev=q.set(prev,k,value=v)
prev=q.say(prev,'Saved commissioning restored: critical feeders enabled, lighting shed, and battery reserve ready.');q.destroy_tag(prev,'GridProblem')
assert B.compile_blueprint(bp)
# E operates only nearby controls and leaves the existing interaction system available elsewhere.
e=q.event('Key|E');e.set_editor_property('consume_input',False);pawn=q.n('GameplayStatics.GetPlayerPawn');pos=q.n('Actor.K2_GetActorLocation');q.con(pawn,pos,'self');last=q.set((e,'Pressed'),'Message',expr=q.var('Message'))
for key,event in [('Breaker','InteractBreaker'),('SelectorA','TurnA'),('SelectorB','TurnB'),('SelectorC','TurnC'),('Pump','TogglePump'),('Lamps','ToggleLamps'),('Cold','ToggleCold')]:
 x,y=layout.POINTS[key];v=q.n('KismetMathLibrary.MakeVector');b.value(v,'X',x);b.value(v,'Y',y);b.value(v,'Z',layout.ground(x,y)+90);d=q.n('KismetMathLibrary.Vector_Distance');q.con(pos,d,'V1');q.con(v,d,'V2');test=q.branch(last,q.op('Less_DoubleDouble',d,q.lit(330)));q.call((test,'then'),event);last=q.arm(test,'else')
e=q.event('Key|Y');e.set_editor_property('consume_input',False);d=q.n('self.GetDistanceTo');q.con(pawn,d,'OtherActor');test=q.branch((e,'Pressed'),q.op('Less_DoubleDouble',d,q.lit(4500)));q.call((test,'then'),'ResetGrid')
# Accelerated but unit-consistent kW * hours battery accounting.
tick=q.event('self.ReceiveTick');dt=q.op('FMin',(tick,'DeltaSeconds'),q.lit(.25));connected_dt=q.select(q.var('GridConnected'),dt,q.lit(0));prev=q.set(tick,'SolarElapsed',expr=q.add(q.var('SolarElapsed'),connected_dt));phase=q.n('KismetMathLibrary.FMod');q.con(q.var('SolarElapsed'),phase,'Dividend');q.con(q.lit(54),phase,'Divisor');prev=q.set(prev,'PhaseSeconds',expr=(phase,'Remainder'));prev=q.set(prev,'Cloudy',expr=q.op('GreaterEqual_DoubleDouble',q.var('PhaseSeconds'),q.lit(30)))
solar=q.select(q.var('GridConnected'),q.select(q.var('Cloudy'),q.lit(1.5),q.lit(8)),q.lit(0));prev=q.set(prev,'SolarKW',expr=solar)
demand=q.add(q.add(q.select(q.var('LoadPump'),q.lit(3),q.lit(0)),q.select(q.var('LoadCold'),q.lit(2),q.lit(0))),q.select(q.var('LoadLamps'),q.lit(1),q.lit(0)));prev=q.set(prev,'DemandKW',expr=demand)
energy=q.add(q.var('BatteryKWh'),q.mul(q.sub(q.var('SolarKW'),q.var('DemandKW')),q.mul(connected_dt,q.lit(10/3600))));energy=q.op('FMin',q.op('FMax',energy,q.lit(0)),q.lit(.25));prev=q.set(prev,'BatteryKWh',expr=energy)
supply=q.both(q.var('GridConnected'),q.either(q.op('GreaterEqual_DoubleDouble',q.var('SolarKW'),q.var('DemandKW')),q.op('Greater_DoubleDouble',q.var('BatteryKWh'),q.lit(.000001))));prev=q.set(prev,'SupplyAvailable',expr=supply)
for powered,load in [('PumpPowered','LoadPump'),('LampsPowered','LoadLamps'),('ColdPowered','LoadCold')]:prev=q.set(prev,powered,expr=q.both(q.var('SupplyAvailable'),q.var(load)))
temp=q.add(q.var('FoodTemperature'),q.mul(dt,q.select(q.var('ColdPowered'),q.lit(-.25),q.lit(.15))));prev=q.set(prev,'FoodTemperature',expr=q.op('FMin',q.op('FMax',temp,q.lit(2)),q.lit(18)))
critical=q.both(q.var('Cloudy'),q.both(q.var('PumpPowered'),q.var('ColdPowered')));prev=q.set(prev,'CloudRunSeconds',expr=q.select(critical,q.add(q.var('CloudRunSeconds'),dt),q.lit(0)))
# Power has visible consequences and actually gates the flood pump.
floodcls=E.load_asset(ROOT+'/Blueprints/BP_FloodController').generated_class();flood=q.actor(prev,floodcls);prev=q.set_external(flood,'PumpPowerAvailable',floodcls,flood,expr=q.var('PumpPowered'))
prev=q.visible(prev,'PumpLED',q.var('PumpPowered'));prev=q.visible(prev,'ColdLED',q.var('ColdPowered'))
for i in range(3):
 prev=q.visible(prev,'Lamp'+str(i)+'Bulb',q.var('LampsPowered'));prev=q.visible(prev,'Lamp'+str(i)+'Light',q.var('LampsPowered'))
for key in ['SelectorA','SelectorB','SelectorC']:
 rot=q.n('KismetMathLibrary.MakeRotator');q.con(q.mul(q.var(key),q.lit(120)),rot,'Roll');turn=q.n('SceneComponent.K2_SetRelativeRotation');q.con(q.var(key+'Wheel'),turn,'self');q.con(rot,turn,'NewRotation');q.go(prev,turn);prev=turn
rot=q.n('KismetMathLibrary.MakeRotator');q.con(q.mul(q.var('SolarElapsed'),q.select(q.var('ColdPowered'),q.lit(180),q.lit(0))),rot,'Roll');turn=q.n('SceneComponent.K2_SetRelativeRotation');q.con(q.var('ColdFan'),turn,'self');q.con(rot,turn,'NewRotation');q.go(prev,turn);prev=turn
scale=q.n('KismetMathLibrary.MakeVector');b.value(scale,'X',1);b.value(scale,'Y',1);q.con(q.op('FMax',q.mul(q.var('BatteryKWh'),q.lit(4)),q.lit(.01)),scale,'Z');resize=q.n('SceneComponent.SetRelativeScale3D');q.go(prev,resize);q.con(q.var('ChargeBar'),resize,'self');q.con(scale,resize,'NewScale3D');prev=resize
suntext=q.ss(q.var('Cloudy'),'CLOUD 1.5 kW','SUN 8 kW');status=q.cat(suntext,' | Demand ');status=q.cat(status,q.integer(q.var('DemandKW')));status=q.cat(status,' kW | Battery ');status=q.cat(status,q.integer(q.mul(q.var('BatteryKWh'),q.lit(400))));status=q.cat(status,'% | Front ');remaining=q.select(q.var('Cloudy'),q.sub(q.lit(54),q.var('PhaseSeconds')),q.sub(q.lit(30),q.var('PhaseSeconds')));status=q.cat(status,q.integer(remaining));status=q.cat(status,'s');prev=q.set(prev,'HUDStatus',expr=status)
services=q.cat('Pump ',q.ss(q.var('PumpPowered'),'ON','OFF'));services=q.cat(services,q.cat(' | Lamps ',q.ss(q.var('LampsPowered'),'ON','OFF')));services=q.cat(services,' | Food ');services=q.cat(services,q.integer(q.var('FoodTemperature')));services=q.cat(services,' C | Cloud reserve ');services=q.cat(services,q.integer(q.var('CloudRunSeconds')));services=q.cat(services,' /23s | A/B/C ');services=q.cat(services,q.integer(q.var('SelectorA')));services=q.cat(services,'/');services=q.cat(services,q.integer(q.var('SelectorB')));services=q.cat(services,'/');services=q.cat(services,q.integer(q.var('SelectorC')));prev=q.set(prev,'ServiceStatus',expr=services)
finished=q.both(q.neg(q.var('IsComplete')),q.both(q.op('GreaterEqual_DoubleDouble',q.var('CloudRunSeconds'),q.lit(22.9)),q.op('LessEqual_DoubleDouble',q.var('FoodTemperature'),q.lit(5))));check=q.branch(prev,finished);done=q.set((check,'then'),'IsComplete',value=True);done=q.say(done,'COMMISSIONED: the pump and food store survived the cloud front. Priority loads and battery reserve keep New Dawn resilient.');q.destroy_tag(done,'GridProblem')
q.save(defaults,tag='REEarth.GridBuilt');u.get_default_object(bp.generated_class()).set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0);E.save_loaded_asset(bp,False)
u.log('RE_MICROGRID SUCCESS nodes='+str(q.i))
