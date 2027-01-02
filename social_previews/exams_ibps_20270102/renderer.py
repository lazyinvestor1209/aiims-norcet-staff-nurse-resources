"""Original generic bank/recruitment news props, projected native 3D geometry.

Not official bank or website replica. Source text only as separate clean labels.
No provider or publish. Runtime constructs a new frame at measured scene time.
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont

NAVY=(13,21,36);INK=(31,43,64);PAPER=(210,217,219);GOLD=(215,174,82);MINT=(89,209,180)
FACE=((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))
BASE=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],float)
def box(pos,size,col,angle=0):
    p=BASE*np.array(size);a=math.radians(angle);r=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
    return [(q,col) for q in (p@r.T+pos)[np.array(FACE)]]
def cylinder(pos,r,h,col,n=18):
    a=np.linspace(0,2*math.pi,n,endpoint=False)
    xy=np.column_stack((np.cos(a)*r+pos[0],np.sin(a)*r+pos[1]))
    lo=np.column_stack((xy,np.full(n,pos[2]-h/2)));hi=np.column_stack((xy,np.full(n,pos[2]+h/2)))
    return [(np.array([lo[i],lo[(i+1)%n],hi[(i+1)%n],hi[i]]),col) for i in range(n)]+[(hi,col),(lo,col)]
def prism_tri(col):
    a=np.array([[-1.18,-.68,1.66],[1.18,-.68,1.66],[0,-.68,2.11]])
    b=a+np.array([0,1.36,0])
    return [(a,col),(b,col)]+[(np.array([a[i],a[(i+1)%3],b[(i+1)%3],b[i]]),col) for i in range(3)]
def bank():
    p=box((0,0,.09),(1.45,.83,.10),INK)+box((0,0,.22),(1.27,.72,.075),PAPER)
    p+=box((0,.2,.89),(1.03,.41,.64),(143,160,170))
    for x in (-.82,-.27,.27,.82):
        p+=cylinder((x,-.61,.91),.09,1.22,PAPER)+box((x,-.61,.33),(.13,.13,.07),GOLD)+box((x,-.61,1.52),(.13,.13,.065),GOLD)
    p+=box((0,0,1.60),(1.22,.74,.06),PAPER)+prism_tri(GOLD)
    p+=box((0,-.225,.74),(.25,.035,.40),(28,57,76))
    return p
def papers(p):
    out=[]
    for i in range(3):out+=box((.42,-.10,.13+i*.095),(.88,.62,.045),PAPER,-10+i*6+3*p)
    for i in range(4):out+=box((.34,-.38+.15*i,.43),(.61,.018,.013),(77,105,123),2+3*p)
    out+=box((.20,.42,.44),(.35,.047,.02),MINT,2+3*p)
    return out
def phone(p,locked=False):
    base=box((0,0,.16),(.66,1.01,.10),INK)+box((0,0,.27),(.59,.91,.018),(167,185,193))
    out=[]
    if locked:
        out+=box((0,-.12,.32),(.22,.25,.045),GOLD)
        for x in (-.14,.14):out+=box((x,.21,.33),(.045,.14,.045),GOLD)
        out+=box((0,.35,.33),(.14,.045,.045),GOLD)
    else:
        for i in range(4):out+=box((0,.58-.25*i,.32),(.48,.05,.012),MINT if i==min(3,int(p*4)) else (71,105,126))
    return (base,out)
def calendar():
    out=box((-.62,0,.17),(.54,.74,.11),INK)+box((-.62,0,.30),(.48,.67,.025),PAPER)
    out+=box((-.62,.47,.34),(.48,.16,.015),GOLD)
    for i in range(3):
        for j in range(3):out+=box((-.93+j*.29,-.14-i*.16,.34),(.08,.055,.012),MINT if i==2 and j==2 else (124,149,163))
    return out
def unit(a):return a/max(np.linalg.norm(a),1e-9)
class Renderer:
 def __init__(self,width=1080,height=1920):
    if width*16!=height*9 or width not in (360,720,1080):raise ValueError("native portrait required")
    self.w=width;self.h=height
    sky=np.zeros((height,width,3),np.uint8)
    for y in range(height):
        q=y/(height-1);sky[y,:,0]=int(11+13*q);sky[y,:,1]=int(22+22*q);sky[y,:,2]=int(38+28*q)
    self.bg=Image.fromarray(sky)
 @lru_cache(None)
 def font(self,size,bold=True):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if bold else "")+".ttf",round(size*self.w/1080))
 def image(self,scene,p):
    if type(scene) is not int or scene not in range(5) or not 0<=p<=1:raise ValueError("scene bounds")
    w,h=self.w,self.h;p=p*p*(3-2*p)
    im=self.bg.copy();d=ImageDraw.Draw(im)
    # Original props are actual 3D positions with changing camera view, not
    # screen-card movement. Orthographic-like mild perspective.
    eye=np.array([2.7-.7*p,-5.9+0.1*p,5.2]);target=np.array([0.,0.,.72])
    f=unit(target-eye);r=unit(np.cross(f,[0.,0.,1.]));u=np.cross(r,f)
    def project(q):
        q=np.array(q)-eye;z=q@f
        zoom=1.58 if scene in (0,1) else 1.96
        return np.column_stack((w/2+w*zoom*(q@r)/z,h*.49-w*zoom*(q@u)/z)),z
    def shade(q,col):
        normal=unit(np.cross(q[1]-q[0],q[2]-q[0]));light=unit(np.array([-.6,-.5,1.]))
        # Double sided material preview; soft orientation-based contrast.
        k=.75+.25*abs(float(normal@light));return tuple(int(x*k) for x in col)
    if scene in (0,1):groups=(bank(),)
    elif scene==2:groups=phone(p)
    elif scene==3:groups=phone(p,True)
    else:groups=(calendar(),papers(p))
    # Screen ornaments are explicitly in front of the physical handset.
    # Sort each original disjoint surface group back-to-front; the top
    # screen layer is drawn last, not accidentally buried in its base.
    d.ellipse((w*.21,h*.59,w*.79,h*.68),fill=(14,23,37))
    for props in groups:
        rows=[]
        for q,col in props:
            pix,z=project(q);rows.append((z.mean(),pix,shade(q,col)))
        for _,pix,col in sorted(rows,key=lambda x:x[0],reverse=True):d.polygon([tuple(x) for x in pix],fill=col)
    label=[
       ("IBPS RRBs XIV","31 DEC 2026","Office Assistants • reserve list"),
       ("Regional Rural Banks","Not Railway RRB",""),
       ("ibps.in","CRP RRBs → XIV","Office Assistants"),
       ("Check privately","Verify HTTPS before login",""),
       ("Provisional allotment","Not final joining letter",""),
    ][scene]
    # Short relevant source labels, no tech badges/footer or fake subtitles.
    for i,(s,yy,sz) in enumerate(zip(label,(165,278,1380),(86,55,42))):
        if not s:continue
        font=self.font(sz);limit=w*.91
        while d.textlength(s,font=font)>limit and sz>24:sz-=2;font=self.font(sz)
        d.text((w/2,h*yy/1920),s,font=font,fill=(242,246,249) if i!=1 else (123,232,206),anchor="mm")
    return im
