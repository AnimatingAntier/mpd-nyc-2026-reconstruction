"""Local import path. No downloads or changes to the machine or the global interpreter."""
import os,sys,shutil
from pathlib import Path
STUDIO=Path(__file__).resolve().parent
ART=STUDIO.parent
RUNTIME=ART/'runtime'
sys.dont_write_bytecode=True
os.environ.setdefault('PYTHONUTF8','1')
os.environ.setdefault('PYTHONDONTWRITEBYTECODE','1')
os.environ.setdefault('OPENCV_IO_ENABLE_OPENEXR','1')
os.environ.setdefault('NYC_VFX_REQUIRED','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
for d in [RUNTIME/('py%d%d'%sys.version_info[:2]),RUNTIME/'packages']:
    if d.is_dir():
        if str(d) not in sys.path:sys.path.insert(0,str(d))
        paths=os.environ.get('PYTHONPATH','').split(os.pathsep)
        if str(d) not in paths:os.environ['PYTHONPATH']=os.pathsep.join([str(d)]+[p for p in paths if p])
def tool(var,fallback):
    v=os.environ.get(var)
    if v:return v
    return shutil.which(fallback) or fallback
FF=tool('NYC_FFMPEG','ffmpeg')
BL=tool('NYC_BLENDER','blender')
os.environ.setdefault('NYC_FFMPEG',FF)
os.environ.setdefault('NYC_BLENDER',BL)
def scene_file(n):
    if n=='00':return ART/'opening/01_Bell_Array.blend'
    if n.isdigit() and 1<=int(n)<=48:return ART/'scenes'/(n+'.blend')
    return ART/'comps/credits.json'
def folders():
    return ART/'renders',ART/'comps',ART/'audio',ART/'review',ART/'delivery'
def python():
    exe=Path(sys.executable)
    return str(exe.with_name('python.exe')) if exe.stem.lower()=='pythonw' else str(exe)
