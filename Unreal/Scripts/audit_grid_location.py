import unreal as u,os,json
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');rows=[]
for a in A.get_all_level_actors():
 if a.get_class().get_name() in ['BP_FloodController_C','BP_MicrogridController_C'] or 'SOLAR MICROGRID' in a.get_actor_label():
  p=a.get_actor_location();rows.append({'label':a.get_actor_label(),'class':a.get_class().get_name(),'location':[p.x,p.y,p.z],'root':str(a.root_component)})
json.dump(rows,open(os.path.join(os.path.dirname(__file__),'../Validation/art/grid-location-audit.json'),'w'),indent=2);u.log('RE_GRID_LOCATION '+json.dumps(rows))
