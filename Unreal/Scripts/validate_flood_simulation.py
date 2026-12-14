"""Exercise the actual Blueprint solver and interaction events in a headless editor world."""
import unreal as u,os,json,sys
sys.path.insert(0,os.path.dirname(__file__))
import flood_layout as layout
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');ACT=u.get_editor_subsystem(u.EditorActorSubsystem);bp=u.load_asset('/Game/REEarth/Valley/Blueprints/BP_FloodController');cases=[]
# An explicit Blueprint fixture supplies power without exposing internal runtime variables in the game.
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary
fixture_path='/Game/REEarth/Valley/Validation/BP_FloodHydraulicFixture';fixture=E.load_asset(fixture_path)
if not fixture:
 factory=u.BlueprintFactory();factory.set_editor_property('parent_class',bp.generated_class());fixture=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_FloodHydraulicFixture','/Game/REEarth/Valley/Validation',u.Blueprint,factory)
 graph=B.find_event_graph(fixture);event=b.entry(graph,'Custom|ProvideFixturePower');setter=b.node(graph,'set self.PumpPowerAvailable');b.connect(event,'then',setter,'execute');b.value(setter,'PumpPowerAvailable','true');assert B.compile_blueprint(fixture);E.save_loaded_asset(fixture,False)
bp=fixture

def new():
 a=ACT.spawn_actor_from_class(bp.generated_class(),u.Vector(*layout.BASE));a.call_method('ProvideFixturePower');return a
def call(a,name):return a.call_method(name)
def val(a,name):return a.get_editor_property(name)
def tick(a,seconds):
 for i in range(round(seconds*10)):
  a.call_method('ReceiveTick',(.1,))
  volumes=[float(val(a,k)) for k in ['CourtyardLitres','StreetLitres','StoredLitres','WetlandLitres']]
  assert min(volumes)>=-.1,volumes
  assert abs(sum(volumes)-120000)<2,volumes
  assert val(a,'StoredLitres')<=16000.1
# Opening an outlet while blocked must not magically drain the flood.
a=new();call(a,'SelectWetland');tick(a,3);assert val(a,'CourtyardLitres')==120000
call(a,'InteractDrain');assert val(a,'DrainInspected') and not val(a,'DrainCleared');tick(a,2);assert val(a,'CourtyardLitres')==120000
call(a,'InteractDrain');assert val(a,'DrainCleared');cases.append('diagnosis before clearing; blocked outlet cannot drain')
# A tempting shortcut has a visible downstream consequence, followed by recovery.
call(a,'SelectStreet');tick(a,4);assert val(a,'StreetLitres')>19000 and val(a,'CourtyardLitres')<101000;cases.append('street shortcut transfers flood downstream')
call(a,'ResetFlood');assert val(a,'StreetLitres')==0 and val(a,'CourtyardLitres')==120000 and not val(a,'DrainCleared');cases.append('local reset restores initial state')
call(a,'InteractDrain');call(a,'InteractDrain');call(a,'SelectStorage');tick(a,22);assert val(a,'StoredLitres')==16000 and val(a,'StreetLitres')>5000;cases.append('limited storage overflows into street')
call(a,'SelectWetland');tick(a,60);assert val(a,'IsComplete') and val(a,'StreetLitres')<=1000 and val(a,'CourtyardLitres')<=1000;cases.append('wetland drains courtyard and relieves street; combined goals complete')
ACT.destroy_actor(a)
# Wetland-first remains recoverable: the solar pump can recover retained wetland water.
a=new();call(a,'InteractDrain');call(a,'InteractDrain');call(a,'SelectWetland');tick(a,45);assert val(a,'CourtyardLitres')<=1 and not val(a,'IsComplete')
call(a,'SelectStorage');tick(a,7);assert val(a,'IsComplete') and val(a,'StoredLitres')>=6000;cases.append('wetland-first path can still store water; no dead end')
ACT.destroy_actor(a)
report={'result':'PASS','tests':cases,'conservation':'120,000 L conserved within 2 L across every Blueprint tick','negative_volumes':False,'storage_capacity_litres':16000,'tested_code':'actual Blueprint custom events and ReceiveTick, not a mirrored Python solver'}
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/flood-simulation.json'),'w') as f:json.dump(report,f,indent=2)
u.log('RE_FLOOD_SIMULATION SUCCESS '+json.dumps(report))


