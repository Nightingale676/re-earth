"""Keep the selected outlet and in-world board readable during the flood experiment."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;ROOT='/Game/REEarth/Valley'
controller=E.load_asset(ROOT+'/Blueprints/BP_FloodController');hud=E.load_asset(ROOT+'/Blueprints/BP_ValleyHUD')
if E.get_metadata_tag(hud,'REEarth.FloodFlowHeader')!='1':
 g=B.find_event_graph(hud);ed=u.BlueprintGraphEditor.get_graph_editor(g);nodes=ed.list_all_nodes();actor=next(n for n in nodes if B.get_node_reference(n)=='GameplayStatics.GetActorOfClass');title=next(n for n in nodes if B.get_node_reference(n)=='self.DrawText' and float(P.get_pin_value(b.pin(n,'ScreenY')))==550)
 outlet=ed.add_get_member_variable_node('Outlet',controller.generated_class().get_path_name());b.connect(actor,'ReturnValue',outlet,'self')
 def n(ref):return b.node(g,ref,0,7300)
 route=n('KismetStringLibrary.Concat_StrStr');b.value(route,'A','CLOSED')
 for mode,label in [(1,'STREET'),(2,'WETLAND'),(3,'STEPWELL PUMP')]:
  eq=n('KismetMathLibrary.EqualEqual_IntInt');b.connect(outlet,'Outlet',eq,'A');b.value(eq,'B',mode);choose=n('KismetMathLibrary.SelectString');b.value(choose,'A',label);b.connect(route,'ReturnValue',choose,'B');b.connect(eq,'ReturnValue',choose,'bPickA');route=choose
 done=ed.add_get_member_variable_node('IsComplete',controller.generated_class().get_path_name());b.connect(actor,'ReturnValue',done,'self');prefix=n('KismetMathLibrary.SelectString');b.value(prefix,'A','MONSOON RESTORED | OUTLET: ');b.value(prefix,'B','MONSOON | OUTLET: ');b.connect(done,'IsComplete',prefix,'bPickA')
 text=n('KismetStringLibrary.Concat_StrStr');b.connect(prefix,'ReturnValue',text,'A');b.connect(route,'ReturnValue',text,'B');b.connect(text,'ReturnValue',title,'Text')
 assert B.compile_blueprint(hud);E.set_metadata_tag(hud,'REEarth.FloodFlowHeader','1');E.save_loaded_asset(hud,False)
if E.get_metadata_tag(controller,'REEarth.FloodBoardWrapped')!='1':
 g=B.find_event_graph(controller);ed=u.BlueprintGraphEditor.get_graph_editor(g);nodes=ed.list_all_nodes();board=next(n for n in nodes if B.get_node_reference(n)=='TextRenderComponent.K2_SetText')
 def n(ref):return b.node(g,ref,0,9500)
 message=n('self.Message');status=n('self.HUDStatus');a=n('KismetStringLibrary.GetSubstring');b.connect(message,'Message',a,'SourceString');b.value(a,'StartIndex',0);b.value(a,'Length',96)
 z=n('KismetStringLibrary.GetSubstring');b.connect(message,'Message',z,'SourceString');b.value(z,'StartIndex',96);b.value(z,'Length',96)
 first=n('KismetStringLibrary.Concat_StrStr');b.connect(status,'HUDStatus',first,'A');b.value(first,'B','\n');second=n('KismetStringLibrary.Concat_StrStr');b.connect(first,'ReturnValue',second,'A');b.connect(a,'ReturnValue',second,'B');third=n('KismetStringLibrary.Concat_StrStr');b.connect(second,'ReturnValue',third,'A');b.value(third,'B','\n');fourth=n('KismetStringLibrary.Concat_StrStr');b.connect(third,'ReturnValue',fourth,'A');b.connect(z,'ReturnValue',fourth,'B')
 text=n('KismetTextLibrary.Conv_StringToText');b.connect(fourth,'ReturnValue',text,'InString');b.connect(text,'ReturnValue',board,'Value')
 for h in u.get_engine_subsystem(u.SubobjectDataSubsystem).k2_gather_subobject_data_for_blueprint(controller):
  c=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
  if isinstance(c,u.TextRenderComponent):c.set_world_size(18)
 assert B.compile_blueprint(controller);assert u.get_default_object(controller.generated_class()).get_editor_property('CourtyardLitres')==120000
 E.set_metadata_tag(controller,'REEarth.FloodBoardWrapped','1');E.save_loaded_asset(controller,False)
u.log('RE_FLOOD_FEEDBACK SUCCESS')
