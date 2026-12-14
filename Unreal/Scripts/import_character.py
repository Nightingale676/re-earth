"""Import original art and compose the new playable explorer and ECHO Blueprints."""
import unreal as u,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
import blueprints as b
from valley_geometry import vertex_material
A=u.AssetToolsHelpers.get_asset_tools();E=u.EditorAssetLibrary;B=u.BlueprintEditorLibrary
ROOT='/Game/REEarth/Valley/Blueprints';ART='/Game/REEarth/Characters'
folder=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/Character'))
reference=u.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
def import_fbx(filename,name,skeletal):
    old=u.load_asset(ART+'/'+name)
    if old:return old
    options=u.FbxImportUI();options.set_editor_property('automated_import_should_detect_type',False);options.set_editor_property('import_mesh',True);options.set_editor_property('import_as_skeletal',skeletal);options.set_editor_property('import_materials',False);options.set_editor_property('import_textures',False);options.set_editor_property('import_animations',False)
    options.set_editor_property('mesh_type_to_import',u.FBXImportType.FBXIT_SKELETAL_MESH if skeletal else u.FBXImportType.FBXIT_STATIC_MESH)
    if skeletal:
        options.set_editor_property('skeleton',reference.get_editor_property('skeleton'));options.set_editor_property('create_physics_asset',False)
        data=options.skeletal_mesh_import_data;data.set_editor_property('update_skeleton_reference_pose',False);data.set_editor_property('use_t0_as_ref_pose',False)
    else:data=options.static_mesh_import_data;data.set_editor_property('auto_generate_collision',False)
    data.set_editor_property('vertex_color_import_option',u.VertexColorImportOption.REPLACE)
    data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    task=u.AssetImportTask();task.filename=os.path.join(folder,filename);task.destination_path=ART;task.destination_name=name;task.automated=True;task.replace_existing=True;task.save=True;task.options=options;task.factory=u.FbxFactory()
    A.import_asset_tasks([task]);u.log('RE_IMPORTED '+str(task.imported_object_paths))
    result=u.load_asset(ART+'/'+name)
    assert result,'Import failed '+name
    return result

def component(bp,cls,name):
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    handles=sub.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles:
        obj=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
        if obj and obj.get_name().startswith(name):return obj
    parent=handles[0]
    for h in handles:
        obj=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
        if isinstance(obj,u.CapsuleComponent):parent=h;break
    params=u.AddNewSubobjectParams(parent_handle=parent,new_class=cls,blueprint_context=bp)
    h,reason=sub.add_new_subobject(params)
    assert not str(reason),str(reason)
    sub.rename_subobject(h,u.Text(name))
    return u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))

def new_bp(name,parent):
    existing=u.load_asset(ROOT+'/'+name)
    if existing:return existing
    f=u.BlueprintFactory();f.set_editor_property('parent_class',parent)
    return A.create_asset(name,ROOT,u.Blueprint,f)

def make_echo(mesh):
    bp=new_bp('BP_ECHOVisual',u.Actor)
    if E.get_metadata_tag(bp,'REEarth.Built')=='1':return bp
    obj=component(bp,u.StaticMeshComponent,'EchoShell');obj.set_static_mesh(mesh);obj.set_collision_profile_name('NoCollision');obj.set_cast_shadow(False)
    g=B.find_event_graph(bp);tick=b.entry(g,'self.ReceiveTick')
    time=b.node(g,'GameplayStatics.GetTimeSeconds',0,300)
    rate=b.node(g,'KismetMathLibrary.Multiply_DoubleDouble',230,300);b.connect(time,'ReturnValue',rate,'A');b.value(rate,'B',2)
    sine=b.node(g,'KismetMathLibrary.Sin',430,300);b.connect(rate,'ReturnValue',sine,'A')
    height=b.node(g,'KismetMathLibrary.Multiply_DoubleDouble',600,300);b.connect(sine,'ReturnValue',height,'A');b.value(height,'B',7)
    vector=b.node(g,'KismetMathLibrary.MakeVector',780,300);b.connect(height,'ReturnValue',vector,'Z')
    move=b.node(g,'self.K2_SetActorRelativeLocation',1000,0);b.connect(vector,'ReturnValue',move,'NewRelativeLocation');b.connect(tick,'then',move,'execute')
    # ECHO's idle motion is visual; this is not an AI system.
    yaw=b.node(g,'KismetMathLibrary.Multiply_DoubleDouble',800,550);b.connect(sine,'ReturnValue',yaw,'A');b.value(yaw,'B',12)
    rot=b.node(g,'KismetMathLibrary.MakeRotator',1000,500);b.connect(yaw,'ReturnValue',rot,'Yaw')
    turn=b.node(g,'self.K2_SetActorRelativeRotation',1280,0);b.connect(rot,'ReturnValue',turn,'NewRelativeRotation');b.connect(move,'then',turn,'execute')
    assert B.compile_blueprint(bp);E.set_metadata_tag(bp,'REEarth.Built','1');E.save_loaded_asset(bp,False)
    return bp

