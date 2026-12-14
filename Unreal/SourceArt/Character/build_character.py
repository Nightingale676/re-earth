"""Original RE:Earth explorer and ECHO. Blender 5.x; no downloaded art."""
import bpy,math,os,json,random,sys
from mathutils import Vector
P=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(P,'ReferenceRig.fbx'),use_anim=False,automatic_bone_orientation=False)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
arm.name='Armature'
# UE's FBX root node is consumed as the armature object by Blender's importer.
# Restore that bone explicitly, retaining every existing bone's world rest pose.
world_matrix=arm.matrix_world.copy();arm.parent=None;arm.matrix_world=world_matrix
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
if 'root' not in arm.data.bones:
    bpy.ops.object.mode_set(mode='EDIT')
    roots=[bone for bone in arm.data.edit_bones if bone.parent is None]
    root=arm.data.edit_bones.new('root');root.head=(0,0,0);root.tail=(0,.1,0)
    for bone in roots:bone.parent=root
    bpy.ops.object.mode_set(mode='OBJECT')
for o in list(bpy.data.objects):
    if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
def joint(name):return arm.matrix_world@arm.data.bones[name].head_local
U=Vector((0,0,1));F=Vector((0,-1,0));L=Vector((1,0,0))
C={'skin':(.34,.17,.095,0),'ochre':(.57,.29,.075,0),'trim':(.83,.59,.24,0),'pants':(.085,.13,.12,0),'teal':(.035,.26,.24,0),'leather':(.105,.055,.033,0),'hair':(.027,.016,.012,0),'white':(.84,.82,.70,0),'eye':(.017,.025,.021,0),'metal':(.37,.43,.40,0),'glow':(.035,.72,.78,.8)}
class Model:
    def __init__(self):self.v=[];self.f=[];self.c=[];self.w=[];self.s=[]
    def add(self,v,f,col,weights,smooth=False):
        n=len(self.v);self.v.extend([tuple(x) for x in v]);self.f.extend([tuple(n+i for i in face) for face in f]);self.c.extend([C.get(col,col)]*len(v));self.w.extend([dict(weights)]*len(v));self.s.extend([smooth]*len(f))
    def sphere(self,p,r,col,weights,segments=12,rings=8):
        p=Vector(p);v=[];f=[]
        for j in range(rings+1):
            a=math.pi*j/rings
            for i in range(segments):
                b=math.tau*i/segments
                v.append(p+Vector((math.sin(a)*math.cos(b)*r[0],math.sin(a)*math.sin(b)*r[1],math.cos(a)*r[2])))
        for j in range(rings):
            for i in range(segments):
                a=j*segments+i;b=j*segments+(i+1)%segments
                if j>0:f.append((a,b,a+segments))
                if j<rings-1:f.append((b,b+segments,a+segments))
        self.add(v,f,col,weights,True)
    def tube(self,a,b,r0,r1,col,weights,n=10):
        a=Vector(a);b=Vector(b);d=(b-a).normalized();x=d.cross(U)
        if x.length<.01:x=L.copy()
        x.normalize();y=d.cross(x).normalized();v=[];f=[]
        for p,r in [(a,r0),(b,r1)]:
            for i in range(n):v.append(p+r*(math.cos(i*math.tau/n)*x+math.sin(i*math.tau/n)*y))
        for i in range(n):
            k=(i+1)%n;f.append((i,k,n+k,n+i))
        f.extend([tuple(reversed(range(n))),tuple(range(n,n*2))]);self.add(v,f,col,weights,True)
    def box(self,p,size,col,weights,bevel=0):
        p=Vector(p);v=[p+Vector((x*size[0]/2,y*size[1]/2,z*size[2]/2)) for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        self.add(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col,weights)
    def torus(self,p,r,tube,col,weights,front=False):
        p=Vector(p);v=[];f=[];n=20;m=6
        for i in range(n):
            a=i*math.tau/n
            for j in range(m):
                b=j*math.tau/m
                v.append(p+(Vector(((r+tube*math.cos(b))*math.cos(a),tube*math.sin(b),(r+tube*math.cos(b))*math.sin(a))) if front else Vector(((r+tube*math.cos(b))*math.cos(a),(r+tube*math.cos(b))*math.sin(a),tube*math.sin(b)))))
        for i in range(n):
            for j in range(m):f.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m))
        self.add(v,f,col,weights,True)
    def object(self,name,rigged=False):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f);mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o)
        colors=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
        for face,smooth in zip(mesh.polygons,self.s):
            face.use_smooth=smooth
            for li in face.loop_indices:colors.data[li].color=self.c[mesh.loops[li].vertex_index]
        mesh.color_attributes.active_color=colors
        mesh.materials.append(mat)
        if rigged:
            for i,weights in enumerate(self.w):
                for bone,weight in weights.items():
                    if bone not in o.vertex_groups:o.vertex_groups.new(name=bone)
                    o.vertex_groups[bone].add([i],weight,'REPLACE')
            modifier=o.modifiers.new('Explorer deformation','ARMATURE');modifier.object=arm
            o.parent=arm;o.matrix_parent_inverse=arm.matrix_world.inverted()
        return o
