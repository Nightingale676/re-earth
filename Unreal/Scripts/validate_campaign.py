"""Exercise all story states and input transitions; build isolated renderer previews."""
import unreal as u,os,sys,json,hashlib,math
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);ROOT='/Game/REEarth/Valley/Blueprints';VAL='/Game/REEarth/Valley/Validation';BASE=os.path.dirname(__file__);data=json.load(open(os.path.join(BASE,'../Story/new_dawn.json')));save=os.path.abspath(os.path.join(BASE,'../Saved/SaveGames/REEarth_Phase1.sav'))
def digest():return hashlib.sha256(open(save,'rb').read()).hexdigest() if os.path.exists(save) else None
before=digest();assert L.load_level('/Game/REEarth/Maps/NewDawnValley');managerbp=E.load_asset(ROOT+'/BP_REProgressManager');campaignbp=E.load_asset(ROOT+'/BP_RECampaign');campaign=next(a for a in A.get_all_level_actors() if a.get_class()==campaignbp.generated_class());tests=[]
def child(name,parent):
 path=VAL+'/'+name
 if E.does_asset_exist(path):return E.load_asset(path)
 f=u.BlueprintFactory();f.set_editor_property('parent_class',parent);return u.AssetToolsHelpers.get_asset_tools().create_asset(name,VAL,u.Blueprint,f)
fixture=child('BP_CampaignStateFixture',managerbp.generated_class())
if E.get_metadata_tag(fixture,'REEarth.Built')!='1':
 q=Graph(fixture)
 for i in range(8):
  p=q.entry('State'+str(i))
  for key,val in [('HasLoaded',True),('SaveEnabled',False),('CachedGrid',bool(i&1)),('CachedFlood',bool(i&2)),('CachedHabitat',bool(i&4))]:p=q.set(p,key,value=val)
 q.save(tag='REEarth.Built');assert E.save_loaded_asset(fixture,False)
for a in list(A.get_all_level_actors()):
 if a.get_class()==managerbp.generated_class():A.destroy_actor(a)
manager=A.spawn_actor_from_class(fixture.generated_class(),u.Vector())
for i in range(8):
 manager.call_method('State'+str(i));campaign.call_method('UpdateStory');chapter=0 if not i&1 else 1 if not i&2 else 2 if not i&4 else 3;assert str(campaign.get_editor_property('ChapterTitle'))==data['chapters'][chapter]['title'];assert str(campaign.get_editor_property('TargetTag'))==data['chapters'][chapter]['tag']
 for name,visible in [('PowerDamage',not bool(i&1)),('WaterDamage',not bool(i&2)),('HabitatDamage',not bool(i&4)),('PowerLife',bool(i&1)),('WaterLife',bool(i&2)),('WaterBranches',True),('HabitatLife',bool(i&4)),('Welcome',i==7),('WelcomeText',i==7)]:assert campaign.get_editor_property(name).is_visible()==visible,(i,name)
 tests.append('repair combination '+str(i)+' selects the correct chapter, route and damaged/restored scenery')
manager.call_method('State0');campaign.call_method('InitializeStory');assert campaign.get_editor_property('ShowBriefing') and campaign.get_editor_property('PageIndex')==0
for page in [1,2]:campaign.call_method('ContinueStory');assert campaign.get_editor_property('PageIndex')==page and campaign.get_editor_property('ShowBriefing')
campaign.call_method('ContinueStory');assert not campaign.get_editor_property('ShowBriefing');tests.append('opening requires three pages and closes cleanly on Enter')
campaign.call_method('ToggleJournal');assert campaign.get_editor_property('ShowBriefing') and campaign.get_editor_property('PageIndex')==3;campaign.call_method('ToggleJournal');assert not campaign.get_editor_property('ShowBriefing');tests.append('N opens and closes the journal')
for i,key in [(1,'power'),(3,'water')]:
 manager.call_method('State'+str(i));campaign.call_method('UpdateStory');assert str(manager.get_editor_property('NoticeText'))==data['milestones'][key]
