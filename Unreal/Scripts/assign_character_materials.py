import unreal as u,json,os
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;ROOT='/Game/REEarth/Valley'
bp=E.load_asset(ROOT+'/Blueprints/BP_ValleyExplorer');mesh=E.load_asset('/Game/REEarth/Characters/SK_REExplorer_CM');new=[];report=[]
for old in mesh.get_editor_property('materials'):
 name=str(old.get_editor_property('material_slot_name'));kind=next((k for k in ['Skin','Cloth','Hair','Leather','Metal','Eyes','Tech'] if k.lower() in name.lower()),'Cloth')
 mat=E.load_asset(ROOT+'/Materials/MI_Explorer_'+kind);assert mat
 slot=u.SkeletalMaterial();slot.set_editor_property('material_slot_name',name);slot.set_editor_property('material_interface',mat);new.append(slot);report.append({'slot':name,'material':mat.get_path_name()})
mesh.set_editor_property('materials',new);E.save_loaded_asset(mesh,False)
s=u.get_engine_subsystem(u.SubobjectDataSubsystem)
for h in s.k2_gather_subobject_data_for_blueprint(bp):
 c=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
 if isinstance(c,u.SkeletalMeshComponent):
  for i,slot in enumerate(new):c.set_material(i,slot.get_editor_property('material_interface'))
assert B.compile_blueprint(bp);E.save_loaded_asset(bp,False)
for slot in mesh.get_editor_property('materials'):assert slot.get_editor_property('material_interface') is not None
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/character-materials.json'),'w') as f:json.dump(report,f,indent=2)
u.log('RE_CHARACTER_MATERIALS SUCCESS')
