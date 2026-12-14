import unreal as u,sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary
hud=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_ValleyHUD');g=B.find_event_graph(hud);nodes=u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes();event=next(n for n in nodes if any(str(P.get_pin_name(p))=='SizeX' for p in B.list_all_pins(n)))
def screen_x(offset):
 n=b.node(g,'KismetMathLibrary.MapRangeUnclamped',0,5000)
 b.connect(event,'SizeX',n,'Value')
 for name,val in [('InRangeA',0),('InRangeB',10000),('OutRangeA',offset-260),('OutRangeB',10000+offset-260)]:b.value(n,name,val)
 return n
count=0
for n in nodes:
 ref=B.get_node_reference(n)
 if ref not in ['self.DrawRect','self.DrawText']:continue
 try:y=float(P.get_pin_value(b.pin(n,'ScreenY')))
 except:continue
 for label,x,wy in [('WATER',-7700,6000),('POWER',-5700,-3500),('HABITAT',2400,3300)]:
  sy=50+(10000-x)*230.4/20000
  offset=(wy+10000)*230.4/20000
  if ref=='self.DrawRect' and abs(y-(sy-4))<.01:
   b.connect(screen_x(offset-4),'ReturnValue',n,'ScreenX');count+=1
  elif ref=='self.DrawText' and P.get_pin_value(b.pin(n,'Text'))==label:
   b.connect(screen_x(offset-28),'ReturnValue',n,'ScreenX');count+=1
assert count==6,count
assert B.compile_blueprint(hud);E.save_loaded_asset(hud,False)
u.log('RE_MINIMAP_COORDINATES SUCCESS '+str(count))
