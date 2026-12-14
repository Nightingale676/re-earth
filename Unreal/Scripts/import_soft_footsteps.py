import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=u.BlueprintGraphPinLibrary;root='/Game/REEarth/Valley/Audio';tasks=[]
for name in ['StepGrass','StepStone','StepWater']:
 t=u.AssetImportTask();t.filename=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/Audio/'+name+'.wav'));t.destination_path=root;t.destination_name='S_'+name;t.automated=True;t.replace_existing=True;t.save=True;t.factory=u.SoundFactory();tasks.append(t)
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for name in ['StepGrass','StepStone','StepWater']:
 s=E.load_asset(root+'/S_'+name);assert s;s.set_editor_property('looping',False);E.save_loaded_asset(s,False)
bp=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_REExperience');g=B.find_event_graph(bp);changed=0
for n in u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes():
 if B.get_node_reference(n)=='AudioComponent.SetVolumeMultiplier':
  links=P.list_connected_pins(b.pin(n,'self'))
  if links and str(P.get_pin_name(links[0]))=='FootstepAudio':
   select=P.get_owning_node(P.list_connected_pins(b.pin(n,'NewVolumeMultiplier'))[0]);amount=P.get_owning_node(P.list_connected_pins(b.pin(select,'A'))[0]);b.value(amount,'A',.22);changed+=1
assert changed==1,changed;assert B.compile_blueprint(bp);E.save_loaded_asset(bp,False);u.log('RE_SOFT_STEPS SUCCESS imported=3 footstep_volume=0.22')
