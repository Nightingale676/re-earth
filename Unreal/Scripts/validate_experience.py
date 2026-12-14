"""Exercise actual Blueprint proximity/state decisions without changing the player save."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import grid_layout,flood_layout,blueprints as b
from blueprint_runtime_tools import Graph,blueprint
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints';L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');actors=A.get_all_level_actors();exp=next(a for a in actors if a.get_class().get_name()=='BP_REExperience_C');flood=next(a for a in actors if a.get_class().get_name()=='BP_FloodController_C');grid=next(a for a in actors if a.get_class().get_name()=='BP_MicrogridController_C');cases=[]
def at(ident):
 data=next(d for d in json.load(open(os.path.join(os.path.dirname(__file__),'../Validation/art/experience-targets.json'))) if d['id']==ident);exp.set_actor_location(u.Vector(*data['position']),False,True);exp.call_method('EvaluateTargets');assert exp.get_editor_property('CurrentTargetId')==ident,(ident,exp.get_editor_property('CurrentTargetId'));return str(exp.get_editor_property('PromptText'))
assert 'Inspect' in at(100);flood.call_method('InteractDrain');assert 'Clear' in at(100);flood.call_method('InteractDrain');assert 'cleared' in at(100);cases.append('intake prompt follows inspect / clear / cleared state')
assert 'Inspect' in at(200);grid.call_method('InteractBreaker');assert 'Energize' in at(200);cases.append('breaker diagnosis changes action prompt')
for ident in [101,102,103,201,202,203,204,205,206,300,301,302,303,400]:at(ident)
cases.append('all valves, selectors, loads, notes and habitat select at their authored positions')
exp.set_actor_location(u.Vector(10000,-10000,200),False,True);exp.call_method('EvaluateTargets');assert exp.get_editor_property('CurrentTargetId')==-1 and not exp.get_editor_property('PromptText');cases.append('empty space hides prompt')
flood.call_method('RestoreCompleted');grid.call_method('RestoreCommissioned');assert 'Disable' in at(204);cases.append('commissioned system retains live feeder controls')
for ident in [100,200,201]:
 d=next(d for d in json.load(open(os.path.join(os.path.dirname(__file__),'../Validation/art/experience-targets.json'))) if d['id']==ident);exp.set_actor_location(u.Vector(*d['position']),False,True);exp.call_method('EvaluateTargets');assert exp.get_editor_property('CurrentTargetId')!=ident
cases.append('completed repair controls no longer advertise unusable actions')
# A fresh main-map load discards all test mutations before authoring an isolated runtime preview.
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');actors=A.get_all_level_actors();start=next(a for a in actors if isinstance(a,u.PlayerStart));x,y=grid_layout.POINTS['Breaker'];start.set_actor_location(u.Vector(x-160,y,grid_layout.ground(x,y)+140),False,True)
A.spawn_actor_from_class(E.load_asset(ROOT+'/BP_RuntimeCapture').generated_class(),u.Vector())
# Log native playback and prompt state after startup; never paint diagnostics onto the HUD.
bp=blueprint('BP_ExperienceRuntimeAudit',u.Actor,{})
if E.get_metadata_tag(bp,'REEarth.AuditBuilt')!='1':
 q=Graph(bp);begin=q.event('self.ReceiveBeginPlay');delay=q.n('KismetSystemLibrary.Delay');q.go(begin,delay);b.value(delay,'Duration',5);ex=q.actor(delay,E.load_asset(ROOT+'/BP_REExperience').generated_class());wave=q.external('WindAudio',E.load_asset(ROOT+'/BP_REExperience').generated_class(),ex);playing=q.n('AudioComponent.IsPlaying');q.con(wave,playing,'self');conv=q.n('KismetStringLibrary.Conv_BoolToString');q.con(playing,conv,'InBool');msg=q.cat('RE_NATIVE_AUDIO WindPlaying=',conv);msg=q.cat(msg,q.cat(' Prompt=',q.external('PromptText',E.load_asset(ROOT+'/BP_REExperience').generated_class(),ex)));log=q.n('KismetSystemLibrary.PrintString');q.go(ex,log);q.con(msg,log,'InString');b.value(log,'bPrintToScreen','false');q.save(tag='REEarth.AuditBuilt')
A.spawn_actor_from_class(bp.generated_class(),u.Vector());assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/ExperienceValidation')
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/experience-tests.json'),'w') as f:json.dump({'result':'PASS','cases':cases,'player_save_modified':False},f,indent=2)
u.log('RE_EXPERIENCE_TESTS SUCCESS '+str(len(cases)))
