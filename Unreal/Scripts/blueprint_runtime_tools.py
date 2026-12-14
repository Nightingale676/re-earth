"""Small shared authoring helpers. Generated gameplay remains ordinary runtime Blueprint."""
import unreal as u
import blueprints as b
B=u.BlueprintEditorLibrary;E=u.EditorAssetLibrary;ROOT='/Game/REEarth/Valley/Blueprints'
def blueprint(name,parent,defaults):
 bp=E.load_asset(ROOT+'/'+name)
 if bp:return bp
 f=u.BlueprintFactory();f.set_editor_property('parent_class',parent);bp=u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT,u.Blueprint,f)
 for key,value in defaults.items():
  kind='bool' if isinstance(value,bool) else 'int' if isinstance(value,int) else 'float' if isinstance(value,float) else 'string'
  assert B.add_member_variable(bp,key,B.get_basic_type_by_name(kind)),key
 assert B.compile_blueprint(bp)
 for key,value in defaults.items():u.get_default_object(bp.generated_class()).set_editor_property(key,value)
 return bp
class Graph:
 def __init__(self,bp):self.bp=bp;self.g=B.find_event_graph(bp);self.ed=u.BlueprintGraphEditor.get_graph_editor(self.g);self.i=0
 def n(self,ref):
  self.i+=1;return b.node(self.g,ref,self.i%10*260,self.i//10*220)
 def entry(self,name):return b.entry(self.g,'Custom|'+name)
 def event(self,ref):return b.entry(self.g,ref)
 def var(self,name):return (self.n('self.'+name),name)
 def con(self,expr,node,pin):
  if isinstance(expr,tuple):b.connect(expr[0],expr[1],node,pin)
  else:b.connect(expr,'ReturnValue',node,pin)
 def go(self,prev,node):
  if isinstance(prev,tuple):b.connect(prev[0],prev[1],node,'execute')
  else:b.connect(prev,'then',node,'execute')
  return node
 def lit(self,value):
  n=self.n('KismetMathLibrary.SelectFloat');b.value(n,'A',float(value));b.value(n,'bPickA','true');return n
 def op(self,ref,a,bb):
  n=self.n('KismetMathLibrary.'+ref);self.con(a,n,'A');self.con(bb,n,'B');return n
 def add(self,a,bb):return self.op('Add_DoubleDouble',a,bb)
 def sub(self,a,bb):return self.op('Subtract_DoubleDouble',a,bb)
 def mul(self,a,bb):return self.op('Multiply_DoubleDouble',a,bb)
 def eq(self,a,value):
  n=self.n('KismetMathLibrary.EqualEqual_IntInt');self.con(a,n,'A');b.value(n,'B',value);return n
 def both(self,a,bb):return self.op('BooleanAND',a,bb)
 def either(self,a,bb):return self.op('BooleanOR',a,bb)
 def neg(self,a):
  n=self.n('KismetMathLibrary.Not_PreBool');self.con(a,n,'A');return n
 def select(self,c,a,bb):
  n=self.n('KismetMathLibrary.SelectFloat');self.con(c,n,'bPickA');self.con(a,n,'A');self.con(bb,n,'B');return n
 def ss(self,c,a,bb):
  n=self.n('KismetMathLibrary.SelectString');self.con(c,n,'bPickA')
  for key,x in [('A',a),('B',bb)]:
   if isinstance(x,str):b.value(n,key,x)
   else:self.con(x,n,key)
  return n
 def conststr(self,s):
  n=self.n('KismetStringLibrary.Concat_StrStr');b.value(n,'A',s);return n
 def cat(self,a,bb):
  n=self.n('KismetStringLibrary.Concat_StrStr');self.con(self.conststr(a) if isinstance(a,str) else a,n,'A');self.con(self.conststr(bb) if isinstance(bb,str) else bb,n,'B');return n
 def integer(self,a):
  n=self.n('KismetMathLibrary.FTrunc');self.con(a,n,'A');s=self.n('KismetStringLibrary.Conv_IntToString');self.con(n,s,'InInt');return s
 def set(self,prev,name,expr=None,value=None):
  n=self.n('set self.'+name);self.go(prev,n)
  if expr is not None:self.con(expr,n,name)
  else:b.value(n,name,str(value).lower() if isinstance(value,bool) else value)
  return n
 def branch(self,prev,c):
  n=self.n('|IfThenElse');self.go(prev,n);self.con(c,n,'Condition');return n
 def arm(self,q,which):return self.set((q,which),'Message',expr=self.var('Message'))
 def say(self,prev,text,prefix='GRID'): 
  prev=self.set(prev,'Message',value=text);n=self.n('KismetSystemLibrary.PrintString');self.go(prev,n);b.value(n,'InString',prefix+': '+text);b.value(n,'bPrintToScreen','false');return n
 def call(self,prev,name,target=None,scope='self'):
  n=self.n(scope+'.'+name);self.go(prev,n)
  if target is not None:self.con(target,n,'self')
  return n
 def external(self,name,cls,target):
  n=self.ed.add_get_member_variable_node(name,cls.get_path_name());assert n;self.con(target,n,'self');return n,name
 def set_external(self,prev,name,cls,target,expr=None,value=None):
  n=self.ed.add_set_member_variable_node(name,cls.get_path_name());assert n;self.go(prev,n);self.con(target,n,'self')
  if expr is not None:self.con(expr,n,name)
  else:b.value(n,name,str(value).lower() if isinstance(value,bool) else value)
  return n
 def actor(self,prev,cls):
  n=self.n('GameplayStatics.GetActorOfClass');b.value(n,'ActorClass',cls.get_path_name());self.go(prev,n);return n
 def visible(self,prev,component,condition):
  n=self.n('SceneComponent.SetVisibility');self.go(prev,n);self.con(self.var(component),n,'self');self.con(condition,n,'bNewVisibility');return n
 def destroy_tag(self,prev,tag):
  n=self.n('GameplayStatics.GetAllActorsWithTag');b.value(n,'Tag',tag);self.go(prev,n);length=self.n('KismetArrayLibrary.Array_Length');self.con((n,'OutActors'),length,'TargetArray');test=self.n('KismetMathLibrary.Greater_IntInt');self.con(length,test,'A');b.value(test,'B',0);check=self.branch(n,test)
  item=self.n('KismetArrayLibrary.Array_Get');self.con((n,'OutActors'),item,'TargetArray');b.value(item,'Index',0);kill=self.n('Actor.K2_DestroyActor');self.con((item,'Item'),kill,'self');self.go((check,'then'),kill);return kill
 def save(self,defaults=None,tag=None):
  assert B.compile_blueprint(self.bp),self.bp.get_name()
  if defaults:
   for k,v in defaults.items():u.get_default_object(self.bp.generated_class()).set_editor_property(k,v)
  if tag:E.set_metadata_tag(self.bp,tag,'1')
  E.save_loaded_asset(self.bp,False)
