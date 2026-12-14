"""Canvas minimap with live player heading, repaired-state markers and nearest-problem guidance."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from build_valley import ground
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley'
hud=E.load_asset(ROOT+'/Blueprints/BP_ValleyHUD');g=B.find_event_graph(hud);editor=u.BlueprintGraphEditor.get_graph_editor(g);nodes=editor.list_all_nodes()
if E.get_metadata_tag(hud,'REEarth.Minimap')=='1':u.log('RE_MINIMAP ALREADY_BUILT');raise SystemExit
last=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and float(P.get_pin_value(b.pin(n,'ScreenY')))==155)
event=next(n for n in nodes if any(str(P.get_pin_name(p))=='SizeX' for p in B.list_all_pins(n)))
site=E.load_asset(ROOT+'/Blueprints/BP_RestorationSite');tex=E.load_asset(ROOT+'/Textures/T_ValleyMap');assert site and tex
idx=0
def n(ref):
 global idx
 idx+=1;return b.node(g,ref,(idx%8)*270,1600+(idx//8)*230)
def op(ref,a,ap=None,lit=None):
 o=n('KismetMathLibrary.'+ref);b.connect(a,ap or 'ReturnValue',o,'A')
 if lit is not None:b.value(o,'B',lit)
 return o
def add(a,ap,v):return op('Add_DoubleDouble',a,ap,v)
def mul(a,ap,v):return op('Multiply_DoubleDouble',a,ap,v)
def linkcoord(draw,pin,node,out='ReturnValue'):b.connect(node,out,draw,pin)
def text(prev,words,y,scale=.85,color='(R=0.95,G=0.94,B=0.8,A=1)'):
 d=n('self.DrawText');b.connect(prev,'then',d,'execute');b.value(d,'Text',words);linkcoord(d,'ScreenX',mx);b.value(d,'ScreenY',y);b.value(d,'Scale',scale);b.value(d,'TextColor',color);return d
screen_double=n('KismetMathLibrary.Conv_IntToDouble');b.connect(event,'SizeX',screen_double,'InInt')
mx=op('Subtract_DoubleDouble',screen_double,'ReturnValue',260)
allsite=n('GameplayStatics.GetAllActorsOfClass');b.value(allsite,'ActorClass',site.generated_class().get_path_name());b.connect(last,'then',allsite,'execute')
length=n('KismetArrayLibrary.Array_Length');b.connect(allsite,'OutActors',length,'TargetArray')
has=op('Greater_IntInt',length,'ReturnValue',0)
frame=n('self.DrawRect');b.connect(allsite,'then',frame,'execute');linkcoord(frame,'ScreenX',add(mx,'ReturnValue',-8));b.value(frame,'ScreenY',20);b.value(frame,'ScreenW',246);b.value(frame,'ScreenH',309);b.value(frame,'RectColor','(R=0.015,G=0.045,B=0.04,A=0.94)')
title=text(frame,'VALLEY MAP              N',28,1)
image=n('self.DrawTextureSimple');b.connect(title,'then',image,'execute');b.value(image,'Texture',tex.get_path_name());linkcoord(image,'ScreenX',mx);b.value(image,'ScreenY',50);b.value(image,'Scale',.9)
pawn=n('GameplayStatics.GetPlayerPawn');loc=n('Actor.K2_GetActorLocation');b.connect(pawn,'ReturnValue',loc,'self');split=n('KismetMathLibrary.BreakVector');b.connect(loc,'ReturnValue',split,'InVec')
def project(split):
 # +X is north/up; +Y is east/right. A 200 m square maps to a 230.4 px tile.
 ucoord=mul(add(split,'Y',10000),'ReturnValue',230.4/20000)
 vcoord=op('Multiply_DoubleDouble',split,'X',-230.4/20000);vcoord=add(vcoord,'ReturnValue',165.2)
 xpos=n('KismetMathLibrary.Add_DoubleDouble');b.connect(mx,'ReturnValue',xpos,'A');b.connect(ucoord,'ReturnValue',xpos,'B');return xpos,vcoord
px,py=project(split)
near=n('GameplayStatics.FindNearestActor');b.connect(loc,'ReturnValue',near,'Origin');b.connect(allsite,'OutActors',near,'ActorsToCheck')
branch=n('|IfThenElse');b.connect(image,'then',branch,'execute');b.connect(has,'ReturnValue',branch,'Condition')
nearpos=n('Actor.K2_GetActorLocation');b.connect(near,'ReturnValue',nearpos,'self');ns=n('KismetMathLibrary.BreakVector');b.connect(nearpos,'ReturnValue',ns,'InVec');gx,gy=project(ns)
route=n('self.DrawLine');b.connect(branch,'then',route,'execute')
for pin,o in [('StartScreenX',px),('StartScreenY',py),('EndScreenX',gx),('EndScreenY',gy)]:linkcoord(route,pin,o)
b.value(route,'LineColor','(R=1,G=0.78,B=0.18,A=1)');b.value(route,'LineThickness',2)
metres=mul(near,'Distance',.01);integer=n('KismetMathLibrary.FTrunc');b.connect(metres,'ReturnValue',integer,'A');string=n('KismetStringLibrary.Conv_IntToString');b.connect(integer,'ReturnValue',string,'InInt')
concat=n('KismetStringLibrary.Concat_StrStr');b.value(concat,'A','Nearest repair: ');b.connect(string,'ReturnValue',concat,'B');suffix=n('KismetStringLibrary.Concat_StrStr');b.connect(concat,'ReturnValue',suffix,'A');b.value(suffix,'B',' m')
distance=text(route,'',307,.9,'(R=1,G=0.8,B=0.25,A=1)');b.connect(suffix,'ReturnValue',distance,'Text')
complete=n('self.DrawText');b.connect(branch,'else',complete,'execute');b.value(complete,'Text','VALLEY RESTORED');linkcoord(complete,'ScreenX',mx);b.value(complete,'ScreenY',307);b.value(complete,'Scale',1);b.value(complete,'TextColor','(R=0.4,G=1,B=0.65,A=1)')
player=n('self.DrawRect');b.connect(distance,'then',player,'execute');b.connect(complete,'then',player,'execute');linkcoord(player,'ScreenX',add(px,'ReturnValue',-4));linkcoord(player,'ScreenY',add(py,'ReturnValue',-4));b.value(player,'ScreenW',8);b.value(player,'ScreenH',8);b.value(player,'RectColor','(R=0.7,G=1,B=1,A=1)')
forward=n('Actor.GetActorForwardVector');b.connect(pawn,'ReturnValue',forward,'self');fs=n('KismetMathLibrary.BreakVector');b.connect(forward,'ReturnValue',fs,'InVec');dx=mul(fs,'Y',14);dy=mul(fs,'X',-14)
ex=n('KismetMathLibrary.Add_DoubleDouble');b.connect(px,'ReturnValue',ex,'A');b.connect(dx,'ReturnValue',ex,'B');ey=n('KismetMathLibrary.Add_DoubleDouble');b.connect(py,'ReturnValue',ey,'A');b.connect(dy,'ReturnValue',ey,'B')
heading=n('self.DrawLine');b.connect(player,'then',heading,'execute')
for pin,o in [('StartScreenX',px),('StartScreenY',py),('EndScreenX',ex),('EndScreenY',ey)]:linkcoord(heading,pin,o)
b.value(heading,'LineColor','(R=0.7,G=1,B=1,A=1)');b.value(heading,'LineThickness',3)
prev=heading
for label,x,y in [('WATER',-7700,6000),('POWER',-5700,-3500),('HABITAT',2400,3300)]:
 known=n('KismetMathLibrary.MakeVector');b.value(known,'X',x);b.value(known,'Y',y);b.value(known,'Z',ground(x,y)+8)
 nearest=n('GameplayStatics.FindNearestActor');b.connect(known,'ReturnValue',nearest,'Origin');b.connect(allsite,'OutActors',nearest,'ActorsToCheck')
 close=op('Less_DoubleDouble',nearest,'Distance',100);active=n('KismetMathLibrary.BooleanAND');b.connect(has,'ReturnValue',active,'A');b.connect(close,'ReturnValue',active,'B')
 color=n('KismetMathLibrary.SelectColor');b.value(color,'A','(R=1,G=0.28,B=0.1,A=1)');b.value(color,'B','(R=0.25,G=0.9,B=0.45,A=1)');b.connect(active,'ReturnValue',color,'bPickA')
 sx=add(mx,'ReturnValue',(y+10000)*230.4/20000);sy=50+(10000-x)*230.4/20000
 dot=n('self.DrawRect');b.connect(prev,'then',dot,'execute');linkcoord(dot,'ScreenX',add(sx,'ReturnValue',-4));b.value(dot,'ScreenY',sy-4);b.value(dot,'ScreenW',8);b.value(dot,'ScreenH',8);b.connect(color,'ReturnValue',dot,'RectColor')
 labelnode=n('self.DrawText');b.connect(dot,'then',labelnode,'execute');b.value(labelnode,'Text',label);linkcoord(labelnode,'ScreenX',add(sx,'ReturnValue',-28));b.value(labelnode,'ScreenY',sy-17);b.value(labelnode,'Scale',.72);b.value(labelnode,'TextColor','(R=1,G=1,B=0.88,A=1)');prev=labelnode
text(prev,'RED repair | GREEN restored',286,.8)
assert B.compile_blueprint(hud),'Minimap HUD compilation failed'
E.set_metadata_tag(hud,'REEarth.Minimap','1');E.save_loaded_asset(hud,False)
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/minimap-build.json'),'w') as f:json.dump({'result':'PASS','nodes_added':idx,'map_metres':200,'north':'+X','east':'+Y','features':['live player position and heading','nearest unresolved site line and metres','red/green repair-state markers','completion message']},f,indent=2)
u.log('RE_MINIMAP_BUILD SUCCESS nodes='+str(idx))


