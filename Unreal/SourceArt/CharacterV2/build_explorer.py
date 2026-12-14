"""RE:Earth explorer redesign: continuous anatomy, layered original field clothing.
The base and morphs are CC0 MakeHuman data; see CREDITS.md. Dimensions in metres.
"""
import bpy,math,os,json,gzip,sys
from mathutils import Vector
P=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(P,'../Character/ReferenceRig.fbx'),use_anim=False,automatic_bone_orientation=False)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.name='Armature'
world=arm.matrix_world.copy();arm.parent=None;arm.matrix_world=world
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
if 'root' not in arm.data.bones:
    bpy.ops.object.mode_set(mode='EDIT');roots=[b for b in arm.data.edit_bones if not b.parent];r=arm.data.edit_bones.new('root');r.head=(0,0,0);r.tail=(0,.1,0)
    for b in roots:b.parent=r
    bpy.ops.object.mode_set(mode='OBJECT')
for o in list(bpy.data.objects):
    if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
def target(n):return arm.matrix_world@arm.data.bones[n].head_local
raw=[];faces={};g='';uv=[]
for line in open(os.path.join(P,'Base/base.obj'),encoding='utf8'):
    a=line.split()
    if not a:continue
    if a[0]=='v':raw.append(Vector(tuple(map(float,a[1:4]))))
    elif a[0]=='g':g=a[1]
    elif a[0]=='f':faces.setdefault(g,[]).append(tuple(int(x.split('/')[0])-1 for x in a[1:]))
for name,factor in [('asian-female-young',.5),('caucasian-female-young',.3),('african-female-young',.2),('universal-female-young-averagemuscle-averageweight',.75),('universal-female-young-maxmuscle-averageweight',.25)]:
    with gzip.open(os.path.join(P,'Base',name+'.target.gz'),'rt') as f:
        for line in f:
            a=line.split()
            if len(a)==4 and a[0].isdigit():raw[int(a[0])]+=Vector(tuple(map(float,a[1:])))*factor
used=sorted(set(i for f in faces['body'] for i in f));floor=min(raw[i].y for i in used);height=max(raw[i].y for i in used)-floor;unit=1.84/height
src=[Vector((v.x*unit,-v.z*unit,(v.y-floor)*unit)) for v in raw]
def center(group):
    ids=set(i for f in faces[group] for i in f)
    return sum((src[i] for i in ids),Vector())/len(ids)
J={name[6:]:center(name) for name in faces if name.startswith('joint-')}
snodes={'pelvis':J['pelvis'],'spine_01':J['spine-4'],'spine_02':J['spine-3'],'spine_03':J['spine-2'],'spine_04':J['spine-2'].lerp(J['spine-1'],.55),'spine_05':J['spine-1'],'neck_01':J['neck']}
snodes['head']=J['neck'].lerp(J['head'],.5);snodes['neck_02']=J['neck'].lerp(snodes['head'],.6)
defs=[]
def bone(name,a,b,ta,tb):
    d=b-a;td=tb-ta
    if d.length<.0001 or td.length<.0001:return
    defs.append((name,a,b,ta,tb,d.normalized().rotation_difference(td.normalized())))
chain=['pelvis','spine_01','spine_02','spine_03','spine_04','spine_05','neck_01','neck_02','head']
for i,name in enumerate(chain):
    nxt=chain[i+1] if i+1<len(chain) else None
    bone(name,snodes[name],snodes[nxt] if nxt else snodes[name]+Vector((0,0,.16)),target(name),target(nxt) if nxt else target(name)+Vector((0,0,.16)))
