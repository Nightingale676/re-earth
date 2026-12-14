"""Silent Grid layout, wiring labels and reusable procedural fixtures."""
import unreal as u,math
from valley_geometry import Mesh,place,ACT
from build_valley import ground
from flood_layout import surface
BASE=(-4800,-3200,ground(-4800,-3200))
POINTS={'Breaker':(-4800,-3200),'SelectorA':(-4750,-2300),'SelectorB':(-3900,-2800),'SelectorC':(-3850,-3900),'Pump':(-3900,-4900),'Lamps':(-3300,-3200),'Cold':(-3700,-5800)}
def relative(x,y,z=0):return u.Vector(x-BASE[0],y-BASE[1],ground(x,y)-BASE[2]+z)
def meshes():
 out={};m=Mesh();m.box((0,0,110),(140,90,220),(.14,.22,.2));m.box((-75,0,130),(8,68,90),(.04,.38,.44,.7));out['Console']=surface(m.asset('Grid_ControlConsole',False),'Metal')
 m=Mesh();m.box((0,0,0),(30,30,6),(.14,.8,.45,3));out['GreenLED']=surface(m.asset('Grid_GreenSignal',False),'Metal')
 m=Mesh();m.box((0,0,0),(30,30,6),(.05,.6,.85,3));out['BlueLED']=surface(m.asset('Grid_BlueSignal',False),'Metal')
 m=Mesh();m.box((0,0,50),(14,65,100),(.12,.7,.36,1.8));out['ChargeBar']=surface(m.asset('Grid_ChargeBar',False),'Metal')
 m=Mesh();m.tube((0,0,0),(0,0,290),9,7,(.24,.28,.25),8);m.tube((0,0,290),(70,0,290),6,6,(.24,.28,.25),7);out['LampPost']=surface(m.asset('Grid_LampPost',False),'Metal')
 m=Mesh();m.ellipsoid((0,0,0),(25,18,10),(.85,.65,.28,3),1);out['LampBulb']=surface(m.asset('Grid_LampBulb',False),'Metal')
 m=Mesh();m.box((0,0,0),(8,150,17),(.44,.49,.44));m.box((0,0,0),(8,17,150),(.44,.49,.44));out['Fan']=surface(m.asset('Grid_ColdStoreFan',False),'Metal')
 return out

def static_scene():
 if any(a.get_actor_label()=='GridPuzzle: cable network' for a in ACT.get_all_level_actors()):return
 m=Mesh()
 for points,color in [([(-5550,-3400),POINTS['SelectorA'],POINTS['SelectorB'],POINTS['SelectorC'],POINTS['Breaker']],(.38,.16,.06)),([POINTS['Breaker'],POINTS['Pump']],(.18,.38,.21)),([POINTS['Breaker'],POINTS['Lamps']],(.44,.37,.12)),([POINTS['Pump'],POINTS['Cold']],(.06,.3,.43))]:
  for a,b in zip(points,points[1:]):m.tube((a[0],a[1],ground(*a)+15),(b[0],b[1],ground(*b)+15),6,6,color,7)
 asset=surface(m.asset('Grid_FeederCables',False),'Metal');a=place(asset,label='GridPuzzle: cable network',folder='Microgrid');a.static_mesh_component.set_material(0,asset.get_material(0))
 m=Mesh();x,y=POINTS['Cold'];z=ground(x,y);m.box((x+300,y,z+20),(620,540,40),(.32,.35,.3));m.box((x+500,y,z+225),(70,540,410),(.52,.54,.46));m.box((x+280,y-250,z+225),(500,50,410),(.52,.54,.46));m.box((x+280,y+250,z+225),(500,50,410),(.52,.54,.46));m.box((x+280,y,z+450),(650,590,35),(.19,.24,.23));m.box((x-25,y,z+160),(15,140,270),(.12,.31,.34))
 asset=surface(m.asset('Grid_FoodColdStore',True),'Architecture');a=place(asset,label='GridPuzzle: food cold store',folder='Microgrid',collision=True);a.static_mesh_component.set_material(0,asset.get_material(0))
 labels={'Breaker':'MICROGRID BREAKER\nE: DIAGNOSE / ENERGIZE','SelectorA':'A: SOLAR INPUT\n0 OFF | 1 CHARGER | 2 DIRECT BUS','SelectorB':'B: CHARGER OUTPUT\n0 OFF | 1 EARTH | 2 BATTERY','SelectorC':'C: BATTERY OUTPUT\n0 OFF | 1 FUSED BUS | 2 CHARGER','Pump':'IRRIGATION PUMP FEEDER\nE: TOGGLE 3 kW','Lamps':'ACCESS LIGHTING\nE: TOGGLE 1 kW','Cold':'FOOD COLD STORAGE\nE: TOGGLE 2 kW'}
 for key,text in labels.items():
  x,y=POINTS[key];a=ACT.spawn_actor_from_class(u.TextRenderActor,u.Vector(x,y+110,ground(x,y)+275),u.Rotator(pitch=0,yaw=180,roll=0));a.set_actor_label('GridPuzzle: '+key+' sign');a.text_render.set_text(text);a.text_render.set_world_size(17)
 a=ACT.spawn_actor_from_class(u.TextRenderActor,u.Vector(BASE[0]-240,BASE[1]+400,BASE[2]+310),u.Rotator(pitch=0,yaw=180,roll=0));a.set_actor_label('GridPuzzle: wiring diagram');a.text_render.set_text('SAFE POWER PATH\nSOLAR > CHARGE CONTROLLER\nCHARGER > BATTERY > FUSED BUS\nCloud fronts need battery reserve.\nProtect pumps and food; shed lamps.');a.text_render.set_world_size(22)
