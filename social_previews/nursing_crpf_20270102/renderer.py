"""Original CRPF nursing recruitment scene renderer, native EGL/GLES3 rasterization.
No provider/API/media fetch, no logo, no borrowed media, no publication. Each frame
uses original 3D geometry and a new projected pose. Captions are added after measured
speech; this layer displays only essential source facts and a small signature.
"""
import ctypes as C, ctypes.util as U, math, os, sys, time, json, subprocess
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont

D=Path(__file__).resolve().parent
VP=C.c_void_p; I=C.c_int; UI=C.c_uint; F=C.c_float; B=C.c_ubyte; P=C.POINTER
def bind(lib,name,ret,args):
 x=getattr(lib,name);x.restype=ret;x.argtypes=args;return x
def unit(x):
 x=np.asarray(x,dtype=np.float32);return x/max(1e-8,np.linalg.norm(x))
def smooth(x):
 x=float(np.clip(x,0,1));return x*x*(3-2*x)
def translation(x,y,z):
 M=np.eye(4,dtype=np.float32);M[:3,3]=[x,y,z];return M
def rz(a):
 c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1]],np.float32)
def sc(x,y,z):return np.diag([x,y,z,1]).astype(np.float32)
def box():
 faces=[([1,0,0],[(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)]),([-1,0,0],[(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)]),([0,1,0],[(-1,1,-1),(1,1,-1),(1,1,1),(-1,1,1)]),([0,-1,0],[(1,-1,-1),(-1,-1,-1),(-1,-1,1),(1,-1,1)]),([0,0,1],[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]),([0,0,-1],[(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)])]
 return np.asarray([(*vs[j],*n) for n,vs in faces for j in (0,1,2,0,2,3)],np.float32)
def cylinder(n=64):
 data=[]
 for j in range(n):
  a,b=2*np.pi*j/n,2*np.pi*(j+1)/n
  pa,pb=np.array([np.cos(a),np.sin(a),0]),np.array([np.cos(b),np.sin(b),0])
  vs=[pa+[0,0,-1],pb+[0,0,-1],pb+[0,0,1],pa+[0,0,1]]
  for k in (0,1,2,0,2,3):data.append((*vs[k],*(pa if k in (0,3) else pb)))
  for z in (-1,1):
   for p in ([0,0,z],pa+[0,0,z],pb+[0,0,z]):data.append((*p,0,0,z))
 return np.asarray(data,np.float32)
def spline(points,n=10):
 pts=np.array(points,np.float32);ext=np.vstack([pts[0],pts,pts[-1]])
 out=[]
 for i in range(1,len(ext)-2):
  a,b,c,d=ext[i-1:i+3]
  for t in np.linspace(0,1,n,endpoint=False):out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 out.append(pts[-1]);return np.array(out)
def tube(points,r,steps=18):
 pts=np.asarray(points,np.float32);rings=[]
 for j,p in enumerate(pts):
  t=unit(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)])
  v=unit(np.cross(t,[0,0,1]));w=unit(np.cross(t,v))
  rings.append([(p+r*(math.cos(a)*v+math.sin(a)*w),math.cos(a)*v+math.sin(a)*w) for a in np.linspace(0,2*np.pi,steps,endpoint=False)])
 dat=[]
 for j in range(len(rings)-1):
  for k in range(steps):
   b=(k+1)%steps;corners=[rings[j][k],rings[j+1][k],rings[j+1][b],rings[j][b]]
   for q in (0,1,2,0,2,3):p,n=corners[q];dat.append((*p,*n))
 return np.asarray(dat,np.float32)
