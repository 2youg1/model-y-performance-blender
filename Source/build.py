"""Run with Blender 4.5 LTS Python, NumPy and SciPy. No external models required."""
import os,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from form import *
import finishes,studio,body,deck,canopy
def build():
    t=time.monotonic()
    G.reset()
    finishes.setup()
    body.main_sides()
    body.wheelarches()
    canopy.roof_glass()
    canopy.windows()
    deck.bonnet()
    # Additional parts
    for part in ['nose','stern','running','exterior','cabin']:
        if (D/(part+'.py')).is_file():
            __import__(part).build()
    if not (D/'running.py').is_file():
        G.group=body.GW+'/51   Wheels'
        for x,y in [(895,818),(3785,811)]:
            for sg in [-1,1]:
                cyl('Proportion study',[x,sg*y,345],Y,351,250,'tyre',96,rad=38)
                cyl('Rim study',[x,sg*(y+115),345],Y,275,29,'rim',96,rad=10)
    studio.build_stages()
    studio.viewport()
    return t
if __name__=='__main__':
    start=build()
    if not os.getenv("STUDIO_ONLY"):
        from Cinema.reel import complete
        complete(G.scene)
    bpy.context.preferences.filepaths.save_version=0
    path=os.environ.get('Y_OUT',str(DEST/'Model_Y_Performance.blend'))
    bpy.ops.wm.save_as_mainfile(filepath=path,compress=not 'QUICK' in os.environ)
    print('Saved',path,round(time.monotonic()-start,3),'seconds')
