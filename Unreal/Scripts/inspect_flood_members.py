import unreal as u,os,json,sys
sys.path.insert(0,os.path.dirname(__file__))
B=u.BlueprintEditorLibrary
r={k:str(getattr(B,k).__doc__) for k in ['create_node_from_reference','find_node_references','find_node_references_from_pins','find_nodes_in_comment'] if hasattr(B,k)}
r['graph_methods']=str(dir(u.BlueprintGraphEditor))
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/flood-member-api.json'),'w') as f:json.dump(r,f,indent=2)
import validate_flood_simulation
