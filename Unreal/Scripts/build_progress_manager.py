"""Checkpoint-only persistence: completed restorations survive a game restart."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from blueprint_runtime_tools import Graph,blueprint
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints';SLOT='REEarth_Phase1'
defaults={'HasLoaded':False,'SaveEnabled':True,'CachedFlood':False,'CachedGrid':False,'CachedHabitat':False,'SavedFlood':False,'SavedGrid':False,'SavedHabitat':False,'Message':'Loading restoration checkpoint...'}
bp=blueprint('BP_REProgressManager',u.Actor,defaults)
if E.get_metadata_tag(bp,'REEarth.ProgressBuilt')=='1':u.log('RE_PROGRESS ALREADY_BUILT');raise SystemExit
q=Graph(bp);save=E.load_asset(ROOT+'/BP_RESaveGame').generated_class();flood=E.load_asset(ROOT+'/BP_FloodController').generated_class();grid=E.load_asset(ROOT+'/BP_MicrogridController').generated_class()
entries={k:q.entry(k) for k in ['LoadProgress','RefreshProgress','SaveCached']};assert B.compile_blueprint(bp)
def external_call(prev,name,cls,target):
 n=q.ed.add_call_function_node(cls.get_path_name()+':'+name);assert n,name;q.go(prev,n);q.con(target,n,'self');return n
def ready(prev,text):
 prev=q.set(prev,'HasLoaded',value=True);prev=q.say(prev,text,'SAVE');tick=q.n('Actor.SetActorTickInterval');q.go(prev,tick);b.value(tick,'TickInterval',.5);return tick
# Load a typed SaveGame object, then restore each completed system to a safe commissioned state.
exists=q.n('GameplayStatics.DoesSaveGameExist');b.value(exists,'SlotName',SLOT);q.go(entries['LoadProgress'],exists);check=q.branch(exists,exists);ready(q.arm(check,'else'),'No checkpoint yet. Complete a restoration or press F5 to save.')
load=q.n('GameplayStatics.LoadGameFromSlot');b.value(load,'SlotName',SLOT);q.go((check,'then'),load);cast=q.n('cast '+save.get_path_name());q.go(load,cast);q.con(load,cast,'Object');castout=next(str(P.get_pin_name(p)) for p in B.list_all_pins(cast) if str(P.get_pin_name(p)).startswith('As'))
failed=q.set((cast,'CastFailed'),'SaveEnabled',value=False);ready(failed,'Checkpoint could not be read; the existing file will not be overwritten.')
schema=q.external('SchemaVersion',save,(cast,castout));version=q.branch((cast,'then'),q.eq(schema,1));bad=q.set((version,'else'),'SaveEnabled',value=False);ready(bad,'Checkpoint format is unsupported; the existing file is preserved.')
prev=q.arm(version,'then')
for source,cache,last in [('FloodDone','CachedFlood','SavedFlood'),('GridDone','CachedGrid','SavedGrid'),('HabitatDone','CachedHabitat','SavedHabitat')]:
 value=q.external(source,save,(cast,castout));prev=q.set(prev,cache,expr=value);prev=q.set(prev,last,expr=q.var(cache))
for flag,cls,event in [('CachedFlood',flood,'RestoreCompleted'),('CachedGrid',grid,'RestoreCommissioned')]:
 branch=q.branch(prev,q.var(flag));actor=q.actor((branch,'then'),cls);restored=external_call(actor,event,cls,actor);merge=q.set((branch,'else'),'Message',expr=q.var('Message'));q.go(restored,merge);prev=merge
branch=q.branch(prev,q.var('CachedHabitat'));killed=q.destroy_tag((branch,'then'),'HabitatProblem');merge=q.set((branch,'else'),'Message',expr=q.var('Message'));q.go(killed,merge);ready(merge,'Restoration checkpoint loaded. F5 saves completed work.')
# Save only cached completion flags, so EndPlay never dereferences actors being destroyed.
check=q.branch(entries['SaveCached'],q.both(q.var('HasLoaded'),q.var('SaveEnabled')));create=q.n('GameplayStatics.CreateSaveGameObject');b.value(create,'SaveGameClass',save.get_path_name());q.go((check,'then'),create);prev=create
for field,value in [('SchemaVersion',1),('FloodDone',q.var('CachedFlood')),('GridDone',q.var('CachedGrid')),('HabitatDone',q.var('CachedHabitat'))]:
 prev=q.set_external(prev,field,save,create,value=value) if isinstance(value,int) else q.set_external(prev,field,save,create,expr=value)
write=q.n('GameplayStatics.SaveGameToSlot');q.go(prev,write);q.con(create,write,'SaveGameObject');b.value(write,'SlotName',SLOT);okay=q.branch(write,write);prev=q.arm(okay,'then')
for last,cache in [('SavedFlood','CachedFlood'),('SavedGrid','CachedGrid'),('SavedHabitat','CachedHabitat')]:prev=q.set(prev,last,expr=q.var(cache))
q.say(prev,'Progress saved. Completed restorations will survive restarting.','SAVE');q.say(q.arm(okay,'else'),'Save failed. Press F5 to retry when storage is available.','SAVE')
# Refresh at two Hz and write immediately when a completion flag changes.
check=q.branch(entries['RefreshProgress'],q.var('HasLoaded'));f=q.actor((check,'then'),flood);prev=q.set(f,'CachedFlood',expr=q.either(q.var('CachedFlood'),q.external('IsComplete',flood,f)));g=q.actor(prev,grid);prev=q.set(g,'CachedGrid',expr=q.either(q.var('CachedGrid'),q.external('IsComplete',grid,g)))
markers=q.n('GameplayStatics.GetAllActorsWithTag');b.value(markers,'Tag','HabitatProblem');q.go(prev,markers);length=q.n('KismetArrayLibrary.Array_Length');q.con((markers,'OutActors'),length,'TargetArray');prev=q.set(markers,'CachedHabitat',expr=q.either(q.var('CachedHabitat'),q.eq(length,0)))
changed=None
for cache,last in [('CachedFlood','SavedFlood'),('CachedGrid','SavedGrid'),('CachedHabitat','SavedHabitat')]:
 differs=q.neg(q.op('EqualEqual_BoolBool',q.var(cache),q.var(last)));changed=differs if changed is None else q.either(changed,differs)
test=q.branch(prev,changed);q.call((test,'then'),'SaveCached')
e=q.event('self.ReceiveBeginPlay');q.call(e,'LoadProgress');tick=q.event('self.ReceiveTick');q.call(tick,'RefreshProgress');key=q.event('Key|F5');key.set_editor_property('consume_input',False);refresh=q.call((key,'Pressed'),'RefreshProgress');q.call(refresh,'SaveCached');end=q.event('self.ReceiveEndPlay');q.call(end,'SaveCached')
q.save(defaults,tag='REEarth.ProgressBuilt');u.get_default_object(bp.generated_class()).set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0);E.save_loaded_asset(bp,False)
u.log('RE_PROGRESS SUCCESS nodes='+str(q.i))
