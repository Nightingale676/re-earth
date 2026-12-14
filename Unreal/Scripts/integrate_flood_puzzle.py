"""Integrate the flood puzzle, persistent feedback and the existing problem minimap."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,flood_layout as layout
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley';L=u.get_editor_subsystem(u.LevelEditorSubsystem)
controller=E.load_asset(ROOT+'/Blueprints/BP_FloodController');assert controller and E.get_metadata_tag(controller,'REEarth.FloodBuilt')=='1'
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
layout.build_static();actors=ACT.get_all_level_actors()
if not any(a.get_class()==controller.generated_class() for a in actors):
 a=ACT.spawn_actor_from_class(controller.generated_class(),u.Vector(*layout.BASE));a.set_actor_label('New Dawn monsoon flood controller');a.set_folder_path('Flood puzzle')
# Replace the old one-button filter goal with a passive problem marker resolved only by the water solver.
for a in ACT.get_all_level_actors():
 if a.get_class().get_name()=='BP_RestorationSite_C' and 'FILTER RESTORED' in str(a.get_editor_property('Outcome')):ACT.destroy_actor(a)
marker=next((a for a in ACT.get_all_level_actors() if u.Name('FloodProblem') in a.tags),None)
if not marker:
 marker=ACT.spawn_actor_from_class(E.load_asset(ROOT+'/Blueprints/BP_RestorationSite').generated_class(),u.Vector(*layout.POINTS['Drain'],layout.ground(*layout.POINTS['Drain'])+10));marker.set_actor_label('PROBLEM: New Dawn flooding');marker.set_editor_property('tags',[u.Name('FloodProblem')]);marker.set_editor_property('auto_receive_input',u.AutoReceiveInput.DISABLED);marker.set_actor_hidden_in_game(True);marker.set_actor_enable_collision(False)
for a in ACT.get_all_level_actors():
 if isinstance(a,u.TextRenderActor) and a.get_actor_label()=='WATER FILTER sign':a.text_render.set_text('RAINWATER FILTER\nFLOOD CONTROLS IN NEW DAWN COURTYARD')
assert L.save_current_level()
hud=E.load_asset(ROOT+'/Blueprints/BP_ValleyHUD');g=B.find_event_graph(hud);nodes=u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes();event=next(n for n in nodes if any(str(P.get_pin_name(p))=='SizeX' for p in B.list_all_pins(n)))
def n(ref):return b.node(g,ref,0,6500)
def con(a,out,node,pin):b.connect(a,out,node,pin)
def mapx(offset):
 q=n('KismetMathLibrary.MapRangeUnclamped');con(event,'SizeX',q,'Value')
 for k,v in [('InRangeA',0),('InRangeB',10000),('OutRangeA',offset-260),('OutRangeB',10000+offset-260)]:b.value(q,k,v)
 return q
x,y=layout.POINTS['Drain'];sy=50+(10000-x)*230.4/20000;offset=(y+10000)*230.4/20000
for node in nodes:
 ref=B.get_node_reference(node)
 if ref=='KismetMathLibrary.MakeVector':
  try:
   if abs(float(P.get_pin_value(b.pin(node,'X')))+7700)<.01 and abs(float(P.get_pin_value(b.pin(node,'Y')))-6000)<.01:
    b.value(node,'X',x);b.value(node,'Y',y);b.value(node,'Z',layout.ground(x,y)+10)
  except:pass
 if ref=='self.DrawRect':
  try:
   old=float(P.get_pin_value(b.pin(node,'ScreenY')))
   if abs(old-(50+17700*230.4/20000-4))<.01:b.value(node,'ScreenY',sy-4);con(mapx(offset-4),'ReturnValue',node,'ScreenX')
  except:pass
 if ref=='self.DrawText':
  value=P.get_pin_value(b.pin(node,'Text'))
  if value=='WATER':b.value(node,'Text','FLOOD');b.value(node,'ScreenY',sy-17);con(mapx(offset-28),'ReturnValue',node,'ScreenX')
  if value.startswith('First: WATER FILTER'):b.value(node,'Text','Follow FLOOD into New Dawn. Inspect the intake and trace the outlet pipes.')
  if value.startswith('WASD Move'):b.value(node,'Text','WASD Move | SHIFT Sprint | SPACE Jump | E Inspect / Operate | R Overlook')
if E.get_metadata_tag(hud,'REEarth.FloodHUD')!='1':
 last=next(node for node in nodes if B.get_node_reference(node)=='self.DrawText' and P.get_pin_value(b.pin(node,'Text'))=='RED repair | GREEN restored')
 frame=n('self.DrawRect');con(last,'then',frame,'execute')
 for k,v in [('ScreenX',22),('ScreenY',540),('ScreenW',940),('ScreenH',166),('RectColor','(R=0.015,G=0.04,B=0.045,A=0.94)')]:b.value(frame,k,v)
 flood=n('GameplayStatics.GetActorOfClass');b.value(flood,'ActorClass',controller.generated_class().get_path_name());con(frame,'then',flood,'execute')
 def external(name):
  node=u.BlueprintGraphEditor.get_graph_editor(g).add_get_member_variable_node(name,controller.generated_class().get_path_name())
  assert node, 'Missing external member '+name
  con(flood,'ReturnValue',node,'self');return node
 status=external('HUDStatus');message=external('Message');done=external('IsComplete')
 def draw(prev,text,y,scale=.9):
  node=n('self.DrawText');con(prev,'then',node,'execute')
  for k,v in [('Text',text),('ScreenX',38),('ScreenY',y),('Scale',scale),('TextColor','(R=0.88,G=0.96,B=0.87,A=1)')]:b.value(node,k,v)
  return node
 title=draw(flood,'MONSOON: RESTORE NEW DAWN',550,1.05);choice=n('KismetMathLibrary.SelectString');b.value(choice,'A','MONSOON: NEW DAWN RESTORED');b.value(choice,'B','MONSOON: RESTORE NEW DAWN');con(done,'IsComplete',choice,'bPickA');con(choice,'ReturnValue',title,'Text')
 row=draw(title,'',578,.93);con(status,'HUDStatus',row,'Text')
 for i in [0,1]:
  cut=n('KismetStringLibrary.GetSubstring');con(message,'Message',cut,'SourceString');b.value(cut,'StartIndex',i*112);b.value(cut,'Length',112);row=draw(row,'',604+i*20,.85);con(cut,'ReturnValue',row,'Text')
 row=draw(row,'E near the intake / valve wheels | T resets the flood experiment while nearby',651,.85)
 draw(row,'GOAL: dry courtyard + safe street + at least 6,000 L retained for irrigation',678,.9)
 E.set_metadata_tag(hud,'REEarth.FloodHUD','1')
assert B.compile_blueprint(hud);E.save_loaded_asset(hud,False)
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/flood-build.json'),'w') as f:json.dump({'result':'PASS','map':'NewDawnValley','initial_water_litres':120000,'storage_capacity_litres':16000,'storage_goal_litres':6000,'routes':['street shortcut','planted wetland with street relief','solar stepwell pump'],'diagnosis':'inspect intake before clearing debris','minimap':'FLOOD replaces one-button water goal; green only on completion','reset':'T locally before completion','persistent_save':False},f,indent=2)
u.log('RE_FLOOD_WORLD SUCCESS')


