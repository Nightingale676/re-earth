"""Preserve verified prior restoration once, without overwriting an existing player checkpoint."""
import unreal as u,os,json,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints';slot='REEarth_Phase1';report={'slot':slot,'existing_preserved':u.GameplayStatics.does_save_game_exist(slot,0)}
if not report['existing_preserved']:
 p=os.path.join(os.path.dirname(__file__),'../Validation/art/flood-runtime.json');flood=False
 if os.path.exists(p):
  with open(p) as f:r=json.load(f);flood=bool(r.get('completion_observed')) and r.get('result')=='PASS'
 p=os.path.join(os.path.dirname(__file__),'../Validation/art/flood-runtime.log');habitat=False
 if os.path.exists(p):
  with open(p,encoding='utf8',errors='replace') as f:habitat='HABITAT RESTORED:' in f.read()
 obj=u.GameplayStatics.create_save_game_object(E.load_asset(ROOT+'/BP_RESaveGame').generated_class())
 for k,v in {'SchemaVersion':1,'FloodDone':flood,'GridDone':False,'HabitatDone':habitat}.items():obj.set_editor_property(k,v)
 assert u.GameplayStatics.save_game_to_slot(obj,slot,0);report.update({'flood_preserved':flood,'habitat_preserved':habitat,'grid_new_challenge':True})
# Completed experiments are now retained, so the old restart hint must not suggest that restarting clears them.
bp=E.load_asset(ROOT+'/BP_FloodController');g=B.find_event_graph(bp)
for node in u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes():
 for pin in B.list_all_pins(node):
  if str(P.get_pin_name(pin)) in ['Message','InString']:
   text=P.get_pin_value(pin)
   if 'Restart the game to repeat' in text:
    P.set_pin_value(pin,text.replace('Flood restored. Restart the game to repeat this experiment; the other regions remain explorable.','Restoration is checkpointed. Explore POWER and HABITAT; T resets only an unfinished flood experiment.'))
assert B.compile_blueprint(bp);E.save_loaded_asset(bp,False)
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/profile-migration.json'),'w') as f:json.dump(report,f,indent=2)
# A copy is used for the rendered control check. The main map keeps its overlook spawn.
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in ACT.get_all_level_actors():
 if isinstance(a,u.PlayerStart):a.set_actor_location(u.Vector(-5030,-3200,310),False,False)
capture=E.load_asset(ROOT+'/BP_RuntimeCapture');ACT.spawn_actor_from_class(capture.generated_class(),u.Vector(0,0,0))
assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/MicrogridValidation')
u.log('RE_PROFILE_PREPARED '+json.dumps(report))
