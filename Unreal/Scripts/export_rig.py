import unreal as u,os
mesh=u.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
assert mesh
folder=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/Character'))
task=u.AssetExportTask()
task.object=mesh
task.filename=os.path.join(folder,'ReferenceRig.fbx')
task.automated=True
task.prompt=False
task.replace_identical=True
task.exporter=u.SkeletalMeshExporterFBX()
task.options=u.FbxExportOption()
task.options.set_editor_property('level_of_detail',False)
assert u.Exporter.run_asset_export_task(task)
u.log('RE_RIG_EXPORTED '+task.filename)
