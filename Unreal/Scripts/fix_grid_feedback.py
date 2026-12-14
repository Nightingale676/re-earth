"""Align simulation actors with their world controls and expose commissioning progress."""
import unreal as u,sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,grid_layout,flood_layout
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints';L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');audit=[]
for a in A.get_all_level_actors():
 for name,base in [('BP_FloodController_C',flood_layout.BASE),('BP_MicrogridController_C',grid_layout.BASE)]:
  if a.get_class().get_name()==name:
   a.root_component.set_mobility(u.ComponentMobility.MOVABLE);a.set_actor_location(u.Vector(*base),False,True);assert (a.get_actor_location()-u.Vector(*base)).length()<1
   if name=='BP_MicrogridController_C':
    for key in grid_layout.POINTS:
     c=a.get_editor_property(key+'Console');p=c.get_world_location();x,y=grid_layout.POINTS[key];assert abs(p.x-x)<1 and abs(p.y-y)<1,(key,p);audit.append({'control':key,'world':[p.x,p.y,p.z]})
 if a.get_actor_label()=='SOLAR MICROGRID restored equipment':a.set_actor_hidden_in_game(True);a.set_actor_enable_collision(False)
 elif a.get_actor_label()=='SOLAR MICROGRID sign':a.text_render.set_text('SOLAR FIELD\nUSE THE LABELLED BREAKER AND FEEDER CONTROLS');a.text_render.set_world_size(20)
assert L.save_current_level()
bp=E.load_asset(ROOT+'/BP_MicrogridController')
if E.get_metadata_tag(bp,'REEarth.ClearGridGoal')!='1':
 assert B.add_member_variable(bp,'RepairGoal',B.get_basic_type_by_name('string'));assert B.compile_blueprint(bp);q=Graph(bp);event=q.entry('UpdateRepairGoal');assert B.compile_blueprint(bp)
 correct=q.both(q.eq(q.var('SelectorA'),1),q.both(q.eq(q.var('SelectorB'),2),q.eq(q.var('SelectorC'),1)))
 reserve=q.cat('CLOUD TEST: ',q.cat(q.integer(q.var('CloudRunSeconds')),' /23s | Food must be <=5 C. Keep both essentials powered.'))
 waiting=q.cat('NEXT: wait for cloud in ',q.cat(q.integer(q.sub(q.lit(30),q.var('PhaseSeconds'))),'s. Keep irrigation + cold store ON; shed lamps.'))
 goal=q.ss(q.var('IsComplete'),'POWER RESTORED: essential services survived the cloud test.',q.ss(q.neg(q.var('Diagnosed')),'NEXT: inspect the MAIN BREAKER with E.',q.ss(q.neg(correct),'NEXT: trace the safe wiring path using selectors A, B and C.',q.ss(q.neg(q.var('GridConnected')),'NEXT: return to the MAIN BREAKER and energize the bus.',q.ss(q.neg(q.both(q.var('LoadPump'),q.var('LoadCold'))),'NEXT: enable IRRIGATION and COLD STORAGE feeders. Lights are optional.',q.ss(q.var('Cloudy'),reserve,waiting))))))
 q.set(event,'RepairGoal',expr=goal);nodes=q.ed.list_all_nodes();service=next(n for n in nodes if B.get_node_reference(n)=='set self.ServiceStatus');following=P.list_connected_pins(b.pin(service,'then'));assert len(following)==1;P.break_pin_links(b.pin(service,'then'));call=q.call(service,'UpdateRepairGoal');b.connect(call,'then',P.get_owning_node(following[0]),str(P.get_pin_name(following[0])))
 completed=next(n for n in nodes if B.get_node_reference(n).endswith('.PrintString') and P.get_pin_value(b.pin(n,'InString')).startswith('GRID: COMMISSIONED:'));following=P.list_connected_pins(b.pin(completed,'then'));assert len(following)==1;P.break_pin_links(b.pin(completed,'then'));cls=E.load_asset(ROOT+'/BP_REProgressManager').generated_class();manager=q.actor(completed,cls);prev=q.set_external(manager,'NoticeText',cls,manager,value='POWER RESTORED\nIrrigation and food storage survived the cloud front.\nReliable clean energy now supports water and food security.');clock=q.n('GameplayStatics.GetTimeSeconds');prev=q.set_external(prev,'NoticeUntil',cls,manager,expr=q.add(clock,q.lit(12)));b.connect(prev,'then',P.get_owning_node(following[0]),str(P.get_pin_name(following[0])));q.save(tag='REEarth.ClearGridGoal');assert E.save_loaded_asset(bp,False)
hud=E.load_asset(ROOT+'/BP_ValleyHUD')
if E.get_metadata_tag(hud,'REEarth.ClearGridGoal')!='1':
 q=Graph(hud);nodes=q.ed.list_all_nodes();grid=next(n for n in nodes if B.get_node_reference(n)=='GameplayStatics.GetActorOfClass' and 'BP_MicrogridController' in P.get_pin_value(b.pin(n,'ActorClass')));row=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and float(P.get_pin_value(b.pin(n,'ScreenY')))==684);P.break_pin_links(b.pin(row,'Text'));q.con(q.external('RepairGoal',bp.generated_class(),grid),row,'Text');b.value(row,'Scale',.85);q.save(tag='REEarth.ClearGridGoal');assert E.save_loaded_asset(hud,False)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');assert L.save_current_level()
# A separate UI preview preserves the actual playable spawn and the user's checkpoint.
start=next(a for a in A.get_all_level_actors() if isinstance(a,u.PlayerStart));x,y=grid_layout.POINTS['Breaker'];start.set_actor_location(u.Vector(x-170,y,grid_layout.ground(x,y)+140),False,True);A.spawn_actor_from_class(E.load_asset(ROOT+'/BP_FreshStartCapture').generated_class(),u.Vector());assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/GridFeedbackValidation');json.dump({'result':'PASS','controls':audit,'legacy_decoration_hidden':True},open(os.path.join(os.path.dirname(__file__),'../Validation/art/grid-feedback.json'),'w'),indent=2);u.log('RE_GRID_FEEDBACK SUCCESS')
