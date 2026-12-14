"""Compare live Blueprint inference with the trained export; preserve player save."""
import unreal as u,os,sys,json,random,hashlib
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from blueprint_runtime_tools import Graph,blueprint
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);ROOT='/Game/REEarth/Valley/Blueprints';BASE=os.path.dirname(__file__);rng=random.Random(402)
slot=os.path.abspath(os.path.join(BASE,'../Saved/SaveGames/REEarth_Phase1.sav'))
def digest():return hashlib.sha256(open(slot,'rb').read()).hexdigest() if os.path.exists(slot) else None
before=digest();assert L.load_level('/Game/REEarth/Maps/NewDawnValley');advisor=next(a for a in A.get_all_level_actors() if a.get_class().get_name()=='BP_ECHOAdvisor_C');assert u.get_default_object(advisor.get_class()).get_editor_property('auto_receive_input')==u.AutoReceiveInput.PLAYER0;results=[]
def predict(tree,row):
 while 'feature' in tree:tree=tree['left'] if row[tree['feature']]<=tree['threshold'] else tree['right']
 return tree['prediction']
for kind,parent,event in [('water','BP_FloodController','EvaluateWater'),('grid','BP_MicrogridController','EvaluateGrid')]:
 model=json.load(open(os.path.join(BASE,'../SourceArt/AI/'+kind+'_advisor.json')));parentbp=E.load_asset(ROOT+'/'+parent)
 for a in list(A.get_all_level_actors()):
  if a.get_class().get_name()==parent+'_C':A.destroy_actor(a)
 path='/Game/REEarth/Valley/Validation/BP_AdvisorFixture_'+kind;fixture=E.load_asset(path)
 cases=[]
 for i in range(32):
  if kind=='water':row=[0,rng.randrange(2),rng.randrange(2),rng.randrange(4),rng.uniform(0,16000),rng.uniform(0,120000),rng.uniform(0,20000),rng.randrange(2)]
  else:row=[0,rng.randrange(2),rng.randrange(2),rng.randrange(2),rng.randrange(2),rng.randrange(2),rng.randrange(2),rng.uniform(0,.25),rng.randrange(2),rng.uniform(2,18)]
  cases.append(row)
 if kind=='water':cases += [[0,1,1,3,15800,10000,0,1],[0,0,0,0,0,120000,0,0],[1,1,1,0,6000,0,0,1]]
 else:cases += [[0,1,1,1,1,1,1,.02,1,8],[0,1,1,1,1,0,0,.2,0,8],[1,1,1,1,1,1,0,.2,0,4]]
 if not fixture:
  f=u.BlueprintFactory();f.set_editor_property('parent_class',parentbp.generated_class());fixture=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_AdvisorFixture_'+kind,'/Game/REEarth/Valley/Validation',u.Blueprint,f);q=Graph(fixture)
  for i,row in enumerate(cases):
   prev=q.entry('Case'+str(i))
   for name,value in zip(model['features'],row):
    if name=='WiringCorrect':
     for n,v in [('SelectorA',1 if value else 0),('SelectorB',2 if value else 0),('SelectorC',1 if value else 0)]:prev=q.set(prev,n,value=v)
    else:
     if name in ['FloodDone','DrainInspected','DrainCleared','PumpPowerAvailable','IsComplete','Diagnosed','GridConnected','LoadPump','LoadCold','LoadLamps','Cloudy']:value=bool(value)
     prev=q.set(prev,'IsComplete' if name=='FloodDone' else name,value=value)
  q.save()
 actor=A.spawn_actor_from_class(fixture.generated_class(),u.Vector())
 for i,row in enumerate(cases):
  actor.call_method('Case'+str(i));advisor.call_method(event);actual=advisor.get_editor_property('Prediction');expected=predict(model['tree'],row);assert actual==expected,(kind,i,actual,expected);assert str(advisor.get_editor_property('Advice'))==model['hints'][expected];results.append({'model':kind,'case':i,'prediction':actual,'result':'PASS'})
 # The overflow and cloud-load probes must explicitly warn about their risks.
 actor.call_method('Case32');advisor.call_method(event);assert advisor.get_editor_property('Prediction')==(5 if kind=='water' else 3)
 A.destroy_actor(actor)
assert digest()==before,'Player checkpoint changed during inference tests'
# Discard fixtures, then prepare a native startup hint / screenshot on a separate map.
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');capture=blueprint('BP_AdvisorRuntimeCapture',u.Actor,{})
if E.get_metadata_tag(capture,'REEarth.Built')!='1':
 q=Graph(capture);begin=q.event('self.ReceiveBeginPlay');delay=q.n('KismetSystemLibrary.Delay');q.go(begin,delay);b.value(delay,'Duration',4);ad=q.actor(delay,E.load_asset(ROOT+'/BP_ECHOAdvisor').generated_class());call=q.ed.add_call_function_node(E.load_asset(ROOT+'/BP_ECHOAdvisor').generated_class().get_path_name()+':AskAdvisor');q.go(ad,call);q.con(ad,call,'self');log=q.n('KismetSystemLibrary.PrintString');q.go(call,log);q.con(q.cat('RE_NATIVE_ADVISOR ',q.cat(q.external('AdviceSource',E.load_asset(ROOT+'/BP_ECHOAdvisor').generated_class(),ad),q.cat(' | ',q.external('Advice',E.load_asset(ROOT+'/BP_ECHOAdvisor').generated_class(),ad)))),log,'InString');b.value(log,'bPrintToScreen','false');pause=q.n('KismetSystemLibrary.Delay');q.go(log,pause);b.value(pause,'Duration',3);shot=q.n('KismetSystemLibrary.ExecuteConsoleCommand');q.go(pause,shot);b.value(shot,'Command','HighResShot 1280x720 filename='+os.path.abspath(os.path.join(BASE,'../Validation/art/advisor-preview.png')).replace('\\','/'));q.save(tag='REEarth.Built')
A.spawn_actor_from_class(capture.generated_class(),u.Vector());assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/AdvisorValidation');assert digest()==before
json.dump({'result':'PASS','live_blueprint_cases':len(results),'player_save_unchanged':True,'probes':results},open(os.path.join(BASE,'../Validation/art/advisor-tests.json'),'w'),indent=2);u.log('RE_ADVISOR_TESTS SUCCESS cases='+str(len(results)))

