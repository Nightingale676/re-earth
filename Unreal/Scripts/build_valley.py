"""New Dawn Valley: an authored procedural art pass for the RE:Earth slice."""
import unreal as u,math,random,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
from valley_geometry import Mesh,place,vertex_material,ACT,ROOT
RNG=random.Random(2050)
MAP='/Game/REEarth/Maps/NewDawnValley'
STONE=(.31,.34,.29);PALE=(.49,.49,.39);MOSS=(.12,.25,.105);BARK=(.16,.085,.045);LEAF=(.13,.29,.10);LEAF_L=(.23,.39,.13);SAND=(.45,.36,.23);PLASTER=(.61,.44,.27);ROOF=(.37,.13,.065);METAL=(.18,.25,.24);CYAN=(.025,.62,.72,.9)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
def river(y):return 720*math.sin(y*.00033)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def ground(x,y):
    hills=230+140*math.sin(x*.00045)+100*math.cos(y*.00052)
    hills+=1050*math.exp(-((x-6900)**2+(y-5600)**2)/18000000)
    hills+=650*math.exp(-((x+8500)**2+(y-7600)**2)/7000000)
    for cx,cy,r,target in [(-5800,2800,2600,210),(-5700,-4800,2400,160),(-8200,6500,900,690)]:
        k=1-smooth((math.hypot(x-cx,y-cy)-r*.65)/(r*.35));hills=hills*(1-k)+target*k
    bank=smooth((abs(x-river(y))-340)/850)
    return -170*(1-bank)+hills*bank

def tree_mesh(index):
    r=random.Random(40+index);m=Mesh();h=r.uniform(780,1060)
    m.tube((0,0,0),(25,-12,h*.58),38,23,BARK,9)
    for i in range(5):
        a=i*math.tau/5+r.uniform(-.3,.3);p=(math.cos(a)*r.uniform(160,260),math.sin(a)*r.uniform(160,260),h*r.uniform(.58,.78))
        m.tube((15,0,h*.35),p,21,9,BARK,7)
        shade=LEAF if i%2 else LEAF_L
        m.ellipsoid((p[0],p[1],p[2]+80),(r.uniform(230,290),r.uniform(220,280),r.uniform(150,230)),shade,1)
        for k in range(7):
            b=k*math.tau/7;m.ellipsoid((p[0]+math.cos(b)*200,p[1]+math.sin(b)*180,p[2]+r.uniform(30,140)),(65,70,50),shade,0)
    m.ellipsoid((0,0,h),(260,245,180),LEAF_L,1)
    for i in range(5):
        a=i*math.tau/5;m.tube((0,0,50),(math.cos(a)*140,math.sin(a)*140,5),28,9,BARK,6)
    return m.asset('Broadleaf'+str(index),True,True)