class Renderer:
 def __init__(self,w=1080,h=1920):
  if w*16!=h*9 or not 270<=w<=1080:raise ValueError('portrait native dimensions')
  self.w,self.h=w,h;self.E=C.CDLL(U.find_library('EGL'));self.G=C.CDLL(U.find_library('GLESv2'))
  E=self.E;G=self.G;d=bind(E,'eglGetPlatformDisplay',VP,[UI,VP,VP])(0x31DD,None,None);major=I();minor=I()
  if not d or not bind(E,'eglInitialize',UI,[VP,P(I),P(I)])(d,C.byref(major),C.byref(minor)):raise RuntimeError('EGL_INIT_FAILED')
  if not bind(E,'eglBindAPI',UI,[UI])(0x30A0):raise RuntimeError('EGL_API_FAILED')
  cfg=VP();n=I();attrs=(I*17)(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3038,0,0)
  if not bind(E,'eglChooseConfig',UI,[VP,P(I),P(VP),I,P(I)])(d,attrs,C.byref(cfg),1,C.byref(n)) or n.value!=1:raise RuntimeError('EGL_CONFIG_FAILED')
  surf=bind(E,'eglCreatePbufferSurface',VP,[VP,VP,P(I)])(d,cfg,(I*5)(0x3057,w,0x3056,h,0x3038));ctx=bind(E,'eglCreateContext',VP,[VP,VP,VP,P(I)])(d,cfg,None,(I*3)(0x3098,3,0x3038))
  if not surf or not ctx or not bind(E,'eglMakeCurrent',UI,[VP,VP,VP,VP])(d,surf,surf,ctx):raise RuntimeError('EGL_CONTEXT_FAILED')
  self.d,self.surf,self.ctx=d,surf,ctx
  def g(name,ret,args):return bind(G,'gl'+name,ret,args)
  self.gl=g;self.getErr=g('GetError',UI,[])
  self.get_render=g('GetString',C.c_char_p,[UI])(0x1F01).decode()
  self.mesh={}
  cs=g('CreateShader',UI,[UI]);ss=g('ShaderSource',None,[UI,I,P(C.c_char_p),P(I)]);co=g('CompileShader',None,[UI]);gs=g('GetShaderiv',None,[UI,UI,P(I)]);sl=g('GetShaderInfoLog',None,[UI,I,P(I),C.c_char_p])
  cp=g('CreateProgram',UI,[]);attach=g('AttachShader',None,[UI,UI]);link=g('LinkProgram',None,[UI]);gp=g('GetProgramiv',None,[UI,UI,P(I)])
  VS="""#version 300 es
  layout(location=0) in vec3 pos;layout(location=1) in vec3 normal;uniform mat4 uVP,uModel;out vec3 vPos,vNormal;
  void main(){vec4 p=uModel*vec4(pos,1.0);vPos=p.xyz;vNormal=transpose(inverse(mat3(uModel)))*normal;gl_Position=uVP*p;}
  """
  FS="""#version 300 es
  precision highp float;in vec3 vPos,vNormal;uniform vec3 uColor,uEye;uniform float uMetal;out vec4 frag;
  void main(){vec3 N=normalize(vNormal),L=normalize(vec3(-.6,-.5,1.0)),V=normalize(uEye-vPos),H=normalize(L+V);
  float diffuse=max(dot(N,L),0.);float edge=pow(1.-max(dot(N,V),0.),3.);float spec=pow(max(dot(N,H),0.),mix(20.,75.,uMetal));
  vec3 col=uColor*(.65+.48*diffuse)+vec3(.88,.96,1.)*spec*mix(.07,.48,uMetal)+vec3(.11,.22,.24)*edge*.28;frag=vec4(clamp(col,0.,1.),1.);}
  """
  self.program=cp()
  for typ,source in ((0x8B31,VS),(0x8B30,FS)):
   sh=cs(typ);p=C.c_char_p(source.encode());ss(sh,1,C.byref(p),None);co(sh);ok=I();gs(sh,0x8B81,C.byref(ok))
   if not ok.value:
    log=C.create_string_buffer(4096);sl(sh,len(log),None,log);raise RuntimeError('SHADER_COMPILE_FAILED '+log.value.decode())
   attach(self.program,sh)
  link(self.program);ok=I();gp(self.program,0x8B82,C.byref(ok))
  if not ok.value:raise RuntimeError('SHADER_LINK_FAILED')
  self.use=g('UseProgram',None,[UI]);self.use(self.program)
  get=g('GetUniformLocation',I,[UI,C.c_char_p]);self.loc={s:get(self.program,s.encode()) for s in ['uVP','uModel','uColor','uEye','uMetal']}
  self.mat=g('UniformMatrix4fv',None,[I,I,B,P(F)]);self.u3=g('Uniform3f',None,[I,F,F,F]);self.u1=g('Uniform1f',None,[I,F]);self.bindVA=g('BindVertexArray',None,[UI]);self.draw=g('DrawArrays',None,[UI,I,I])
  self.clear=g('Clear',None,[UI]);self.clearColor=g('ClearColor',None,[F,F,F,F]);self.viewport=g('Viewport',None,[I,I,I,I]);self.read=g('ReadPixels',None,[I,I,I,I,UI,UI,VP]);self.drawbuf=np.empty((h,w,4),np.uint8)
  g('Enable',None,[UI])(0x0B71);g('PixelStorei',None,[UI,I])(0x0D05,1)
  self.upload('box',box());self.upload('cyl',cylinder())
  # Continuous original stethoscope tubing: one chestpiece stem, curved flexible trunk, Y-junction and two earpieces.
  self.upload('tube',tube(spline([(.43,-.82,.08),(.05,-1.08,.08),(-.67,-.94,.08),(-1.02,-.32,.08),(-.80,.26,.08),(-.32,.38,.08)]),.058))
  self.upload('branch_l',tube(spline([(-.32,.38,.08),(-.65,.57,.08),(-.69,.88,.08)]),.048))
  self.upload('branch_r',tube(spline([(-.32,.38,.08),(.03,.59,.08),(.12,.88,.08)]),.048))
  self.upload('ear_l',tube(spline([(-.69,.88,.08),(-.61,1.05,.10),(-.42,1.09,.12),(-.32,.98,.13)]),.037))
  self.upload('ear_r',tube(spline([(.12,.88,.08),(.07,1.05,.10),(-.10,1.09,.12),(-.20,.98,.13)]),.037))
 def upload(self,name,data):
  g=self.gl;va=UI();v=UI();g('GenVertexArrays',None,[I,P(UI)])(1,C.byref(va));g('GenBuffers',None,[I,P(UI)])(1,C.byref(v));self.bindVA(va.value)
  g('BindBuffer',None,[UI,UI])(0x8892,v.value);g('BufferData',None,[UI,C.c_ssize_t,VP,UI])(0x8892,data.nbytes,data.ctypes.data,0x88E4)
  for ix,offset in [(0,0),(1,12)]:
   g('EnableVertexAttribArray',None,[UI])(ix);g('VertexAttribPointer',None,[UI,I,UI,B,I,VP])(ix,3,0x1406,0,24,VP(offset))
  self.mesh[name]=(va.value,len(data),v.value)
 def setmat(self,name,M):
  a=np.ascontiguousarray(M.T,np.float32);self.mat(self.loc[name],1,0,a.ctypes.data_as(P(F)))
 def object(self,mesh,pos,scale,col,angle=0,metal=0):
  M=translation(*pos)@rz(angle)@sc(*scale);self.setmat('uModel',M);self.u3(self.loc['uColor'],*col);self.u1(self.loc['uMetal'],metal);va,n,_=self.mesh[mesh];self.bindVA(va);self.draw(4,0,n)
 def image(self,i,p):
  if i not in range(5) or not 0<=p<=1:raise ValueError('invalid scene')
  w,h=self.w,self.h;u=smooth(p);self.viewport(0,0,w,h);self.clearColor(.042,.085,.105,1);self.clear(0x4100)
  eye=np.array([2.8-.65*u,-5.8+(.2 if i==1 else 0),5.4]);target=np.array([0,.05,.15]);fwd=unit(eye-target);right=unit(np.cross([0,0,1],fwd));up=np.cross(fwd,right)
  view=np.eye(4,dtype=np.float32);view[:3,:3]=[right,up,fwd];view[:3,3]=-view[:3,:3]@eye
  width=3.65-.10*u;proj=np.diag([2/width,2/(width*h/w),-.065,1]).astype(np.float32)
  self.setmat('uVP',proj@view);self.u3(self.loc['uEye'],*eye)
  # Worktop and a softly shaded backdrop. Actual props have material and depth.
  self.object('box',(0,0,-.125),(8,8,.12),(.105,.18,.205))
  blue=(.09,.45,.51);cream=(.86,.88,.84);paper=(.79,.85,.85);ink=(.09,.19,.22);metal=(.58,.66,.70)
  shift=.12*u
  # Original stethoscope prop: flexible-looking tubing with metal chestpiece and stem.
  if i in (0,1):
   for mesh in ('tube','branch_l','branch_r'):self.object(mesh,(.22+shift,.13,.08),(1,1,1),(.025,.20,.24))
   for mesh in ('ear_l','ear_r'):self.object(mesh,(.22+shift,.13,.08),(1,1,1),metal,metal=.72)
   for xx in (-.32,-.20):self.object('cyl',(.22+shift+xx,1.11,.21),(.061,.057,.039),ink)
   self.object('cyl',(.65+shift,-.69,.13),(.23,.23,.060),metal,metal=.78)
   self.object('cyl',(.65+shift,-.69,.202),(.172,.172,.025),ink,metal=.35)
   self.object('cyl',(.65+shift,-.69,.235),(.115,.115,.012),metal,metal=.75)
  if i in (0,1):
   # Layered original sheets are not official documents, no issuer logo or fake seal.
   for j in range(3):
    a=-.20+j*.07+u*.025;self.object('box',(.36+.08*j,.50-.04*j,.08+.035*j),(.48,.64,.025),cream,a)
   self.object('box',(.42,.64,.19),(.27,.035,.013),blue,-.07)
   for j in range(4):self.object('box',(.38,.47-j*.115,.19),(.31,.013,.009),(.48,.61,.63),-.07)
  if i in (2,3,4):
   # A desktop calendar with front support, raised pages and ring joints.
   y=.44;self.object('box',(0,y,.085),(.86,.53,.050),ink)
   self.object('box',(0,y,.17),(.79,.47,.035),cream)
   self.object('box',(0,y+.35,.216),(.79,.15,.012),blue)
   for xx in (-.52,.52):self.object('cyl',(xx,y+.42,.255),(.045,.045,.048),metal,metal=.66)
   for j in range(3):
    for k in range(4):self.object('box',(-.56+.37*k,y+.07-.20*j,.218),(.12,.07,.006),(.63,.72,.73))
   self.object('box',(-.56+.37*3,y+.07-.20*2,.236),(.129,.079,.011),(.91,.45,.24))
   if i==2:
    self.object('cyl',(-.94,-.49,.17),(.32,.32,.10),metal,metal=.7)
    self.object('cyl',(-.94,-.49,.285),(.26,.26,.015),cream)
    hand_angle=-2.2+u*.75
    self.object('box',(-.94+.10*np.cos(hand_angle),-.49+.10*np.sin(hand_angle),.31),(.11,.014,.008),ink,hand_angle)
  self.read(0,0,w,h,0x1908,0x1401,self.drawbuf.ctypes.data)
  if self.getErr()!=0:raise RuntimeError('GL_RENDER_FAILED')
  im=Image.fromarray(self.drawbuf[::-1,:,:3].copy(),'RGB')
  return self.overlay(im,i,p)
 @lru_cache(None)
 def font(self,size,bold=True):
  return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',max(12,round(size*self.w/1080)))
 def overlay(self,im,i,p):
  # Deliberate safe-area labels; no huge header/footer boxes or fake captions.
  d=ImageDraw.Draw(im);sf=self.w/1080;pos=lambda x:x*sf
  cream=(240,247,248);mint=(119,238,216);dim=(193,213,215);gold=(255,201,112)
  def text(s,x,y,size,color=cream,bold=True):d.text((pos(x),pos(y)),s,font=self.font(size,bold),fill=color,anchor='lt')
  text('JustMockAI',64,65,27,dim,False)
  if i==0:
   text('CRPF · SI STAFF NURSE',64,145,43,mint)
   text('118',64,207,174,cream);text('NURSING POSTS',64,392,47,cream)
   text('502 paramedical posts in total',64,471,34,dim,False)
  elif i==1:
   text('PAY LEVEL 6',64,145,44,mint);text('₹35,400–1,12,400',64,222,65,cream)
   text('Basic pay scale',64,312,33,dim,False)
   text('12th + GNM (3y 6m)',64,1350,42);text('Nursing Council registration',64,1417,34,dim,False)
  elif i==2:
   text('AGE ≤ 30',64,148,92,mint);text('As on 30 Jan 2027',64,256,42)
   text('Category relaxations apply',64,316,32,dim,False)
   text('PET / PST • CBT • Trade test',64,1395,40)
  elif i==3:
   text('LAST DATE',64,145,42,mint);text('30 JAN',64,215,130,cream);text('2027 · 11:59 PM',64,367,54,gold)
   text('recruitment.crpf.gov.in',64,1360,42);text('Read the official notice',64,1430,35,dim,False)
  else:
   text('APPLICATIONS OPEN',64,150,47,mint);text('Save the deadline',64,232,63)
   text('Share with a GNM friend',64,1390,40,dim,False)
  return im

def main():
 w=int(os.environ.get('CRPF_WIDTH','720'));r=Renderer(w,w*16//9);out=Path(os.environ.get('CRPF_OUTPUT',D/'smoke'));out.mkdir(exist_ok=True)
 start=time.monotonic();frames=[]
 for i in range(5):
  for k,p in enumerate((.15,.8)):
   im=r.image(i,p);fn=out/f'scene-{i}-{k}.png';im.save(fn);frames.append(fn)
 print('CRPF_NATIVE_PREFLIGHT',json.dumps({'renderer':r.get_render,'native':[r.w,r.h],'frames':len(frames),'seconds':time.monotonic()-start}),flush=True)
if __name__=='__main__':main()
