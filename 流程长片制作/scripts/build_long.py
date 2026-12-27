"""Offline rebuild with an explicit fresh name. Never launches a player."""
from project_long import *
import argparse
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--output',required=True,help='A new MP4 basename, written beside the signed-off master')
 p.add_argument('--rebuild-models',action='store_true',help='Re-render the nine Blender collection groups for each scene')
 p.add_argument('--cpu-check',action='store_true',help='Use CPU for the final decode instead of NVDEC')
 args=p.parse_args()
 if Path(args.output).name!=args.output or Path(args.output).suffix.lower()!='.mp4' or (ROOT/args.output).exists():
  p.error('Choose an unused MP4 filename with no folders')
 os.environ['NYC_LONG_NAME']=args.output
 code=Path(__file__).resolve().parent
 def run(script,*args):
  sp.run([sys.executable,'-B','-u',str(code/(script+'.py')),*args],check=True)
 for f in (MASTER,REF,CG/'audio/02_Mix.wav',TEN/'00/0000.planes'):
  if not f.is_file():raise FileNotFoundError(f'Provide local media and rebuild the master first. Missing {f}')
 if args.rebuild_models or not all((LAYERS/n/f'geometry_{i:02d}.png').is_file() for n in HERO for i in range(9)):
  sp.run([BL,'-b','--factory-startup','-noaudio','--python-exit-code','7','-P',str(code/'model_passes.py'),'--'],check=True)
 run('light_passes')
 run('credits')
 run('pair')
 run('breakdown')
 run('score')
 run('guide')
 run('quality','ref')
 run('assemble')
 run('quality',*(['--cpu'] if args.cpu_check else []))
if __name__=='__main__':main()