def vegetation():
    trees=[tree_mesh(i) for i in range(3)]
    for i in range(100):
        x=RNG.uniform(-9650,9650);y=RNG.uniform(-9650,9650)
        if abs(x-river(y))<1350:continue
        if x<0 and -7400<y<6000 and x>-8500:continue
        if abs(math.hypot(x/5800,y/4700)-1)<.12:continue
        s=RNG.uniform(.74,1.25)
        place(trees[i%3],(x,y,ground(x,y)),(s,s,s),RNG.uniform(0,360),'Broadleaf tree','Forest/Canopy',True)
    # Hero trees give the courtyard and river distinct silhouettes.
    for i,(x,y,s) in enumerate([(-6600,3900,1.2),(-4400,1450,.9),(2650,3100,1.1),(7200,-5200,1.3),(-8400,8500,1)]):place(trees[i%3],(x,y,ground(x,y)),(s,s,s),i*73,'Landmark tree','Forest/Canopy',True)
    fern=Mesh()
    for i in range(10):
        a=i*math.tau/10;tip=(math.cos(a)*95,math.sin(a)*95,25+20*(i%2));mid=(tip[0]*.5,tip[1]*.5,58)
        fern.tube((0,0,0),mid,2,1,LEAF,5)
        for j in range(5):
            t=(j+1)/6;p=(mid[0]*t,mid[1]*t,mid[2]*math.sin(t*math.pi*.75));w=25*(1-t*.65)
            q=(-math.sin(a)*w,math.cos(a)*w,8)
            fern.add([p,(p[0]+q[0],p[1]+q[1],p[2]+q[2]),(p[0]+tip[0]*.15,p[1]+tip[1]*.15,p[2]+5),(p[0]-q[0],p[1]-q[1],p[2]+q[2])],[(0,1,2),(0,2,3),(2,1,0),(3,2,0)],LEAF_L)
    fm=fern.asset('Fern',False)
    rock_meshes=[]
    for i in range(4):
        m=Mesh();m.ellipsoid((0,0,40),(120+i*25,95+i*18,115+i*20),STONE,1);m.ellipsoid((-40,10,130+i*12),(70,65,20),MOSS,0);rock_meshes.append(m.asset('MossRock'+str(i),True))
    for i in range(180):
        x=RNG.uniform(-9700,9700);y=RNG.uniform(-9700,9700)
        if abs(x-river(y))<1000:continue
        if i%3==0:
            s=RNG.uniform(.55,1.6);place(rock_meshes[i%4],(x,y,ground(x,y)),(s,s,s),RNG.uniform(0,360),'Moss-covered boulder','Forest/Rocks',True)
        elif x>1000 or y>5500:place(fm,(x,y,ground(x,y)),(1,1,1),RNG.uniform(0,360),'Fern bed','Forest/Undergrowth')
    meadow=Mesh()
    for i in range(3500):
        x=RNG.uniform(-9800,9800);y=RNG.uniform(-9800,9800)
        if abs(x-river(y))<1000:continue
        if x<0 and -7200<y<5600 and x>-8300 and i%4:continue
        h=ground(x,y);size=RNG.uniform(18,48)
        color=LEAF_L if i%3 else (.3,.4,.16)
        for dx,dy in [(1,0),(0,1)]:meadow.add([(x-12*dx,y-12*dy,h),(x+12*dx,y+12*dy,h),(x+7,y+3,h+size)],[(0,1,2),(2,1,0)],color)
        if i%21==0:meadow.ellipsoid((x,y,h+size), (7,7,5),(.74,.60,.22) if i%2 else (.53,.39,.65),0)
    place(meadow.asset('Meadow',False),label='Grass and wildflowers',folder='Forest/Undergrowth',shadow=False)

def landscape():
    m=Mesh();n=100
    for j in range(n+1):
        for i in range(n+1):
            x=i*200-10000;y=j*200-10000;h=ground(x,y)
            m.v.append((x,y,h));c=(.22,.33,.14) if x<0 else (.16,.28,.115)
            fade=.95+.08*math.sin(x*.003+y*.002);m.colors.append((c[0]*fade,c[1]*fade,c[2]*fade,0))
    for j in range(n):
        for i in range(n):a=j*(n+1)+i;m.t.extend([(a,a+1,a+n+1),(a+1,a+n+2,a+n+1)])
    place(m.asset('ValleyTerrain',True),label='200 metre valley terrain',folder='Landscape',collision=True)
    banks=Mesh();water=Mesh()
    for side in [-1,1]:
        v=[];t=[]
        for y in range(-10000,10001,200):
            for d in [345,850]:x=river(y)+side*d;v.append((x,y,ground(x,y)+4))
        for i in range(100):a=i*2;t.extend([(a,a+1,a+2),(a+1,a+3,a+2)] if side==1 else [(a,a+2,a+1),(a+1,a+2,a+3)])
        banks.add(v,t,SAND)
    water.ribbon([(river(y),y,-65) for y in range(-10000,10001,200)],700,(.065,.28,.31))
    place(banks.asset('RiverBanks'),label='Sandy river margins',folder='Water')
    place(water.asset('RiverSurface',replace=True),label='Central river',folder='Water',shadow=False)
    # Distant terrain is a visual backdrop outside the 200 m playable boundary.
    mountains=Mesh()
    for i in range(16):
        a=i*math.tau/16;radius=RNG.uniform(19000,30000);x=math.cos(a)*radius;y=math.sin(a)*radius;h=RNG.uniform(4500,9200)
        mountains.tube((x,y,-3000),(x+RNG.uniform(-1300,1300),y,h),RNG.uniform(5000,8000),0,(.23,.32,.34),7)
        if h>7500:mountains.tube((x,y,h*.72),(x,y,h+50),1200,0,(.56,.64,.62),7)
    place(mountains.asset('MountainSilhouette'),label='Distant mountain silhouettes',folder='Backdrop',shadow=False)
    boundary=Mesh()
    for x,y in [(-10100,0),(10100,0),(0,-10100),(0,10100)]:boundary.box((x,y,3500),(200,20400,10000) if x else (20400,200,10000),STONE)
    b=place(boundary.asset('Boundary',True),label='Playable boundary',folder='Boundary',collision=True,shadow=False);b.set_actor_hidden_in_game(True)

