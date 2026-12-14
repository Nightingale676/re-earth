"""Generate small original tileable textures and a north-up valley overview without external assets."""
import os,math,random,struct,zlib
P=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/Textures'));os.makedirs(P,exist_ok=True);N=256;tiles={}
def png(name,pixels):
 def chunk(t,d):return struct.pack('!I',len(d))+t+d+struct.pack('!I',zlib.crc32(t+d)&0xffffffff)
 rows=b''.join(b'\0'+bytes(pixels[y*N*4:(y+1)*N*4]) for y in range(N))
 with open(os.path.join(P,name+'.png'),'wb') as f:f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',N,N,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(rows,8))+chunk(b'IEND',b''))
def noise(x,y):return sum(math.sin((x*a+y*b)*math.tau/N+c)*v for a,b,c,v in [(3,2,1,.13),(7,-5,2,.07),(17,11,3,.04),(31,-19,4,.025)])
for name in ['Grass','Stone','Plaster','Terracotta','Bark','Leaf','Metal','Fabric','Leather','Skin','Water','Sand']:
 rng=random.Random(name);data=[]
 for y in range(N):
  for x in range(N):
   v=.78+noise(x,y)
   if name=='Grass':v=.88+noise(x,y)*.22+rng.uniform(-.025,.025)
   elif name=='Stone':
    xx=(x+(y//64%2)*64)%128;edge=min(xx,128-xx,y%64,64-y%64);v=.79+noise(x,y)*.5-(.23 if edge<3 else 0)
   elif name=='Plaster':v=.88+noise(x,y)*.28+rng.uniform(-.025,.025)
   elif name=='Terracotta':v=.78+.08*math.cos(x*math.tau/32)+noise(x,y)*.2-(.2 if y%64<3 else 0)
   elif name=='Bark':v=.7+noise(x,y)*.35+.13*math.sin(x*math.tau/32+math.sin(y*math.tau/256)*2)+.07*math.sin(x*math.tau/8+math.sin(y*math.tau/256))
   elif name=='Leaf':v=.85+noise(x,y)*.4-.08*abs(math.sin((x+y)*math.tau/64))
   elif name=='Metal':v=.85+noise(x,y)*.22-(.23 if x%64<2 or y%64<2 else 0);v-=.16 if ((x%64-7)**2+(y%64-7)**2)<6 else 0
   elif name=='Fabric':v=.86+noise(x,y)*.15+(.045 if (x//2+y//2)%2 else -.045)
   elif name=='Leather':v=.8+noise(x,y)*.35+rng.uniform(-.025,.025)
   elif name=='Skin':v=.94+noise(x,y)*.08+rng.uniform(-.006,.006)
   elif name=='Water':v=.78+.12*math.sin(y*math.tau/32+math.sin(x*math.tau/128)*1.5)+noise(x,y)*.2
   elif name=='Sand':v=.87+noise(x,y)*.25+rng.uniform(-.05,.05)
   c=max(35,min(255,int(v*255)));data.extend((c,c,c,255))
 tiles[name]=data;png('T_'+name,data)
for name,channels in [('Architecture',('Plaster','Terracotta','Stone')),('Tree',('Leaf','Bark','Leaf'))]:
 data=[]
 for i in range(0,N*N*4,4):data.extend((tiles[channels[0]][i],tiles[channels[1]][i],tiles[channels[2]][i],255))
 png('T_'+name,data)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def river(y):return 720*math.sin(y*.00033)
def ground(x,y):
 h=230+140*math.sin(x*.00045)+100*math.cos(y*.00052)+1050*math.exp(-((x-6900)**2+(y-5600)**2)/18000000)+650*math.exp(-((x+8500)**2+(y-7600)**2)/7000000)
 for cx,cy,r,target in [(-5800,2800,2600,210),(-5700,-4800,2400,160),(-8200,6500,900,690)]:k=1-smooth((math.hypot(x-cx,y-cy)-r*.65)/(r*.35));h=h*(1-k)+target*k
 bank=smooth((abs(x-river(y))-340)/850);return -170*(1-bank)+h*bank
data=[]
for py in range(N):
 for px in range(N):
  x=10000-py/255*20000;y=px/255*20000-10000;h=ground(x,y);c=(47,78,57) if x>1000 else (76,96,62)
  if x<0 and y>0:c=(119,112,77)
  if x<0 and y<-1500:c=(84,94,86)
  c=tuple(min(255,int(v*(.85+.0002*max(0,h)))) for v in c)
  if int(h/120)%2:c=tuple(int(v*.94) for v in c)
  if abs(x-river(y))<430:c=(53,127,145)
  if abs(math.hypot(x/5800,y/4700)-1)<.035:c=(170,151,108)
  if min(px,py,255-px,255-py)<3:c=(180,174,132)
  data.extend((*c,255))
def dot(x,y,r,c):
 px=int((y+10000)/20000*255);py=int((10000-x)/20000*255)
 for yy in range(max(0,py-r),min(256,py+r+1)):
  for xx in range(max(0,px-r),min(256,px+r+1)):
   if (xx-px)**2+(yy-py)**2<=r*r:i=(yy*256+xx)*4;data[i:i+4]=[*c,255]
for x,y in [(-6400,1300),(-7000,4000),(-4100,4300),(-5700,-4800)]:dot(x,y,5,(193,166,118))
for x,y in [(-6600,3900),(-4400,1450),(2650,3100),(7200,-5200)]:dot(x,y,4,(35,74,43))
png('T_ValleyMap',data)
print('RE_TEXTURES_GENERATED',len(tiles)+3)

