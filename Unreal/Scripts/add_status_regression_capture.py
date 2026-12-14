"""Opt-in normal-map renderer regression capture, inactive in normal play."""
import unreal as u,sys,os
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;ROOT='/Game/REEarth/Valley/Blueprints';bp=E.load_asset(ROOT+'/BP_ValleyHUD')
if E.get_metadata_tag(bp,'REEarth.StatusRegressionCapture')!='1':
 q=Graph(bp);begin=q.event('self.ReceiveBeginPlay');cmd=q.n('KismetSystemLibrary.GetCommandLine');contains=q.n('KismetStringLibrary.Contains');q.con(cmd,contains,'SearchIn');b.value(contains,'Substring','-REEarthValidateHUD');q.go(begin,cmd);check=q.branch(cmd,contains);delay=q.n('KismetSystemLibrary.Delay');q.go((check,'then'),delay);b.value(delay,'Duration',6);cls=E.load_asset(ROOT+'/BP_REProgressManager').generated_class();manager=q.actor(delay,cls);msg=q.conststr('RE_NORMAL_MAP_STATUS ')
 for name in ['CachedFlood','CachedGrid','CachedHabitat']:
  val=q.external(name,cls,manager);word=q.ss(val,'DONE','REPAIR');msg=q.cat(msg,q.cat(name+'=',q.cat(word,' ')))
 log=q.n('KismetSystemLibrary.PrintString');q.go(manager,log);q.con(msg,log,'InString');b.value(log,'bPrintToScreen','false');b.value(log,'bPrintToLog','true');mixed=q.n('KismetStringLibrary.Contains');q.con(cmd,mixed,'SearchIn');b.value(mixed,'Substring','-REEarthStatusMixed');shot=q.n('KismetSystemLibrary.ExecuteConsoleCommand');q.go(log,shot);base=os.path.abspath(os.path.join(os.path.dirname(__file__),'../Validation/art')).replace('\\','/');q.con(q.ss(mixed,'HighResShot 1280x720 filename='+base+'/normal-map-mixed-status.png','HighResShot 1280x720 filename='+base+'/normal-map-fresh-status.png'),shot,'Command');q.save(tag='REEarth.StatusRegressionCapture');assert E.save_loaded_asset(bp,False)

q=Graph(bp);nodes=q.ed.list_all_nodes();cmd=next(n for n in nodes if u.BlueprintEditorLibrary.get_node_reference(n)=='KismetSystemLibrary.GetCommandLine')
if not u.BlueprintGraphPinLibrary.list_connected_pins(b.pin(cmd,'execute')):
 begin=next(n for n in nodes if u.BlueprintEditorLibrary.get_node_reference(n).endswith('.ReceiveBeginPlay'));following=u.BlueprintGraphPinLibrary.list_connected_pins(b.pin(begin,'then'));assert len(following)==1;dst=following[0];u.BlueprintGraphPinLibrary.break_pin_links(b.pin(begin,'then'));q.go(begin,cmd);b.connect(cmd,'then',u.BlueprintGraphPinLibrary.get_owning_node(dst),str(u.BlueprintGraphPinLibrary.get_pin_name(dst)));q.save();assert E.save_loaded_asset(bp,False)
u.log('RE_STATUS_CAPTURE SUCCESS')

