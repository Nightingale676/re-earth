"""Derive the PBR material builder from the verified triplanar implementation."""
import os
P=os.path.dirname(__file__)
s=open(os.path.join(P,'apply_surface_textures.py')).read()
s=s.replace('../SourceArt/Textures','../SourceArt/PBR').replace("ROOT+'/Textures'","ROOT+'/PBRTextures'").replace("ROOT+'/Textures/'+name","ROOT+'/PBRTextures/'+name")
s=s.replace("if not tex or name=='T_Grass':","if not tex:")
s=s.replace("E.save_loaded_asset(tex,False);textures[name[2:]]=tex", "if name.startswith('N_'):tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);tex.set_editor_property('srgb',False)\n E.save_loaded_asset(tex,False);textures[('N_' if name.startswith('N_') else '')+name[2:]]=tex")
s=s.replace("name='M_Surface_'","name='M_PBR_'")
s=s.replace("m.set_editor_property('two_sided',True)","m.set_editor_property('two_sided',True);m.set_editor_property('tangent_space_normal',False)")
s=s.replace('weighted=[]','weighted=[];normal_samples=[]')
s=s.replace("uv=mask(p,axes);sample=", "uv=mask(p,axes)\n  if kind=='Water':\n   flow=n('Panner',speed_x=.018,speed_y=.011);c(uv,'',flow,'Coordinate');uv=flow\n  ns=n('TextureSample',texture=textures['N_'+tile],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL);c(uv,'',ns,'Coordinates');normal_samples.append((ns,weight))\n  sample=")
anchor=" colored=mul(base,'' if skin else 'RGB',pattern,'');ME.connect_material_property(colored,'',u.MaterialProperty.MP_BASE_COLOR)"
replacement=''' # Reorient the three tangent-space normal samples into world space without extra render passes.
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
 ME.connect_material_property(colored,'',u.MaterialProperty.MP_BASE_COLOR)'''
assert anchor in s;s=s.replace(anchor,replacement)
s=s.replace("parameter_name='Emission',default_value=.18", "parameter_name='Emission',default_value=.035")
s=s.replace("r=n('ScalarParameter',parameter_name='Roughness',default_value=rough);ME.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS)","r=n('ScalarParameter',parameter_name='Roughness',default_value=rough);variation=n('OneMinus');c(pattern if packed else mask(pattern,'r'),'',variation,'Input');amount=n('Constant',r=.2);var=plus(r,mul(variation,'',amount,''));clamp=n('Clamp',min_default=.04,max_default=1);c(var,'',clamp,'Input');ME.connect_material_property(clamp,'',u.MaterialProperty.MP_ROUGHNESS)")
s=s.replace("parameter_name='Metallic',default_value=0", "parameter_name='Metallic',default_value=.55 if kind=='Metal' else 0")
s=s.replace("'Water':material('Water','Water',500,.28)","'Water':material('Water','Water',500,.13)")
s=s.replace("1.5 if kind=='Tech' else .18", "1.2 if kind=='Tech' else .035")
s=s.replace("'texture_resolution':256", "'texture_resolution':512")
s=s.replace('RE_TEXTURE_BUILD SUCCESS','RE_PBR_BUILD SUCCESS').replace("'../Validation/art/textures-build.json'","'../Validation/art/pbr-build.json'")
open(os.path.join(P,'apply_pbr_materials.py'),'w').write(s)
print('RE_PBR_BUILDER_READY')

