import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import import_character as ic
E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary;ROOT='/Game/REEarth/Valley';L=u.get_editor_subsystem(u.LevelEditorSubsystem)
master=E.load_asset(ROOT+'/Materials/M_CharacterMaster')
# Explicit material tints are a robust fallback for FBX vertex-colour loss.
tint=u.MaterialEditingLibrary.create_material_expression(master,u.MaterialExpressionVectorParameter,-800,-200);tint.set_editor_property('parameter_name','BaseTint');tint.set_editor_property('default_value',u.LinearColor(.2,.35,.3,1))
u.MaterialEditingLibrary.connect_material_property(tint,'',u.MaterialProperty.MP_BASE_COLOR)
ambient=u.MaterialEditingLibrary.create_material_expression(master,u.MaterialExpressionMultiply,-450,-200);ambient.set_editor_property('const_b',.22);u.MaterialEditingLibrary.connect_material_expressions(tint,'',ambient,'A');u.MaterialEditingLibrary.connect_material_property(ambient,'',u.MaterialProperty.MP_EMISSIVE_COLOR);E.save_loaded_asset(master,False)
for name,rgb in {'Skin':(.48,.28,.16),'Cloth':(.14,.32,.29),'Hair':(.026,.019,.014),'Leather':(.24,.12,.055),'Metal':(.44,.28,.12),'Eyes':(.29,.39,.32),'Tech':(.04,.8,.9)}.items():
 mi=E.load_asset(ROOT+'/Materials/MI_Explorer_'+name);u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi,'BaseTint',u.LinearColor(*rgb,1));E.save_loaded_asset(mi,False)
cam=ic.new_bp('BP_RECameraManager',u.PlayerCameraManager);c=u.get_default_object(cam.generated_class());c.set_editor_property('view_pitch_min',-55);c.set_editor_property('view_pitch_max',35);assert B.compile_blueprint(cam);E.save_loaded_asset(cam,False)
pc=E.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController');u.get_default_object(pc.generated_class()).set_editor_property('player_camera_manager_class',cam.generated_class());assert B.compile_blueprint(pc);E.save_loaded_asset(pc,False)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in ACT.get_all_level_actors():
 if isinstance(a,u.DirectionalLight):a.light_component.set_editor_property('forward_shading_priority',1 if 'sun' in a.get_actor_label().lower() else 0)
 if isinstance(a,u.TextRenderActor) and ' sign' in a.get_actor_label():a.text_render.set_text(a.get_actor_label().replace(' sign',''))
assert L.save_current_level()
# Validation starts within reach of the water-filter repair so one E press verifies native input and HUD progress.
ACT.spawn_actor_from_class(E.load_asset(ROOT+'/Blueprints/BP_RuntimeCapture').generated_class(),u.Vector(0,0,0))
for a in ACT.get_all_level_actors():
 if isinstance(a,u.PlayerStart):a.set_actor_location(u.Vector(-7950,6150,870),False,False)
assert u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'/Game/REEarth/Maps/RuntimeValidation')
u.log('RE_APPEARANCE_CAMERA SUCCESS')