for side in ['l','r']:
    sh=J[side+'-shoulder'];el=J[side+'-elbow'];ha=J[side+'-hand'];hip=J[side+'-upper-leg'];kn=J[side+'-knee'];an=J[side+'-ankle'];toe=J.get(side+'-foot-2',an+Vector((0,-.15,-.07)))
    bone('clavicle_'+side,J.get(side+'-clavicle',snodes['spine_05'].lerp(sh,.4)),sh,target('clavicle_'+side),target('upperarm_'+side))
    for name,a,b,tn in [('upperarm_',sh,el,'lowerarm_'),('lowerarm_',el,ha,'hand_'),('thigh_',hip,kn,'calf_'),('calf_',kn,an,'foot_'),('foot_',an,toe,'ball_')]:bone(name+side,a,b,target(name+side),target(tn+side))
    bone('ball_'+side,toe,toe+Vector((0,-.05,0)),target('ball_'+side),target('ball_'+side)+Vector((0,-.05,0)))
    bone('hand_'+side,ha,J[side+'-finger-3-1'],target('hand_'+side),target('middle_01_'+side))
    for number,name in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:
        for k in range(1,4):
            a=J.get(f'{side}-finger-{number}-{k}');b=J.get(f'{side}-finger-{number}-{k+1}')
            bn=f'{name}_{k:02}_{side}'
            if a is None or b is None or bn not in arm.data.bones:continue
            ta=target(bn);tb=target(f'{name}_{k+1:02}_{side}') if k<3 else ta+(ta-target(f'{name}_{k-1:02}_{side}'))*.8
            bone(bn,a,b,ta,tb)
byname={b[0]:b for b in defs}
def weights(p):
    if p.z>=snodes['head'].z-.015:return {'head':1.0}
    if p.z>snodes['neck_01'].z and abs(p.x)<.11:
        t=max(0,min(1,(p.z-snodes['neck_01'].z)/(snodes['head'].z-snodes['neck_01'].z)))
        return {'neck_01':1-t,'head':t}
    scores=[]
    for name,a,b,ta,tb,q in defs:
        d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared));distance=(p-(a+d*t)).length
        scores.append((distance,name))
    nearest=sorted(scores)[:4];values=[(n,1/(d+.006)**4) for d,n in nearest];total=sum(w for n,w in values)
    return {n:w/total for n,w in values if w/total>.015}
def warp(p,w=None):
    w=weights(p) if w is None else w;out=Vector()
    total=sum(w.values())
    for name,amount in w.items():
        name,a,b,ta,tb,q=byname[name];axis=(b-a).normalized();v=p-a;axial=v.dot(axis);radial=v-axis*axial
        out+=(ta+(q@radial)+(tb-ta).normalized()*axial*((tb-ta).length/(b-a).length))*amount/total
    hw=w.get('head',0);v=out-target('head');out+=Vector((v.x*.14,v.y*.06,v.z*.025))*hw
    return out
indices={i:n for n,i in enumerate(used)};W=[weights(src[i]) for i in used];V=[warp(src[i],w) for i,w in zip(used,W)];F=[tuple(indices[i] for i in f) for f in faces['body']]
joints={name:warp(p,{'head':1}) if ('eye' in name or name in ['head','head-2','jaw','mouth']) else warp(p) for name,p in J.items()}
# Refine the neutral human face into a softer, expressive adult adventure design.
eye_level=sum(joints[x+'-eye'].z for x in ['l','r'])/2
mouth_point=joints.get('mouth',target('head')+Vector((0,-.10,.04)))
for i,p0 in enumerate(V):
    p=p0.copy();hw=W[i].get('head',0)
    if hw>.5:
        jaw=math.exp(-((p.z-(eye_level-.075))/.052)**2)
        p.x*=1-.14*jaw
        for side in ['l','r']:
            e=joints[side+'-eye'];dx=abs(p.x-e.x);dz=p.z-e.z
            if dx<.024 and abs(dz)<.019 and p.y<e.y+.014:
                lift=(1-(dx/.024)**2)*math.exp(-(dz/.018)**2)
                p.z+=(.0023 if dz>0 else -.0009)*lift
        smile=math.exp(-((abs(p.x)-.024)/.011)**2-((p.z-mouth_point.z)/.013)**2)
        if p.y<mouth_point.y+.025:p.z+=.0018*smile
    V[i]=p