tests.append('real flag transitions publish the corresponding community radio message')
manager.call_method('State7');campaign.call_method('UpdateStory');assert campaign.get_editor_property('ShowBriefing') and campaign.get_editor_property('PageIndex')==4;assert str(campaign.get_editor_property('PageTitle'))==data['ending']['title'];campaign.call_method('ContinueStory');campaign.call_method('UpdateStory');assert not campaign.get_editor_property('ShowBriefing');tests.append('all repairs open the ending once and allow exploration afterwards');assert digest()==before;tests.append('player checkpoint hash unchanged')
# Native preview managers deliberately cannot read/write the player's save.
for label,complete in [('Opening',False),('Ending',True)]:
 assert L.load_level('/Game/REEarth/Maps/NewDawnValley');assert sum(a.get_class()==managerbp.generated_class() for a in A.get_all_level_actors())==1
 preview=child('BP_Story'+label+'Manager',managerbp.generated_class())
 if E.get_metadata_tag(preview,'REEarth.Built')!='1':
  q=Graph(preview);p=q.event('self.ReceiveBeginPlay')
  for key,val in [('SaveEnabled',False),('HasLoaded',True),('CachedGrid',complete),('CachedFlood',complete),('CachedHabitat',complete),('SavedGrid',complete),('SavedFlood',complete),('SavedHabitat',complete)]:p=q.set(p,key,value=val)
  if complete:
   for name,event in [('BP_MicrogridController','RestoreCommissioned'),('BP_FloodController','RestoreCompleted')]:
    cls=E.load_asset(ROOT+'/'+name).generated_class();actor=q.actor(p,cls);call=q.ed.add_call_function_node(cls.get_path_name()+':'+event);q.go(actor,call);q.con(actor,call,'self');p=call
   q.destroy_tag(p,'HabitatProblem')
  q.save(tag='REEarth.Built');assert E.save_loaded_asset(preview,False)
 for a in list(A.get_all_level_actors()):
  if a.get_class()==managerbp.generated_class():A.destroy_actor(a)
 A.spawn_actor_from_class(preview.generated_class(),u.Vector())
 name='BP_Story'+label+'Capture';capture=child(name,u.Actor.static_class())
 if E.get_metadata_tag(capture,'REEarth.Built')!='1':
  q=Graph(capture);p=q.event('self.ReceiveBeginPlay');delay=q.n('KismetSystemLibrary.Delay');q.go(p,delay);b.value(delay,'Duration',5);p=delay
  def shot(prev,filename):
   n=q.n('KismetSystemLibrary.ExecuteConsoleCommand');q.go(prev,n);b.value(n,'Command','HighResShot 1280x720 filename='+os.path.abspath(os.path.join(BASE,'../Validation/art/'+filename+'.png')).replace('\\','/'));return n
  p=shot(p,'story-'+label.lower());actor=q.actor(p,campaignbp.generated_class())
  for _ in range(3):
   call=q.ed.add_call_function_node(campaignbp.generated_class().get_path_name()+':ContinueStory');q.go(p if _ else actor,call);q.con(actor,call,'self');p=call
  camera=q.actor(p,u.CameraActor.static_class());pc=q.n('GameplayStatics.GetPlayerController');view=q.n('PlayerController.SetViewTargetWithBlend');q.go(camera,view);q.con(pc,view,'self');q.con(camera,view,'NewViewTarget');delay=q.n('KismetSystemLibrary.Delay');q.go(view,delay);b.value(delay,'Duration',3);shot(delay,'world-'+label.lower());q.save(tag='REEarth.Built');assert E.save_loaded_asset(capture,False)
 p=u.Vector(-3300,-100,1150);target=u.Vector(-5900,2900,350);d=target-p;camera=A.spawn_actor_from_class(u.CameraActor,p,u.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0));camera.camera_component.set_field_of_view(72);A.spawn_actor_from_class(capture.generated_class(),u.Vector());assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/Story'+label+'Validation')
assert digest()==before;json.dump({'result':'PASS','tests':tests,'player_checkpoint_unchanged':True,'preview_saves_disabled':True},open(os.path.join(BASE,'../Validation/art/campaign-tests.json'),'w'),indent=2);u.log('RE_CAMPAIGN_TESTS SUCCESS '+str(len(tests)))