mat=bpy.data.materials.new('RE_VertexPalette');mat.use_nodes=True
nodes=mat.node_tree.nodes;bs=nodes.get('Principled BSDF');vc=nodes.new('ShaderNodeVertexColor');vc.layer_name='Color';mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.74
mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Emission Color']);mat.node_tree.links.new(vc.outputs['Alpha'],bs.inputs['Emission Strength'])
body=Model()
spines=['pelvis','spine_01','spine_02','spine_03','spine_04','spine_05']
def torso_weight(z):
    levels=sorted([(joint(n).z,n) for n in spines])
    if z<=levels[0][0]:return {levels[0][1]:1}
    for (a,an),(b,bn) in zip(levels,levels[1:]):
        if a<=z<=b:
            t=(z-a)/(b-a);return {an:1-t,bn:t}
    return {levels[-1][1]:1}
# Tailored utility kurta with a generous shoulder silhouette and a narrow waist.
rings=[(.92,.185,.125),(1.025,.195,.13),(1.16,.175,.115),(1.34,.22,.135),(1.46,.195,.105)]
base=len(body.v);n=12
for z,rx,ry in rings:
    v=[Vector((math.cos(i*math.tau/n)*rx,math.sin(i*math.tau/n)*ry,z)) for i in range(n)]
    body.add(v,[], 'ochre',torso_weight(z))
for j in range(len(rings)-1):
    for i in range(n):body.f.append((base+j*n+i,base+j*n+(i+1)%n,base+(j+1)*n+(i+1)%n,base+(j+1)*n+i));body.s.append(False)
body.f.extend([tuple(base+i for i in reversed(range(n))),tuple(base+(len(rings)-1)*n+i for i in range(n))]);body.s.extend([False,False])
body.tube((0,0,1.44),(0,0,1.64),.062,.055,'skin',{'neck_01':.5,'neck_02':.5})
body.torus((0,0,1.535),.075,.024,'teal',{'neck_01':.4,'spine_05':.6})
body.box((-.07,-.124,1.34),(.09,.025,.28),'teal',{'spine_04':.5,'spine_05':.5})
body.box((-.12,.12,1.42),(.075,.026,.24),'teal',{'spine_05':1})
body.box((0,-.136,1.06),(.37,.018,.045),'leather',{'spine_01':1})
body.box((0,-.153,1.06),(.045,.014,.037),'metal',{'spine_01':1})
for side,sign in [('l',1),('r',-1)]:
    shoulder=joint('upperarm_'+side);elbow=joint('lowerarm_'+side);wrist=joint('hand_'+side);hip=joint('thigh_'+side);knee=joint('calf_'+side);ankle=joint('foot_'+side)
    body.sphere(shoulder,(.082,.082,.082),'ochre',{'upperarm_'+side:1})
    body.tube(shoulder,elbow,.073,.059,'ochre',{'upperarm_'+side:1})
    body.sphere(elbow,(.059,.059,.059),'ochre',{'lowerarm_'+side:1})
    direction=(wrist-elbow).normalized()
    body.tube(elbow,elbow+(wrist-elbow)*.32,.059,.054,'ochre',{'lowerarm_'+side:1})
    body.tube(elbow+(wrist-elbow)*.27,elbow+(wrist-elbow)*.38,.06,.058,'trim',{'lowerarm_'+side:1})
    body.tube(elbow+(wrist-elbow)*.35,wrist,.048,.034,'skin',{'lowerarm_'+side:1})
    body.tube(wrist-direction*.045,wrist-direction*.012,.043,.043,'teal',{'lowerarm_'+side:1})
    if side=='l':body.sphere(wrist-direction*.035+F*.033,(.025,.012,.017),'glow',{'lowerarm_'+side:1},8,4)
    finger=joint('middle_01_'+side) if 'middle_01_'+side in arm.data.bones else wrist+direction*.09
    body.sphere((wrist+finger)*.5,(.044,.034,.065),'skin',{'hand_'+side:1},10,6)
    body.sphere(wrist+direction*.06-L*sign*.035,(.022,.026,.04),'skin',{'hand_'+side:1},8,5)
    body.tube(hip,knee,.106,.078,'pants',{'thigh_'+side:1})
    body.sphere(knee,(.079,.079,.075),'pants',{'calf_'+side:.6,'thigh_'+side:.4},10,5)
    body.tube(knee,ankle,.077,.057,'pants',{'calf_'+side:1})
    body.tube(ankle+U*.105,ankle-U*.025,.079,.083,'leather',{'foot_'+side:1})
    body.sphere(ankle+F*.065-U*.027,(.08,.145,.053),'leather',{'foot_'+side:1},12,5)
    body.box(ankle+F*.065-U*.055,(.15,.255,.025),'pants',{'foot_'+side:1})
    body.box(ankle+F*.07+U*.015,(.125,.055,.018),'trim',{'foot_'+side:1})
