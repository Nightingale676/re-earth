"""Stabilize and activate the current playable valley build in one pass."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import import_character as ic
A=u.AssetToolsHelpers.get_asset_tools();E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary
ROOT='/Game/REEarth/Valley'
ic.folder=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/CharacterV2'))
character=ic.import_fbx('Explorer_CM.fbx','SK_REExplorer_CM',True)
master=E.load_asset(ROOT+'/Materials/M_CharacterMaster')
if not master:
    master=A.create_asset('M_CharacterMaster',ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
    master.set_editor_property('used_with_skeletal_mesh',True);master.set_editor_property('two_sided',True)
    vc=u.MaterialEditingLibrary.create_material_expression(master,u.MaterialExpressionVertexColor,-600,0)
    u.MaterialEditingLibrary.connect_material_property(vc,'RGB',u.MaterialProperty.MP_BASE_COLOR)
    params={}
    for i,(name,value,prop) in enumerate([('Roughness',.7,u.MaterialProperty.MP_ROUGHNESS),('Metallic',0,u.MaterialProperty.MP_METALLIC),('Emission',0,None)]):
        n=u.MaterialEditingLibrary.create_material_expression(master,u.MaterialExpressionScalarParameter,-600,160+i*120);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',value);params[name]=n
        if prop is not None:u.MaterialEditingLibrary.connect_material_property(n,'',prop)
    mul=u.MaterialEditingLibrary.create_material_expression(master,u.MaterialExpressionMultiply,-250,350);u.MaterialEditingLibrary.connect_material_expressions(vc,'RGB',mul,'A');u.MaterialEditingLibrary.connect_material_expressions(params['Emission'],'',mul,'B');u.MaterialEditingLibrary.connect_material_property(mul,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    E.save_loaded_asset(master,False)
materials={}
for name,rough,metal,emission in [('Skin',.57,0,0),('Cloth',.83,0,0),('Hair',.46,0,0),('Leather',.65,0,0),('Metal',.38,.72,0),('Eyes',.13,0,0),('Tech',.28,.2,3)]:
    asset_name='MI_Explorer_'+name;mi=E.load_asset(ROOT+'/Materials/'+asset_name)
    if not mi:mi=A.create_asset(asset_name,ROOT+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    u.MaterialEditingLibrary.set_material_instance_parent(mi,master)
    for param,value in [('Roughness',rough),('Metallic',metal),('Emission',emission)]:u.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mi,param,value)
    E.save_loaded_asset(mi,False);materials[name]=mi
slots=character.get_editor_property('materials');bound_slots=[]
for slot in slots:
    name=str(slot.get_editor_property('material_slot_name')).replace('RE_','')
    if name not in materials:
        name=next((k for k in materials if k.lower() in name.lower()),'Cloth')
    bound=u.SkeletalMaterial();bound.set_editor_property('material_slot_name',slot.get_editor_property('material_slot_name'));bound.set_editor_property('material_interface',materials[name]);bound_slots.append(bound)
character.set_editor_property('materials',bound_slots);E.save_loaded_asset(character,False)
echo=E.load_asset(ROOT+'/Blueprints/BP_ECHOVisual');assert echo
player=ic.make_character(character,echo)
cdo=u.get_default_object(player.generated_class());cdo.mesh.set_editor_property('relative_location',u.Vector(x=0,y=0,z=-98.5))
assert B.compile_blueprint(player);E.save_loaded_asset(player,False)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
for actor in actors:
    if isinstance(actor,u.PlayerStart):actor.set_actor_location(u.Vector(x=-8200,y=6150,z=870),False,False)
gm=E.load_asset(ROOT+'/Blueprints/BP_ValleyGameMode');assert gm
u.get_default_object(gm.generated_class()).set_editor_property('default_pawn_class',player.generated_class());assert B.compile_blueprint(gm);E.save_loaded_asset(gm,False)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();world.get_world_settings().set_editor_property('default_game_mode',gm.generated_class());assert L.save_current_level()
for name in ['BP_ValleyExplorer','BP_ValleyGameMode','BP_ValleyHUD','BP_ECHOVisual']:
    bp=E.load_asset(ROOT+'/Blueprints/'+name);assert bp and B.compile_blueprint(bp),name
assert character.get_editor_property('skeleton')==ic.reference.get_editor_property('skeleton')
assert len([a for a in actors if isinstance(a,u.PlayerStart)])==1
assert len([a for a in actors if a.get_class().get_name()=='BP_FieldMarker_C'])==4
assert cdo.character_movement.max_walk_speed==550
assert cdo.mesh.get_num_bones()>50
assert str(cdo.mesh.get_bone_name(0))=='root'
terrain=E.load_asset(ROOT+'/Meshes/SM_ValleyTerrain');assert terrain.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
report={'result':'PASS','map':'/Game/REEarth/Maps/NewDawnValley','character':character.get_path_name(),'blueprints_compiled':4,'actors':len(actors),'landmarks':4,'skeleton_compatible':True,'root_bone':'root','walk_speed_cm_s':550,'collision':'complex terrain; blocking actor profiles','note':'Visual art remains a draft; this pass validates the playable project configuration.'}
with open(os.path.join(os.path.dirname(__file__),'../Validation/art/playable-build.json'),'w') as f:json.dump(report,f,indent=2)
u.log('RE_PLAYABLE_BUILD SUCCESS '+json.dumps(report))


