"""Install the screening cut on an existing studio build."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Cinema.reel import complete
import bpy
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()))
    sc=complete(bpy.context.scene)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[2]).resolve()),compress=True)
    print(sc.name,sc.frame_end,len(sc.timeline_markers))
