"""Validate realistic pack resources, surface slots and preserved gameplay layout."""
import unreal as u,os,sys,json,hashlib
sys.path.insert(0,os.path.dirname(__file__))
import grid_layout,flood_layout
E=u.EditorAssetLibrary;ME=u.MaterialEditingLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);ROOT='/Game/REEarth/Valley';DEST=ROOT+'/RealisticPack';textures=[]
for kind in ['Rock','Ground','Plaster','Wood','Roof']:
 mat=E.load_asset(DEST+'/Materials/M_REPack_'+kind);assert mat;assert not mat.get_editor_property('tangent_space_normal')
 for role in ['Color','Normal','Roughness']:
  tex=E.load_asset(DEST+'/Textures/T_REPack_'+kind+'_'+role);assert tex;assert tex.get_editor_property('srgb')==(role=='Color');assert tex.get_editor_property('max_texture_size')==(512 if role=='Roughness' else 1024);textures.append(tex.get_path_name())
assert L.load_level('/Game/REEarth/Maps/NewDawnValley');actors=A.get_all_level_actors();building=next(a for a in actors if isinstance(a,u.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()=='SM_REPack_CourtyardBuildings');assert building.static_mesh_component.get_num_materials()==5;assert len(building.static_mesh_component.static_mesh.get_editor_property('static_materials'))==5
for name,base in [('BP_FloodController_C',flood_layout.BASE),('BP_MicrogridController_C',grid_layout.BASE)]:
 a=next(a for a in actors if a.get_class().get_name()==name);assert (a.get_actor_location()-u.Vector(*base)).length()<1
for tag in ['FloodProblem','GridProblem','HabitatProblem']:assert sum(u.Name(tag) in a.tags for a in actors)==1
start=next(a for a in actors if isinstance(a,u.PlayerStart));assert (start.get_actor_location()-u.Vector(-8200,6150,870)).length()<1
# Wide renderer preview in an isolated map, without changing the source level.
import math
p=u.Vector(-3100,-200,1500);target=u.Vector(-5800,2700,400);d=target-p;camera=A.spawn_actor_from_class(u.CameraActor,p,u.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0));camera.camera_component.set_field_of_view(72);bp=E.load_asset(ROOT+'/Blueprints/BP_CourtyardWideCapture');A.spawn_actor_from_class(bp.generated_class(),u.Vector());assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/RealisticPackValidation')
report={'result':'PASS','texture_maps_checked':len(textures),'surface_slots':5,'normal_convention':'DirectX','runtime_colour_normal_cap':1024,'runtime_roughness_cap':512,'main_spawn_preserved':True,'controller_positions_preserved':True,'all_problem_tags_preserved':True,'validation_map':'RealisticPackValidation'};json.dump(report,open(os.path.join(os.path.dirname(__file__),'../Validation/art/realistic-pack-validation.json'),'w'),indent=2);u.log('RE_REALISTIC_VALIDATION SUCCESS '+json.dumps(report))

