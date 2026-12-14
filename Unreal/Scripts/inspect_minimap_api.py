import unreal as u,sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
bp=b.blueprint('BP_MinimapAPICheck',u.HUD);g=u.BlueprintEditorLibrary.find_event_graph(bp);out={}
for ref in ['GameplayStatics.FindNearestActor','Actor.K2_GetActorLocation','KismetMathLibrary.BreakVector','KismetMathLibrary.SelectColor','KismetMathLibrary.FTrunc','self.DrawTextureSimple','self.DrawLine']:
 try:
  n=b.node(g,ref);out[ref]=[str(u.BlueprintGraphPinLibrary.get_pin_name(p)) for p in u.BlueprintEditorLibrary.list_all_pins(n)]
 except Exception as e:out[ref]=str(e)
out['pre_skin_position']=str(getattr(u,'MaterialExpressionPreSkinnedPosition',None))
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/minimap-api.json'),'w') as f:json.dump(out,f,indent=2)
u.log('RE_MINIMAP_API '+json.dumps(out))
