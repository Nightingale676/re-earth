import unreal as u,os,json
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if isinstance(a,u.PlayerStart):a.set_actor_location(u.Vector(-8200,6150,870),False,False)
assert L.save_current_level()
p=os.path.join(os.path.dirname(__file__),'../Validation/art/pbr-validation.json')
with open(p) as f:r=json.load(f)
r['player_start_cm']=[-8200,6150,870];r.pop('player_start',None)
with open(p,'w') as f:json.dump(r,f,indent=2)
u.log('RE_OVERLOOK_START RESTORED')
