"""Bronze portrait. Local coordinates in metres. Continuous relief and
separate cast details for the nose, orbit, mouth and patina. The height
function is shared by the closed head, eyelashes, trim and cheek decals.
No shell copies or image projection. Z is measured from the eye datum.
"""
import numpy as np
from rig import *
from liberty_chisel import BONE as RIDGE,planes
def arch(ax):
    q=np.exp(-((ax-.678)/.436)**2)
    return .529+.096*q-.109*np.clip((ax-.966)/.464,0.,1.)**1.59
def form(x,z,profiles,transit):
    ax=np.abs(x)
    def rise(c,k,w,h):return np.exp(-((ax-c)/w)**2-((z-k)/h)**2)
    def slash(c,k,w,h,a):return np.exp(-((ax-c)/w)**2-((z-k-a*(ax-c))/h)**2)
    x1=ax-.669
    # The inside corner undercuts the bridge. A convex orbital block rises
    # like a shelf at the upper lid, with a shallower tear trough below.
    r=x1/.534;s=(z-.26-.045*x1)/.349
    orbit=-.472*np.exp(-.974*(r*r+s*s)**1.29)
    orbit-=.058*rise(.396,.213,.263,.279)
    orbit-=.045*rise(1.081,.35,.36,.284)
    orbit+=.027*rise(.783,-.15,.44,.132)
    orbit-=.013*slash(.712,-.103,.291,.026,-.082)
    orbit-=.024*rise(1.317,.403,.24,.491)
    # Two notches divide each eyebrow from the forehead. A raised arris
    # catches light on the side nearest the nose.
    ridge_z=arch(ax)
    t=z-ridge_z
    lid=np.exp(-((ax-.68)/.546)**4)
    ridge=.172*np.exp(-((t-.017)/.154)**2)*lid
    ridge+=.027*np.exp(-((t-.021)/.053)**2)*lid
    ridge-=.013*np.exp(-((t-.11)/.043)**2)*lid
    ridge+=.066*rise(.611,.839,.705,.298)+.064*rise(.331,.729,.149,.239)
    ridge+=.018*rise(.16,.786,.161,.141)-.026*rise(.111,.917,.086,.224)
    ridge+=.027*rise(.226,1.239,.231,.379)
    ridge+=.181*np.exp(-((x+.907)/.374)**2-((z-.67)/.183)**2)
    ridge+=.064*np.exp(-((x+.961)/.393)**2-((z-.911)/.498)**2)
    ridge-=.006*slash(.348,.761,.152,.036,-.543)
    ridge+=.023*slash(.554,.799,.207,.061,.087)
    # Broad planar cheeks. The far side turns early into the cast jaw.
    cheek=.059*rise(.842,-.231,.586,.41)+.049*rise(.641,-.489,.603,.394)
    cheek+=.039*np.exp(-((x+.946)/.397)**2-((z+.281)/.379)**2)
    cheek+=.081*np.exp(-((x+1.014)/.361)**2-((z+.747)/.397)**2)
    cheek+=.018*rise(1.127,-.331,.217,.303)-.029*rise(.97,-.922,.311,.443)
    cheek+=.056*rise(.801,-.84,.421,.144)
    cheek+=.028*rise(.312,-1.017,.448,.317)
    cheek+=.026*rise(.0,-1.251,.487,.217)-.055*rise(.482,-1.258,.171,.19)
    cheek+=.029*rise(.391,-.981,.245,.24)
    cheek+=.012*rise(.152,-1.49,.359,.162)
    cheek-=.057*rise(.111,-1.629,.441,.157)
    cheek+=.071*rise(.0,-1.874,.513,.301)
    crease=.394-.347*(.794+z)
    cheek-=.015*np.exp(-((ax-crease)/.048)**2-((z+.961)/.223)**2)
    cheek+=.032*slash(.111,-.994,.069,.169,-.28)-.043*rise(.0,-.997,.063,.129)
    cheek+=.056*rise(.291,-1.327,.316,.188)
    cheek+=.069*rise(.782,-.709,.371,.452)
    cheek-=.032*rise(.342,-.938,.069,.121)
    ridge*=1.-.178*rise(.48,.623,.771,.233)
    cheek-=.112*rise(.793,-.696,.339,.531)
    cheek-=.069*np.exp(-((x+.356)/.388)**2-((z+.591)/.396)**2)
    cheek+=.047*rise(.054,-.916,.271,.177)
    cheek-=.036*rise(.163,-1.26,.159,.174)
    cheek-=.073*np.exp(-((x+.812)/.522)**2-((z+.641)/.562)**2)
    cheek+=.037*rise(.056,-1.052,.174,.186)
    cheek-=.036*rise(.171,-.979,.099,.12)
    return planes(x,z,profiles,transit,orbit,ridge,cheek)

