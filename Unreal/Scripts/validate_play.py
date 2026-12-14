"""Run in the rendered editor with -ExecutePythonScript (not as a commandlet)."""
import unreal as u,os,json,time,traceback
u.EditorPythonScripting.set_keep_python_script_alive(True)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.UnrealEditorSubsystem)
start=time.monotonic()
state={'phase':'start','age':0.0,'tests':[]}
report_path=os.path.abspath(os.path.join(os.path.dirname(__file__),'../Validation/play.json'))
shot=os.path.abspath(os.path.join(os.path.dirname(__file__),'../Validation/preview.png'))

def finish(ok,detail):
    state['result']='PASS' if ok else 'FAIL'
    state['detail']=detail
    with open(report_path,'w') as f:json.dump(state,f,indent=2)
    u.log('RE_PLAY '+state['result']+' '+detail)
    u.unregister_slate_post_tick_callback(handle)
    L.editor_request_end_play()
    u.SystemLibrary.quit_editor()

def tick(delta):
    try:
        if time.monotonic()-start>240:
            finish(False,'Play validation timeout');return
        phase=state['phase']
        if phase=='start':
            assert L.load_level('/Game/REEarth/Maps/REEarth')
            L.editor_request_begin_play()
            state['phase']='wait';return
        world=E.get_game_world()
        if not world:return
        pawn=u.GameplayStatics.get_player_character(world,0)
        if not pawn:return
        state['age']+=delta
        if phase=='wait' and state['age']>3:
            if not state.get('diagnostic_shot'):
                u.AutomationLibrary.take_high_res_screenshot(1280,720,shot)
                state['diagnostic_shot']=True
            if not pawn.character_movement.is_moving_on_ground() and state['age']<15:return
            assert pawn.get_class().get_name()=='BP_Explorer_C'
            state['ground_debug']={'location':str(pawn.get_actor_location()),'velocity':str(pawn.get_velocity()),'mode':str(pawn.character_movement.movement_mode),'paused':u.GameplayStatics.is_game_paused(world)}
            trace=u.SystemLibrary.line_trace_single(world,u.Vector(-4300,3200,5000),u.Vector(-4300,3200,-5000),u.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[pawn],u.DrawDebugTrace.NONE,True)
            state['trace']=str(trace)
            u.log('RE_GROUND '+str(state['ground_debug'])+' '+str(trace))
            assert pawn.character_movement.is_moving_on_ground(),'Spawn is not grounded'
            assert u.GameplayStatics.get_player_controller(world,0).get_hud().get_class().get_name()=='BP_REHUD_C'
            state['tests']+=['spawned explorer','grounded terrain collision','HUD spawned']
            state['origin']=[pawn.get_actor_location().x,pawn.get_actor_location().y,pawn.get_actor_location().z]
            state['phase']='walk';state['age']=0
        elif phase=='walk':
            pawn.add_movement_input(u.Vector(1,0,0),1)
            if state['age']>1.2:
                assert pawn.get_actor_location().x-state['origin'][0]>250,'Walking failed'
                state['tests'].append('walking displacement')
                state['jump_z']=pawn.get_actor_location().z
                pawn.jump()
                state['phase']='jump';state['age']=0
        elif phase=='jump' and state['age']>.18:
            assert pawn.get_actor_location().z>state['jump_z']+35,'Jump failed'
            state['tests'].append('jump vertical displacement')
            state['phase']='land';state['age']=0
        elif phase=='land' and state['age']>2:
            assert pawn.character_movement.is_moving_on_ground(),'Did not land'
            state['tests'].append('landed after jumping')
            pc=u.GameplayStatics.get_player_controller(world,0)
            pc.set_control_rotation(u.Rotator(-12,20,0))
            state['phase']='capture';state['age']=0
        elif phase=='capture' and state['age']>2:
            u.AutomationLibrary.take_high_res_screenshot(1280,720,shot)
            state['phase']='finish';state['age']=0
        elif phase=='finish' and state['age']>3:
            finish(True,'Rendered play session: explorer, grounded terrain, HUD, walking, jumping and landing')
    except Exception:
        finish(False,traceback.format_exc())

handle=u.register_slate_post_tick_callback(tick)




