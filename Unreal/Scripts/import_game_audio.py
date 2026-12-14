import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b,import_character as ic
A=u.AssetToolsHelpers.get_asset_tools();E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;P=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/Audio'));root='/Game/REEarth/Valley/Audio';r={}
for filename in os.listdir(P):
 if not filename.endswith('.wav'):continue
 name='S_'+filename[:-4];sound=E.load_asset(root+'/'+name)
 if not sound:
  task=u.AssetImportTask();task.filename=os.path.join(P,filename);task.destination_path=root;task.destination_name=name;task.automated=True;task.save=True;task.factory=u.SoundFactory();A.import_asset_tasks([task]);sound=E.load_asset(root+'/'+name)
 assert isinstance(sound,u.SoundWave),name
 sound.set_editor_property('looping','Loop' in name);sound.set_editor_property('virtualization_mode',u.VirtualizationMode.PLAY_WHEN_SILENT);E.save_loaded_asset(sound,False)
f=u.BlueprintFactory();f.set_editor_property('parent_class',u.Actor);bp=A.create_asset('BP_ExperienceAPIProbe','/Game/REEarth/Valley/Validation',u.Blueprint,f);g=B.find_event_graph(bp)
for ref in ['GameplayStatics.GetPlayerCharacter','CharacterMovementComponent.IsMovingOnGround','KismetMathLibrary.VSizeXY','AudioComponent.Play','AudioComponent.SetVolumeMultiplier','AudioComponent.SetPitchMultiplier','AudioComponent.SetSound','GameplayStatics.PlaySound2D','SceneComponent.K2_SetWorldLocation']:
 try:n=b.node(g,ref);r[ref]=[str(u.BlueprintGraphPinLibrary.get_pin_name(p)) for p in B.list_all_pins(n)]
 except Exception as e:r[ref]=str(e)
ic.component(bp,u.SceneComponent,'ProbeRoot');c=ic.component(bp,u.AudioComponent,'ProbeSound');s=u.SoundAttenuationSettings();notes={}
for name,value in [('attenuate',True),('spatialize',True),('attenuation_shape',u.AttenuationShape.SPHERE),('attenuation_shape_extents',u.Vector(100,0,0)),('falloff_distance',1200)]:
 try:s.set_editor_property(name,value);notes[name]='ok'
 except Exception as e:notes[name]=str(e)
for name,value in [('absolute_location',True),('auto_activate',False),('override_attenuation',True),('attenuation_overrides',s)]:
 try:c.set_editor_property(name,value);notes[name]='ok'
 except Exception as e:notes[name]=str(e)
r['attenuation']=notes
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/experience-api.json'),'w') as f:json.dump(r,f,indent=2)
u.log('RE_AUDIO_IMPORT SUCCESS')
