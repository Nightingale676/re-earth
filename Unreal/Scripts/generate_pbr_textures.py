"""Original seamless PBR detail maps. Blender ships NumPy; no downloaded assets required."""
import numpy as np,os,struct,zlib
P=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/PBR'));os.makedirs(P,exist_ok=True);N=512
Y,X=np.mgrid[0:N,0:N].astype(np.float32);rng=np.random.default_rng(2050)
def noise(freq,seed):
 r=np.random.default_rng(seed);g=r.random((freq,freq));xx=X*freq/N;yy=Y*freq/N;ix=xx.astype(int);iy=yy.astype(int);fx=xx-ix;fy=yy-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
 return (g[iy%freq,ix%freq]*(1-fx)+g[iy%freq,(ix+1)%freq]*fx)*(1-fy)+(g[(iy+1)%freq,ix%freq]*(1-fx)+g[(iy+1)%freq,(ix+1)%freq]*fx)*fy
coarse=noise(5,10);mid=noise(19,20);fine=noise(87,30);grain=noise(173,40);base=.45*coarse+.3*mid+.16*fine+.09*grain

def write(name,data):
 if data.ndim==2:data=np.repeat(data[:,:,None],3,axis=2)
 rgb=np.uint8(np.clip(data,0,1)*255);rgba=np.concatenate((rgb,np.full((N,N,1),255,dtype=np.uint8)),axis=2)
 def ch(t,d):return struct.pack('!I',len(d))+t+d+struct.pack('!I',zlib.crc32(t+d)&0xffffffff)
 raw=b''.join(b'\0'+rgba[y].tobytes() for y in range(N))
 with open(os.path.join(P,name+'.png'),'wb') as f:f.write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('!2I5B',N,N,8,6,0,0,0))+ch(b'IDAT',zlib.compress(raw,7))+ch(b'IEND',b''))
heights={};tiles={}
for kind in ['Grass','Sand','Stone','Plaster','Terracotta','Bark','Leaf','Metal','Fabric','Leather','Skin','Water']:
 h=base.copy();a=.7+.3*base
 if kind=='Grass':h=.6*mid+.3*fine+.1*grain;a=.68+.32*base
 elif kind=='Sand':h=.6*fine+.4*grain;a=.76+.2*base
 elif kind=='Stone':
  row=np.floor(Y/128);xx=(X+(row%2)*128)%256;dy=Y%128;edge=np.minimum(np.minimum(xx,256-xx),np.minimum(dy,128-dy));mortar=np.clip(edge/8,0,1);h=(.7+.1*mid)*mortar+.025*fine;a=(.65+.27*base)*(.75+.25*mortar)
 elif kind=='Plaster':h=.12*mid+.3*fine+.2*grain;a=.82+.15*base
 elif kind=='Terracotta':
  tile=(.5+.5*np.cos(X*np.pi*2/64));seam=np.minimum(Y%128,128-Y%128);m=np.clip(seam/5,0,1);h=(.45+.3*tile)*m+.035*fine;a=(.72+.18*tile+.06*mid)*(.78+.22*m)
 elif kind=='Bark':
  ridge=.5+.5*np.sin(X*np.pi*2/32+(coarse-.5)*5);h=.5*ridge+.4*mid+.1*fine;a=.58+.23*ridge+.15*base
 elif kind=='Leaf':h=.3*mid+.5*fine+.2*grain;a=.72+.25*base
 elif kind=='Metal':
  xx=X%128;yy=Y%128;edge=np.minimum(np.minimum(xx,128-xx),np.minimum(yy,128-yy));seam=np.clip(edge/3,0,1);h=.035*fine+.2*seam;a=(.78+.17*base)*(.82+.18*seam)
 elif kind=='Fabric':
  weave=(np.sin(X*np.pi*2/8)*np.sin(Y*np.pi*2/8)+1)*.5;h=.15*weave+.03*fine;a=.86+.045*weave+.05*mid
 elif kind=='Leather':h=.5*fine+.15*grain+.15*mid;a=.7+.2*base
 elif kind=='Skin':h=.05*grain+.04*fine;a=.94+.035*mid
 elif kind=='Water':
  h=.45*np.sin(X*np.pi*2/128+np.sin(Y*np.pi*2/256))+.2*np.sin((X+Y)*np.pi*2/64)+.08*mid;a=.84+.07*h
 heights[kind]=h;tiles[kind]=a
 tiles['Architecture']=np.stack((tiles['Plaster'],tiles['Terracotta'],tiles['Stone']),axis=2) if kind=='Water' else tiles.get('Architecture',a)
# Three albedo channels let one shared material distinguish walls, roofs and masonry.
tiles['Architecture']=np.stack((tiles['Plaster'],tiles['Terracotta'],tiles['Stone']),axis=2);heights['Architecture']=heights['Plaster']
tiles['Tree']=np.stack((tiles['Leaf'],tiles['Bark'],tiles['Leaf']),axis=2);heights['Tree']=heights['Leaf']
for kind,a in tiles.items():
 write('T_'+kind,a);h=heights[kind];dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5
 strength=7 if kind in ['Stone','Terracotta','Metal','Water'] else 4
 normal=np.stack((-dx*strength,-dy*strength,np.ones_like(h)),axis=2);normal/=np.sqrt(np.sum(normal*normal,axis=2,keepdims=True));write('N_'+kind,normal*.5+.5)
with open(os.path.join(P,'README.md'),'w') as f:f.write('Original seamless 512px albedo modulation and tangent normal detail maps generated locally by Scripts/generate_pbr_textures.py. No external images.\n')
print('RE_PBR_TEXTURES',len(tiles)*2)
