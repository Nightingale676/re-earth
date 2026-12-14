"""Fix explorer units and add a small, session-only environmental restoration loop."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic
from valley_geometry import Mesh,place,ACT
from build_valley import ground
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;ROOT='/Game/REEarth/Valley';L=u.get_editor_subsystem(u.LevelEditorSubsystem)
ic.folder=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/CharacterV2'))
character=ic.import_fbx('Explorer_CM.fbx','SK_REExplorer_CM',True)
# Material slots are bound explicitly by assign_character_materials.py; preserve them here.
player=E.load_asset(ROOT+'/Blueprints/BP_ValleyExplorer')
s=u.get_engine_subsystem(u.SubobjectDataSubsystem)
for h in s.k2_gather_subobject_data_for_blueprint(player):
 obj=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
 if isinstance(obj,u.SkeletalMeshComponent):
  obj.set_skeletal_mesh_asset(character);obj.set_editor_property('relative_scale3d',u.Vector(1,1,1));obj.set_editor_property('relative_location',u.Vector(0,0,-98.5));obj.set_editor_property('visible',True);obj.set_editor_property('hidden_in_game',False);obj.set_editor_property('owner_no_see',False);obj.set_editor_property('bounds_scale',1.5)
 if isinstance(obj,u.SpringArmComponent):
  obj.set_editor_property('target_arm_length',450);obj.set_editor_property('relative_location',u.Vector(0,0,55));obj.set_editor_property('socket_offset',u.Vector(0,35,0));obj.set_editor_property('do_collision_test',True)
assert B.compile_blueprint(player);E.save_loaded_asset(player,False)
# A reusable repair-site actor: proximity-gated E removes a visible damaged shell.
path=ROOT+'/Blueprints/BP_RestorationSite';site=E.load_asset(path)
if not site:
 f=u.BlueprintFactory();f.set_editor_property('parent_class',u.Actor);site=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_RestorationSite',ROOT+'/Blueprints',u.Blueprint,f)
 b.add_var(site,'Outcome','string','Restored. A small step towards a resilient city.')
 shell=Mesh();shell.box((0,0,65),(130,100,130),(.34,.14,.075));shell.box((0,-54,85),(100,12,60),(.8,.08,.025,.4));shell.tube((0,0,130),(0,0,210),5,5,(.3,.2,.1),8);shell.ellipsoid((0,0,220),(18,18,18),(.8,.07,.02,.8),1)
 mesh=shell.asset('DamagedRestorationConsole',False)
 c=ic.component(site,u.StaticMeshComponent,'DamagedConsole');c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision')
 g=B.find_event_graph(site);ev=b.entry(g,'Key|E');ev.set_editor_property('consume_input',False)
 pawn=b.node(g,'GameplayStatics.GetPlayerPawn',0,300);dist=b.node(g,'self.GetDistanceTo',230,300);b.connect(pawn,'ReturnValue',dist,'OtherActor')
 less=b.node(g,'KismetMathLibrary.Less_DoubleDouble',450,300);b.connect(dist,'ReturnValue',less,'A');b.value(less,'B',350)
 branch=b.node(g,'|IfThenElse',500,0);b.connect(ev,'Pressed',branch,'execute');b.connect(less,'ReturnValue',branch,'Condition')
 outcome=b.node(g,'self.Outcome',720,300);show=b.node(g,'KismetSystemLibrary.PrintString',750,0);b.connect(outcome,'Outcome',show,'InString');b.value(show,'Duration',16);b.value(show,'TextColor','(R=0.4,G=1,B=0.7,A=1)');b.connect(branch,'then',show,'execute')
 destroy=b.node(g,'self.K2_DestroyActor',1100,0);b.connect(show,'then',destroy,'execute')
 assert B.compile_blueprint(site);u.get_default_object(site.generated_class()).set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0);assert B.compile_blueprint(site);E.save_loaded_asset(site,False)
# Damage actors disappear on repair, revealing the green operating console and restored planting below.
assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
actors=ACT.get_all_level_actors()
if not any(a.get_class()==site.generated_class() for a in actors):
 specs=[('WATER FILTER',-7700,6000,'FILTER RESTORED: cleared the clogged intake and replaced filter media. This reduces sediment; drinking water still needs treatment.'),('SOLAR MICROGRID',-5700,-3500,'MICROGRID RESTORED: reconnected the isolated solar circuit. Renewable local power supports essential services; storage is needed at night.'),('POLLINATOR HABITAT',2400,3300,'HABITAT RESTORED: removed dumped waste and protected native planting. Diverse local plants support pollinators and reduce soil erosion.')]
 for title,x,y,outcome in specs:
  z=ground(x,y)+8
  clean=Mesh();clean.box((0,0,45),(120,90,90),(.12,.32,.23));clean.box((0,-48,65),(90,8,45),(.09,.65,.45,.65));clean.ellipsoid((0,0,145),(20,20,20),(.12,.8,.4,.6),1)
  if 'WATER' in title:
   for dx in [-120,120]:clean.tube((dx,0,0),(dx,0,130),40,40,(.22,.42,.44),12)
  elif 'SOLAR' in title:
   clean.box((0,130,95),(270,140,12),(.07,.2,.4));clean.tube((0,130,0),(0,130,95),8,8,(.3,.35,.3),8)
  else:
   for dx,dy in [(-95,20),(95,10),(10,100),(-70,110)]:
    clean.tube((dx,dy,0),(dx,dy,75),4,3,(.13,.34,.09),6);clean.ellipsoid((dx,dy,75),(24,24,14),(.8,.55,.14),1)
  place(clean.asset('Restored'+title.replace(' ',''),False),(x,y,z),label=title+' restored equipment',folder='Restoration')
  a=ACT.spawn_actor_from_class(site.generated_class(),u.Vector(x,y,z));a.set_actor_label('REPAIR '+title);a.set_editor_property('Outcome',outcome)
  sign=ACT.spawn_actor_from_class(u.TextRenderActor,u.Vector(x,y-90,z+270),u.Rotator(pitch=0,yaw=180,roll=0));sign.set_actor_label(title+' sign');sign.text_render.set_text(title);sign.text_render.set_world_size(27);sign.text_render.set_text_render_color(u.Color(235,220,150,255))
assert L.save_current_level()
# HUD progress derives directly from the damaged sites remaining in the world.
hud=E.load_asset(ROOT+'/Blueprints/BP_ValleyHUD');g=B.find_event_graph(hud);nodes=u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes()
for n in nodes:
 ref=B.get_node_reference(n)
 if ref=='self.DrawRect':b.value(n,'ScreenW',900);b.value(n,'ScreenH',170)
 if ref=='self.DrawText':
  y=float(u.BlueprintGraphPinLibrary.get_pin_value(b.pin(n,'ScreenY')))
  if y==68:b.value(n,'Text','RESTORE THE VALLEY: repair water, solar power and native habitat.')
  elif y==98:b.value(n,'Text','WASD Move | SHIFT Sprint | SPACE Jump | E Repair / Read | R Return')
if E.get_metadata_tag(hud,'REEarth.RestorationHUD')!='1':
 last=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and float(u.BlueprintGraphPinLibrary.get_pin_value(b.pin(n,'ScreenY')))==98)
 allsites=b.node(g,'GameplayStatics.GetAllActorsOfClass',0,900);b.value(allsites,'ActorClass',site.generated_class().get_path_name())
 length=b.node(g,'KismetArrayLibrary.Array_Length',300,1100);b.connect(allsites,'OutActors',length,'TargetArray')
 conv=b.node(g,'KismetStringLibrary.Conv_IntToString',500,1100);b.connect(length,'ReturnValue',conv,'InInt')
 append=b.node(g,'KismetStringLibrary.Concat_StrStr',700,1100);b.value(append,'A','Damaged sites remaining: ');b.connect(conv,'ReturnValue',append,'B')
 draw=b.node(g,'self.DrawText',1000,900);b.connect(last,'then',allsites,'execute');b.connect(allsites,'then',draw,'execute');b.connect(append,'ReturnValue',draw,'Text');b.value(draw,'ScreenX',38);b.value(draw,'ScreenY',128);b.value(draw,'TextColor','(R=0.5,G=1,B=0.65,A=1)')
 hint=b.node(g,'self.DrawText',1300,900);b.connect(draw,'then',hint,'execute');b.value(hint,'Text','First: WATER FILTER down the path from the overlook. Green console = restored.');b.value(hint,'ScreenX',38);b.value(hint,'ScreenY',155);b.value(hint,'Scale',.95);b.value(hint,'TextColor','(R=0.94,G=0.9,B=0.73,A=1)')
 E.set_metadata_tag(hud,'REEarth.RestorationHUD','1')
assert B.compile_blueprint(hud);E.save_loaded_asset(hud,False)
# Check actual spawned bounds: this catches the 100x scale error that skeleton checks missed.
a=ACT.spawn_actor_from_class(player.generated_class(),u.Vector(-8200,6150,870));origin,extent,radius=u.SystemLibrary.get_component_bounds(a.mesh)
assert 80<extent.z/a.mesh.get_editor_property('bounds_scale')<110, 'Explorer must be human-sized; half-height='+str(extent.z)
assert a.mesh.get_editor_property('visible') and not a.mesh.get_editor_property('hidden_in_game')
ACT.destroy_actor(a)
report={'result':'PASS','character_half_height_cm':extent.z/a.mesh.get_editor_property('bounds_scale'),'repair_sites':3,'blueprints':['BP_ValleyExplorer','BP_RestorationSite','BP_ValleyHUD'],'purpose':'water filtration, renewable energy, pollinator habitat','progress':'session only; restarting resets repairs'}
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/restoration-build.json'),'w') as f:json.dump(report,f,indent=2)
u.log('RE_RESTORATION_BUILD SUCCESS '+json.dumps(report))




