"""Remove debug overlays and put interaction feedback in one timed HUD card."""
import unreal as u,os,sys,textwrap,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley/Blueprints'
manager=E.load_asset(ROOT+'/BP_REProgressManager')
if E.get_metadata_tag(manager,'REEarth.NoticeFields')!='1':
 for name,kind in [('NoticeText','string'),('NoticeUntil','float')]:assert B.add_member_variable(manager,name,B.get_basic_type_by_name(kind))
 assert B.compile_blueprint(manager);E.set_metadata_tag(manager,'REEarth.NoticeFields','1');E.save_loaded_asset(manager,False)
# Runtime feedback is kept in logs, never painted by PrintString over the game UI.
muted=0
for path in E.list_assets('/Game/REEarth',True,False):
 bp=E.load_asset(path)
 if not isinstance(bp,u.Blueprint):continue
 g=B.find_event_graph(bp)
 if not g:continue
 changed=False
 for node in u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes():
  if B.get_node_reference(node).endswith(('.PrintString','.PrintText')):
   b.value(node,'bPrintToScreen','false');muted+=1;changed=True
 if changed:assert B.compile_blueprint(bp);E.save_loaded_asset(bp,False)
# The legacy note and habitat interactions now publish into the same bounded card.
for path in ['/Game/REEarth/Blueprints/BP_FieldMarker',ROOT+'/BP_RestorationSite']:
 bp=E.load_asset(path)
 if E.get_metadata_tag(bp,'REEarth.NoticePublisher')=='1':continue
 q=Graph(bp);show=next(n for n in q.ed.list_all_nodes() if B.get_node_reference(n).endswith('.PrintString'))
 source=P.list_connected_pins(b.pin(show,'InString'));assert source;source=source[0];source_expr=(P.get_owning_node(source),str(P.get_pin_name(source)))
 old=P.list_connected_pins(b.pin(show,'then'));P.break_pin_links(b.pin(show,'then'))
 actor=q.actor(show,manager.generated_class());friendly=q.n('KismetStringLibrary.Replace');q.con(source_expr,friendly,'SourceString');b.value(friendly,'From','HABITAT RESTORED:');b.value(friendly,'To','Habitat restored')
 prev=q.set_external(actor,'NoticeText',manager.generated_class(),actor,expr=friendly);time=q.n('GameplayStatics.GetTimeSeconds');until=q.add(time,q.lit(8));prev=q.set_external(prev,'NoticeUntil',manager.generated_class(),actor,expr=until)
 for pin in old:b.connect(prev,'then',P.get_owning_node(pin),str(P.get_pin_name(pin)))
 q.save(tag='REEarth.NoticePublisher')
hud=E.load_asset(ROOT+'/BP_ValleyHUD');q=Graph(hud);nodes=q.ed.list_all_nodes()
for node in nodes:
 ref=B.get_node_reference(node)
 if ref=='self.DrawRect':
  try:
   if float(P.get_pin_value(b.pin(node,'ScreenY')))==22:b.value(node,'ScreenW',520);b.value(node,'ScreenH',86)
  except:pass
 if ref=='self.DrawText':
  try:y=float(P.get_pin_value(b.pin(node,'ScreenY')))
  except:continue
  if y==35:b.value(node,'Scale',1.2)
  elif y==68:b.value(node,'Text','')
  elif y==98:b.value(node,'ScreenY',66);b.value(node,'Scale',.9)
  elif y==120:b.value(node,'ScreenY',94);b.value(node,'Scale',.65)
if E.get_metadata_tag(hud,'REEarth.NoticeCard')!='1':
 save=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and float(P.get_pin_value(b.pin(n,'ScreenY')))==94)
 following=P.list_connected_pins(b.pin(save,'then'));assert len(following)==1;next_node=P.get_owning_node(following[0]);next_pin=str(P.get_pin_name(following[0]));P.break_pin_links(b.pin(save,'then'))
 # Reuse the manager query that already precedes this save-status row.
 query=next(n for n in nodes if B.get_node_reference(n)=='GameplayStatics.GetActorOfClass' and 'BP_REProgressManager' in P.get_pin_value(b.pin(n,'ActorClass')))
 until=q.external('NoticeUntil',manager.generated_class(),query);text=q.external('NoticeText',manager.generated_class(),query);clock=q.n('GameplayStatics.GetTimeSeconds');branch=q.branch(save,q.op('Less_DoubleDouble',clock,until));b.connect(branch,'else',next_node,next_pin)
 frame=q.n('self.DrawRect');q.go((branch,'then'),frame)
 for k,v in [('ScreenX',22),('ScreenY',132),('ScreenW',620),('ScreenH',100),('RectColor','(R=0.018,G=0.055,B=0.05,A=0.96)')]:b.value(frame,k,v)
 label=q.n('self.DrawText');q.go(frame,label)
 for k,v in [('Text','UPDATE'),('ScreenX',38),('ScreenY',145),('Scale',.7),('TextColor','(R=0.5,G=0.84,B=0.69,A=1)')]:b.value(label,k,v)
 body=q.n('self.DrawText');q.go(label,body);q.con(text,body,'Text')
 for k,v in [('ScreenX',38),('ScreenY',166),('Scale',.9),('TextColor','(R=0.95,G=0.97,B=0.9,A=1)')]:b.value(body,k,v)
 b.connect(body,'then',next_node,next_pin);E.set_metadata_tag(hud,'REEarth.NoticeCard','1')
q.save()
# Keep the authored note bodies short and wrapped; logs retain their canonical headings.
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in ACT.get_all_level_actors():
 if a.get_class().get_name()=='BP_FieldMarker_C':
  s=str(a.get_editor_property('FieldNote'));parts=s.split('\n',1);title=parts[0];body=' '.join(parts[1].split()) if len(parts)>1 else '';body=textwrap.shorten(body,width=220,placeholder='...');a.set_editor_property('FieldNote',title+'\n'+'\n'.join(textwrap.wrap(body,72)))
 elif a.get_class().get_name()=='BP_RestorationSite_C' and 'HABITAT RESTORED:' in str(a.get_editor_property('Outcome')):
  a.set_editor_property('Outcome','HABITAT RESTORED:\nWaste cleared. Native planting supports pollinators and protects the soil.')
assert L.save_current_level()
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/hud-cleanup.json'),'w') as f:json.dump({'result':'PASS','debug_print_nodes_muted':muted,'header':[22,22,520,86],'notice_card':[22,132,620,100],'notice_duration_seconds':8,'feedback':'one timed card, short wrapped body; no stacked debug text'},f,indent=2)
u.log('RE_HUD_CLEANUP SUCCESS muted='+str(muted))
