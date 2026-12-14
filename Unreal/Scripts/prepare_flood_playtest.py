"""Check animated component transforms and create an isolated flood playtest map."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import flood_layout as layout,blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');bp=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_FloodController')
a=ACT.spawn_actor_from_class(bp.generated_class(),u.Vector(*layout.BASE));components=a.get_components_by_class(u.StaticMeshComponent);water=next(c for c in components if c.get_name().startswith('CourtyardWater'));debris=next(c for c in components if c.get_name().startswith('Debris'));floor=next(c for c in components if c.get_name().startswith('CourtyardPaving'))
before=water.get_editor_property('relative_location').z;origin=a.get_actor_location();floor_z=floor.get_editor_property('relative_location').z
assert water.get_editor_property('mobility')==u.ComponentMobility.MOVABLE
for event in ['InteractDrain','InteractDrain','SelectStreet']:a.call_method(event)
for _ in range(20):a.call_method('ReceiveTick',(.1,))
after=water.get_editor_property('relative_location').z
assert after<before-3,(before,after)
assert abs(a.get_actor_location().z-origin.z)<.01,'Water motion moved the entire controller'
assert floor.get_editor_property('relative_location').z==floor_z
assert not debris.get_editor_property('visible')
ACT.destroy_actor(a)
# Compact the legacy header so the new puzzle feedback leaves the centre of the view clear.
hud=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_ValleyHUD');g=B.find_event_graph(hud)
for n in u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes():
 ref=B.get_node_reference(n)
 if ref=='self.DrawRect':
  try:
   if float(P.get_pin_value(b.pin(n,'ScreenY')))==22:b.value(n,'ScreenH',112)
  except:pass
 if ref=='self.DrawText':
  y=float(P.get_pin_value(b.pin(n,'ScreenY')))
  if y==128:b.value(n,'ScreenY',98)
  elif y in [98,155]:b.value(n,'Text','')
assert B.compile_blueprint(hud);E.save_loaded_asset(hud,False)
# Never save the playable source map after changing validation-only actors or spawn positions.
for s in ACT.get_all_level_actors():
 if isinstance(s,u.PlayerStart):s.set_actor_location(u.Vector(-5250,1600,layout.ground(-5250,1600)+120),False,False)
capture=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_RuntimeCapture');ACT.spawn_actor_from_class(capture.generated_class(),u.Vector(0,0,0))
assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/FloodValidation')
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/flood-spatial.json'),'w') as f:json.dump({'result':'PASS','water_level_before_cm':before,'water_level_after_cm':after,'root_stays_fixed':True,'paving_stays_fixed':True,'debris_removed':True,'water_is_movable':True},f,indent=2)
u.log('RE_FLOOD_SPATIAL SUCCESS')
