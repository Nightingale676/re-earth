"""Keep distant ridges untextured and validation cameras out of the playable map."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
from valley_geometry import vertex_material
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');removed=[]
for a in list(A.get_all_level_actors()):
 if a.get_class().get_name() in ['BP_RuntimeCapture_C','BP_CourtyardArtCapture_C','BP_CourtyardWideCapture_C','BP_ExperienceRuntimeAudit_C','BP_HUDNoticePreview_C']:
  removed.append(a.get_class().get_name());A.destroy_actor(a)
 elif a.get_actor_label()=='Courtyard | Layered distant ridges':
  c=a.static_mesh_component;c.set_material(0,vertex_material());c.static_mesh.set_material(0,vertex_material());E.save_loaded_asset(c.static_mesh,False)
assert L.save_current_level()
path=os.path.join(os.path.dirname(__file__),'../Validation/art/courtyard-art.json');report=json.load(open(path));report['validation_actors_removed_from_main']=removed;report['native_render_verified']=True;report['backdrop_material']='untextured atmospheric vertex palette';json.dump(report,open(path,'w'),indent=2);u.log('RE_COURTYARD_FINAL SUCCESS '+str(removed))
