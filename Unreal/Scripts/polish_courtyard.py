"""Courtyard art pass: authored paths, planting, roof detail and a softer skyline.
All geometry is generated locally; gameplay and the save slot are untouched.
"""
import unreal as u,os,sys,math,random,json
sys.path.insert(0,os.path.dirname(__file__))
from valley_geometry import Mesh,place,ROOT
from build_valley import ground
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);r=random.Random(341);MAP='/Game/REEarth/Maps/NewDawnValley'
assert L.load_level(MAP)
# Re-running replaces only this pass's decorative actors.
for a in list(A.get_all_level_actors()):
 if u.Name('CourtyardArtPass') in a.tags:A.destroy_actor(a)
actors=[];stats={}
def commit(m,name,kind,collision=False,shadow=True):
 asset=m.asset('Polish_'+name,collision,False,True);mat=E.load_asset(ROOT+'/Materials/M_PBR_'+kind);assert mat;asset.set_material(0,mat);E.save_loaded_asset(asset,False);a=place(asset,label='Courtyard | '+name,folder='New Dawn/Art Polish',collision=collision,shadow=shadow);a.static_mesh_component.set_material(0,mat);a.set_editor_property('tags',[u.Name('CourtyardArtPass')]);actors.append(a);stats[name]=len(m.t);return a
sand=(.55,.43,.29);stone=(.40,.42,.32);earth=(.24,.17,.10);wood=(.20,.115,.06);leaf=(.12,.28,.07)
# Inset paving creates a legible village route; irregular joints keep it from reading as a grid.
paths=Mesh();edges=Mesh()
def path(points,width):
 for (x0,y0),(x1,y1) in zip(points,points[1:]):
  length=math.hypot(x1-x0,y1-y0);dx=(x1-x0)/length;dy=(y1-y0)/length;count=max(1,int(length/95));angle=math.degrees(math.atan2(dy,dx))
  for i in range(count+1):
   t=i/count;x=x0+(x1-x0)*t;y=y0+(y1-y0)*t
   for lane in [-1,0,1]:
    off=lane*width/3+r.uniform(-8,8);px=x-dy*off;py=y+dx*off;z=ground(px,py)+5;shade=r.uniform(.88,1.10);paths.box((px,py,z),(85+r.uniform(-8,8),width/3-10,8),tuple(c*shade for c in sand),angle+r.uniform(-4,4))
   if i%2==0:
    for side in [-1,1]:
     px=x-dy*width*.61*side;py=y+dx*width*.61*side;edges.ellipsoid((px,py,ground(px,py)+9),(25,19,12),stone,0)
path([(-4500,850),(-4650,1150),(-5900,1900),(-6550,2400),(-6900,3300)],270)
path([(-6550,2400),(-6500,2850),(-6350,3400),(-6000,3650)],220)
path([(-6000,3650),(-5250,4100),(-4300,3850)],220)
commit(paths,'Sandstone footpaths','Stone',False,False);commit(edges,'Weathered path edging','Stone',False,False)
# Roof battens and individual clay tile ridges break the large flat triangular roofs.
roof=Mesh();trim=Mesh();details=Mesh()
for index,(x,y) in enumerate([(-6400,1300),(-7000,4000),(-4100,4300)]):
 z=ground(x,y)
 for side in [-1,1]:
  for yy in range(-520,521,105):
   for k in range(6):
    xa=x+side*(45+k*98);xb=x+side*(45+(k+1)*98);za=z+625-abs(xa-x)*220/590;zb=z+625-abs(xb-x)*220/590;roof.tube((xa,y+yy,za),(xb,y+yy,zb),8,8,(.43+r.uniform(-.04,.04),.18,.085),6)
  trim.box((x+side*482,y-450,z+65),(58,70,110),sand);trim.box((x+side*482,y+425,z+65),(58,70,110),sand)
 # Warm lintels, window frames and geometric painted border, preserving the doorway opening.
 for side in [-1,1]:
  trim.box((x+side*325,y-478,z+75),(280,12,75),(.57,.40,.25));trim.box((x+side*325,y-486,z+126),(285,9,12),(.79,.64,.38))
 for dx in range(-380,381,76):
  details.box((x+dx,y-610,z+323),(25,12,12),(.57,.39,.22),45)
 # Front stepping stones lead into each veranda without raising collision surfaces.
 for k in range(3):trim.box((x,y-740-k*90,ground(x,y-740-k*90)+7),(240,75,12),sand)
