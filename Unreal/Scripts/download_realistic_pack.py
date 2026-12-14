"""Download selected ambientCG CC0 1K PBR packs; extract texture images only."""
import os,json,urllib.request,zipfile,hashlib,concurrent.futures
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/RealisticPack'));os.makedirs(ROOT,exist_ok=True)
ASSETS={'Rock':'Rock058','Ground':'Ground037','Plaster':'Plaster007','Wood':'Wood049','Roof':'RoofingTiles014B'}
def fetch(item):
 kind,asset=item;url='https://ambientcg.com/get?file='+asset+'_1K-JPG.zip';folder=os.path.join(ROOT,asset);os.makedirs(folder,exist_ok=True);archive=os.path.join(folder,asset+'_1K-JPG.zip')
 if not os.path.exists(archive):
  req=urllib.request.Request(url,headers={'User-Agent':'REEarth-TextureImporter/1.0'})
  with urllib.request.urlopen(req,timeout=90) as response:payload=response.read(40*1024*1024+1)
  assert len(payload)<=40*1024*1024,asset
  assert payload[:2]==b'PK',(asset,payload[:100]);open(archive,'wb').write(payload)
 extracted={}
 with zipfile.ZipFile(archive) as z:
  assert sum(i.file_size for i in z.infolist())<180*1024*1024
  for role,suffix in [('Color','_Color.jpg'),('Normal','_NormalDX.jpg'),('Roughness','_Roughness.jpg')]:
   names=[i for i in z.namelist() if i.endswith(suffix)];assert len(names)==1,(asset,role,z.namelist());name=os.path.basename(names[0]);target=os.path.join(folder,name);open(target,'wb').write(z.read(names[0]));extracted[role]=os.path.relpath(target,ROOT).replace('\\','/')
 return kind,{'id':asset,'page':'https://ambientcg.com/view?id='+asset,'download':url,'license':'CC0-1.0','license_page':'https://docs.ambientcg.com/license/','sha256':hashlib.sha256(open(archive,'rb').read()).hexdigest(),'maps':extracted,'resolution':1024}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=dict(pool.map(fetch,ASSETS.items()))
json.dump(results,open(os.path.join(ROOT,'manifest.json'),'w'),indent=2)
with open(os.path.join(ROOT,'ATTRIBUTION.md'),'w') as f:
 f.write('# Realistic material pack\n\nTextures by ambientCG / Lennart Demes, CC0 1.0.\nSource and license: https://docs.ambientcg.com/license/\n\n')
 for k,d in results.items():f.write('- '+k+': ['+d['id']+']('+d['page']+'), 1K JPG, CC0-1.0.\n')
 f.write('\nOriginal archives and selected DirectX normal, colour and roughness maps are retained. No displacement/tessellation is used. Download hashes and exact source URLs are in manifest.json.\n')
print('RE_REALISTIC_DOWNLOAD SUCCESS '+str(len(results)))
