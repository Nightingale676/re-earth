import unreal as u,sys,os,math
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph,blueprint
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);ROOT='/Game/REEarth/Valley/Blueprints'
assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
for a in A.get_all_level_actors():
 if isinstance(a,u.DirectionalLight):a.light_component.set_intensity(6.0 if 'sun' in a.get_actor_label().lower() else 1.7)
 elif isinstance(a,u.SkyLight):a.light_component.set_intensity(1.4)
 elif isinstance(a,u.PostProcessVolume):
  s=a.get_editor_property('settings');s.set_editor_property('override_auto_exposure_bias',True);s.set_editor_property('auto_exposure_bias',.65);a.set_editor_property('settings',s)
assert L.save_current_level()
bp=blueprint('BP_CourtyardWideCapture',u.Actor,{})
if E.get_metadata_tag(bp,'REEarth.Built')!='1':
 q=Graph(bp);begin=q.event('self.ReceiveBeginPlay');delay=q.n('KismetSystemLibrary.Delay');q.go(begin,delay);b.value(delay,'Duration',3);camera=q.actor(delay,u.CameraActor.static_class());pc=q.n('GameplayStatics.GetPlayerController');target=q.n('PlayerController.SetViewTargetWithBlend');q.go(camera,target);q.con(pc,target,'self');q.con(camera,target,'NewViewTarget');pause=q.n('KismetSystemLibrary.Delay');q.go(target,pause);b.value(pause,'Duration',8);shot=q.n('KismetSystemLibrary.ExecuteConsoleCommand');q.go(pause,shot);b.value(shot,'Command','HighResShot 1280x720 filename='+os.path.abspath(os.path.join(os.path.dirname(__file__),'../Validation/art/courtyard-polished.png')).replace('\\','/'));q.save(tag='REEarth.Built')
p=u.Vector(-3200,200,1600);dest=u.Vector(-5900,2900,450);d=dest-p;camera=A.spawn_actor_from_class(u.CameraActor,p,u.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0));camera.camera_component.set_field_of_view(75);A.spawn_actor_from_class(bp.generated_class(),u.Vector());assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/CourtyardWideValidation');u.log('RE_COURTYARD_LIGHTING SUCCESS')