# A temporary continuous surface supplies normals for garment fitting.
ref=bpy.data.meshes.new('Anatomy fitting surface');ref.from_pydata(V,[],F);ref.update();N=[v.normal.copy() for v in ref.vertices]
PALETTE={'skin':(.25,.104,.052,1),'ivory':(.57,.51,.385,1),'navy':(.025,.075,.105,1),'sage':(.11,.18,.145,1),'rust':(.29,.084,.041,1),'leather':(.105,.060,.031,1),'copper':(.36,.17,.065,1),'hair':(.012,.007,.004,1),'iris':(.12,.060,.018,1),'pupil':(.002,.003,.002,1),'white':(.69,.67,.59,1),'cyan':(.018,.65,.72,1)}
MATS={}
for name,rough,metal in [('Skin',.57,0),('Cloth',.83,0),('Hair',.46,0),('Leather',.65,0),('Metal',.38,.72),('Eyes',.13,0),('Tech',.28,.2)]:
    m=bpy.data.materials.new('RE_'+name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');vc=m.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Color';m.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if name=='Skin':bs.inputs['Subsurface Weight'].default_value=.045
    if name=='Tech':m.node_tree.links.new(vc.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=3
    MATS[name]=m
# Project garment detail onto the actual fitted body, rather than fixed planes.
from mathutils.kdtree import KDTree
body_tree=KDTree(len(V))
for i,p in enumerate(V):body_tree.insert(p,i)
body_tree.balance()
def surface_y(x,z,back=False):
    pts=[p.y for p in V if abs(p.x-x)<.026 and abs(p.z-z)<.026]
    if not pts:
        nearest=sorted(V,key=lambda p:(p.x-x)**2+(p.z-z)**2)[:10];pts=[p.y for p in nearest]
    return max(pts) if back else min(pts)
def drape(p,back=False,offset=.029):
    p=Vector(p);p.y=surface_y(p.x,p.z,back)+(offset if back else -offset);return p
def surface_weights(p):
    near=body_tree.find_n(p,3);weights_={};total=sum(1/(d+.003)**3 for co,i,d in near)
    for co,i,d in near:
        factor=(1/(d+.003)**3)/total
        for name,w in W[i].items():weights_[name]=weights_.get(name,0)+factor*w
    return weights_
def curve(points,steps=5):
    points=[Vector(p) for p in points]
    if len(points)<3:return points
    out=[]
    for j in range(len(points)-1):
        a=points[max(0,j-1)];b0=points[j];c=points[j+1];d=points[min(len(points)-1,j+2)]
        for k in range(steps):
            t=k/steps;out.append((2*b0+(-a+c)*t+(2*a-5*b0+4*c-d)*t*t+(-a+3*b0-3*c+d)*t*t*t)*.5)
    out.append(points[-1]);return out

class Builder:
    def __init__(self):self.v=[];self.f=[];self.w=[];self.c=[];self.mi=[]
    def add(self,v,f,color,mat,w):
        start=len(self.v);self.v.extend([Vector(p) for p in v]);self.f.extend([tuple(start+i for i in face) for face in f]);self.w.extend([dict(w)]*len(v) if isinstance(w,dict) else w);self.c.extend([PALETTE.get(color,color)]*len(v));self.mi.extend([list(MATS).index(mat)]*len(f))
    def surface(self,selected,offset,color,mat,zclip=None):
        def interp(a,b,t):
            w={name:a[2].get(name,0)*(1-t)+b[2].get(name,0)*t for name in set(a[2])|set(b[2])}
            return (a[0].lerp(b[0],t),a[1].lerp(b[1],t),w)
        def clip(poly,z,keep_above):
            out=[]
            for j,a in enumerate(poly):
                b0=poly[(j+1)%len(poly)];ia=(a[0].z>=z) if keep_above else (a[0].z<=z);ib=(b0[0].z>=z) if keep_above else (b0[0].z<=z)
                if ia:out.append(a)
                if ia!=ib:out.append(interp(a,b0,(z-a[0].z)/(b0[0].z-a[0].z)))
            return out
        for fi in selected:
            poly=[(V[i],N[i],W[i]) for i in F[fi]]
            if zclip:
                poly=clip(poly,zclip[0],True)
                if poly:poly=clip(poly,zclip[1],False)
            if len(poly)<3:continue
            verts=[]
            for p,n,w in poly:
                fold=.0015*math.sin(p.z*95+p.x*28)*math.sin(p.z*17) if mat=='Cloth' else 0
                verts.append(p+n*(offset+fold))
            self.add(verts,[tuple(range(len(verts)))],color,mat,[q[2] for q in poly])
    def sphere(self,p,r,color,mat,w,n=16,rings=10):
        p=Vector(p);v=[];f=[]
        for j in range(rings+1):
            a=j*math.pi/rings
            for i in range(n):b=i*math.tau/n;v.append(p+Vector((math.sin(a)*math.cos(b)*r[0],math.sin(a)*math.sin(b)*r[1],math.cos(a)*r[2])))
        for j in range(rings):
            for i in range(n):a=j*n+i;b=j*n+(i+1)%n;f.extend(([(a,b,a+n)] if j else [])+([(b,b+n,a+n)] if j<rings-1 else []))
        self.add(v,f,color,mat,w)
    def tube(self,points,radii,color,mat,w,n=8):
        points=curve(points);r0=radii;old_count=len(radii);radii=[r0[min(int(j*(old_count-1)/max(1,len(points)-1)),old_count-1)] for j in range(len(points))];v=[];f=[]
        if (mat=='Cloth' and color=='copper') or (mat=='Leather' and color=='leather' and len(points)>12 and min(p.z for p in points)>1):points=[drape(p,p.y>0,.032) for p in points]
        for j,(p,r) in enumerate(zip(points,radii)):
            d=(points[min(j+1,len(points)-1)]-points[max(0,j-1)]).normalized();x=d.cross(Vector((0,0,1)))
            if x.length<.01:x=Vector((1,0,0))
            x.normalize();y=d.cross(x).normalized()
            for i in range(n):a=i*math.tau/n;v.append(p+r*(math.cos(a)*x+math.sin(a)*y))
        for j in range(len(points)-1):
            for i in range(n):a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
        f.extend([tuple(reversed(range(n))),tuple((len(points)-1)*n+i for i in range(n))]);self.add(v,f,color,mat,w)
    def box(self,p,size,color,mat,w,bevel=.008):
        # A beveled mesh is converted into the common skinned object below.
        bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        mod=o.modifiers.new('Rounded worn edges','BEVEL');mod.width=bevel;mod.segments=2;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
        self.add([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons],color,mat,w);bpy.data.objects.remove(o,do_unlink=True)
    def ribbon(self,points,widths,color,mat,weightfn):
        original=points;points=curve(points,5);v=[];f=[];ww=[]
        for j,p in enumerate(points):
            t=j*(len(widths)-1)/max(1,len(points)-1);a=int(t);width=widths[a]*(1-(t-a))+widths[min(a+1,len(widths)-1)]*(t-a)
            d=points[min(j+1,len(points)-1)]-points[max(j-1,0)];side=Vector((d.z,0,-d.x)).normalized()
            for across in [-1,0,1]:
                q=drape(p+side*width*across/2,p.y>0,.028+.006*(1-abs(across)));v.append(q);ww.append(surface_weights(q))
        for j in range(len(points)-1):
            for i in range(2):a=j*3+i;f.append((a,a+1,a+4,a+3))
        self.add(v,f,color,mat,ww)
    def object(self):
        # Weld shared garment vertices after exact plane clipping for smooth hems.
        lookup={};newv=[];neww=[];newc=[];remap={}
        for i,(p,w,c) in enumerate(zip(self.v,self.w,self.c)):
            key=tuple(round(a,6) for a in p)+tuple(round(a,6) for a in c)
            if key not in lookup:lookup[key]=len(newv);newv.append(p);neww.append(w);newc.append(c)
            remap[i]=lookup[key]
        self.v=newv;self.w=neww;self.c=newc;self.f=[tuple(remap[i] for i in face) for face in self.f]
        mesh=bpy.data.meshes.new('Explorer_02');mesh.from_pydata(self.v,[],self.f);mesh.update();o=bpy.data.objects.new('SK_REExplorer_02',mesh);bpy.context.collection.objects.link(o)
        for m in MATS.values():mesh.materials.append(m)
        colors=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
        for face,mi in zip(mesh.polygons,self.mi):
            face.use_smooth=True;face.material_index=mi
            for li in face.loop_indices:colors.data[li].color=self.c[mesh.loops[li].vertex_index]
        mesh.color_attributes.active_color=colors
        for i,weights_ in enumerate(self.w):
            total=sum(weights_.values())
            for name,amount in weights_.items():
                if name not in o.vertex_groups:o.vertex_groups.new(name=name)
                o.vertex_groups[name].add([i],amount/total,'REPLACE')
        mod=o.modifiers.new('Animation rig','ARMATURE');mod.object=arm;o.parent=arm;o.matrix_parent_inverse=arm.matrix_world.inverted();return o
b=Builder();skin=[];shirt=[];pants=[];gloves=[]
for fi,face in enumerate(F):
    p=sum((V[i] for i in face),Vector())/len(face);w={}
    for i in face:
        for name,amount in W[i].items():w[name]=w.get(name,0)+amount
    dominant=max(w,key=w.get);hand=any(x in dominant for x in ['hand','thumb','index','middle','ring','pinky']);arm_part='upperarm' in dominant or 'lowerarm' in dominant
    forearm=False
    if 'lowerarm' in dominant:
        side=dominant[-1];a=target('lowerarm_'+side);d=target('hand_'+side)-a;t=(p-a).dot(d)/d.length_squared;forearm=t>.43
    if p.z>1.50 or hand or forearm:skin.append(fi)
    if (1.005<p.z<1.535 and not hand and (not arm_part or not forearm)):shirt.append(fi)
    if .255<p.z<1.055 and not arm_part and not hand:pants.append(fi)
b.surface(skin,0,'skin','Skin');b.surface(shirt,.018,'ivory','Cloth',(1.015,1.52));b.surface(pants,.026,'sage','Cloth',(.27,1.055))
# Natural lip and cheek coloration belongs to the continuous face surface.
mouth=joints.get('mouth',target('head')+Vector((0,-.09,.045)))
for i,p in enumerate(b.v):
    if b.mi and p.z>1.55 and b.c[i]==PALETTE['skin']:
        lip=math.exp(-((p.x-mouth.x)/.032)**4-((p.z-mouth.z)/.009)**2)*max(0,min(1,(-p.y+mouth.y+.02)/.025))
        c=Vector(b.c[i][:3]).lerp(Vector((.30,.077,.055)),lip*.7);b.c[i]=(c.x,c.y,c.z,1)
# Eyes sit inside anatomical eyelids; the iris and cornea are small, not round face attachments.
EYES=[]
for side in ['l','r']:
    eye=joints[side+'-eye'];EYES.append(eye);r=.0140
    b.sphere(eye,(r,r,r),'white','Eyes',{'head':1},24,14)
    b.sphere(eye+Vector((0,-r*.94,0)),(.0065,.0016,.0065),'iris','Eyes',{'head':1},20,10)
    b.sphere(eye+Vector((0,-r*1.04,0)),(.0027,.0008,.0032),'pupil','Eyes',{'head':1},16,8)
    sign=1 if side=='l' else -1
    brow=[eye+Vector((sign*x,-.010,z)) for x,z in [(-.013,.021),(0,.026),(.015,.022)]]
    b.tube(brow,[.0011,.0022,.0007],'hair','Hair',{'head':1},7)
# A fitted scalp and swept, tapered locks give a distinct tied-back silhouette.
eyez=sum(p.z for p in EYES)/2;eyefront=sum(p.y for p in EYES)/2
scalp=[]
for fi,f in enumerate(F):
    p=sum((V[i] for i in f),Vector())/len(f)
    if (p.z>eyez+.035 or (p.z>eyez-.035 and p.y>eyefront+.055)) and p.z>1.59:scalp.append(fi)
b.surface(scalp,.006,'hair','Hair')
head_top=max(p.z for p in V);hc=target('head');bun=Vector((0,.075,head_top-.015))
b.sphere(bun,(.052,.055,.046),'hair','Hair',{'head':1},20,12)
# Swept bangs follow the head, ending at different heights instead of forming a helmet.
for k in range(6):
    t=k/5;x=-.065+t*.055
    pts=[Vector((x,.018,head_top+.005)),Vector((x+.015,eyefront+.070,head_top-.018)),Vector((.025+t*.043,eyefront+.018,eyez+.078)),Vector((.064+t*.022,eyefront+.028,eyez+.029+t*.012))]
    b.tube(pts,[.010,.013,.010,.001],'hair','Hair',{'head':1},8)
for sign in [-1,1]:
    b.tube([(sign*.087,.012,head_top-.04),(sign*.098,-.015,eyez+.025),(sign*.093,-.025,eyez-.055)],[.013,.011,.0015],'hair','Hair',{'head':1},8)
for k in range(12):
    a=k*math.tau/12;pts=[bun+Vector((math.cos(a)*.035,.0,math.sin(a)*.035)),bun+Vector((math.cos(a+.6)*.047,.035,math.sin(a+.6)*.039)),bun+Vector((math.cos(a+1.2)*.026,.055,math.sin(a+1.2)*.022))]
    b.tube(pts,[.005,.006,.002],'hair','Hair',{'head':1},6)
b.tube([bun+Vector((0,.035,-.01)),bun+Vector((.035,.075,-.075)),bun+Vector((.025,.045,-.18))],[.024,.028,.004],'hair','Hair',{'head':1},10)
b.tube([bun+Vector((-.042,.018,0)),bun+Vector((.042,.018,0))],[.007,.007],'copper','Metal',{'head':1},8)
# Goggles are stowed above the brow; the eyes remain unobstructed.
for sign in [-1,1]:
    p=Vector((sign*.039,eyefront-.002,eyez+.095));b.sphere(p,(.028,.014,.024),'copper','Metal',{'head':1},20,10);b.sphere(p+Vector((0,-.012,0)),(.022,.005,.018),'navy','Eyes',{'head':1},20,10)
b.tube([(-.014,eyefront-.012,eyez+.095),(.014,eyefront-.012,eyez+.095)],[.004,.004],'copper','Metal',{'head':1})
def tw(z):
    levels=sorted((target(n).z,n) for n in ['pelvis','spine_01','spine_02','spine_03','spine_04','spine_05'])
    for (za,na),(zb,nb) in zip(levels,levels[1:]):
        if za<=z<=zb:t=(z-za)/(zb-za);return {na:1-t,nb:t}
    return {levels[0][1] if z<levels[0][0] else levels[-1][1]:1}
# Draped handloom shoulder wrap, fitted utility tunic and asymmetrical waist sash.
points=[(-.20,.008,1.46),(-.16,-.105,1.44),(-.08,-.145,1.35),(.04,-.145,1.23),(.15,-.105,1.11)]
b.ribbon(points,[.12,.20,.22,.20,.14],'navy','Cloth',tw)
back=[(-.20,.01,1.46),(-.16,.105,1.43),(-.10,.145,1.30),(.02,.14,1.13)]
b.ribbon(back,[.12,.23,.26,.23],'navy','Cloth',tw)
for offset in [-.065,.065]:
    edge=[(x+offset,y-.006,z) for x,y,z in points];b.tube(edge,[.003]*len(edge),'copper','Cloth',{'spine_04':.5,'spine_05':.5},6)
# Lower wrap panels create a layered hem; they are blended to the hips for locomotion.
for sign in [-1,1]:
    p=[(sign*.11,-.13,1.04),(sign*.14,-.14,.94),(sign*.16,-.13,.85)]
    b.ribbon(p,[.17,.18,.15],'navy','Cloth',lambda z,s=sign:{'pelvis':.8,'thigh_'+('l' if s>0 else 'r'):.2})
# Belt and small, weathered utility pouches.
for side,sign in [('l',1),('r',-1)]:
    b.box((sign*.19,-.07,1.01),(.085,.065,.115),'leather','Leather',{'pelvis':1},.013)
    b.box((sign*.19,-.109,1.025),(.075,.010,.042),'rust','Cloth',{'pelvis':1},.006)
    b.box((sign*.19,-.117,1.01),(.021,.008,.023),'copper','Metal',{'pelvis':1},.003)
    elbow=target('lowerarm_'+side);wrist=target('hand_'+side);d=(wrist-elbow).normalized();p=elbow.lerp(wrist,.43)
    for j in range(2):b.tube([p+d*j*.013,p+d*(j*.013+.012)],[.053,.053],'ivory','Cloth',{'lowerarm_'+side:1},14)
    b.tube([wrist-d*.06,wrist-d*.015],[.041,.038],'leather','Leather',{'lowerarm_'+side:1},12)
    if side=='l':
        b.box(wrist-d*.045+Vector((0,-.035,.004)),(.032,.025,.057),'copper','Metal',{'lowerarm_'+side:1},.005)
        b.box(wrist-d*.045+Vector((0,-.050,.004)),(.022,.006,.039),'cyan','Tech',{'lowerarm_'+side:1},.003)
    ankle=target('foot_'+side);fwd=target('ball_'+side)-ankle;fwd.z=0;fwd.normalize();left=Vector((-fwd.y,fwd.x,0));v=[];ff=[]
    for along,width,top in [(-.065,.055,.105),(0,.069,.145),(.08,.077,.11),(.18,.061,.068)]:
        for i in range(12):
            a=i*math.tau/12;p=ankle+fwd*along+left*(math.cos(a)*width);p.z=.025+(top-.025)*(math.sin(a)+1)/2;v.append(p)
    for j in range(3):
        for i in range(12):a=j*12+i;c=j*12+(i+1)%12;ff.append((a,c,c+12,a+12))
    ff.extend([tuple(reversed(range(12))),tuple(36+i for i in range(12))]);b.add(v,ff,'leather','Leather',{'foot_'+side:1})
    b.tube([ankle+Vector((0,0,.01)),ankle+Vector((0,0,.17))],[.074,.068],'leather','Leather',{'foot_'+side:1},14)
    for zz in [.09,.16]:b.tube([ankle+Vector((-.06,0,zz)),ankle+Vector((.06,0,zz))],[.009,.009],'rust','Leather',{'foot_'+side:1},8)
# Field pack: curved straps, a bedroll, a folded survey instrument and replaceable cells.
b.box((0,.185,1.285),(.285,.15,.31),'leather','Leather',{'spine_03':1},.027)
b.box((0,.273,1.215),(.215,.050,.115),'sage','Cloth',{'spine_03':1},.014)
b.tube([(-.16,.18,1.47),(.16,.18,1.47)],[.047,.047],'sage','Cloth',{'spine_05':1},16)
for sign in [-1,1]:
    b.tube([(sign*.12,-.12,1.15),(sign*.15,-.11,1.39),(sign*.16,.0,1.48),(sign*.12,.19,1.37)],[.009,.014,.014,.009],'leather','Leather',{'spine_04':.5,'spine_05':.5},8)
    b.box((sign*.09,.268,1.31),(.026,.018,.16),'rust','Leather',{'spine_03':1},.003)
    b.box((sign*.09,.283,1.34),(.031,.008,.025),'copper','Metal',{'spine_03':1},.002)
b.tube([(.18,.20,1.0),(-.19,.20,1.56)],[.013,.013],'copper','Metal',{'spine_03':.5,'spine_05':.5},10)
b.box((-.19,.20,1.56),(.035,.04,.08),'navy','Metal',{'spine_05':1},.008);b.box((-.19,.174,1.575),(.022,.012,.036),'cyan','Tech',{'spine_05':1},.004)
character=b.object();bpy.data.meshes.remove(ref)
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);character.select_set(True);bpy.context.view_layer.objects.active=character
bpy.ops.export_scene.fbx(filepath=os.path.join(P,'Explorer_02.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,axis_forward='-Y',axis_up='Z',apply_scale_options='FBX_SCALE_UNITS',path_mode='STRIP',mesh_smooth_type='FACE')
# A neutral studio preview is deliberately separated from the exported game asset.
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));floorobj=bpy.context.object;m=bpy.data.materials.new('Studio floor');m.diffuse_color=(.045,.065,.055,1);floorobj.data.materials.append(m)
bpy.ops.object.camera_add(location=(2.4,-5,2.0));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.15;bpy.context.scene.camera=cam
for loc,power,size,color in [((2,-3.5,4),300,3.5,(1,.86,.70)),((-2,-2,2.4),105,3,(.6,.76,1)),((0,3,3),300,2.5,(1,.75,.45))]:
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
scene=bpy.context.scene;scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.045,.065,.07,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.max_bounces=5;scene.render.resolution_x=900;scene.render.resolution_y=1200;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX';scene.render.filepath=os.path.join(P,'Explorer_02-preview.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'Explorer_02.blend'))
if '--skip-render' not in sys.argv:bpy.ops.render.render(write_still=True)
report={'vertices':len(b.v),'faces':len(b.f),'triangles':sum(len(f)-2 for f in b.f),'height_m':max(p.z for p in b.v)-min(p.z for p in b.v),'min_z_m':min(p.z for p in b.v),'materials':list(MATS),'skin_base':'CC0 MakeHuman core mesh; original clothing, hair, accessories and rig adaptation','review_status':'Awaiting visual review'}
with open(os.path.join(P,'model.json'),'w') as f:json.dump(report,f,indent=2)
print('RE_EXPLORER_02 SUCCESS',json.dumps(report))

