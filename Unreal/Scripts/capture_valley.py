"""Capture the environment from three viewpoints through the rendered Unreal editor."""
import unreal as u,os,time,math,traceback
u.EditorPythonScripting.set_keep_python_script_alive(True)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert L.load_level('/Game/REEarth/Maps/NewDawnValley')
u.EditorLevelLibrary.editor_set_game_view(True)
u.EditorLevelLibrary.set_selected_level_actors([])
folder=os.path.abspath(os.path.join(os.path.dirname(__file__),'../Validation/art'))
views=[('valley-overlook',(-9300,6100,2100),(-1800,2000,450)),('new-dawn-courtyard',(-3400,-200,1250),(-5700,2600,400)),('forest-cascade',(4300,2200,1700),(7000,4700,1100))]
state={'phase':0,'start':time.monotonic(),'last':time.monotonic()}
def view(i):
    name,p,q=views[i];dx=q[0]-p[0];dy=q[1]-p[1];dz=q[2]-p[2]
    rot=u.Rotator(pitch=math.degrees(math.atan2(dz,math.hypot(dx,dy))),yaw=math.degrees(math.atan2(dy,dx)),roll=0)
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(*p),rot)
view(0)
def tick(delta):
    try:
        now=time.monotonic();phase=state['phase']
        if now-state['start']>360:raise RuntimeError('Environment capture timeout')
        if phase==0 and now-state['last']>90:
            u.AutomationLibrary.take_high_res_screenshot(1280,720,os.path.join(folder,views[0][0]+'.png'));state['phase']=1;state['last']=now
        elif phase in [1,3] and now-state['last']>12:
            view((phase+1)//2);state['phase']=phase+1;state['last']=now
        elif phase in [2,4] and now-state['last']>12:
            i=phase//2;u.AutomationLibrary.take_high_res_screenshot(1280,720,os.path.join(folder,views[i][0]+'.png'));state['phase']=phase+1;state['last']=now
        elif phase==5 and now-state['last']>15:
            u.log('RE_ENVIRONMENT_CAPTURE SUCCESS');u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
    except Exception:
        u.log_error(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
