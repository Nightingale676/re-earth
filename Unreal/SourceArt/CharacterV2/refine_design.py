from pathlib import Path
p=Path('Unreal/SourceArt/CharacterV2/build_explorer.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("v.x*.08,v.y*.06,v.z*.035","v.x*.14,v.y*.06,v.z*.025")
s=s.replace("'skin':(.32,.145,.077,1)","'skin':(.25,.104,.052,1)")
s=s.replace("('Hair',.38,0)","('Hair',.46,0)")
needle="# A temporary continuous surface supplies normals for garment fitting."
extra='''# Refine the neutral human face into a softer, expressive adult adventure design.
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
'''
s=s.replace(needle,extra+'\n'+needle)
needle='class Builder:'
helpers='''# Project garment detail onto the actual fitted body, rather than fixed planes.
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
'''
s=s.replace(needle,helpers+'\n'+needle)
start=s.index('    def surface(');end=s.index('    def sphere(',start)
s=s[:start]+'''    def surface(self,selected,offset,color,mat,zclip=None):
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
''' + s[end:]
s=s.replace("points=[Vector(p) for p in points];v=[];f=[]","points=curve(points);r0=radii;old_count=len(radii);radii=[r0[min(int(j*(old_count-1)/max(1,len(points)-1)),old_count-1)] for j in range(len(points))];v=[];f=[]\n        if (mat=='Cloth' and color=='copper') or (mat=='Leather' and color=='leather' and len(points)>12 and min(p.z for p in points)>1):points=[drape(p,p.y>0,.032) for p in points]")
start=s.index('    def ribbon(');end=s.index('    def object(',start)
s=s[:start]+'''    def ribbon(self,points,widths,color,mat,weightfn):
        original=points;points=curve(points,5);v=[];f=[];ww=[]
        for j,p in enumerate(points):
            t=j*(len(widths)-1)/max(1,len(points)-1);a=int(t);width=widths[a]*(1-(t-a))+widths[min(a+1,len(widths)-1)]*(t-a)
            d=points[min(j+1,len(points)-1)]-points[max(j-1,0)];side=Vector((d.z,0,-d.x)).normalized()
            for across in [-1,0,1]:
                q=drape(p+side*width*across/2,p.y>0,.028+.006*(1-abs(across)));v.append(q);ww.append(surface_weights(q))
        for j in range(len(points)-1):
            for i in range(2):a=j*3+i;f.append((a,a+1,a+4,a+3))
        self.add(v,f,color,mat,ww)
''' + s[end:]
s=s.replace("        mesh=bpy.data.meshes.new('Explorer_02');",'''        # Weld shared garment vertices after exact plane clipping for smooth hems.
        lookup={};newv=[];neww=[];newc=[];remap={}
        for i,(p,w,c) in enumerate(zip(self.v,self.w,self.c)):
            key=tuple(round(a,6) for a in p)+tuple(round(a,6) for a in c)
            if key not in lookup:lookup[key]=len(newv);newv.append(p);neww.append(w);newc.append(c)
            remap[i]=lookup[key]
        self.v=newv;self.w=neww;self.c=newc;self.f=[tuple(remap[i] for i in face) for face in self.f]
        mesh=bpy.data.meshes.new('Explorer_02');''')
s=s.replace('p.z>1.465 or hand or forearm','p.z>1.50 or hand or forearm').replace('1.015<p.z<1.49','1.005<p.z<1.535')
s=s.replace("b.surface(shirt,.014,'ivory','Cloth');b.surface(pants,.019,'sage','Cloth')","b.surface(shirt,.018,'ivory','Cloth',(1.015,1.52));b.surface(pants,.026,'sage','Cloth',(.27,1.055))")
s=s.replace("eye=joints[side+'-eye'];EYES.append(eye);r=.0128","eye=joints[side+'-eye'];EYES.append(eye);r=.0140")
s=s.replace("(.0058,.0016,.0058)","(.0065,.0016,.0065)")
start=s.index('for k in range(10):');end=s.index('for sign in [-1,1]:',start)
s=s[:start]+'''for k in range(6):
    t=k/5;x=-.065+t*.055
    pts=[Vector((x,.018,head_top+.005)),Vector((x+.015,eyefront+.070,head_top-.018)),Vector((.025+t*.043,eyefront+.018,eyez+.078)),Vector((.064+t*.022,eyefront+.028,eyez+.029+t*.012))]
    b.tube(pts,[.010,.013,.010,.001],'hair','Hair',{'head':1},8)
''' + s[end:]
s=s.replace("b.ribbon(p,[.17,.18,.15],'ivory','Cloth'","b.ribbon(p,[.17,.18,.15],'navy','Cloth'")
s=s.replace("[.048,.048],'ivory'","[.053,.053],'ivory'")
p.write_text(s,encoding='utf8')