def vines(m,x,y,z,width,height):
    for i in range(4):
        xx=x-width/2+i*width/3
        for j in range(8):
            zz=z+j*height/8;off=math.sin(j*.9+i)*16
            m.tube((xx+off,y,zz),(xx+math.sin((j+1)*.9+i)*16,y,zz+height/8),3,2,BARK,5)
            m.ellipsoid((xx+off+12,y-7,zz+15),(24,10,34),MOSS if j%2 else LEAF,0)

def architecture():
    m=Mesh();decor=Mesh()
    for index,(x,y) in enumerate([(-6400,1300),(-7000,4000),(-4100,4300)]):
        z=ground(x,y);m.box((x,y,z+20),(1100,1000,40),STONE)
        for side in [-1,1]:
            m.box((x+side*480,y,z+200),(50,900,360 if index!=2 else 250),PLASTER)
            m.box((x+side*320,y-450,z+200),(300,50,360),PLASTER)
        m.box((x,y+450,z+190),(1000,50,340),PLASTER)
        # Gabled roof and deep verandas replace the blockout slabs.
        roofv=[(x-590,y-560,z+400),(x+590,y-560,z+400),(x,y-560,z+620),(x-590,y+560,z+400),(x+590,y+560,z+400),(x,y+560,z+620)]
        m.add(roofv,[(0,1,2),(5,4,3),(0,3,4),(0,4,1),(0,2,5),(0,5,3),(1,4,5),(1,5,2)],ROOF)
        for dx in [-430,430]:m.tube((x+dx,y-640,z),(x+dx,y-640,z+340),18,14,BARK,8)
        m.box((x,y-590,z+350),(1100,330,22),BARK)
        for dx in range(-400,401,80):decor.box((x+dx,y-615,z+320),(5,10,52),SAND)
        vines(decor,x,y-478,z,700,360)
        for i in range(5):decor.ellipsoid((x-430+i*200,y+390,z+420),(120,80,45),MOSS,0)
        # Original geometric jali screen in the rear opening.
        for dx in range(-300,301,100):decor.box((x+dx,y+480,z+220),(12,12,130),SAND)
        for dz in [170,220,270]:decor.box((x,y+480,z+dz),(640,12,12),SAND)
    # Layered ruins and a carved gateway mark the entrance to New Dawn.
    x=-4500;y=1150;z=ground(x,y);m.arch((x,y,z),330,510,95,PALE)
    for side in [-1,1]:
        m.box((x+side*420,y,z+140),(330,100,280),STONE);m.box((x+side*420,y,z+295),(370,125,35),PALE)
        vines(decor,x+side*420,y-58,z,300,285)
    # Stepwell, with steps descending visually into a raised rainwater basin.
    x=-5500;y=2900;z=ground(x,y)
    for k in range(4):
        r=650-k*100;zz=z+30+k*35
        for p,size in [((x,y-r,zz),(r*2,90,70)),((x,y+r,zz),(r*2,90,70)),((x-r,y,zz),(90,r*2,70)),((x+r,y,zz),(90,r*2,70))]:m.box(p,size,PALE)
    decor.box((x,y,z+115),(560,560,12),(.06,.29,.30))
    # Research shelter at the initial overlook.
    x=-8200;y=6500;z=ground(x,y)
    m.box((x,y,z+25),(1000,750,50),PALE)
    for dx in [-450,450]:m.box((x+dx,y,z+220),(50,650,390),STONE)
    m.box((x,y+330,z+230),(950,50,400),STONE);m.box((x,y,z+460),(1100,850,45),METAL)
    decor.box((x,y+295,z+260),(460,12,150),(.04,.25,.29))
    decor.box((x-240,y+270,z+200),(35,25,105),CYAN)
    vines(decor,x,y-350,z,850,420)
    place(m.asset('NewDawnArchitecture',True,replace=True),label='New Dawn houses, gateway and stepwell',folder='New Dawn/Architecture',collision=True)
    place(decor.asset('NewDawnDetails'),label='Climbing vines and architectural details',folder='New Dawn/Details')

