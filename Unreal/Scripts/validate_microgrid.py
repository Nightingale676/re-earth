"""Exercise real Blueprint circuit/energy/coupling logic and a real disk save round trip."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import grid_layout as layout,blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);ACT=u.get_editor_subsystem(u.EditorActorSubsystem);ROOT='/Game/REEarth/Valley/Blueprints'
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');bp=E.load_asset(ROOT+'/BP_MicrogridController');cases=[]
def new():return ACT.spawn_actor_from_class(bp.generated_class(),u.Vector(*layout.BASE))
def call(a,name):return a.call_method(name)
def value(a,name):return a.get_editor_property(name)
def tick(a,seconds,stable=False):
 for _ in range(round(seconds*10)):
  a.call_method('ReceiveTick',(.1,));energy=value(a,'BatteryKWh');temp=value(a,'FoodTemperature');assert -.00001<=energy<=.25001,energy;assert 1.99<=temp<=18.01,temp
  if stable:assert value(a,'PumpPowered') and value(a,'ColdPowered'),'Critical supply failed under a sustainable allocation'
def wire(a):
 call(a,'InteractBreaker');call(a,'TurnA');call(a,'TurnB');call(a,'TurnB');call(a,'TurnC');call(a,'InteractBreaker');assert value(a,'GridConnected')
a=new();call(a,'InteractBreaker');call(a,'InteractBreaker');assert value(a,'Diagnosed') and not value(a,'GridConnected');cases.append('incorrect circuit is rejected by the safety interlock')
call(a,'TurnA');call(a,'TurnB');call(a,'TurnB');call(a,'TurnC');call(a,'InteractBreaker');assert value(a,'GridConnected');tick(a,7);assert value(a,'BatteryKWh')>.249;cases.append('safe A/B/C 1/2/1 wiring energizes and charges the battery')
for e in ['TogglePump','ToggleCold','ToggleLamps']:call(a,e)
tick(a,45);assert not value(a,'IsComplete') and not value(a,'SupplyAvailable');cases.append('all-on allocation exhausts the battery and browns out during cloud')
call(a,'ResetGrid');wire(a);call(a,'TogglePump');call(a,'ToggleCold');tick(a,54);assert value(a,'IsComplete') and value(a,'FoodTemperature')<=5;cases.append('prioritising pump and food over lamps survives the cloud front')
tick(a,216,True);cases.append('critical-only allocation remains sustainable over multiple cloud cycles')
before=value(a,'SelectorA');call(a,'TurnA');assert value(a,'SelectorA')==before;cases.append('commissioned wiring is protected from accidental changes');ACT.destroy_actor(a)
# Verify that the electrical model actually controls the existing flood solver.
flood=next(a for a in ACT.get_all_level_actors() if a.get_class().get_name()=='BP_FloodController_C');call(flood,'ResetFlood');call(flood,'InteractDrain');call(flood,'InteractDrain');call(flood,'SelectStorage');a=new();tick(a,.1)
for _ in range(10):flood.call_method('ReceiveTick',(.1,))
assert value(flood,'StoredLitres')==0,'Unpowered flood pump transferred water'
call(a,'RestoreCommissioned');tick(a,.1)
for _ in range(10):flood.call_method('ReceiveTick',(.1,))
assert value(flood,'StoredLitres')>900;cases.append('flood storage pump stops without a feeder and works when the grid supplies it');ACT.destroy_actor(a)
# A dedicated temporary slot avoids modifying the player's checkpoint.
slot='REEarth_Automation_Temp';saveclass=E.load_asset(ROOT+'/BP_RESaveGame').generated_class();data=u.GameplayStatics.create_save_game_object(saveclass)
for k,v in {'SchemaVersion':1,'FloodDone':True,'GridDone':True,'HabitatDone':True}.items():data.set_editor_property(k,v)
assert u.GameplayStatics.save_game_to_slot(data,slot,0);loaded=u.GameplayStatics.load_game_from_slot(slot,0);assert loaded and loaded.get_editor_property('FloodDone') and loaded.get_editor_property('GridDone') and loaded.get_editor_property('HabitatDone');cases.append('SaveGame binary round trip preserves completion flags')
# Load through the actual manager Blueprint, with all its slots redirected to the test slot.
path='/Game/REEarth/Valley/Validation/BP_ProgressAutomation';test=E.load_asset(path) or E.duplicate_asset(ROOT+'/BP_REProgressManager',path)
g=B.find_event_graph(test)
for n in u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes():
 for pin in B.list_all_pins(n):
  if str(P.get_pin_name(pin))=='SlotName':P.set_pin_value(pin,slot)
assert B.compile_blueprint(test);E.save_loaded_asset(test,False)
for a in list(ACT.get_all_level_actors()):
 if u.Name('HabitatProblem') in a.tags:ACT.destroy_actor(a)
m=ACT.spawn_actor_from_class(test.generated_class(),u.Vector(0,0,0));call(m,'LoadProgress');assert value(m,'HasLoaded') and value(m,'CachedFlood') and value(m,'CachedGrid') and value(m,'CachedHabitat');assert value(flood,'IsComplete')
worldgrid=next(a for a in ACT.get_all_level_actors() if a.get_class().get_name()=='BP_MicrogridController_C');assert value(worldgrid,'IsComplete') and value(worldgrid,'GridConnected');assert not u.GameplayStatics.get_all_actors_with_tag(m,'FloodProblem') and not u.GameplayStatics.get_all_actors_with_tag(m,'GridProblem');cases.append('checkpoint manager restores commissioned systems even when a completed marker is already absent')
call(m,'SaveCached');loaded=u.GameplayStatics.load_game_from_slot(slot,0);assert loaded.get_editor_property('GridDone');ACT.destroy_actor(m);assert u.GameplayStatics.delete_game_in_slot(slot,0)
r={'result':'PASS','tests':cases,'battery_capacity_kwh':.25,'clear_solar_kw':8,'cloud_solar_kw':1.5,'cloud_duration_seconds':24,'reserve_goal_seconds':23,'energy_model':'kW * accelerated hours, bounded battery','save_test':'real binary SaveGame + actual manager Blueprint; player slot untouched'}
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/microgrid-simulation.json'),'w') as f:json.dump(r,f,indent=2)
u.log('RE_MICROGRID_TESTS SUCCESS '+json.dumps(r))

