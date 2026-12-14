import bpy,json
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
print('RE_ARM',arm.name,'parent',arm.parent,'scale',list(arm.scale),'roots',[b.name for b in arm.data.bones if b.parent is None])
for o in bpy.data.objects:
 if o.name=='SK_REExplorer':print('RE_MESH',o.name,'parent',o.parent.name,'scale',list(o.scale),'parent_inverse',str(o.matrix_parent_inverse),'mod',[(m.type,m.object.name if m.type=='ARMATURE' else '') for m in o.modifiers])
