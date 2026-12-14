"""RE:Earth Blueprint authoring. Requires Unreal 5.9 BlueprintEditorLibrary."""
import unreal as u
B = u.BlueprintEditorLibrary
P = u.BlueprintGraphPinLibrary
A = u.AssetToolsHelpers.get_asset_tools()
ROOT = '/Game/REEarth'

def pin(node, name):
    for p in B.list_all_pins(node):
        if str(P.get_pin_name(p)) == name:
            return p
    raise RuntimeError('Missing pin '+name+' on '+str(node)+'; '+str([str(P.get_pin_name(x)) for x in B.list_all_pins(node)]))

def connect(a, out, b, inp):
    assert P.try_create_connection(pin(a,out), pin(b,inp)), str((a,out,b,inp))

def value(node, name, val):
    assert P.set_pin_value(pin(node,name), str(val)), 'Could not set '+name

def node(graph, ref, x=0, y=0):
    n=B.create_node_from_reference(graph,ref,u.Vector2D(x,y))
    assert n, 'Unresolved node reference '+ref
    return n

def entry(graph, ref, x=0, y=0):
    n=B.create_entry_point(graph,ref,u.Vector2D(x,y))
    assert n, 'Unresolved entry '+ref
    return n

def blueprint(name, parent):
    path=ROOT+'/Blueprints/'+name
    bp=u.load_asset(path)
    if not bp:
        factory=u.BlueprintFactory()
        factory.set_editor_property('parent_class',parent)
        bp=A.create_asset(name,ROOT+'/Blueprints',u.Blueprint,factory)
    return bp

def save(bp):
    assert B.compile_blueprint(bp), 'Blueprint compiler failed: '+bp.get_name()
    u.EditorAssetLibrary.save_loaded_asset(bp,False)

def add_var(bp,name,kind,default=None):
    B.add_member_variable(bp,name,B.get_basic_type_by_name(kind))
    B.set_blueprint_variable_instance_editable(bp,name,True)
    B.compile_blueprint(bp)
    if default is not None:
        u.get_default_object(bp.generated_class()).set_editor_property(name,default)

def make_hud():
    existing=u.load_asset(ROOT+'/Blueprints/BP_REHUD')
    if existing:return existing
    bp=blueprint('BP_REHUD',u.HUD)
    g=B.find_event_graph(bp)
    ev=entry(g,'self.ReceiveDrawHUD')
    rect=node(g,'self.DrawRect',240,0)
    for key,val in {'RectColor':'(R=0.025,G=0.06,B=0.055,A=0.88)','ScreenX':22,'ScreenY':22,'ScreenW':520,'ScreenH':112}.items():value(rect,key,val)
    connect(ev,'then',rect,'execute')
    prev=rect
    for i,(text,y,scale) in enumerate([('RE:EARTH  |  THE RETURN',35,1.4),('Explore Neem Courtyard, the Textile Works and Aranya Forest.',68,1.0),('WASD Move   SHIFT Sprint   SPACE Jump   E Read   R Reset',98,0.95)]):
        draw=node(g,'self.DrawText',500+i*300,0)
        for key,val in {'Text':text,'ScreenX':38,'ScreenY':y,'Scale':scale,'TextColor':'(R=0.94,G=0.9,B=0.73,A=1)'}.items():value(draw,key,val)
        connect(prev,'then',draw,'execute')
        prev=draw
    save(bp)
    return bp

def make_marker():
    existing=u.load_asset(ROOT+'/Blueprints/BP_FieldMarker')
    if existing:return existing
    bp=blueprint('BP_FieldMarker',u.Actor)
    add_var(bp,'FieldNote','string','A trace of the world before.')
    g=B.find_event_graph(bp)
    ev=entry(g,'Key|E')
    ev.set_editor_property('consume_input',False)
    pawn=node(g,'GameplayStatics.GetPlayerPawn',0,300)
    dist=node(g,'self.GetDistanceTo',250,300)
    connect(pawn,'ReturnValue',dist,'OtherActor')
    less=node(g,'KismetMathLibrary.Less_DoubleDouble',500,300)
    connect(dist,'ReturnValue',less,'A')
    value(less,'B',450)
    branch=node(g,'|IfThenElse',600,0)
    connect(ev,'Pressed',branch,'execute')
    connect(less,'ReturnValue',branch,'Condition')
    text=node(g,'self.FieldNote',750,300)
    show=node(g,'KismetSystemLibrary.PrintString',950,0)
    connect(branch,'then',show,'execute')
    connect(text,'FieldNote',show,'InString')
    value(show,'Duration',9)
    value(show,'TextColor','(R=0.6,G=1,B=0.8,A=1)')
    save(bp)
    u.get_default_object(bp.generated_class()).set_editor_property('auto_receive_input',u.AutoReceiveInput.PLAYER0)
    save(bp)
    return bp

def patch_player(spawn):
    # Always duplicate the pristine template, leaving the original reusable.
    path=ROOT+'/Blueprints/BP_Explorer'
    if u.EditorAssetLibrary.does_asset_exist(path):return u.load_asset(path)
    bp=u.EditorAssetLibrary.duplicate_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter',path)
    if not bp: bp=u.load_asset(path)
    g=B.find_event_graph(bp)
    ev=entry(g,'Key|LeftShift',0,2400)
    movement=node(g,'self.CharacterMovement',200,2750)
    for i,(output,speed) in enumerate([('Pressed',900),('Released',550)]):
        setter=node(g,'set CharacterMovementComponent.MaxWalkSpeed',500,2400+i*250)
        value(setter,'MaxWalkSpeed',speed)
        connect(ev,output,setter,'execute')
        connect(movement,'CharacterMovement',setter,'self')
    reset=entry(g,'Key|R',0,3100)
    teleport=node(g,'self.K2_SetActorLocation',350,3100)
    value(teleport,'NewLocation','(X=%f,Y=%f,Z=%f)'%spawn)
    value(teleport,'bTeleport','true')
    connect(reset,'Pressed',teleport,'execute')
    cdo=u.get_default_object(bp.generated_class())
    move=cdo.character_movement
    move.set_editor_property('max_walk_speed',550)
    move.set_editor_property('jump_z_velocity',650)
    move.set_editor_property('air_control',0.3)
    # Configure Blueprint component templates, including the spring-arm collision probe.
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
        data=u.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
        obj=u.SubobjectDataBlueprintFunctionLibrary.get_object(data)
        if isinstance(obj,u.SpringArmComponent):
            obj.set_editor_property('target_arm_length',480)
            obj.set_editor_property('do_collision_test',True)
            obj.set_editor_property('probe_size',18)
            obj.set_editor_property('enable_camera_lag',True)
            obj.set_editor_property('camera_lag_speed',12)
            obj.set_editor_property('enable_camera_rotation_lag',True)
            obj.set_editor_property('camera_rotation_lag_speed',16)
    save(bp)
    return bp

def build(spawn):
    hud=make_hud()
    marker=make_marker()
    player=patch_player(spawn)
    gm=blueprint('BP_REGameMode',u.GameModeBase)
    B.compile_blueprint(gm)
    cdo=u.get_default_object(gm.generated_class())
    cdo.set_editor_property('default_pawn_class',player.generated_class())
    cdo.set_editor_property('hud_class',hud.generated_class())
    cdo.set_editor_property('player_controller_class',u.load_class(None,'/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController.BP_ThirdPersonPlayerController_C'))
    save(gm)
    return gm,marker


