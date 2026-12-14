import os,sys,unreal as u
sys.path.insert(0,os.path.dirname(__file__))
import build_minimap
# Keep the ECHO prop in the same textured material family.
E=u.EditorAssetLibrary;echo=E.load_asset('/Game/REEarth/Characters/SM_ECHO');mat=E.load_asset('/Game/REEarth/Valley/Materials/M_Surface_Metal')
if echo and mat:echo.set_material(0,mat);E.save_loaded_asset(echo,False)
import prepare_runtime_capture
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/REEarth/Maps/RuntimeValidation')
ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in ACT.get_all_level_actors():
 if isinstance(a,u.PlayerStart):a.set_actor_location(u.Vector(-7950,6150,870),False,False)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
u.log('RE_TEXTURE_MINIMAP READY')