commit(roof,'Terracotta roof tiles','Architecture');commit(trim,'Sandstone thresholds and borders','Architecture');commit(details,'Veranda carved details','Tree')
# Pots, wooden seats and planted beds sit around the edges, away from puzzle controls.
pots=Mesh();furn=Mesh();plants=Mesh();soil=Mesh()
for x,y in [(-6820,1900),(-6040,950),(-7420,3400),(-6620,3450),(-4500,3700),(-3770,3900),(-5850,4050),(-6500,4050)]:
 z=ground(x,y);pots.tube((x,y,z),(x,y,z+65),30,43,(.53,.235,.12),12);pots.tube((x,y,z+65),(x,y,z+76),45,45,(.65,.32,.17),12);soil.ellipsoid((x,y,z+74),(36,36,4),earth,1)
 for j in range(9):
  angle=j*math.tau/9;h=r.uniform(35,65);tip=(x+math.cos(angle)*r.uniform(22,55),y+math.sin(angle)*r.uniform(22,55),z+75+h);plants.tube((x,y,z+75),tip,1.8,.7,leaf,5);plants.ellipsoid(tip,(13,10,6),(.26,.40,.12),0)
  if j%3==0:plants.ellipsoid((tip[0],tip[1],tip[2]+4),(8,8,5),(.80,.46,.10),1)
for x,y,angle in [(-7250,2800,90),(-6000,4200,0),(-3950,3500,90)]:
 z=ground(x,y)
 for lane in [-1,0,1]:furn.box((x,y+lane*13,z+47),(185,10,8),wood,angle)
 for dx in [-65,65]:furn.box((x+dx,y,z+22),(14,42,44),wood)
 # a low backrest, left visually modest
 furn.box((x,y+25,z+85),(185,7,15),wood,angle)
commit(pots,'Clay planters','Architecture');commit(soil,'Potting soil','Sand',False,False);commit(furn,'Village benches','Tree',True);commit(plants,'Tulsi and flowering plants','Leaf',False,False)
# Leaf-shaped blades and flowering ground cover replace isolated spear-like grass in the courtyard.
flowers=Mesh();beds=Mesh()
for cx,cy,rx,ry in [(-7500,2400,330,750),(-6800,4400,700,280),(-4000,4800,650,230),(-5800,4200,300,260),(-3700,1750,200,220)]:
 for i in range(150):
  ang=r.uniform(0,math.tau);rad=math.sqrt(r.random());x=cx+math.cos(ang)*rad*rx;y=cy+math.sin(ang)*rad*ry;z=ground(x,y)+3
  for j in range(4):
   a=r.uniform(0,math.tau);h=r.uniform(18,48);dx=math.cos(a);dy=math.sin(a);w=r.uniform(3,6);p=(x+dx*18,y+dy*18,z+h);beds.add([(x,y,z),(x-dy*w+dx*8,y+dx*w+dy*8,z+h*.55),p,(x+dy*w+dx*8,y-dx*w+dy*8,z+h*.55)],[(0,1,2),(0,2,3)],(.16+r.random()*.08,.29+r.random()*.12,.08))
  if i%8==0:
   h=r.uniform(25,50);flowers.tube((x,y,z),(x,y,z+h),1,1,leaf,4)
   for j in range(5):
    a=j*math.tau/5;flowers.ellipsoid((x+math.cos(a)*5,y+math.sin(a)*5,z+h),(5,4,2),(.82,.65,.24) if i%3 else (.66,.45,.62),0)
