import unreal as u,os,json
result={}
for name,obj in [('append_buffers',u.GeometryScript_MeshEdits.append_buffers_to_mesh),('copy_mesh',u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh)]:result[name]=obj.__doc__
result['material_api']=[n for n in dir(u.GeometryScript_Materials) if 'material' in n.lower()]
for n in result['material_api']:
 try:result[n]=getattr(u.GeometryScript_Materials,n).__doc__
 except:pass
json.dump(result,open(os.path.join(os.path.dirname(__file__),'../Validation/art/texture-pack-api.json'),'w'),indent=2);u.log('RE_PACK_API SUCCESS')
