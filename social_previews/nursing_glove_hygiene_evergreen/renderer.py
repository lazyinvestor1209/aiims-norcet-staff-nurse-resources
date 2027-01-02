"""Original stylized 3D clinical props, native EGL, no third-party media.
Illustrative educational sequencing only (not clinical technique/simulation).
"""
import math
import numpy as np
from PIL import Image,ImageDraw
from social_previews.nursing_crpf_20270102.renderer import Renderer as Base,unit,smooth
def sphere(segments=32,rings=20):
 data=[]
 def vertex(j,k):
  a=2*math.pi*j/segments;b=math.pi*k/rings
  v=(math.sin(b)*math.cos(a),math.sin(b)*math.sin(a),math.cos(b))
  return (*v,*v)
 for k in range(rings):
  for j in range(segments):
   v=[vertex(j,k),vertex(j+1,k),vertex(j+1,k+1),vertex(j,k+1)]
   data.extend(v[q] for q in (0,1,2,0,2,3))
 return np.asarray(data,np.float32)
class Renderer(Base):
 def __init__(self,w=1080,h=1920):
  super().__init__(w,h);self.upload("sphere",sphere())
 def hand(self,x,y,z,gloved=True,angle=0,detached=False,scale=1.):
  # Root rotations in worktop plane; recognizable palm, thumb and four
  # unequal rounded fingers. Qualitative model, not clinical anatomy.
  col=(.06,.40,.63) if gloved else (.54,.30,.20)
  def ob(p,s,a=0,c=col):
   xx,yy,zz=(k*scale for k in p)
   q=(x+xx*math.cos(angle)-yy*math.sin(angle),y+xx*math.sin(angle)+yy*math.cos(angle),z+zz)
   self.object("sphere",q,tuple(k*scale for k in s),c,angle+a,metal=.12 if gloved else 0)
  ob((0,-.56,0),(.26,.42,.17));ob((0,-.05,0),(.40,.51,.19));ob((0,.31,0),(.40,.25,.17))
  for xx,ll,rr in [(-.30,.57,.092),(-.10,.78,.106),(.106,.74,.10),(.30,.53,.082)]:
   ob((xx,.35+ll*.48,0),(rr,ll*.54,.105))
  ob((-.43,.15,-.015),(.14,.35,.13),.52)
  ob((0,-.83,0),(.31,.14,.19),0,(.035,.24,.39) if gloved else col)
  if not detached:ob((0,-1.04,-.015),(.31,.3,.18),0,(.025,.12,.16))
 def pump(self,x,y,u=0):
  white=(.82,.91,.90);teal=(.12,.51,.55)
  self.object("box",(x,y,.40),(.28,.24,.39),teal)
  self.object("box",(x,y-.245,.42),(.22,.014,.19),white)
  self.object("cyl",(x,y,.85),(.11,.11,.08),white)
  self.object("cyl",(x,y,.97-.06*u),(.055,.055,.09),white)
  self.object("box",(x,y-.10,1.05-.06*u),(.14,.19,.056),white)
  self.object("box",(x,y-.27,1.015-.06*u),(.09,.06,.025),white)
 def tray(self,x,y,used=False):
  metal=(.52,.64,.68)
  self.object("box",(x,y,.09),(.59,.51,.07),metal,metal=.73)
  for dx in (-.57,.57):self.object("box",(x+dx,y,.17),(.045,.51,.075),metal,metal=.73)
  for dy in (-.49,.49):self.object("box",(x,y+dy,.17),(.56,.04,.075),metal,metal=.73)
  for i in range(3):
   self.object("box",(x+.035*i,y-.03*i,.18+.027*i),(.37,.33,.018),(.80,.85,.82) if used else (.86,.94,.92),.10*i)
  if used:self.object("sphere",(x+.09,y+.08,.272),(.19,.11,.014),(.28,.12,.064))
  else:self.object("box",(x,y,.28),(.25,.075,.006),(.09,.44,.46),.1)
 def bin(self,x,y):
  teal=(.11,.43,.47)
  self.object("box",(x,y,.09),(.49,.45,.08),teal)
  for dx in (-.45,.45):self.object("box",(x+dx,y,.42),(.045,.45,.35),teal)
  for dy in (-.41,.41):self.object("box",(x,y+dy,.42),(.45,.045,.35),teal)
  self.object("box",(x,y-.457,.48),(.28,.012,.13),(.86,.92,.89))
 def image(self,i,p):
  if i not in range(5) or not 0<=p<=1:raise ValueError("invalid scene")
  w,h=self.w,self.h;u=smooth(p);self.viewport(0,0,w,h);self.clearColor(.035,.075,.09,1);self.clear(0x4100)
  eye=np.array([2.15-.52*u,-4.8,6.1]);target=np.array([0,0,.30]);fwd=unit(eye-target);right=unit(np.cross([0,0,1],fwd));up=np.cross(fwd,right)
  view=np.eye(4,dtype=np.float32);view[:3,:3]=[right,up,fwd];view[:3,3]=-view[:3,:3]@eye
  width=3.5-.08*u;proj=np.diag([2/width,2/(width*h/w),-.065,1]).astype(np.float32)
  self.setmat("uVP",proj@view);self.u3(self.loc["uEye"],*eye)
  self.object("box",(0,0,-.14),(8,8,.13),(.103,.19,.22))
  if i==0:
   self.tray(.72,.78);self.pump(-.94,.82);self.hand(.0,-.80+.28*u,.49,True,-.14)
  elif i==1:
   self.pump(-.55,.55,smooth(min(1,p*3))*(1-smooth(max(0,p*3-2))));self.tray(.90,.85)
   self.hand(-.15,-.69+.21*u,.43,False,.17)
  elif i==2:
   self.tray(-.65,.64,True);self.tray(.80,.69)
   self.hand(-.54,-.35-.45*u,.48+.09*u,True,.08)
  elif i==3:
   self.bin(-.78,.65);self.pump(.81,.65);self.hand(-.78,.61,.82-.22*u,True,.2,detached=True,scale=.35)
  else:
   # Sink and faucet, soap dispenser, spare gloves; no technique demonstration.
   metal=(.57,.69,.75)
   self.object("box",(-.45,.50,.12),(.73,.64,.09),metal,metal=.8)
   self.object("box",(-.45,.50,.23),(.52,.42,.015),(.13,.26,.32))
   self.object("cyl",(-.45,1.0,.55),(.072,.072,.35),metal,metal=.8)
   self.object("box",(-.45,.85,.91),(.072,.20,.068),metal,metal=.8)
   self.object("box",(-.45,.65,.85),(.068,.066,.078),metal,metal=.8)
   self.pump(.72,.77);self.hand(.40,-.58,.20+.03*u,True,-.14,detached=True,scale=.65)
  self.read(0,0,w,h,0x1908,0x1401,self.drawbuf.ctypes.data)
  if self.getErr()!=0:raise RuntimeError("GL_RENDER_FAILED")
  im=Image.fromarray(self.drawbuf[::-1,:,:3].copy(),"RGB")
  d=ImageDraw.Draw(im);s=w/1080
  def t(txt,x,y,sz,color=(243,249,248),bold=True):
   d.text((x*s,y*s),txt,font=self.font(sz,bold),fill=color,anchor="lt")
  mint=(112,237,216);grey=(194,215,216);gold=(255,199,110)
  t("JustMockAI",64,65,27,grey,False)
  labels=[
   ("GLOVES ON?","Still need clean hands?", "A common nursing mistake"),
   ("MOMENT 2","Before aseptic care","Hand hygiene first"),
   ("DIRTY TO CLEAN","Do not carry germs","Same patient, different sites"),
   ("CHANGE GLOVES","Clean your hands","New gloves if indicated"),
   ("BEFORE + AFTER","Gloves are not enough","Visible dirt? Soap and water")]
  a,b,c=labels[i];t(a,64,164,49,mint);t(b,64,251,52);t(c,64,1380,36,gold)
  return im
