import os,sys,unreal as u
sys.path.insert(0,os.path.dirname(__file__))
import apply_surface_textures
import inspect_minimap_math
u.log('RE_LITERAL_DOUBLE '+str(getattr(u.SystemLibrary,'make_literal_double',None)))
u.log('RE_NODE_DELETE '+str([k for k in dir(u.BlueprintEditorLibrary) if 'node' in k.lower()]))
