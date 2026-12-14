"""Readable courtyard transformation plus correctly timed story renderer captures."""
import unreal as u,os,sys,math,random
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic
from blueprint_runtime_tools import Graph
from valley_geometry import Mesh,ROOT as ART
from build_valley import ground
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);ROOT=ART+'/Blueprints';VAL=ART+'/Validation';bp=E.load_asset(ROOT+'/BP_RECampaign')
if E.get_metadata_tag(bp,'REEarth.CanopyStages')!='1':
 branches=Mesh();leaves=Mesh();r=random.Random(1095)
 for cx,cy,h in [(-4400,1450,900),(-6600,3900,1080)]:
  z=ground(cx,cy);wood=(.20,.12,.055);branches.tube((cx,cy,z),(cx+35,cy-20,z+h*.48),30,20,wood,9);branches.tube((cx+35,cy-20,z+h*.48),(cx-20,cy+10,z+h*.9),20,6,wood,8)
  for j in range(10):
   a=j*math.tau/10;tx=cx+math.cos(a)*r.uniform(180,320);ty=cy+math.sin(a)*r.uniform(160,280);tz=z+h*r.uniform(.65,.93);branches.tube((cx+20,cy,z+h*.45),(tx,ty,tz),12,3,wood,7)
   for k in range(120):
    a=r.uniform(0,math.tau);rr=math.sqrt(r.random())*195;x=tx+math.cos(a)*rr;y=ty+math.sin(a)*rr;zz=tz+r.uniform(-55,115);a=r.uniform(0,math.tau);dx=math.cos(a);dy=math.sin(a);length=r.uniform(18,32);w=length*.45;c=(r.uniform(.09,.20),r.uniform(.24,.38),r.uniform(.04,.09));leaves.add([(x-dx*length,y-dy*length,zz),(x-dy*w,y+dx*w,zz+8),(x+dx*length,y+dy*length,zz+4),(x+dy*w,y-dx*w,zz+8)],[(0,1,2),(0,2,3)],c)
 for name,mesh,kind,visible in [('WaterBranches',branches,'Wood',True),('WaterLife',leaves,'Leaf',False)]:
  asset=mesh.asset('Story_'+name,False,False,True);mat=E.load_asset(ART+'/RealisticPack/Materials/M_REPack_Wood') if kind=='Wood' else E.load_asset(ART+'/Materials/M_PBR_Leaf');asset.set_material(0,mat);assert E.save_loaded_asset(asset,False);c=ic.component(bp,u.StaticMeshComponent,name);c.set_static_mesh(asset);c.set_material(0,mat);c.set_collision_profile_name('NoCollision');c.set_visibility(visible);c.set_cast_shadow(True)
 q=Graph(bp);nodes=q.ed.list_all_nodes();anchor=None
 for n in nodes:
  if B.get_node_reference(n).endswith('.SetVisibility'):
   link=P.list_connected_pins(b.pin(n,'self'))
   if link and str(P.get_pin_name(link[0]))=='WelcomeText':anchor=n;break
 assert anchor;old=P.list_connected_pins(b.pin(anchor,'then'));assert len(old)==1;P.break_pin_links(b.pin(anchor,'then'));p=q.visible(anchor,'WaterLife',q.var('WaterDone'));b.connect(p,'then',P.get_owning_node(old[0]),str(P.get_pin_name(old[0])));q.save(tag='REEarth.CanopyStages');assert E.save_loaded_asset(bp,False)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');hidden=0
for a in A.get_all_level_actors():
 if a.get_actor_label()=='Landmark tree':
  p=a.get_actor_location()
  if any(abs(p.x-x)<2 and abs(p.y-y)<2 for x,y in [(-4400,1450),(-6600,3900)]):a.set_actor_hidden_in_game(True);a.set_actor_enable_collision(False);hidden+=1
assert hidden==2,hidden;assert L.save_current_level()
# A screenshot request completes on the next rendered frame: do not close the card immediately.
for label in ['Opening','Ending']:
 capture=E.load_asset(VAL+'/BP_Story'+label+'Capture')
 if E.get_metadata_tag(capture,'REEarth.CaptureFrameDelay')=='1':continue
 q=Graph(capture);first=next(n for n in q.ed.list_all_nodes() if B.get_node_reference(n)=='KismetSystemLibrary.ExecuteConsoleCommand' and 'story-'+label.lower()+'.png' in P.get_pin_value(b.pin(n,'Command')));old=P.list_connected_pins(b.pin(first,'then'));assert len(old)==1;P.break_pin_links(b.pin(first,'then'));pause=q.n('KismetSystemLibrary.Delay');q.go(first,pause);b.value(pause,'Duration',1);b.connect(pause,'then',P.get_owning_node(old[0]),str(P.get_pin_name(old[0])));q.save(tag='REEarth.CaptureFrameDelay');assert E.save_loaded_asset(capture,False)
u.log('RE_STORY_VISUALS SUCCESS')
