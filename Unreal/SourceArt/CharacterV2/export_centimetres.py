import bpy,os
from mathutils import Matrix
p=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(p,'Explorer_02.blend'))
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
meshes=[o for o in bpy.data.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
bpy.ops.object.select_all(action='DESELECT')
for o in [arm]+meshes:
 world=o.matrix_world.copy();o.parent=None;o.matrix_world=world
 # Store centimetres directly so Unreal's Armature-node removal cannot drop the unit conversion.
 o.data.transform(Matrix.Scale(100,4));o.location*=100;o.select_set(True)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.fbx(filepath=os.path.join(p,'Explorer_CM.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',mesh_smooth_type='FACE')
print('RE_CENTIMETRES_EXPORTED',len(meshes))
