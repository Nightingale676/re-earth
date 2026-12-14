import unreal as u,json,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;bp=u.load_asset('/Game/REEarth/Valley/Blueprints/BP_ValleyHUD');g=B.find_event_graph(bp);out=[]
for n in u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes():
 ref=B.get_node_reference(n)
 if any(str(P.get_pin_name(p))=='B' for p in B.list_all_pins(n)):
  out.append({'node':n.get_name(),'ref':ref,'pins':{str(P.get_pin_name(p)):P.get_pin_value(p) for p in B.list_all_pins(n)}})
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/minimap-math.json'),'w') as f:json.dump(out,f,indent=2)