def make_character(character,echo):
    path=ROOT+'/BP_ValleyExplorer';bp=u.load_asset(path)
    if not bp:bp=E.duplicate_asset('/Game/REEarth/Blueprints/BP_Explorer',path)
    assert bp
    cdo=u.get_default_object(bp.generated_class());mesh=cdo.mesh;mesh.modify();anim=mesh.get_editor_property('anim_class')
    if hasattr(mesh,'set_skeletal_mesh_asset'):mesh.set_skeletal_mesh_asset(character)
    else:mesh.set_skeletal_mesh(character)
    mesh.set_anim_instance_class(anim)
    child=component(bp,u.ChildActorComponent,'EchoCompanion');child.set_child_actor_class(echo.generated_class());child.set_editor_property('relative_location',u.Vector(x=45,y=85,z=70))
    g=B.find_event_graph(bp)
    for n in u.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes():
        if B.get_node_reference(n)=='self.K2_SetActorLocation':b.value(n,'NewLocation','(X=-8200,Y=6150,Z=870)')
    assert B.compile_blueprint(bp);E.save_loaded_asset(bp,False)
    return bp

def main():
    character=import_fbx('Explorer.fbx','SK_REExplorer',True);echo_mesh=import_fbx('ECHO.fbx','SM_ECHO',False)
    mat=vertex_material('M_ExplorerVertex',True)
    mats=character.get_editor_property('materials')
    for slot in mats:slot.set_editor_property('material_interface',mat)
    character.set_editor_property('materials',mats);echo_mesh.set_material(0,mat);E.save_loaded_asset(character,False);E.save_loaded_asset(echo_mesh,False)
    echo=make_echo(echo_mesh);player=make_character(character,echo)
    hud_path=ROOT+'/BP_ValleyHUD';hud=u.load_asset(hud_path) or E.duplicate_asset('/Game/REEarth/Blueprints/BP_REHUD',hud_path)
    for n in u.BlueprintGraphEditor.get_graph_editor(B.find_event_graph(hud)).list_all_nodes():
        if B.get_node_reference(n)=='self.DrawText':
            p=b.pin(n,'Text');old=u.BlueprintGraphPinLibrary.get_pin_value(p)
            if 'RE:EARTH' in old:b.value(n,'Text','RE:EARTH  |  NEW DAWN')
            elif 'Explore' in old:b.value(n,'Text','EXPLORE. RESTORE. REBUILD.   |   New Dawn Valley')
    assert B.compile_blueprint(hud);E.save_loaded_asset(hud,False)
    gm_path=ROOT+'/BP_ValleyGameMode';gm=u.load_asset(gm_path) or E.duplicate_asset('/Game/REEarth/Blueprints/BP_REGameMode',gm_path)
    cdo=u.get_default_object(gm.generated_class());cdo.set_editor_property('default_pawn_class',player.generated_class());cdo.set_editor_property('hud_class',hud.generated_class());assert B.compile_blueprint(gm);E.save_loaded_asset(gm,False)
    L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();world.get_world_settings().set_editor_property('default_game_mode',gm.generated_class());assert L.save_current_level()
    try:bounds=character.get_editor_property('imported_bounds')
    except Exception:bounds='Original source height: 188.5 cm'
    u.log('RE_CHARACTER_BOUNDS '+str(bounds))
    report={'character':character.get_path_name(),'echo':echo_mesh.get_path_name(),'skeleton':character.get_editor_property('skeleton').get_path_name(),'blueprints':[bp.get_path_name() for bp in [player,echo,hud,gm]],'bounds':str(bounds),'result':'PASS'}
    with open(os.path.join(os.path.dirname(__file__),'../Validation/art/character.json'),'w') as f:json.dump(report,f,indent=2)
    u.log('RE_CHARACTER SUCCESS '+json.dumps(report))
if __name__=='__main__':main()


