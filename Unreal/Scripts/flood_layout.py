"""Reusable layout and procedural assets for the New Dawn post-monsoon flood puzzle."""
import unreal as u,math
from valley_geometry import Mesh,place,ACT
from build_valley import ground
ROOT='/Game/REEarth/Valley';BASE=(-4600,2000,ground(-4600,2000))
POINTS={'Drain':(-5000,1700),'Street':(-3600,1300),'Wetland':(-3450,2350),'Storage':(-6350,2900)}
BASINS={'Courtyard':(-4600,2000,1800,1200,2160,6),'Street':(-4400,800,900,900,810,8),'Wetland':(-300,1500,1000,1500,1500,8),'Storage':(-5500,2900,560,560,313.6,116)}
E=u.EditorAssetLibrary

def surface(mesh,kind):
 mat=E.load_asset(ROOT+'/Materials/M_PBR_'+kind) or E.load_asset(ROOT+'/Materials/M_Surface_'+kind);assert mat;mesh.set_material(0,mat);E.save_loaded_asset(mesh,False);return mesh

def meshes():
 out={}
 for key,(_,_,w,d,_,_) in BASINS.items():
  m=Mesh();m.box((0,0,0),(w,d,4),(.045,.24,.28));out[key+'Water']=surface(m.asset('Flood_'+key+'Water',False),'Water')
 m=Mesh();m.box((0,0,5),(1800,1200,10),(.39,.36,.29));out['Floor']=surface(m.asset('Flood_CourtyardPaving',True),'Stone')
 m=Mesh()
 for i in range(9):
  a=i*math.tau/9;m.box((math.cos(a)*95,math.sin(a)*70,18+i%3*18),(75,45,35),(.22,.14,.065));m.ellipsoid((math.cos(a)*65,math.sin(a)*50,35),(22,25,40),(.16,.22,.10),0)
 out['Debris']=surface(m.asset('Flood_DrainDebris',False),'Tree')
 m=Mesh();m.box((0,0,5),(240,180,10),(.12,.16,.15))
 for i in range(-3,4):m.box((i*30,0,15),(9,170,12),(.34,.38,.33))
 out['Grate']=surface(m.asset('Flood_IntakeGrate',False),'Metal')
 m=Mesh();m.tube((0,0,0),(0,0,110),13,13,(.23,.3,.28),8)
 for i in range(12):
  a=i*math.tau/12;b=(i+1)*math.tau/12;m.tube((0,math.cos(a)*55,110+math.sin(a)*55),(0,math.cos(b)*55,110+math.sin(b)*55),7,7,(.74,.44,.10),7)
 m.tube((0,-55,110),(0,55,110),5,5,(.4,.43,.35),6);m.tube((0,0,55),(0,0,165),5,5,(.4,.43,.35),6)
 out['Wheel']=surface(m.asset('Flood_ValveWheel',False),'Metal')
 return out

def relative(x,y,z=0):return u.Vector(x-BASE[0],y-BASE[1],ground(x,y)-BASE[2]+z)

def build_static():
 labels={a.get_actor_label() for a in ACT.get_all_level_actors()}
 if 'FloodPuzzle: drainage network' in labels:return
 m=Mesh();paths=[([POINTS['Drain'],POINTS['Street'],(-4400,800)],(.44,.16,.075)),([POINTS['Drain'],POINTS['Wetland'],(-2400,2000),(-1500,1800),(-300,1500)],(.08,.39,.46)),([POINTS['Drain'],(-5900,1700),POINTS['Storage'],(-5500,2900)],(.26,.43,.20))]
 for points,color in paths:
  for a,b in zip(points,points[1:]):m.tube((a[0],a[1],ground(*a)+28),(b[0],b[1],ground(*b)+28),13,13,color,10)
 pipe=surface(m.asset('Flood_DrainagePipes',False),'Metal');a=place(pipe,label='FloodPuzzle: drainage network',folder='Flood puzzle');a.static_mesh_component.set_material(0,pipe.get_material(0))
 m=Mesh();x,y,z=BASE;m.box((x-1200,y-100,z+255),(24,960,310),(.12,.17,.16))
 for dy in [-500,300]:m.box((x-1200,y+dy,z+100),(25,25,200),(.17,.20,.16))
 # Dry raised routes around the courtyard make the flooded surface readable and accessible.
 for dy in [-710,710]:m.box((x,y+dy,z+92),(1950,180,22),(.27,.18,.105))
 for dx in [-840,840]:m.box((x+dx,y,z+92),(180,1200,22),(.27,.18,.105))
 for i in range(3):m.box((x-1100-i*100,y-700,z+22+i*22),(110,180,44),(.35,.32,.24))
 # Shop thresholds make damage from the street shortcut visible.
 for xx in [-4900,-3900]:
  zz=ground(xx,350);m.box((xx,350,zz+20),(700,450,40),(.4,.34,.24));m.box((xx,200,zz+190),(700,60,340),(.51,.39,.25));m.box((xx,330,zz+375),(790,550,45),(.32,.13,.065));m.box((xx,160,zz+140),(150,12,230),(.18,.24,.23))
 base=surface(m.asset('Flood_BoardwalkAndShops',True),'Architecture');a=place(base,label='FloodPuzzle: boardwalk and street shops',folder='Flood puzzle',collision=True);a.static_mesh_component.set_material(0,base.get_material(0))
 m=Mesh()
 for i in range(34):
  x=-700+(i%6)*130;y=1050+(i//6)*155;z=ground(x,y)
  for dx in [-15,15]:m.tube((x+dx,y,z),(x+dx+15,y+10,z+130+(i%4)*12),3,2,(.17,.32,.1),5)
 reed=surface(m.asset('Flood_WetlandReeds',False),'Leaf');a=place(reed,label='FloodPuzzle: planted retention wetland',folder='Flood puzzle');a.static_mesh_component.set_material(0,reed.get_material(0))
 m=Mesh();x,y=POINTS['Storage'];z=ground(x,y);m.box((x+100,y+190,z+175),(240,160,12),(.04,.14,.26));m.tube((x+100,y+190,z),(x+100,y+190,z+170),10,10,(.25,.3,.29),8)
 solar=surface(m.asset('Flood_StorageSolarPump',False),'Metal');a=place(solar,label='FloodPuzzle: solar storage pump',folder='Flood puzzle');a.static_mesh_component.set_material(0,solar.get_material(0))
 signs=[('Drain','INTAKE: E TO INSPECT / CLEAR'),('Street','STREET OUTLET\nFAST FLOW - FLOODS THE SHOPS'),('Wetland','WETLAND OUTLET\nSAFE RETENTION + STREET RELIEF'),('Storage','STEPWELL SOLAR PUMP\n16,000 L LIMIT - WATCH OVERFLOW')]
 for key,text in signs:
  x,y=POINTS[key];a=ACT.spawn_actor_from_class(u.TextRenderActor,u.Vector(x,y+100,ground(x,y)+250),u.Rotator(pitch=0,yaw=180,roll=0));a.set_actor_label('FloodPuzzle: '+key+' sign');a.text_render.set_text(text);a.text_render.set_world_size(24)
 a=ACT.spawn_actor_from_class(u.TextRenderActor,u.Vector(-4400,750,ground(-4400,750)+300),u.Rotator(pitch=0,yaw=180,roll=0));a.set_actor_label('FloodPuzzle: street risk sign');a.text_render.set_text('NEIGHBOURING SHOPS\nKEEP THIS STREET DRY');a.text_render.set_world_size(26)
