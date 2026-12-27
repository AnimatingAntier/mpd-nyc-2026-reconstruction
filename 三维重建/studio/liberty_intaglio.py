"""Portrait-specific return on the face casting, in local metres.
The softened jaw and the raised nose are separate three-axis sculpt
keys. Lip cuts and nostril lips follow the forged skin at rest."""
import numpy as np

def coining(v):
    x,y,z=np.moveaxis(v,-1,0)
    def lobe(c,h,w,b,skew=0.):
        return np.exp(-((x-c)/w)**2-((z-h-skew*(x-c))/b)**2)
    def smooth(t):
        q=np.clip(t,0.,1.);return q*q*(3.-2.*q)
    front=smooth((.082-y)/.647)
    # The far cheek has a vertical temple, a short external plane, and a
    # deeper undercut where it reaches the mouth. The chin turns inward.
    hollow=smooth((-x-.427)/.421)
    hinge=front*hollow*(.514+.486*smooth((1.394+x)/.543))
    jaw=hinge*(.79*lobe(-1.,-.73,.952,.736)+.63*lobe(-.986,-1.33,.592,.594))
    jaw+=.294*hollow*front*lobe(-1.242,-.174,.662,.432)
    j=np.stack([.099*jaw,.067*jaw,.029*jaw],axis=-1)
    # Narrow the tip in plan and move the nasal dorsum forward, preserving
    # the transition into the ridge between the eyes.
    root=front*lobe(-.013,.136,.181,.537)
    foot=front*lobe(-.039,-.456,.274,.312)
    bridge=front*lobe(.061,-.041,.073,.583,.266)
    ala=front*lobe(.263,-.522,.243,.102,.31)
    crease=front*lobe(.211,-.562,.168,.052,.186)
    tip=front*lobe(.009,-.418,.226,.424)
    n=np.stack([-.012*root+.082*foot-.007*ala-.024*x*tip,
                -.003*root+.013*foot-.019*bridge-.037*ala+.024*crease,
                .021*foot+.027*ala-.013*root+.012*tip],axis=-1)
    # A slightly asymmetric bow at the contact of the lips.
    mouth=front*lobe(.0,-1.173,.644,.312)
    a=front*lobe(-.038,-1.148,.271,.047,.041)
    b=front*lobe(.183,-1.285,.197,.072,.041)
    r=front*lobe(.297,-1.164,.136,.084,.073)
    lip=np.stack([-.058*mouth-.029*front*lobe(-.267,-1.134,.274,.219),
        -.019*mouth-.027*a-.019*b+.018*r,
        .018*mouth-.003*a+.04*r+.007*b],axis=-1)
    return j,n,lip

