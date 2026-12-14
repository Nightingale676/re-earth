"""A separate validation map captures the actual possessed player in native game mode."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem)
p='/Game/REEarth/Valley/Blueprints/BP_RuntimeCapture';bp=E.load_asset(p)
if not bp:
 f=u.BlueprintFactory();f.set_editor_property('parent_class',u.Actor);bp=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_RuntimeCapture','/Game/REEarth/Valley/Blueprints',u.Blueprint,f)
 g=B.find_event_graph(bp);ev=b.entry(g,'self.ReceiveBeginPlay')
 pc=b.node(g,'GameplayStatics.GetPlayerController',0,300)
 rot=b.node(g,'Controller.SetControlRotation',300,0);b.connect(ev,'then',rot,'execute');b.connect(pc,'ReturnValue',rot,'self');angles=b.node(g,'KismetMathLibrary.MakeRotator',200,500);b.value(angles,'Pitch',-12);b.value(angles,'Yaw',-32);b.connect(angles,'ReturnValue',rot,'NewRotation')
 delay=b.node(g,'KismetSystemLibrary.Delay',600,0);b.value(delay,'Duration',8);b.connect(rot,'then',delay,'execute')
 shot=b.node(g,'KismetSystemLibrary.ExecuteConsoleCommand',900,0);b.connect(delay,'then',shot,'execute');b.value(shot,'Command','HighResShot 1280x720 filename='+os.path.abspath(os.path.join(os.path.dirname(__file__),'../Validation/art/actual-player.png')).replace('\\','/'))
 assert B.compile_blueprint(bp);E.save_loaded_asset(bp,False)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(bp.generated_class(),u.Vector(0,0,0))
assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/RuntimeValidation')
u.log('RE_RUNTIME_MAP READY')



