"""Import five CC0 PBR sets and apply full-colour world-projected materials.
Separate building material slots avoid painting roof textures over walls.
"""
import unreal as u,os,sys,json,math
sys.path.insert(0,os.path.dirname(__file__))
from valley_geometry import Mesh,ROOT
import build_valley as v
E=u.EditorAssetLibrary;A=u.AssetToolsHelpers.get_asset_tools();ME=u.MaterialEditingLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);ACT=u.get_editor_subsystem(u.EditorActorSubsystem);SOURCE=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/RealisticPack'));DEST=ROOT+'/RealisticPack';manifest=json.load(open(os.path.join(SOURCE,'manifest.json')));textures={}
for kind,d in manifest.items():
 textures[kind]={}
 for role,filename in d['maps'].items():
  name='T_REPack_'+kind+'_'+role;path=DEST+'/Textures/'+name;tex=E.load_asset(path) if E.does_asset_exist(path) else None
  if not tex:
   task=u.AssetImportTask();task.filename=os.path.join(SOURCE,filename);task.destination_path=DEST+'/Textures';task.destination_name=name;task.automated=True;task.save=True;A.import_asset_tasks([task]);tex=E.load_asset(path)
  assert isinstance(tex,u.Texture2D),name
  tex.set_editor_property('max_texture_size',1024 if role!='Roughness' else 512);tex.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if role=='Normal' else u.TextureGroup.TEXTUREGROUP_WORLD);tex.set_editor_property('srgb',role=='Color')
  if role=='Normal':tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);tex.set_editor_property('flip_green_channel',False)
  elif role=='Roughness':tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
  assert E.save_loaded_asset(tex,False);textures[kind][role]=tex

def material(kind,size,tint,strength):
 path=DEST+'/Materials/M_REPack_'+kind;m=E.load_asset(path) if E.does_asset_exist(path) else None
 if m and E.get_metadata_tag(m,'REEarth.RealisticPack')=='1':return m
 m=m or A.create_asset('M_REPack_'+kind,DEST+'/Materials',u.Material,u.MaterialFactoryNew());ME.delete_all_material_expressions(m);m.set_editor_property('tangent_space_normal',False)
 def n(cls,**props):
  obj=ME.create_material_expression(m,getattr(u,'MaterialExpression'+cls))
  for k,val in props.items():obj.set_editor_property(k,val)
  return obj
 def c(a,ao,dst,inp):assert ME.connect_material_expressions(a,ao,dst,inp)
 def op(cls,a,bb,ao='',bo=''):
  o=n(cls);c(a,ao,o,'A');c(bb,bo,o,'B');return o
 def mask(a,s,out=''):
  o=n('ComponentMask',r='r' in s,g='g' in s,b='b' in s);c(a,out,o,'Input');return o
 def add(a,bb):return op('Add',a,bb)
 def mul(a,bb):return op('Multiply',a,bb)
 def scale(a,value):return mul(a,n('Constant',r=value))
 def xyz(x,y,z):
  xy=n('AppendVector');c(x,'',xy,'A');c(y,'',xy,'B');o=n('AppendVector');c(xy,'',o,'A');c(z,'',o,'B');return o
 pos=n('WorldPosition');coord=mul(pos,n('ScalarParameter',parameter_name='TextureScale',default_value=1/size));normal=n('VertexNormalWS');ab=n('Abs');c(normal,'',ab,'Input');power=n('Power',const_exponent=4);c(ab,'',power,'Base');den=n('DotProduct');c(power,'',den,'A');c(n('Constant3Vector',constant=u.LinearColor(1,1,1)),'',den,'B');weights=op('Divide',power,den)
 colours=[];roughs=[];normals=[]
 for axes,axis in [('gb','r'),('rb','g'),('rg','b')]:
  uv=mask(coord,axes);w=mask(weights,axis);samples={}
  for role in ['Color','Normal','Roughness']:
   sampler={'Color':u.MaterialSamplerType.SAMPLERTYPE_COLOR,'Normal':u.MaterialSamplerType.SAMPLERTYPE_NORMAL,'Roughness':u.MaterialSamplerType.SAMPLERTYPE_MASKS}[role];s=n('TextureSample',texture=textures[kind][role],sampler_type=sampler);c(uv,'',s,'Coordinates');samples[role]=s
  colours.append(op('Multiply',samples['Color'],w,'RGB'));roughs.append(op('Multiply',samples['Roughness'],w,'R'));s=samples['Normal'];sign=n('Sign');c(mask(normal,axis),'',sign,'Input');nx=mask(s,'r','RGB');ny=mask(s,'g','RGB');nz=mul(mask(s,'b','RGB'),sign);world=xyz(nz,nx,ny) if axis=='r' else xyz(nx,nz,ny) if axis=='g' else xyz(nx,ny,nz);normals.append(mul(world,w))
 colour=add(add(colours[0],colours[1]),colours[2]);colour=mul(colour,n('VectorParameter',parameter_name='Tint',default_value=u.LinearColor(*tint,1)));ME.connect_material_property(colour,'',u.MaterialProperty.MP_BASE_COLOR)
 rough=add(add(roughs[0],roughs[1]),roughs[2]);clamp=n('Clamp',min_default=.38,max_default=.98);c(rough,'',clamp,'Input');ME.connect_material_property(clamp,'',u.MaterialProperty.MP_ROUGHNESS)
 blended=add(add(normals[0],normals[1]),normals[2]);delta=op('Subtract',blended,normal);result=add(normal,mul(delta,n('ScalarParameter',parameter_name='NormalStrength',default_value=strength)));normalized=n('Normalize');c(result,'',normalized,'VectorInput');ME.connect_material_property(normalized,'',u.MaterialProperty.MP_NORMAL)
 spec=n('Constant',r=.3);ME.connect_material_property(spec,'',u.MaterialProperty.MP_SPECULAR);metal=n('Constant',r=0);ME.connect_material_property(metal,'',u.MaterialProperty.MP_METALLIC);E.set_metadata_tag(m,'REEarth.RealisticPack','1');assert E.save_loaded_asset(m,False);return m