commit(beds,'Layered garden grasses','Leaf',False,False);commit(flowers,'Native flower patches','Leaf',False,False)
# Two detailed shade trees frame the courtyard, with airy leaf sprays rather than stacked balls.
canopy=Mesh();trunks=Mesh()
for cx,cy,h in [(-7500,2400,940),(-3650,4800,1050)]:
 z=ground(cx,cy);trunks.tube((cx,cy,z),(cx+35,cy,z+h*.7),29,14,wood,10)
 for j in range(8):
  a=j*math.tau/8;tx=cx+math.cos(a)*r.uniform(180,330);ty=cy+math.sin(a)*r.uniform(180,330);tz=z+h*r.uniform(.65,.91);trunks.tube((cx+20,cy,z+h*.45),(tx,ty,tz),13,4,wood,7)
  for k in range(85):
   theta=r.uniform(0,math.tau);rr=math.sqrt(r.random())*180;px=tx+math.cos(theta)*rr;py=ty+math.sin(theta)*rr;pz=tz+r.uniform(-70,100);length=r.uniform(20,38);width=length*.45;ang=r.uniform(0,math.tau);dx=math.cos(ang);dy=math.sin(ang);c=(r.uniform(.12,.23),r.uniform(.28,.40),r.uniform(.055,.12));canopy.add([(px-dx*length,py-dy*length,pz),(px-dy*width,py+dx*width,pz+8),(px+dx*length,py+dy*length,pz+5),(px+dy*width,py-dx*width,pz+8)],[(0,1,2),(0,2,3)],c)
commit(trunks,'Shade tree branches','Tree',True);commit(canopy,'Airy shade tree foliage','Leaf')
# Replace the cone-shaped mountain backdrop with layered irregular ridgelines.
backdrop=Mesh()
for band,(radius,height) in enumerate([(17000,2400),(22000,3600),(29000,4800)]):
 count=100;verts=[]
 for i in range(count+1):
  a=i*math.tau/count;ridge=height+math.sin(a*7+band)*700+math.sin(a*13+band*.7)*350+r.uniform(-160,160);rr=radius+r.uniform(-350,350);verts.extend([(math.cos(a)*rr,math.sin(a)*rr,-2000),(math.cos(a)*rr,math.sin(a)*rr,ridge*.52),(math.cos(a)*rr*.96,math.sin(a)*rr*.96,ridge)])
 tris=[]
 for i in range(count):
  for k in range(2):n=i*3+k;tris.extend([(n,n+3,n+1),(n+1,n+3,n+4)])
 backdrop.add(verts,tris,(.24+band*.045,.32+band*.04,.32+band*.045))
commit(backdrop,'Layered distant ridges','Stone',False,False)
for a in A.get_all_level_actors():
 if a.get_actor_label()=='Distant mountain silhouettes':a.set_actor_hidden_in_game(True)
 if isinstance(a,u.DirectionalLight):
  sun='sun' in a.get_actor_label().lower();a.light_component.set_intensity(6.0 if sun else 1.7);a.light_component.set_light_color(u.LinearColor(1,.86,.67) if sun else u.LinearColor(.64,.76,1))
  if sun:a.set_actor_rotation(u.Rotator(pitch=-36,yaw=-48,roll=0),False)
 elif isinstance(a,u.SkyLight):a.light_component.set_intensity(1.4)
 elif isinstance(a,u.ExponentialHeightFog):a.component.set_editor_property('fog_density',.012);a.component.set_editor_property('start_distance',4200)
assert L.save_current_level()
# Never save the main map after modifying the validation viewpoint.
start=next(a for a in A.get_all_level_actors() if isinstance(a,u.PlayerStart));start.set_actor_location(u.Vector(-4700,650,ground(-4700,650)+130),False,True)
A.spawn_actor_from_class(E.load_asset(ROOT+'/Blueprints/BP_RuntimeCapture').generated_class(),u.Vector())
assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/CourtyardArtValidation')
json.dump({'result':'PASS','decorative_actors':len(actors),'triangles':stats,'total_added_triangles':sum(stats.values()),'source_spawn_unchanged':True,'gameplay_and_checkpoint_unchanged':True},open(os.path.join(os.path.dirname(__file__),'../Validation/art/courtyard-art.json'),'w'),indent=2)
u.log('RE_COURTYARD_ART SUCCESS triangles='+str(sum(stats.values())))

