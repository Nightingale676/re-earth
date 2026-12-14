import unreal as u,sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
import import_character
import_character.main()
import build_valley as v
L=u.get_editor_subsystem(u.LevelEditorSubsystem);L.load_level(v.MAP)
before={a.get_path_name() for a in v.ACT.get_all_level_actors()}
v.landscape();v.architecture()
for a in v.ACT.get_all_level_actors():
    if a.get_path_name() not in before:v.ACT.destroy_actor(a)
    elif isinstance(a,u.PlayerStart):a.set_actor_location(u.Vector(x=-8200,y=6150,z=870),False,False)
assert L.save_current_level()
u.log('RE_VALLEY_REFINED SUCCESS')