def energy_station():
    m=Mesh();decor=Mesh();x=-5600;y=-5100;z=ground(x,y)
    m.box((x,y,z+30),(2100,1450,60),STONE)
    for dx in [-900,-300,300,900]:
        for dy in [-600,600]:m.box((x+dx,y+dy,z+350),(35,35,650),METAL)
        m.box((x+dx,y,z+690),(40,1400,40),METAL)
    m.box((x,y-600,z+240),(2000,55,440),STONE);m.box((x-1000,y,z+250),(60,1400,460),STONE)
    for i in range(3):m.box((x+700-i*600,y+600,z+130),(350,55,250),STONE)
    decor.box((x,y,z+700),(2200,1550,35),(.27,.18,.10))
    vines(decor,x,y-640,z,1700,440)
    for dx in [-500,500]:
        m.tube((x+dx,y-950,z),(x+dx,y-950,z+400),150,150,METAL,10)
        decor.tube((x+dx,y-950,z+390),(x+dx,y-950,z+420),155,145,SAND,10)
    for i in range(3):
        tx=-8100+i*1050;ty=-7800;tz=ground(tx,ty)
        m.tube((tx,ty,tz),(tx,ty,tz+1700),90,45,PALE,10);decor.ellipsoid((tx,ty,tz+1700),(110,80,80),PALE,1)
        for k in range(3):
            a=k*math.tau/3+.35;yy=math.sin(a);zz=math.cos(a)
            decor.add([(tx-120,ty+yy*100,tz+1700+zz*100),(tx-120,ty+yy*690-zz*50,tz+1700+zz*690+yy*50),(tx-120,ty+yy*720+zz*30,tz+1700+zz*720-yy*30)],[(0,1,2),(2,1,0)],PALE)
    for i in range(12):
        px=-7500+(i%4)*650;py=-2850-(i//4)*550;pz=ground(px,py)
        for dx in [-180,180]:m.box((px+dx,py,pz+70),(20,20,140),METAL)
        decor.box((px,py,pz+150),(500,360,18),(.035,.13,.21))
        for dx in range(-220,221,110):decor.box((px+dx,py,pz+162),(3,345,3),(.24,.39,.41))
        for dy in [-150,-50,50,150]:decor.box((px,py+dy,pz+162),(480,3,3),(.24,.39,.41))
    decor.box((-4450,-4250,ground(-4450,-4250)+125),(70,65,220),METAL);decor.box((-4450,-4290,ground(-4450,-4250)+180),(50,10,70),CYAN)
    place(m.asset('EnergyStation',True),label='Ruined renewable energy station',folder='Silent Grid/Architecture',collision=True)
    place(decor.asset('EnergyDetails'),label='Solar arrays, turbine rotors and vines',folder='Silent Grid/Details')

def routes_and_waterfall():
    m=Mesh();detail=Mesh()
    for y in [-3600,2700]:
        x=river(y);z=max(ground(x-1800,y),ground(x+1800,y))+80
        m.box((x,y,z),(2600,360,40),BARK)
        for side in [-1,1]:
            xx=x+side*1300;end=x+side*1950;ze=ground(end,y)+10
            v=[(xx,y-180,z+20),(xx,y+180,z+20),(end,y-180,ze),(end,y+180,ze)]
            m.add(v,[(0,2,1),(1,2,3)] if side>0 else [(0,1,2),(1,3,2)],BARK)
        for side in [-1,1]:
            m.tube((x-1260,y+side*170,z+110),(x+1260,y+side*170,z+110),7,7,BARK,6)
            for dx in range(-1200,1201,300):m.box((x+dx,y+side*170,z+60),(14,14,120),BARK)
    for i in range(120):
        a=i/120*math.tau;x=math.cos(a)*5800;y=math.sin(a)*4700
        if abs(x-river(y))<1900:continue
        detail.box((x,y,ground(x,y)+8),(210,170,16),SAND,math.degrees(a))
    # Overgrown elevated metro fragment along the far settlement edge.
    for x in range(-6600,1201,1200):
        y=8500;h=ground(x,y);m.box((x,y,h+360),(140,160,720),STONE);m.box((x,y,h+760),(1150,480,80),PALE)
        for side in [-1,1]:detail.box((x,y+side*100,h+815),(1150,14,18),METAL)
    # A compact forest cascade pours from a rock ledge into a luminous pool.
    x=7000;y=4700;h=ground(x,y)
    for i in range(6):m.ellipsoid((x+(i%3-1)*240,y+(i//3)*250,h+200),(260,260,430),STONE,1)
    water=Mesh();water.add([(x-95,y-270,h+500),(x+95,y-270,h+500),(x-130,y-315,h+20),(x+130,y-315,h+20)],[(0,2,1),(1,2,3)],(.33,.65,.64,.25))
    water.ellipsoid((x,y-400,h+7),(520,360,25),(.06,.27,.29),1)
    for i in range(9):water.ellipsoid((x-180+i*45,y-330,h+30),(35,45,16),(.55,.72,.65),0)
    place(m.asset('BridgesMetroAndCascade',True),label='River crossings, metro ruins and waterfall rocks',folder='Routes',collision=True)
    place(detail.asset('PathAndRailDetails'),label='Stone loop path and rail remnants',folder='Routes/Details')
    place(water.asset('ForestCascade'),label='Forest waterfall and pool',folder='Water',shadow=False)

def lighting_and_landmarks():
    sun=ACT.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,4000),u.Rotator(pitch=-37,yaw=-32,roll=0));sun.set_actor_label('Warm valley sun');sun.light_component.set_intensity(3.8);sun.light_component.set_light_color(u.LinearColor(1,.86,.67));sun.light_component.set_editor_property('atmosphere_sun_light',True);sun.light_component.set_editor_property('dynamic_shadow_distance_movable_light',6500)
    fill=ACT.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,3500),u.Rotator(pitch=-50,yaw=145,roll=0));fill.set_actor_label('Cool ambient fill');fill.light_component.set_intensity(1);fill.light_component.set_light_color(u.LinearColor(.54,.72,1));fill.light_component.set_editor_property('cast_shadows',False)
    ACT.spawn_actor_from_class(u.SkyAtmosphere,u.Vector(0,0,0))
    sky=ACT.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,2500));sky.light_component.set_mobility(u.ComponentMobility.MOVABLE);sky.light_component.set_editor_property('real_time_capture',True);sky.light_component.set_intensity(.9)
    fog=ACT.spawn_actor_from_class(u.ExponentialHeightFog,u.Vector(0,0,0));fog.component.set_editor_property('fog_density',.012);fog.component.set_editor_property('start_distance',2800)
    bp=u.load_class(None,'/Game/REEarth/Blueprints/BP_FieldMarker.BP_FieldMarker_C')
    for x,y,title,note in [(-7850,6150,'RESEARCH OVERLOOK','ECHO archive: the city below still carries the bones of a better future.'),(-3900,2300,'NEW DAWN COURTYARD','A shaded stepwell, shared houses and rainwater channels. A place to begin again.'),(-4200,-3900,'THE SILENT GRID','The old station links wind, sunlight and water. Its machines are waiting.'),(5800,3100,'FORGOTTEN FOREST','Life is returning between roots and stone. Follow the water into the canopy.')]:
        h=ground(x,y);m=Mesh();m.tube((x,y,h),(x,y,h+160),10,8,BARK,7);m.box((x,y,h+145),(18,180,80),PALE);m.box((x-12,y,h+150),(4,130,40),CYAN)
        place(m.asset('Marker'+title.replace(' ','')),label=title+' marker',folder='Landmarks')
        a=ACT.spawn_actor_from_class(bp,u.Vector(x,y,h+80));a.set_editor_property('FieldNote',title+'\n'+note);a.set_actor_label(title);a.set_folder_path('Landmarks')

