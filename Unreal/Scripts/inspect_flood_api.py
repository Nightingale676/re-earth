import unreal as u,os,json,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
B=u.BlueprintEditorLibrary;A=u.AssetToolsHelpers.get_asset_tools();f=u.BlueprintFactory();f.set_editor_property('parent_class',u.Actor);bp=A.create_asset('BP_FloodAPIProbe','/Game/REEarth/Valley/Blueprints',u.Blueprint,f);g=B.find_event_graph(bp)
out={'functions':[k for k in dir(B) if any(x in k for x in ['event','function','node'])],'entry_doc':str(B.create_entry_point.__doc__),'call_method':str(getattr(u.Object,'call_method',None))}
for ref in ['CustomEvent|InspectDrain','CustomEvent|InteractDrain','Event|InspectDrain']:
 try:n=B.create_entry_point(g,ref,u.Vector2D(0,0));out[ref]=str(n)
 except Exception as e:out[ref]=str(e)
for ref in ['KismetMathLibrary.Vector_Distance','SceneComponent.K2_GetComponentLocation','SceneComponent.K2_SetRelativeLocation','SceneComponent.SetVisibility','TextRenderComponent.K2_SetText','KismetSystemLibrary.MakeLiteralFloat','KismetMathLibrary.SelectFloat','KismetArrayLibrary.Array_Get','GameplayStatics.GetAllActorsWithTag']:
 try:n=b.node(g,ref);out[ref]=[str(u.BlueprintGraphPinLibrary.get_pin_name(p)) for p in B.list_all_pins(n)]
 except Exception as e:out[ref]=str(e)
for name in ['float','bool','int','string']:
 try:out['type_'+name]=str(B.get_basic_type_by_name(name))
 except Exception as e:out['type_'+name]=str(e)
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/flood-api.json'),'w') as f:json.dump(out,f,indent=2)
u.log('RE_FLOOD_API READY')
