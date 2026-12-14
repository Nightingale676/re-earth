"""Narrative wrapper for the existing three repair flags; no extra quest/save schema."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic,story_geometry
from blueprint_runtime_tools import Graph,blueprint
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;ROOT='/Game/REEarth/Valley/Blueprints';DATA=json.load(open(os.path.join(os.path.dirname(__file__),'../Story/new_dawn.json')))
defaults={'Ready':False,'ShowBriefing':False,'PageIndex':0,'PageTitle':'','PageBody':'','ChapterTitle':DATA['chapters'][0]['title'],'Objective':DATA['chapters'][0]['objective'],'TargetTag':'GridProblem','PowerDone':False,'WaterDone':False,'HabitatDone':False,'SeenPower':False,'SeenWater':False,'SeenHabitat':False,'AllWasDone':False,'NewPower':False,'NewWater':False,'NewHabitat':False,'NewAll':False,'RadioText':'','Message':''}
bp=blueprint('BP_RECampaign',u.Actor,defaults)
if E.get_metadata_tag(bp,'REEarth.CampaignBuilt')!='1':
 ic.component(bp,u.SceneComponent,'CampaignRoot');assets=story_geometry.build()
 for name,asset in assets.items():
  c=ic.component(bp,u.StaticMeshComponent,name);c.set_static_mesh(asset);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(name not in ['HabitatLife','PowerLife']);c.set_editor_property('visible',name.endswith('Damage'));c.set_material(0,asset.get_material(0))
 text=ic.component(bp,u.TextRenderComponent,'WelcomeText');text.set_editor_property('relative_location',u.Vector(-6080,3583,570));text.set_editor_property('relative_rotation',u.Rotator(pitch=0,yaw=-90,roll=0));text.set_text('WELCOME HOME');text.set_world_size(34);text.set_text_render_color(u.Color(255,227,161,255));text.set_visibility(False)
 q=Graph(bp);entries={n:q.entry(n) for n in ['UpdateStory','InitializeStory','UpdatePage','OpenBriefing','CloseBriefing','ContinueStory','ToggleJournal','ApplyInputLock','PublishRadio','OpenEnding']};assert B.compile_blueprint(bp);managercls=E.load_asset(ROOT+'/BP_REProgressManager').generated_class()
 # On-demand page content lives in a source JSON rather than in level-specific code.
 page=entries['UpdatePage']
 for i,d in enumerate(DATA['opening']+[DATA['resume'],DATA['ending']]):
  test=q.branch(page,q.eq(q.var('PageIndex'),i));p=q.set((test,'then'),'PageTitle',value=d['title']);q.set(p,'PageBody',value=d['body']);page=q.arm(test,'else')
 pc=q.n('GameplayStatics.GetPlayerController');valid=q.n('KismetSystemLibrary.IsValid');q.con(pc,valid,'Object');test=q.branch(entries['ApplyInputLock'],valid);move=q.n('Controller.SetIgnoreMoveInput');q.go((test,'then'),move);q.con(pc,move,'self');q.con(q.var('ShowBriefing'),move,'bNewMoveInput');look=q.n('Controller.SetIgnoreLookInput');q.go(move,look);q.con(pc,look,'self');q.con(q.var('ShowBriefing'),look,'bNewLookInput')
 p=q.set(entries['OpenBriefing'],'ShowBriefing',value=True);p=q.call(p,'UpdatePage');q.call(p,'ApplyInputLock');p=q.set(entries['CloseBriefing'],'ShowBriefing',value=False);q.call(p,'ApplyInputLock')
 shown=q.branch(entries['ContinueStory'],q.var('ShowBriefing'));nextpage=q.branch((shown,'then'),q.op('Less_IntInt',q.var('PageIndex'),q.lit(2)));p=q.set((nextpage,'then'),'PageIndex',expr=q.op('Add_IntInt',q.var('PageIndex'),q.lit(1)));q.call(p,'UpdatePage');q.call((nextpage,'else'),'CloseBriefing')
 shown=q.branch(entries['ToggleJournal'],q.var('ShowBriefing'));q.call((shown,'then'),'CloseBriefing');all_done=q.both(q.var('PowerDone'),q.both(q.var('WaterDone'),q.var('HabitatDone')));end=q.branch((shown,'else'),all_done)
 for arm,index in [('then',4),('else',3)]:p=q.set((end,arm),'PageIndex',value=index);q.call(p,'OpenBriefing')
 p=q.set(entries['OpenEnding'],'PageIndex',value=4);p=q.call(p,'UpdatePage');closed=q.branch(p,q.neg(q.var('ShowBriefing')));q.call((closed,'then'),'OpenBriefing')
 actor=q.actor(entries['PublishRadio'],managercls);p=q.set_external(actor,'NoticeText',managercls,actor,expr=q.var('RadioText'));clock=q.n('GameplayStatics.GetTimeSeconds');q.set_external(p,'NoticeUntil',managercls,actor,expr=q.add(clock,q.lit(12)))
 actor=q.actor(entries['UpdateStory'],managercls);valid=q.n('KismetSystemLibrary.IsValid');q.con(actor,valid,'Object');test=q.branch(actor,valid);loaded=q.branch((test,'then'),q.external('HasLoaded',managercls,actor));prev=(loaded,'then')
 for target,source in [('PowerDone','CachedGrid'),('WaterDone','CachedFlood'),('HabitatDone','CachedHabitat')]:prev=q.set(prev,target,expr=q.external(source,managercls,actor))
 for field,neg,positive in [('ChapterTitle',None,None),('Objective',None,None),('TargetTag',None,None)]:
  key={'ChapterTitle':'title','Objective':'objective','TargetTag':'tag'}[field];expr=q.ss(q.neg(q.var('PowerDone')),DATA['chapters'][0][key],q.ss(q.neg(q.var('WaterDone')),DATA['chapters'][1][key],q.ss(q.neg(q.var('HabitatDone')),DATA['chapters'][2][key],DATA['chapters'][3][key])));prev=q.set(prev,field,expr=expr)
 for component,condition in [('PowerDamage',q.neg(q.var('PowerDone'))),('WaterDamage',q.neg(q.var('WaterDone'))),('HabitatDamage',q.neg(q.var('HabitatDone'))),('PowerLife',q.var('PowerDone')),('HabitatLife',q.var('HabitatDone')),('Welcome',all_done),('WelcomeText',all_done)]:prev=q.visible(prev,component,condition)
 for new,current,seen in [('NewPower','PowerDone','SeenPower'),('NewWater','WaterDone','SeenWater'),('NewHabitat','HabitatDone','SeenHabitat')]:prev=q.set(prev,new,expr=q.both(q.var(current),q.neg(q.var(seen))));prev=q.set(prev,seen,expr=q.var(current))
 prev=q.set(prev,'NewAll',expr=q.both(all_done,q.neg(q.var('AllWasDone'))));prev=q.set(prev,'AllWasDone',expr=all_done);ready=q.branch(prev,q.var('Ready'));ending=q.branch((ready,'then'),q.var('NewAll'));q.call((ending,'then'),'OpenEnding');prev=(ending,'else')
 for key,flag in [('power','NewPower'),('water','NewWater'),('habitat','NewHabitat')]:
  changed=q.branch(prev,q.var(flag));p=q.set((changed,'then'),'RadioText',value=DATA['milestones'][key]);q.call(p,'PublishRadio');prev=(changed,'else')
 # Checkpoint flags are sampled before opening, avoiding fake milestone messages on load.
 p=q.call(entries['InitializeStory'],'UpdateStory');p=q.set(p,'Ready',value=True);ending=q.branch(p,all_done);p=q.set((ending,'then'),'PageIndex',value=4);q.call(p,'OpenBriefing');some=q.either(q.var('PowerDone'),q.either(q.var('WaterDone'),q.var('HabitatDone')));resumed=q.branch((ending,'else'),some)
 for arm,index in [('then',3),('else',0)]:p=q.set((resumed,arm),'PageIndex',value=index);q.call(p,'OpenBriefing')
 begin=q.event('self.ReceiveBeginPlay');interval=q.n('Actor.SetActorTickInterval');q.go(begin,interval);b.value(interval,'TickInterval',.5);delay=q.n('KismetSystemLibrary.Delay');q.go(interval,delay);b.value(delay,'Duration',1.5);q.call(delay,'InitializeStory');tick=q.event('self.ReceiveTick');q.call(tick,'UpdateStory');q.save(defaults,tag='REEarth.CampaignBuilt');assert E.save_loaded_asset(bp,False)
# Reopening/refreshing a visible journal must not stack controller input locks.
if E.get_metadata_tag(bp,'REEarth.BriefingInputGuard')!='1':
 q=Graph(bp);P=u.BlueprintGraphPinLibrary;nodes=q.ed.list_all_nodes();setter=next(n for n in nodes if B.get_node_reference(n)=='set self.ShowBriefing' and P.get_pin_value(b.pin(n,'ShowBriefing')).lower()=='true');incoming=P.list_connected_pins(b.pin(setter,'execute'));assert len(incoming)==1;src=incoming[0];P.break_pin_links(b.pin(setter,'execute'));test=q.branch((P.get_owning_node(src),str(P.get_pin_name(src))),q.neg(q.var('ShowBriefing')));q.go((test,'then'),setter);q.call((test,'else'),'UpdatePage');q.save(tag='REEarth.BriefingInputGuard');assert E.save_loaded_asset(bp,False)
# Bind story navigation on the possessed character, following the repaired H input path.
pawn=E.load_asset(ROOT+'/BP_ValleyExplorer')
if E.get_metadata_tag(pawn,'REEarth.StoryInput')!='1':
 q=Graph(pawn)
 for key,event in [('N','ToggleJournal'),('Enter','ContinueStory')]:
  e=q.event('Key|'+key);e.set_editor_property('consume_input',False);actor=q.actor((e,'Pressed'),bp.generated_class());call=q.ed.add_call_function_node(bp.generated_class().get_path_name()+':'+event);q.go(actor,call);q.con(actor,call,'self')
 q.save(tag='REEarth.StoryInput');assert E.save_loaded_asset(pawn,False)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
if not any(a.get_class()==bp.generated_class() for a in A.get_all_level_actors()):a=A.spawn_actor_from_class(bp.generated_class(),u.Vector());a.set_actor_label('New Dawn campaign - radio, journal and restoration visuals')
# Stronger light/shadow separation helps the damaged scenery read as a different place.
for a in A.get_all_level_actors():
 if isinstance(a,u.DirectionalLight):a.light_component.set_intensity(4.8 if 'sun' in a.get_actor_label().lower() else .7)
 elif isinstance(a,u.SkyLight):a.light_component.set_intensity(.95)
 elif isinstance(a,u.ExponentialHeightFog):a.component.set_editor_property('fog_density',.006);a.component.set_editor_property('start_distance',6500)
 elif isinstance(a,u.PostProcessVolume):
  settings=a.get_editor_property('settings');settings.set_editor_property('override_auto_exposure_bias',True);settings.set_editor_property('auto_exposure_bias',.35);a.set_editor_property('settings',settings)
assert L.save_current_level();u.log('RE_CAMPAIGN SUCCESS')

