import unreal as u,os,json
E=u.EditorAssetLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');rows=[]
for a in A.get_all_level_actors():
 n=a.get_class().get_name()
 if n in ['BP_FloodController_C','BP_MicrogridController_C','BP_REProgressManager_C','BP_RestorationSite_C']:
  row={'class':n,'name':a.get_actor_label(),'tags':[str(t) for t in a.tags]}
  for k in ['IsComplete','CachedFlood','CachedGrid','CachedHabitat','HasLoaded']:
   try:row[k]=a.get_editor_property(k)
   except:pass
  rows.append(row)
p=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_RESaveGame');s=u.GameplayStatics.load_game_from_slot('REEarth_Phase1',0)
if s:rows.append({'save':{k:s.get_editor_property(k) for k in ['FloodDone','GridDone','HabitatDone']}})
json.dump(rows,open(os.path.join(os.path.dirname(__file__),'../Validation/art/fresh-state-audit.json'),'w'),indent=2);u.log('RE_FRESH_AUDIT '+json.dumps(rows))
