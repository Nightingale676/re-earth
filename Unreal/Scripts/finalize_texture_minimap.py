import os,sys,unreal as u
sys.path.insert(0,os.path.dirname(__file__))
import apply_surface_textures
import fix_minimap_coordinates
import prepare_runtime_capture
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/REEarth/Maps/RuntimeValidation')
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if isinstance(a,u.PlayerStart):a.set_actor_location(u.Vector(-7800,6100,860),False,False)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
u.log('RE_TEXTURE_MAP_FIXES SUCCESS')

