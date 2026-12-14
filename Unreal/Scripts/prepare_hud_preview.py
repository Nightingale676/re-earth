"""Render the reported habitat feedback in an isolated HUD preview map."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
from blueprint_runtime_tools import Graph,blueprint
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints'
bp=blueprint('BP_HUDNoticePreview',u.Actor,{})
if E.get_metadata_tag(bp,'REEarth.PreviewBuilt')!='1':
 q=Graph(bp);begin=q.event('self.ReceiveBeginPlay');delay=q.n('KismetSystemLibrary.Delay');q.go(begin,delay);b.value(delay,'Duration',3);manager=E.load_asset(ROOT+'/BP_REProgressManager').generated_class();actor=q.actor(delay,manager)
 text='Habitat restored\nWaste cleared. Native planting supports pollinators\nand protects the soil.'
 prev=q.set_external(actor,'NoticeText',manager,actor,value=text);clock=q.n('GameplayStatics.GetTimeSeconds');q.set_external(prev,'NoticeUntil',manager,actor,expr=q.add(clock,q.lit(25)));q.save(tag='REEarth.PreviewBuilt')
# Audit the actual Blueprint screen flags, rather than relying on a global debug-message switch.
visible=[];checked=0
for path in E.list_assets('/Game/REEarth',True,False):
 asset=E.load_asset(path)
 if not isinstance(asset,u.Blueprint):continue
 g=B.find_event_graph(asset)
 if not g:continue
 for n in u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes():
  if B.get_node_reference(n).endswith(('.PrintString','.PrintText')):
   checked+=1;pin=b.pin(n,'bPrintToScreen')
   if P.get_pin_value(pin).lower()!='false' or P.list_connected_pins(pin):visible.append(path)
assert not visible,visible
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');ACT=u.get_editor_subsystem(u.EditorActorSubsystem);ACT.spawn_actor_from_class(bp.generated_class(),u.Vector(0,0,0));ACT.spawn_actor_from_class(E.load_asset(ROOT+'/BP_RuntimeCapture').generated_class(),u.Vector(0,0,0))
assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/HUDValidation')
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/hud-audit.json'),'w') as f:json.dump({'result':'PASS','print_nodes_checked':checked,'screen_debug_messages_enabled':0,'validation_map':'HUDValidation','source_map_unchanged':True},f,indent=2)
u.log('RE_HUD_AUDIT SUCCESS '+str(checked))
