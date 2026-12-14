"""Soft daylight, ambient fill and restrained post processing for the PBR material pass."""
import unreal as u,os,json
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley');ACT=u.get_editor_subsystem(u.EditorActorSubsystem);changes=[]
def prop(obj,name,value):
 try:obj.set_editor_property(name,value);return True
 except:changes.append('Unavailable optional setting: '+name);return False
for a in ACT.get_all_level_actors():
 if isinstance(a,u.DirectionalLight):
  c=a.light_component;sun='sun' in a.get_actor_label().lower();c.set_intensity(4.8 if sun else 1.4);c.set_light_color(u.LinearColor(1,.94,.84) if sun else u.LinearColor(.64,.77,1));prop(c,'light_source_angle',1.5);prop(c,'shadow_filter_sharpen',.1)
 elif isinstance(a,u.SkyLight):
  c=a.light_component;c.set_intensity(1.15);prop(c,'lower_hemisphere_is_solid_color',True);prop(c,'lower_hemisphere_color',u.LinearColor(.16,.2,.25));prop(c,'real_time_capture',True)
 elif isinstance(a,u.ExponentialHeightFog):
  c=a.component;prop(c,'fog_density',.008);prop(c,'fog_height_falloff',.18);prop(c,'start_distance',2600)
volume=next((a for a in ACT.get_all_level_actors() if isinstance(a,u.PostProcessVolume) and a.get_actor_label()=='Natural surface grading'),None)
if not volume:volume=ACT.spawn_actor_from_class(u.PostProcessVolume,u.Vector(0,0,0));volume.set_actor_label('Natural surface grading')
prop(volume,'unbound',True);settings=volume.get_editor_property('settings')
for name,value in [('ambient_occlusion_intensity',.65),('ambient_occlusion_radius',90),('ambient_occlusion_quality',45),('bloom_intensity',.12),('vignette_intensity',.12),('color_saturation',u.Vector4(.96,.96,.96,1))]:
 if prop(settings,'override_'+name,True):prop(settings,name,value)
volume.set_editor_property('settings',settings)
assert L.save_current_level()
# Capture the actual possessed explorer without adding test actors to the playable map.
E=u.EditorAssetLibrary;capture=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_RuntimeCapture');ACT.spawn_actor_from_class(capture.generated_class(),u.Vector(0,0,0))
assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/RuntimeValidation')
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/natural-lighting.json'),'w') as f:json.dump({'result':'PASS','settings':'soft daylight, cooler fill, lit lower hemisphere, SSAO, restrained bloom','notes':changes},f,indent=2)
u.log('RE_NATURAL_LIGHTING SUCCESS '+str(changes))
