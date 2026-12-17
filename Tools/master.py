"""Mux the PNG sequence produced by the project's original Cycles animation."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Output'/'Frames'
out=Path(sys.argv[2]) if len(sys.argv)>2 else root/'Film'/'Quicksilver_Master.mp4'
missing=[k for k in range(1,817) if not (folder/f'Y_{k:04}.png').is_file()]
if missing:raise SystemExit(f'{len(missing)} of 816 images missing in {folder}. First missing frame {missing[0]}.')
subprocess.run(['ffmpeg','-n','-hide_banner','-framerate','24','-start_number','1','-i',str(folder/'Y_%04d.png'),
    '-i',str(root/'Film'/'Score.wav'),'-map','0:v','-map','1:a','-frames:v','816','-t','34',
    '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709',
    '-color_primaries','bt709','-c:v','libx264','-preset','slow','-crf','14',
    '-c:a','aac','-b:a','256k','-movflags','+faststart',str(out)],check=True)
