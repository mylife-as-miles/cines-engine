# Run a "blender --python" style script under the pip bpy module.
# The bpy module only makes bmesh / mathutils importable after `import bpy`, and some scripts import bmesh first.
#   python -I bpyrun.py script.py -- --arg value ...
import runpy, sys
import bpy  # noqa: F401  (registers bmesh, mathutils)
script = sys.argv[1]
sys.argv = [script] + sys.argv[2:]
runpy.run_path(script, run_name="__main__")
