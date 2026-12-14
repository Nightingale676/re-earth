"""Small merged before/after set dressing. No new gameplay colliders."""
import unreal as u,math,random
from valley_geometry import Mesh,ROOT
from build_valley import ground
E=u.EditorAssetLibrary;r=random.Random(205031)
def build():
 out={}
 # Broken masonry, blocked doorways, silt and discarded planks around the homes.
 m=Mesh()
 for cx,cy in [(-6900,2100),(-7100,3400),(-4100,3900),(-5950,3900)]:
  for i in range(13):
   x=cx+r.uniform(-170,170);y=cy+r.uniform(-150,150);z=ground(x,y);m.box((x,y,z+r.uniform(9,35)),(r.uniform(35,95),r.uniform(25,65),r.uniform(15,55)),(.26,.23,.18),r.uniform(0,180))
 for x,y in [(-6400,820),(-7000,3520),(-4100,3820)]:
  z=ground(x,y)
  for i in range(4):m.box((x-95+i*62,y,z+150),(40,22,265),(.19,.105,.055),(-12 if i%2 else 13))
 out['WaterDamage']=m.asset('Story_FloodRubble',False,False,True)
 # Storm-damaged panel fragments and a disconnected cable spool near the solar field.
 m=Mesh()
 for x,y,angle in [(-5650,-3600,24),(-5100,-4200,-18),(-6550,-2800,37)]:
  z=ground(x,y);m.box((x,y,z+24),(310,170,18),(.035,.075,.085),angle)
  for i in range(7):m.box((x+r.uniform(-190,190),y+r.uniform(-120,120),z+8),(r.uniform(20,55),r.uniform(15,35),8),(.18,.21,.20),r.uniform(0,180))
  m.tube((x-160,y-110,z),(x-100,y-70,z+130),8,5,(.24,.12,.055),6)
 out['PowerDamage']=m.asset('Story_StormDamagedPanels',False,False,True)
 # The habitat restoration patch is visibly littered and brown before cleanup.
 m=Mesh()
 for i in range(50):
  a=r.uniform(0,math.tau);rr=r.uniform(160,650);x=2400+math.cos(a)*rr;y=3300+math.sin(a)*rr;z=ground(x,y)
  if i%4==0:m.tube((x,y,z),(x,y,z+60),24,24,(.20,.16,.10),8)
  else:m.box((x,y,z+10),(r.uniform(20,75),r.uniform(20,55),r.uniform(8,24)),[(.31,.20,.10),(.17,.19,.18),(.39,.33,.20)][i%3],r.uniform(0,180))
  if i%3==0:
   m.tube((x,y,z),(x+10,y,z+95),3,1,(.27,.20,.095),5);m.tube((x,y,z+50),(x-28,y+12,z+83),2,1,(.27,.20,.095),5)
 out['HabitatDamage']=m.asset('Story_HabitatWaste',False,False,True)
 # A restored native garden reveals dense leaves and flowers around the cleared patch.
 m=Mesh()
 for i in range(110):
  a=r.uniform(0,math.tau);rr=r.uniform(170,620);x=2400+math.cos(a)*rr;y=3300+math.sin(a)*rr;z=ground(x,y);h=r.uniform(30,85);m.tube((x,y,z),(x,y,z+h),2,1,(.11,.24,.055),5)
  for j in range(4):
   a=j*math.tau/4;m.ellipsoid((x+math.cos(a)*15,y+math.sin(a)*15,z+h*.65),(20,13,6),(.18,.38,.08),0)
  if i%3==0:
   for j in range(5):
    a=j*math.tau/5;m.ellipsoid((x+math.cos(a)*7,y+math.sin(a)*7,z+h),(7,5,3),(.85,.60,.13) if i%2 else (.65,.38,.66),0)
 out['HabitatLife']=m.asset('Story_NativeGarden',False,False,True)
 # Window light and a welcome lantern line provide a readable settlement payoff.
 m=Mesh()
 for x,y in [(-6400,825),(-7000,3525),(-4100,3825)]:
  z=ground(x,y)
  for dx in [-310,310]:m.box((x+dx,y-8,z+225),(110,8,100),(.85,.47,.12,2.0))
 for i in range(14):
  x=-6620+i*165;y=3550;z=ground(x,y)+410+math.sin(i*math.pi/13)*100;m.ellipsoid((x,y,z),(15,15,20),(.85,.52,.18,2.4),1)
 out['PowerLife']=m.asset('Story_SettlementLights',False,False,True)
 m=Mesh();x=-5800;y=3600;z=ground(x,y)
 for dx in [-360,360]:m.tube((x+dx,y,z),(x+dx,y,z+390),9,7,(.22,.12,.06),7)
 m.box((x,y,z+350),(740,18,100),(.12,.28,.22));out['Welcome']=m.asset('Story_WelcomeBanner',False,False,True)
 for name,asset in out.items():
  kind='Leaf' if name=='HabitatLife' else 'Metal' if name=='PowerDamage' else None
  if kind:asset.set_material(0,E.load_asset(ROOT+'/Materials/M_PBR_'+kind))
  E.save_loaded_asset(asset,False)
 return out
