import bpy, os, json
bpy.ops.wm.read_factory_settings(use_empty=True)
folder=os.path.dirname(os.path.abspath(__file__))
bpy.ops.import_scene.fbx(filepath=os.path.join(folder,'ReferenceRig.fbx'),use_anim=False,automatic_bone_orientation=False)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
data={'armature':arm.name,'scale':list(arm.scale),'bones':{b.name:{'head':list(arm.matrix_world@b.head_local),'tail':list(arm.matrix_world@b.tail_local)} for b in arm.data.bones}}
with open(os.path.join(folder,'rig.json'),'w') as f:json.dump(data,f,indent=2)
print('RE_RIG '+str({k:v for k,v in data['bones'].items() if k in ['head','pelvis','upperarm_l','upperarm_r','hand_l','ball_l','foot_l','neck_01','spine_05']}))
