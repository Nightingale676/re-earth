import unreal as u, os
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert L.load_level('/Game/REEarth/Maps/REEarth')
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
if not any(a.get_actor_label()=='Soft sky fill' for a in actors.get_all_level_actors()):
    fill=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,3000),u.Rotator(pitch=-48,yaw=145,roll=0))
    fill.set_actor_label('Soft sky fill')
    fill.light_component.set_intensity(.85)
    fill.light_component.set_light_color(u.LinearColor(.55,.72,1.0))
    fill.light_component.set_editor_property('cast_shadows',False)
for a in actors.get_all_level_actors():
    if isinstance(a,u.SkyLight):a.light_component.set_mobility(u.ComponentMobility.MOVABLE)
L.save_current_level()
path=os.path.join(os.path.dirname(__file__),'validate_assets.py')
exec(compile(open(path,encoding='utf-8-sig').read(),path,'exec'),{'__file__':path})
u.log('RE_FINISH SUCCESS')
