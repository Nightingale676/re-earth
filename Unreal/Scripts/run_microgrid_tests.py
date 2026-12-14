import unreal as u,os,sys
sys.path.insert(0,os.path.dirname(__file__))
B=u.BlueprintEditorLibrary;E=u.EditorAssetLibrary;bp=E.load_asset('/Game/REEarth/Valley/Blueprints/BP_RESaveGame')
for name in ['FloodDone','GridDone','HabitatDone','SchemaVersion']:B.set_blueprint_variable_instance_editable(bp,name,True)
assert B.compile_blueprint(bp);u.get_default_object(bp.generated_class()).set_editor_property('SchemaVersion',1);E.save_loaded_asset(bp,False)
import validate_microgrid