def main():
    assert not u.EditorAssetLibrary.does_asset_exist(MAP),'Map already exists; preserve it or use a new version name before rebuilding.'
    assert L.new_level(MAP)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();world.get_world_settings().set_editor_property('default_game_mode',u.load_class(None,'/Game/REEarth/Blueprints/BP_REGameMode.BP_REGameMode_C'))
    landscape();architecture();energy_station();routes_and_waterfall();vegetation();lighting_and_landmarks()
    spawn=(-8200,6150,ground(-8200,6150)+180)
    start=ACT.spawn_actor_from_class(u.PlayerStart,u.Vector(*spawn),u.Rotator(pitch=0,yaw=-32,roll=0));start.set_actor_label('Research overlook spawn')
    assert L.save_current_level();u.EditorAssetLibrary.save_directory(ROOT,False,True)
    report={'map':MAP,'playable_metres':[200,200],'spawn_cm':spawn,'actors':len(ACT.get_all_level_actors()),'regions':['New Dawn','Silent Grid','Forgotten Forest'],'art_direction':'Lush, stylized semi-realistic Indian ruins reclaimed by nature','seed':2050}
    with open(os.path.join(os.path.dirname(__file__),'../Validation/art/valley.json'),'w') as f:json.dump(report,f,indent=2)
    u.log('RE_VALLEY SUCCESS '+json.dumps(report))
if __name__=='__main__':main()

