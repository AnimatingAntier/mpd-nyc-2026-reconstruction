"""Sources used only to obtain the vector artwork, not needed at render time."""
from pathlib import Path
import urllib.request as ur, json,concurrent.futures as cf
base=Path(__file__).resolve().parents[1]
out=base/'marks';out.mkdir(exist_ok=True)
sites={
 'blender':['https://download.blender.org/branding/blender_logo.svg','https://upload.wikimedia.org/wikipedia/commons/0/0c/Blender_logo_no_text.svg','https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/blender/blender-original.svg'],
 'python':['https://www.python.org/static/community_logos/python-logo-generic.svg'],
 'opencv':['https://raw.githubusercontent.com/opencv/opencv/4.x/doc/opencv-logo.svg','https://raw.githubusercontent.com/opencv/opencv/4.x/doc/opencv-logo-white.svg','https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/opencv/opencv-original-wordmark.svg'],
 'ffmpeg':['https://upload.wikimedia.org/wikipedia/commons/5/5f/FFmpeg_Logo_new.svg','https://cdn.jsdelivr.net/gh/simple-icons/simple-icons@develop/icons/ffmpeg.svg'],
 'numpy':['https://raw.githubusercontent.com/numpy/numpy.org/main/static/images/logo.svg','https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/numpy/numpy-original-wordmark.svg'],
 'opengl':['https://www.khronos.org/assets/images/api_logos/opengl.svg','https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/opengl/opengl-original.svg']}
def fetch(it):
 key,urls=it
 for url in urls:
  try:
   data=ur.urlopen(ur.Request(url,headers={'user-agent':'VideoCredits/1.0'}),timeout=12).read()
   if b'<svg' not in data[:2500] or len(data)>2*10**6:continue
   print(key,len(data),url,flush=True);(out/f'{key}.svg').write_bytes(data);return key,url
  except Exception as e:print(key,str(e),flush=True)
 return key,None
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6) as p:refs=dict(p.map(fetch,sites.items()))
 (out/'sources.json').write_text(json.dumps(refs,indent=2),encoding='utf8')
