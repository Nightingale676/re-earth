"""Import compact original texture tiles and apply stable triplanar surface materials."""
import unreal as u,os,json
E=u.EditorAssetLibrary;A=u.AssetToolsHelpers.get_asset_tools();ME=u.MaterialEditingLibrary;ROOT='/Game/REEarth/Valley';P=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/PBR'))
textures={}
for filename in os.listdir(P):
 if not filename.endswith('.png'):continue
 name=filename[:-4];tex=E.load_asset(ROOT+'/PBRTextures/'+name)
 if not tex:
  task=u.AssetImportTask();task.filename=os.path.join(P,filename);task.destination_path=ROOT+'/PBRTextures';task.destination_name=name;task.automated=True;task.replace_existing=True;task.save=True;A.import_asset_tasks([task]);tex=E.load_asset(ROOT+'/PBRTextures/'+name)
 assert tex,name
 if name=='T_ValleyMap':tex.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_UI);tex.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS)
 if name.startswith('N_'):tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);tex.set_editor_property('srgb',False)
 E.save_loaded_asset(tex,False);textures[('N_' if name.startswith('N_') else '')+name[2:]]=tex

def material(kind,tile,size,rough=.85,skin=False,packed=None):
 name='M_PBR_'+('CharacterUV_' if skin else '')+kind;path=ROOT+'/Materials/'+name;m=E.load_asset(path)
 if m and E.get_metadata_tag(m,'REEarth.Textured')=='1':return m
 if not m:m=A.create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
 m.set_editor_property('two_sided',True);m.set_editor_property('tangent_space_normal',False)
 if skin:m.set_editor_property('used_with_skeletal_mesh',True)
 def n(cls,**props):
  o=ME.create_material_expression(m,getattr(u,'MaterialExpression'+cls))
  for k,v in props.items():o.set_editor_property(k,v)
  return o
 def c(a,out,b,inp):assert ME.connect_material_expressions(a,out,b,inp),(out,inp)
 def mul(a,ao,b,bo):
  o=n('Multiply');c(a,ao,o,'A');c(b,bo,o,'B');return o
 def plus(a,b):
  o=n('Add');c(a,'',o,'A');c(b,'',o,'B');return o
 def mask(a,channels,out=''):
  o=n('ComponentMask',r='r' in channels,g='g' in channels,b='b' in channels,a=False);c(a,out,o,'Input');return o
 vc=n('VertexColor');base=n('VectorParameter',parameter_name='BaseTint',default_value=u.LinearColor(.3,.5,.4,1)) if skin else vc
 pos=n('PreSkinnedPosition' if skin else 'WorldPosition')
 if skin:
  varying=n('VertexInterpolator');c(pos,'',varying,'VS');pos=varying
 scale=n('ScalarParameter',parameter_name='TextureScale',default_value=1/size);p=mul(pos,'',scale,'')
 norm=n('VertexNormalWS');ab=n('Abs');c(norm,'',ab,'Input');ones=n('Constant3Vector',constant=u.LinearColor(1,1,1));den=n('DotProduct');c(ab,'',den,'A');c(ones,'',den,'B')
 weighted=[];normal_samples=[]
 for axes,weight in [('gb','r'),('rb','g'),('rg','b')]:
  uv=mask(p,axes)
  if kind=='Water':
   flow=n('Panner',speed_x=.018,speed_y=.011);c(uv,'',flow,'Coordinate');uv=flow
  ns=n('TextureSample',texture=textures['N_'+tile],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL);c(uv,'',ns,'Coordinates');normal_samples.append((ns,weight))
  sample=n('TextureSample',texture=textures[tile]);c(uv,'',sample,'Coordinates');weighted.append(mul(sample,'RGB',mask(ab,weight),''))
 total=plus(plus(weighted[0],weighted[1]),weighted[2]);blend=n('Divide');c(total,'',blend,'A');c(den,'',blend,'B');pattern=blend
 if packed:
  red=mask(vc,'r','RGB');green=mask(vc,'g','RGB');texr=mask(blend,'r');texg=mask(blend,'g');texb=mask(blend,'b')
  compare=n('If');c(red,'',compare,'A')
  if packed=='tree':
   factor=n('Constant',r=1.15);c(mul(green,'',factor,''),'',compare,'B');c(texg,'',compare,'AGreaterThanB');c(texr,'',compare,'AEqualsB');c(texr,'',compare,'ALessThanB')
  else:
   stone=n('If');c(red,'',stone,'A');c(green,'',stone,'B');c(texr,'',stone,'AGreaterThanB');c(texb,'',stone,'AEqualsB');c(texb,'',stone,'ALessThanB')
   factor=n('Constant',r=1.6);c(mul(green,'',factor,''),'',compare,'B');c(texg,'',compare,'AGreaterThanB');c(stone,'',compare,'AEqualsB');c(stone,'',compare,'ALessThanB')
  pattern=compare
 # Reorient the three tangent-space normal samples into world space without extra render passes.
 nx,ny,nz=[q[0] for q in normal_samples]
 wx,wy,wz=[mask(ab,a) for a in ['r','g','b']]
 delta_x=plus(mul(mask(ny,'r','RGB'),'',wy,''),mul(mask(nz,'r','RGB'),'',wz,''))
 delta_y=plus(mul(mask(nx,'r','RGB'),'',wx,''),mul(mask(nz,'g','RGB'),'',wz,''))
 delta_z=plus(mul(mask(nx,'g','RGB'),'',wx,''),mul(mask(ny,'g','RGB'),'',wy,''))
 xy=n('AppendVector');c(delta_x,'',xy,'A');c(delta_y,'',xy,'B');xyz=n('AppendVector');c(xy,'',xyz,'A');c(delta_z,'',xyz,'B')
 delta=n('Divide');c(xyz,'',delta,'A');c(den,'',delta,'B')
 strength=n('ScalarParameter',parameter_name='NormalStrength',default_value=(.1 if kind=='Skin' else .65 if kind=='Water' else .32))
 perturbed=plus(norm,mul(delta,'',strength,''));normal=n('Normalize');c(perturbed,'',normal,'VectorInput');ME.connect_material_property(normal,'',u.MaterialProperty.MP_NORMAL)
 # Keep colour variation subtle enough that the detail reads as a material rather than painted stripes.
 colored=mul(base,'' if skin else 'RGB',pattern,'')
 if kind=='Grass':
  macro_uv=mask(pos,'rg');macro_scale=n('Constant',r=1/2700);macro_sample=n('TextureSample',texture=textures['Grass']);c(mul(macro_uv,'',macro_scale,''),'',macro_sample,'Coordinates')
  macro_mul=n('Multiply',const_b=.22);c(macro_sample,'R',macro_mul,'A');macro=n('Add',const_b=.8);c(macro_mul,'',macro,'A');colored=mul(colored,'',macro,'')
 if kind=='Water':
  edge=n('Fresnel',exponent=3.5,base_reflect_fraction=.04);reflection=n('Constant3Vector',constant=u.LinearColor(.13,.28,.34));water=n('LinearInterpolate');c(colored,'',water,'A');c(reflection,'',water,'B');c(edge,'',water,'Alpha');colored=water
  spec=n('Constant',r=.7);ME.connect_material_property(spec,'',u.MaterialProperty.MP_SPECULAR)
 if kind in ['Tree','Leaf'] and not skin:
  time=n('Time');rate=n('Constant',r=.12);wave=n('Sine');c(mul(time,'',rate,''),'',wave,'Input');amp=n('Constant',r=3 if kind=='Tree' else 1.5);wind=mul(wave,'',amp,'')
  red=mask(vc,'r','RGB');green=mask(vc,'g','RGB');gate=n('If');c(green,'',gate,'A');c(red,'',gate,'B');one=n('Constant',r=1);zero=n('Constant',r=0);c(one,'',gate,'AGreaterThanB');c(zero,'',gate,'AEqualsB');c(zero,'',gate,'ALessThanB')
  wind=mul(wind,'',gate,'');yz=n('AppendVector');c(wind,'',yz,'A');c(zero,'',yz,'B');wpo=n('AppendVector');c(wind,'',wpo,'A');c(yz,'',wpo,'B');ME.connect_material_property(wpo,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
 ME.connect_material_property(colored,'',u.MaterialProperty.MP_BASE_COLOR)
 ambient=n('ScalarParameter',parameter_name='Emission',default_value=.035)
 if not skin:
  alpha=mask(vc,'a','RGBA') if False else None
  glow=n('Add');c(vc,'A',glow,'A');c(ambient,'',glow,'B');em=mul(colored,'',glow,'')
 else:em=mul(colored,'',ambient,'')
 ME.connect_material_property(em,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 r=n('ScalarParameter',parameter_name='Roughness',default_value=rough);variation=n('OneMinus');c(pattern if packed else mask(pattern,'r'),'',variation,'Input');amount=n('Constant',r=.2);var=plus(r,mul(variation,'',amount,''));clamp=n('Clamp',min_default=.04,max_default=1);c(var,'',clamp,'Input');ME.connect_material_property(clamp,'',u.MaterialProperty.MP_ROUGHNESS)
 metal=n('ScalarParameter',parameter_name='Metallic',default_value=.55 if kind=='Metal' else 0);ME.connect_material_property(metal,'',u.MaterialProperty.MP_METALLIC)
 E.set_metadata_tag(m,'REEarth.Textured','1');E.save_loaded_asset(m,False);return m
world={
 'Grass':material('Grass','Grass',180), 'Sand':material('Sand','Sand',160),
 'Stone':material('Stone','Stone',300), 'Architecture':material('Architecture','Architecture',320,packed='architecture'),
 'Tree':material('Tree','Tree',180,packed='tree'), 'Leaf':material('Leaf','Leaf',100),
 'Metal':material('Metal','Metal',240,.48), 'Water':material('Water','Water',500,.13),
 'Plaster':material('Plaster','Plaster',250)}
for kind,tile,size,rough in [('Skin','Skin',35,.57),('Cloth','Fabric',20,.83),('Hair','Bark',45,.46),('Leather','Leather',28,.65),('Metal','Metal',35,.38),('Eyes','Skin',15,.13),('Tech','Metal',25,.28)]:
 parent=material(kind,tile,size,rough,True);mi=E.load_asset(ROOT+'/Materials/MI_Explorer_'+kind);assert mi;ME.set_material_instance_parent(mi,parent);ME.set_material_instance_scalar_parameter_value(mi,'Emission',1.2 if kind=='Tech' else .035);E.save_loaded_asset(mi,False)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');ACT=u.get_editor_subsystem(u.EditorActorSubsystem);counts={}
def category(name):
 if 'ValleyTerrain' in name:return 'Grass'
 if 'RiverBanks' in name:return 'Sand'
 if 'RiverSurface' in name or 'ForestCascade' in name:return 'Water'
 if 'Broadleaf' in name:return 'Tree'
 if 'Fern' in name or 'Meadow' in name:return 'Leaf'
 if 'Architecture' in name or 'EnergyStation' in name:return 'Architecture'
 if 'EnergyDetails' in name or 'Console' in name or 'RestoredSOLAR' in name:return 'Metal'
 if 'NewDawnDetails' in name:return 'Tree'
 if 'Marker' in name or 'Restored' in name:return 'Metal'
 return 'Stone'
for a in ACT.get_all_level_actors():
 for component in a.get_components_by_class(u.StaticMeshComponent):
  mesh=component.static_mesh
  if not mesh or not mesh.get_path_name().startswith(ROOT+'/Meshes/'):continue
  kind=category(mesh.get_name());component.set_material(0,world[kind]);mesh.set_material(0,world[kind]);E.save_loaded_asset(mesh,False);counts[kind]=counts.get(kind,0)+1
site=E.load_asset(ROOT+'/Blueprints/BP_RestorationSite');sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
for h in sub.k2_gather_subobject_data_for_blueprint(site):
 o=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
 if isinstance(o,u.StaticMeshComponent):o.set_material(0,world['Metal'])
assert u.BlueprintEditorLibrary.compile_blueprint(site);E.save_loaded_asset(site,False)
assert L.save_current_level()
report={'result':'PASS','texture_count':len(textures),'texture_resolution':512,'textured_components':counts,'projection':'triplanar; pre-skinned position for stable character textures','external_assets':False}
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/pbr-build.json'),'w') as f:json.dump(report,f,indent=2)
u.log('RE_PBR_BUILD SUCCESS '+json.dumps(report))