mats={k:material(k,size,tint,strength) for k,size,tint,strength in [('Rock',260,(.88,.86,.80),.45),('Ground',210,(.95,.95,.90),.4),('Plaster',210,(.92,.86,.72),.3),('Wood',100,(.8,.70,.55),.35),('Roof',290,(1,.92,.82),.45)]}
# Capture the deterministic authored building geometry without spawning or replacing actors.
captured={};old_asset=Mesh.asset;old_place=v.place
try:
 def capture(self,name,*args,**kwargs):captured[name]=self;return E.load_asset(ROOT+'/Meshes/SM_'+name)
 Mesh.asset=capture;v.place=lambda *args,**kwargs:None;v.architecture()
finally:Mesh.asset=old_asset;v.place=old_place
m=captured['NewDawnArchitecture'];groups=[[] for _ in range(5)]
for tri in m.t:
 col=m.colors[tri[0]];red,green,blue=col[:3]
 slot=2 if red>green*2.2 else 1 if red>green*1.3 and red>.45 else 3 if red>green*1.3 and red<.3 else 4 if green>red*1.2 and blue>green*.85 else 0;groups[slot].append(tri)
slotmats=[mats['Rock'],mats['Plaster'],mats['Roof'],mats['Wood'],E.load_asset(ROOT+'/Materials/M_PBR_Metal')];dm=u.DynamicMesh()
for i,tris in enumerate(groups):
 if not tris:continue
 remap={};verts=[];cols=[];out=[]
 for tri in tris:
  row=[]
  for idx in tri:
   if idx not in remap:remap[idx]=len(verts);verts.append(m.v[idx]);cols.append(m.colors[idx])
   row.append(remap[idx])
  out.append(row)
 buf=u.GeometryScriptSimpleMeshBuffers();buf.vertices=[u.Vector(*p) for p in verts];buf.triangles=[u.IntVector(*t) for t in out];buf.vertex_colors=[u.LinearColor(*c) for c in cols];buf.uv0=[u.Vector2D(p[0]/300,p[1]/300) for p in verts];u.GeometryScript_MeshEdits.append_buffers_to_mesh(dm,buf,material_id=i)
u.GeometryScript_Normals.set_per_face_normals(dm);selection=u.GeometryScript_MeshSelection.create_select_all_mesh_selection(dm)[1];u.GeometryScript_Normals.flip_triangle_selection_normals(dm,selection,True,False)
path=DEST+'/Meshes/SM_REPack_CourtyardBuildings';building=E.load_asset(path) if E.does_asset_exist(path) else None
if not building:
 options=u.GeometryScriptCreateNewStaticMeshAssetOptions();options.enable_collision=True;options.collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE;result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,options);building=result[0] if isinstance(result,tuple) else result
else:u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,building,u.GeometryScriptCopyMeshToAssetOptions(),u.GeometryScriptMeshWriteLOD())
assert building;building.set_editor_property('static_materials',[u.StaticMaterial(material_interface=mat,material_slot_name=u.Name('Surface'+str(i))) for i,mat in enumerate(slotmats)]);building.set_editor_property('generate_mesh_distance_field',False);building.get_editor_property('body_setup').set_editor_property('double_sided_geometry',True);assert E.save_loaded_asset(building,False)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');counts={};actors=ACT.get_all_level_actors()
for actor in actors:
 for c in actor.get_components_by_class(u.StaticMeshComponent):
  mesh=c.static_mesh
  if not mesh:continue
  name=mesh.get_name();kind=None
  if name in ['SM_NewDawnArchitecture','SM_REPack_CourtyardBuildings']:
   c.set_static_mesh(building)
   for i,mat in enumerate(slotmats):c.set_material(i,mat)
   counts['Building material slots']=counts.get('Building material slots',0)+1;continue
  if name=='SM_ValleyTerrain':kind='Ground'
  elif 'MossRock' in name or 'Flood_CourtyardPaving' in name or 'Polish_Sandstone' in name or 'Polish_Weathered' in name:kind='Rock'
  elif 'Polish_Terracotta' in name:kind='Roof'
  elif actor.get_actor_label() in ['Courtyard | Village benches','Courtyard | Shade tree branches','Courtyard | Veranda carved details']:kind='Wood'
  if kind:c.set_material(0,mats[kind]);counts[kind]=counts.get(kind,0)+1
# Controller component template must retain the paving texture after construction.
bp=E.load_asset(ROOT+'/Blueprints/BP_FloodController');sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
 obj=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
 if isinstance(obj,u.StaticMeshComponent) and obj.get_name().startswith('CourtyardPaving'):obj.set_material(0,mats['Rock'])
assert u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False);assert L.save_current_level()
report={'result':'PASS','packs':len(manifest),'texture_maps':15,'max_colour_and_normal_resolution':1024,'max_roughness_resolution':512,'building_material_triangle_counts':[len(g) for g in groups],'applied_components':counts,'displacement':False,'source':'ambientCG CC0','gameplay_changed':False};json.dump(report,open(os.path.join(os.path.dirname(__file__),'../Validation/art/realistic-pack-build.json'),'w'),indent=2);u.log('RE_REALISTIC_PACK SUCCESS '+json.dumps(report))



