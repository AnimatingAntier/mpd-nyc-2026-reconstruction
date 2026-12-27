"""An offline preview made from the actual frames. No player, autoplay or network assets."""
from project_long import *
from assemble import CHAPTERS
from breakdown import NAMES,STEPS
from html import escape
def clock(k):
 m,r=divmod(k,24*60);s,f=divmod(r,24)
 return f'{m:02d}:{s:02d}:{f:02d}'
def main():
 imgs=['credit1','credit2']+['pair_'+k for k in ['0126','0205','0834','0947','1212','1541','1663']]
 shots=list(HERO)
 frames=['017','071','100','136','172','208']
 imgs+=['pass_'+n+'_'+f for n in shots for f in frames]
 for i in imgs:assert (PROOF/(i+'.jpg')).is_file(),i
 items=''.join(f'<li><time>{clock(k)}</time>{label}</li>' for k,label in CHAPTERS)
 docs=json.loads((BASE/'marks/sources.json').read_text('utf8'))
 credits='　·　'.join(f'<a href="{escape(v)}">{name}</a>' for name,v in zip(['Blender','Python','OpenCV','FFmpeg','NumPy','OpenGL'],[docs[key] for key in ['blender','python','opencv','ffmpeg','numpy','opengl']]))
 html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NYC 2026 · 长片静帧预览</title>
<style>
@font-face{font-family:mont;src:url('../三维重建/assets/fonts/Montserrat-LightItalic.otf')}
*{box-sizing:border-box}body{margin:auto;background:#080809;color:#dddce0;font:16px/1.7 'Microsoft YaHei',sans-serif;max-width:1344px;padding:52px 30px 84px}
header,h2{text-align:center}h1{font-weight:650;font-size:clamp(24px,3vw,43px);margin:10px 0 8px}h2{font-size:26px;margin:70px 0 12px}
h1,h2{letter-spacing:.04em;text-shadow:0 0 14px #fff2}a{color:inherit;text-decoration-color:#68676e;text-underline-offset:5px}
em{font:22px mont;letter-spacing:.015em}p{margin:8px 0;color:#b2b1b9}small{color:#96959f}
nav{display:flex;justify-content:center;gap:36px;margin:22px 0;font-size:15px}
img{width:100%;display:block;background:#000;aspect-ratio:16/9}
.row,ul{display:grid;gap:12px;grid-template-columns:1fr 1fr}ul{list-style:none;padding:0;grid-template-columns:repeat(3,1fr);font-size:15px;column-gap:36px}
li{padding:10px 0;border-bottom:1px solid #28282b}time{font:15px Consolas,monospace;margin-right:24px;color:#a0a0a7}
.controls{display:flex;gap:8px 24px;justify-content:center;flex-wrap:wrap;margin:12px 0 20px}
button{cursor:pointer;background:none;border:0;border-bottom:1px solid transparent;padding:8px 0;color:#8a8a94;font:inherit}
button[aria-pressed=true]{color:#fff;border-color:#fff}button:hover{color:#fff}
footer{border-top:1px solid #2d2d30;padding-top:26px;margin-top:68px;font-size:14px;line-height:2}
@media(max-width:850px){.row,ul{grid-template-columns:1fr}body{padding:36px 16px}.controls{font-size:14px;gap:3px 12px}nav{gap:14px}}
</style>
<header><em>Motion Plus Design NYC 2026</em>
<h1>长片静帧预览</h1><p>03:23.750　 /　3840 × 2160　 /　24 fps</p>
<small>本页只展示静帧，点击画面可以看大图。</small>
<nav><a href="#titles">两页署名</a><a href="#pair">同步对比</a><a href="#layers">分层渲染</a><a href="#chapters">章节</a></nav></header>
<div id="titles" class="row"><a href="review/credit1.jpg"><img src="review/credit1.jpg" alt="原作者与原作"></a><a href="review/credit2.jpg"><img src="review/credit2.jpg" alt="署名与制作工具"></a></div>
<h2 id="pair">同步对比</h2>
<div class="controls" id="ab"></div><a id="compL"><img id="comp" alt="上方原作，下方临摹"></a>
<h2 id="layers">分层渲染</h2>
<div class="controls" id="sets"></div><a id="passL"><img id="pass" alt="分层过程"></a><div class="controls" id="state"></div>
<h2 id="chapters">章节</h2><p style="text-align:center">时间码按分、秒、帧排列。每秒 24 帧。</p>
<ul>"""+items+"""</ul>
<footer>参考视频发布者　"""+AUTHOR+"""<br>原作　<a href='"""+ORIG_URL+"""'>"""+TITLE+"""</a>
<br>创作署名　"""+LABEL+"""<br>工具标志来源　"""+credits+"""<br><a href="../制作流程与镜头索引.html">三维重建与原始分镜索引</a></footer>
<script>
const root='review/',el=id=>document.getElementById(id);
function preview(id,name){const u=root+name+'.jpg';el(id).src=u;el(id+'L').href=u}
function group(id,titles,change,first){
 const menu=el(id);
 titles.forEach((name,j)=>{const b=document.createElement('button');b.textContent=name;menu.append(b);
 b.onclick=()=>{Array.from(menu.children).forEach(o=>o.setAttribute('aria-pressed',o===b));change(j)}});
 menu.children[first].click();
}
const ids=['03','28','37','45'],frames=['017','071','100','136','172','208'];
let n=0,f=1;function show(){preview('pass','pass_'+ids[n]+'_'+frames[f])}
group('ab',['03 悬桥','05 消防梯','23 鱼眼车阵','28 车阵全景','37 路牌','45 自由女神','48 片名'],j=>preview('comp','pair_'+['0126','0205','0834','0947','1212','1541','1663'][j]),3);
group('sets',['03 悬桥钢架','28 自行车阵','37 动态路牌','45 自由女神'],j=>{n=j;show()},0);
group('state',['装配中','完整灰模','深度通道','材质与灯光','光学合成','最终合成'],j=>{f=j;show()},1);
</script></html>"""
 (BASE/'长片索引与静音预览.html').write_text(html,encoding='utf8')
 print('Verified',len(imgs),'preview sources')
if __name__=='__main__':main()