def copper(x,y,z):
    p=np.exp
    def swell(a,h,w,d,k=0.):
        return p(-((x-a)/w)**2-((z-h-k*(x-a))/d)**2)
    def field(a,b):
        t=np.clip((x-a)/(b-a),.0,1.);return t*t*(3.-2.*t)
    # Wet, lightly planished flats and the long, narrow nose shadow.
    spine=.103+.108*swell(.139,-.42,.589,.326)-.017*swell(.157,.227,.331,.36)
    side=field(spine+.007,spine+.039)*swell(.168,-.093,.172,.658)
    edge=p(-((x-spine+.029)/.036)**2-((z+.081)/.566)**4)
    glint=.146*edge+.274*swell(.091,.144,.081,.323,.451)
    glint+=.203*swell(.166,-.344,.046,.201,-.117)
    glint+=.163*swell(.121,-.221,.072,.323,-.173)
    glint+=.136*swell(.218,-.436,.112,.046,.294)
    glint+=.061*swell(.249,-.389,.08,.206,.41)+.119*swell(.152,-.431,.116,.101,.072)
    glint+=.073*swell(.343,-.311,.082,.026,.44)
    glint+=.029*swell(.198,.097,.116,.644,.569)
    glint+=.028*swell(-.187,-.303,.157,.352,-.236)
    glint+=.079*swell(-.064,.346,.115,.367,-.42)
    glint+=.181*swell(.08,-.361,.099,.217)+.149*swell(.039,-.49,.106,.076,-.243)
    glint+=.093*swell(.447,.661,.314,.067,.261)+.036*swell(.234,.714,.26,.209)
    glint+=.116*swell(-.649,.689,.482,.236,-.116)+.139*swell(-1.053,.673,.348,.104,.293)
    glint+=.104*swell(-.123,-1.137,.031,.046,.141)+.067*swell(-.057,-1.141,.071,.017,-.069)
    glint+=.076*swell(-.034,-1.272,.154,.059,.183)+.026*swell(.196,-1.291,.103,.056,.043)
    glint+=.089*swell(-.123,-1.003,.033,.086,-1.25)+.046*swell(.273,-.437,.113,.024,.441)
    glint+=.021*swell(.886,-.116,.264,.246,.511)
    shadow=.506*side+.468*swell(-.021,-.69,.296,.152)
    shadow+=.349*swell(-.091,-.411,.124,.267,-.141)
    shadow+=.187*swell(.176,-.36,.071,.241)
    shadow+=.164*swell(.111,.073,.097,.391,-.39)
    shadow+=.217*swell(-.164,.828,.476,.417)
    shadow+=.319*swell(-.403,.481,.326,.101,.291)
    shadow+=.42*swell(.068,-.61,.216,.079,.169)
    shadow+=.22*swell(-.661,.589,.43,.049,.113)
    shadow+=.058*swell(-.469,.77,.322,.137,.141)+.203*swell(.316,-1.191,.205,.202)
    shadow+=.607*swell(-.491,-1.554,.436,.329,.218)
    shadow+=.313*swell(.76,.761,.364,.231,.127)
    glint+=.117*swell(-.273,-1.191,.057,.099,.223)
    glint+=.094*swell(-.17,-1.232,.137,.061,.171)
    glint+=.083*swell(-.061,-1.111,.069,.014,-.11)
    glint+=.053*swell(-.102,-1.159,.061,.063,.114)
    # A narrow bright line hangs along the left chisel edge.
    glint+=.113*swell(.033,-.188,.047,.568,.253)
    glint+=.036*swell(-.754,1.011,.271,.446,.223)+.076*swell(.057,.813,.177,.338,-.11)
    glint+=.081*swell(.527,.653,.256,.049,.199)
    glint+=.082*swell(-.801,.689,.426,.021,.131)
    glint+=.057*swell(-.082,-.924,.046,.093,-.061)
    glint+=.062*swell(.091,-1.521,.249,.101,.091)+.18*swell(-.226,-1.681,.277,.234,.416)
    shadow+=.267*swell(.116,-.313,.173,.266,-.319)
    shadow+=.191*swell(.19,-.457,.197,.08,.317)
    shadow+=.174*swell(.167,.157,.078,.413,.229)
    shadow+=.254*swell(.261,.741,.134,.513,.279)
    shadow+=.491*swell(-.088,-1.108,.152,.106,.349)
    shadow+=.169*swell(.016,-1.393,.179,.058,-.07)
    shadow-=.137*swell(-.437,1.026,.643,.316,-.114)
    glint+=.277*swell(-.103,-1.61,.292,.241,.232)
    glint+=.136*swell(.082,-1.68,.191,.166,.077)
    glint+=.074*swell(.011,.929,.314,.447,.13)
    glint+=.06*swell(.713,.813,.206,.093,.209)
    glint+=.041*swell(.231,-.452,.094,.019,.489)
    glint+=.029*swell(.291,-.521,.114,.117,.337)
    glint+=.057*swell(.037,.077,.058,.567,.417)
    glint+=.067*swell(.157,-.441,.106,.127,.419)
    shadow+=.263*swell(-.746,.602,.34,.096,.19)
    shadow+=.163*swell(.178,-.181,.064,.451,-.191)
    shadow+=.051*swell(.091,-.449,.163,.109,.361)
    shadow+=.517*swell(-.073,-1.387,.434,.091,-.049)
    shadow+=.271*swell(.067,-1.24,.316,.139,.114)
    shadow-=.137*swell(-.224,-1.111,.113,.091,.1)
    glint+=.046*swell(-.176,-1.081,.081,.019,-.043)
    glint+=.082*swell(.07,.849,.191,.327,-.119)
    glint+=.042*swell(-.886,.223,.311,.211,.324)
    glint+=.053*swell(.031,-.457,.091,.151,.257)
    glint+=.084*swell(.012,-1.149,.124,.017,.031)
    glint+=.097*swell(-.072,-1.014,.066,.136,-.614)
    glint+=.083*swell(-.042,.346,.094,.217,-.214)
    glint+=.067*swell(-.807,.837,.241,.097,-.113)
    glint+=.037*swell(-.699,.134,.227,.213,-.051)
    glint+=.274*swell(.677,.703,.197,.017,.164)
    glint+=.104*swell(.19,.693,.166,.038,.367)
    glint+=.104*swell(-.608,.664,.227,.026,.164)
    shadow-=.136*swell(.091,-.154,.059,.376,.084)
    shadow+=.183*swell(.18,-.383,.051,.329,.067)
    shadow+=.164*swell(.068,-1.284,.334,.101,-.229)
    shadow+=.414*swell(-.91,.61,.367,.173,.216)
    glint+=.049*swell(.714,-.117,.214,.179,.147)
    glint+=.031*swell(.396,.053,.126,.103,.931)
    glint+=.067*swell(.247,-.406,.134,.041,.554)
    glint+=.096*swell(.189,-.267,.071,.381,.416)
    shadow-=.143*swell(.176,-.193,.079,.309,-.091)
    shadow+=.037*swell(.196,-.471,.13,.053,.267)
    shadow+=.097*swell(-.031,.91,.473,.367,.211)
    glint+=.081*swell(.279,.626,.141,.043,.244)
    glint+=.314*swell(.671,.722,.189,.018,.159)
    glint+=.036*swell(.507,.587,.281,.029,.204)
    glint+=.107*swell(-.133,-1.226,.081,.036,-.191)+.127*swell(.016,-1.144,.071,.013,.061)
    glint+=.079*swell(-.061,-.913,.027,.103,.191)
    glint+=.166*swell(.103,-.393,.081,.093,-.246)
    shadow-=.167*swell(.037,-1.161,.183,.079,.093)
    shadow+=.157*swell(-.406,-1.562,.333,.427,-.121)
    shadow+=.287*swell(.154,-.388,.057,.207,.239)
    shadow+=.19*swell(-.216,.934,.298,.187,.13)
    shadow+=.423*swell(.091,-1.531,.316,.071,.067)
    return glint,shadow

def orbital(x,z):
    # Fold the brow back into the base mesh before adding the rolled trim.
    a=(x+.797)/.569
    b=.739+.037*a-.135*a*a
    cap=np.exp(-(a**4))
    raised=.041*np.exp(-((z-b)/.163)**2)
    trace=.021*np.exp(-((z-b-.102)/.027)**2)
    lower=.048*np.exp(-((z-b+.117)/.067)**2)
    cup=.086*np.exp(-((x+1.042)/.339)**2-((z-.217)/.176)**2)
    flank=.172*np.exp(-((x+1.079)/.309)**2-((z-.541)/.291)**2)
    return cap*(raised-trace-lower*.58)+cup+flank