def mouth_position(u):
    return -1.161+.021*np.exp(-((np.abs(u)-.387)/.253)**2)-.019*np.exp(-(u/.327)**2)-.046*u*u-.001*u
def mouth_surfaces(x,z):
    # The rolled lips and chin join the cheek on the same quad shell.
    u=np.clip(x/.451,-1.,1.);q=np.clip(1.-(x/.451)**2,0.,1.)
    level=mouth_position(u);t=z-level
    above=q**.638*(.058+.027*np.exp(-((np.abs(u)-.25)/.297)**2))*np.exp(-((t-.067)/.093)**2)
    below=q**.687*.142*np.exp(-((t+.123)/.118)**2)
    seam=-q**.587*.039*np.exp(-(t/.031)**2)
    philtrum=.029*np.exp(-((np.abs(x)-.094)/.041)**2-((z+1.029)/.113)**2)
    return above,below,seam,philtrum
def relief_keys(head,v,x,z,att,key):
    ax=np.abs(x)
    def region(p,q,w,h):return np.exp(-((ax-p)/w)**2-((z-q)/h)**2)*att
    jog=np.zeros_like(v)
    jog[:,:,0]=.064*np.sign(x)*region(.204,-.354,.135,.561)
    key(head,'Ridge   /   鼻骨宽度',v,jog)
    jog=np.zeros_like(v);jog[:,:,2]=.055*region(.078,-.748,.231,.24)
    jog[:,:,1]=-.041*region(.0,-.704,.251,.183)
    key(head,'Tip   /   鼻尖翘度',v,jog)
    jog=np.zeros_like(v);jog[:,:,1]=-.108*region(.306,-.669,.099,.131)
    jog[:,:,0]=.039*np.sign(x)*region(.331,-.651,.119,.156)
    key(head,'Ala   /   鼻翼与鼻孔',v,jog)
    jog=np.zeros_like(v);jog[:,:,1]=-.079*region(.111,-1.807,.466,.268)
    key(head,'Chin   /   颏唇沟',v,jog)
    jog=np.zeros_like(v);jog[:,:,2]=.051*region(.62,.621,.437,.256)
    key(head,'Brow height   /   眉弓高度',v,jog)
def patina(o,v,x,z,att):
    # Vertex attributes describe the wear pattern on the deep planes.
    # In shadow the leaded copper is much less polished than the thin ridges.
    ax=np.abs(x)
    def spot(a,b,w,h):return np.exp(-((x-a)/w)**2-((z-b)/h)**2)*att
    wear=np.ones_like(x)
    wear-=.943*spot(.247,-.19,.211,.611)
    wear-=.916*spot(.352,-.696,.296,.25)
    wear-=.467*spot(.327,.311,.217,.329)
    wear-=.541*spot(-.598,.298,.386,.224)
    wear-=.34*spot(-.681,.539,.51,.096)
    wear-=.321*spot(.52,.343,.37,.168)
    wear-=.486*spot(1.164,.39,.475,.21)
    wear-=.518*spot(-1.036,-.258,.392,.534)
    wear-=.176*spot(.579,-.849,.634,.274)
    wear+=.317*spot(-.039,-1.41,.391,.334)
    wear-=.417*spot(.656,-1.306,.23,.533)
    wear+=.196*spot(.133,-.973,.17,.101)
    wear+=.397*spot(-.073,-.211,.09,.738)
    wear+=.38*spot(.54,.66,.57,.157)
    wear+=.427*spot(.587,-.152,.228,.204)
    wear-=.417*spot(-.111,-1.367,.368,.11)
    wear+=.116*spot(.137,.808,.474,.14)
    wear-=.282*spot(.617,-1.642,.372,.613)
    wear-=.971*spot(-.341,1.732,.812,.294)
    wear-=.439*spot(.043,-1.756,.356,.133)
    wear-=.27*spot(-.081,-.748,.114,.187)
    wear=np.clip(wear,.047,1.261)
    a=o.data.attributes.new('Copper wear','FLOAT','POINT')
    a.data.foreach_set('value',np.ascontiguousarray(wear,dtype='f').ravel())
    metal=o.data.materials[0].copy();metal.name='Bronze   /   planes of the portrait'
    o.data.materials[0]=metal
    nt=metal.node_tree;bs=bsdf(metal)
    a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='Copper wear';a.location=(-467,-513);a.label='Copper wear'
    h=nt.nodes.new('ShaderNodeMixRGB');h.location=(-109,423);h.label='Side wall oxide'
    h.blend_type='MULTIPLY';h.inputs[0].default_value=.943
    src=bs.inputs['Base Color'].links[0].from_socket
    nt.links.new(src,h.inputs[1]);nt.links.new(a.outputs['Fac'],h.inputs[2]);nt.links.new(h.outputs[0],bs.inputs['Base Color'])
    nt.links.new(a.outputs['Fac'],bs.inputs['Coat Tint'])
    bs.location=(263,253)
