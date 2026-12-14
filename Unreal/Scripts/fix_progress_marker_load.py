"""Let an already-removed habitat marker finish loading without waiting on a destroy call."""
import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;bp=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_REProgressManager')
if E.get_metadata_tag(bp,'REEarth.EmptyMarkerLoad')!='1':
 g=B.find_event_graph(bp);nodes=u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes();kill=next(n for n in nodes if B.get_node_reference(n).endswith('.K2_DestroyActor'));target=P.list_connected_pins(b.pin(kill,'self'))[0];item=P.get_owning_node(target);array=P.list_connected_pins(b.pin(item,'TargetArray'))[0];tag=P.get_owning_node(array);check=P.get_owning_node(P.list_connected_pins(b.pin(tag,'then'))[0]);merge=P.get_owning_node(P.list_connected_pins(b.pin(kill,'then'))[0]);b.connect(check,'else',merge,'execute');assert B.compile_blueprint(bp);E.set_metadata_tag(bp,'REEarth.EmptyMarkerLoad','1');E.save_loaded_asset(bp,False)
u.log('RE_PROGRESS_EMPTY_MARKER SUCCESS')