# Warm face, expressive eyes, short dark hair. These meshes are original.
hc=joint('head')+U*.085
body.sphere(hc,(.112,.095,.146),'skin',{'head':1},16,10)
for sign in [-1,1]:
    body.sphere(hc+L*sign*.109,(.021,.024,.039),'skin',{'head':1},8,6)
    eye=hc+L*sign*.043+F*.086+U*.019
    body.sphere(eye,(.027,.011,.014),'white',{'head':1},10,6)
    body.sphere(eye+F*.009,(.012,.005,.012),'eye',{'head':1},10,6)
    body.sphere(eye+F*.013+L*.003+U*.004,(.003,.002,.003),'white',{'head':1},6,4)
    body.box(eye+U*.025+F*.001,(.054,.011,.012),'hair',{'head':1})
body.sphere(hc+F*.098-U*.01,(.022,.028,.037),'skin',{'head':1},10,5)
body.box(hc+F*.086-U*.058,(.047,.012,.009),'leather',{'head':1})
# Hair cap covers only the upper/back head; swept curls soften its outline.
body.sphere(hc+U*.092-F*.009,(.116,.101,.075),'hair',{'head':1},14,7)
for i in range(7):
    a=i*math.tau/7
    body.sphere(hc+U*.135+Vector((math.cos(a)*.068,math.sin(a)*.05,0)),(.047,.041,.042),'hair',{'head':1},8,5)
# Field pack and straps; a simple sprouting-leaf emblem is modeled in geometry.
body.box((0,.175,1.275),(.31,.16,.37),'teal',{'spine_03':1})
body.sphere((0,.175,1.46),(.155,.082,.065),'teal',{'spine_03':1},12,5)
body.box((0,.269,1.19),(.24,.045,.13),'pants',{'spine_03':1})
for sign in [-1,1]:
    body.box((sign*.125,-.117,1.30),(.031,.022,.32),'leather',{'spine_03':.5,'spine_05':.5})
    body.box((sign*.112,.264,1.32),(.025,.018,.24),'trim',{'spine_03':1})
    body.sphere((sign*.031,.264,1.395),(.029,.009,.047),'trim',{'spine_03':1},8,5)
body.box((0,.267,1.367),(.008,.015,.077),'trim',{'spine_03':1})
character=body.object('SK_REExplorer',True)
# ECHO: a small ceramic scout, brass protection ring and cyan optical core.
e=Model();e.sphere((0,0,0),(.155,.12,.145),'white',{},12,8);e.sphere((0,-.113,0),(.097,.026,.097),'pants',{},12,6);e.sphere((0,-.137,0),(.068,.012,.068),'glow',{},16,6);e.torus((0,-.14,0),.095,.012,'trim',{},True)
for sign in [-1,1]:e.box((sign*.173,.015,.01),(.064,.055,.08),'teal',{})
e.tube((0,0,.12),(0,0,.20),.012,.009,'metal',{},6);e.sphere((0,0,.205),(.023,.023,.028),'glow',{},8,5)
for x in [-.04,0,.04]:e.box((x,-.109,-.099),(.018,.008,.012),'teal',{})
echo=e.object('SM_ECHO')
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);character.select_set(True);bpy.context.view_layer.objects.active=character
bpy.ops.export_scene.fbx(filepath=os.path.join(P,'Explorer.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',mesh_smooth_type='FACE')
bpy.ops.object.select_all(action='DESELECT');echo.select_set(True);bpy.context.view_layer.objects.active=echo
bpy.ops.export_scene.fbx(filepath=os.path.join(P,'ECHO.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',mesh_smooth_type='FACE')
# Preserve the editable source and a small studio render for review.
echo.location=(.5,-.02,1.48)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.01));floor=bpy.context.object;floor.name='Preview floor'
fm=bpy.data.materials.new('Preview ground');fm.diffuse_color=(.065,.10,.09,1);floor.data.materials.append(fm)
bpy.ops.object.camera_add(location=(2.5,-4.6,2.0));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.99))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.35;bpy.context.scene.camera=cam
for loc,power,size in [((2,-3,4),450,4),((-3,-1,2.5),260,3),((0,3,3),400,3)]:
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
scene=bpy.context.scene;scene.world=bpy.data.worlds.new('Studio');scene.render.engine='CYCLES';scene.cycles.samples=24;scene.render.resolution_x=640;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.world.color=(.12,.12,.12);scene.view_settings.view_transform='AgX';scene.render.filepath=os.path.join(P,'Explorer-preview.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'Explorer.blend'))
if '--skip-render' not in sys.argv:bpy.ops.render.render(write_still=True)
with open(os.path.join(P,'model.json'),'w') as f:json.dump({'character_vertices':len(body.v),'character_faces':len(body.f),'echo_vertices':len(e.v),'echo_faces':len(e.f),'height_m':max(v[2] for v in body.v)-min(v[2] for v in body.v),'rig':'Epic Manny; original geometry and palette'},f,indent=2)
print('RE_CHARACTER SUCCESS')


