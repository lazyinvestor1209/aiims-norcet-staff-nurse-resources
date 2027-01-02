"""Original local OpenGL assets for a held SSC MCQ. Reconstructed after cloud reset.
No external media, provider, scheduler, or publication.
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import moderngl
W,H=672,420
OUT=Path(__file__).with_name('gl-heros')
FONT=next((str(p) for p in (Path('/usr/share/fonts/truetype/artifacts/space-grotesk/SpaceGrotesk_700Bold.ttf'),Path('/usr/share/fonts/truetype/space-grotesk/SpaceGrotesk-Bold.ttf')) if p.is_file()),None)
if FONT is None:raise RuntimeError('Approved Space Grotesk Bold font not installed')
def unit(x):return x/np.linalg.norm(x)
def view(eye,target):
    z=unit(np.array(eye,dtype='f4')-target);x=unit(np.cross([0,0,1],z));y=np.cross(z,x)
    m=np.eye(4,dtype='f4');m[:3,:3]=[x,y,z];m[:3,3]=-m[:3,:3]@eye;return m
def ortho(width,height,n,f):
    m=np.eye(4,dtype='f4');m[0,0]=2/width;m[1,1]=2/height;m[2,2]=-2/(f-n);m[2,3]=-(f+n)/(f-n);return m
def transform(x,y,z,rz=0,rx=0,scale=(1,1,1)):
    a,b=math.cos(rz),math.sin(rz);c,d=math.cos(rx),math.sin(rx)
    m=np.eye(4,dtype='f4')
    m[:3,:3]=np.array([[a,-b,0],[b,a,0],[0,0,1]])@np.array([[1,0,0],[0,c,-d],[0,d,c]])@np.diag(scale)
    m[:3,3]=[x,y,z];return m
def matbytes(a):return np.asarray(a.T,dtype='f4').tobytes()
def face(buf,p,n,uv=None):
    uv=uv or [(0,0)]*len(p)
    for i in range(1,len(p)-1):
        for j in (0,i,i+1):buf.extend([*p[j],*n,*uv[j]])
def cylinder(r,h,ridges=False):
    out=[];N=96
    pts=[]
    for i in range(N):
        a=i*2*math.pi/N
        nr=r*(1-.024*(i%2)) if ridges else r
        pts.append((nr*math.cos(a),nr*math.sin(a)))
    for i in range(N):
        a,b=pts[i],pts[(i+1)%N];n=unit(np.array([(a[0]+b[0])/2,(a[1]+b[1])/2,0]))
        face(out,[(a[0],a[1],0),(b[0],b[1],0),(b[0],b[1],h),(a[0],a[1],h)],n)
        face(out,[(0,0,h),(a[0],a[1],h),(b[0],b[1],h)],(0,0,1))
        face(out,[(0,0,0),(b[0],b[1],0),(a[0],a[1],0)],(0,0,-1))
    return out
def prism(points,h,xmax,zmax):
    # Extrude along Y; camera faces negative Y.
    out=[];N=len(points)
    p=[(x,-h/2,z)for x,z in points];p2=[(x,h/2,z)for x,z in points]
    uv=[((x+xmax)/(2*xmax),(z+zmax)/(2*zmax))for x,z in points]
    for i in range(N):
        j=(i+1)%N
        face(out,[(0.,-h/2,0.),p[i],p[j]],(0,-1,0),[(.5,.5),uv[i],uv[j]])
        face(out,[(0.,h/2,0.),p2[j],p2[i]],(0,1,0))
        dx,dz=points[j][0]-points[i][0],points[j][1]-points[i][1];n=unit(np.array([dz,0,-dx]))
        face(out,[p[i],p2[i],p2[j],p[j]],n)
    return out
def tag():
    return prism([(-1.30,-.48),(.87,-.48),(1.31,0),(.87,.48),(-1.30,.48)],.17,1.31,.48)
def gear():
    n=48
    return prism([(math.cos(i*2*math.pi/n)*(1 if i%4 in (1,2) else .83),math.sin(i*2*math.pi/n)*(1 if i%4 in (1,2) else .83))for i in range(n)],.24,1,1)
def texture_tag(color,text):
    im=Image.new('RGB',(512,188),color);d=ImageDraw.Draw(im)
    d.rounded_rectangle((18,10,494,177),radius=13,outline='#364561',width=3)
    d.text((225,91),text,font=ImageFont.truetype(FONT,88),fill='#18283C',anchor='mm')
    d.ellipse((434,76,469,111),fill='#2F4058',outline='#A9D6E3',width=4);return im
def texture_gear(color):
    im=Image.new('RGB',(384,384),color);d=ImageDraw.Draw(im)
    d.ellipse((55,55,329,329),outline='#263C58',width=5)
    for r in (145,155):d.ellipse((192-r,192-r,192+r,192+r),outline='#C4D3E9',width=2)
    d.ellipse((121,121,263,263),fill='#263C58');d.ellipse((147,147,237,237),fill='#6791D4');return im
VS='''
#version 330
uniform mat4 model;
uniform mat4 vp;
in vec3 p;in vec3 n;in vec2 uv;
out vec3 normal;out vec3 world;out vec2 tex;
void main(){ world=(model*vec4(p,1)).xyz;
normal=normalize(mat3(transpose(inverse(model)))*n); tex=uv; gl_Position=vp*vec4(world,1); }
'''
FS='''
#version 330
uniform vec3 color;uniform vec3 eye;uniform sampler2D image0;uniform int textured;uniform float metallic;
in vec3 normal;in vec3 world;in vec2 tex;
out vec4 outColor;
void main(){
 vec3 n=normalize(normal),v=normalize(eye-world);
 vec3 l=normalize(vec3(-3,-5,7)),k=normalize(vec3(4,2,5));
 vec3 base=color;
 if (textured==1 && normal.y<-.63 && tex.x>.003 && tex.y>.003) base=texture(image0,tex).rgb;
 vec3 lit=base*(.43+.72*max(0.,dot(n,l))+.18*max(0.,dot(n,k)));
 float shine=pow(max(0.,dot(reflect(-l,n),v)),mix(22.,72.,metallic));
 lit+=shine*mix(vec3(.22),base*.85,metallic);
 lit+=base*.13*pow(1.-max(dot(n,v),0.),3.);
 outColor=vec4(clamp(lit,0.,1.),1.);
}
'''
class Renderer:
    def __init__(self):
        self.ctx=moderngl.create_standalone_context(backend='egl')
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.fbo=self.ctx.simple_framebuffer((W,H),components=4)
        self.msaa=self.ctx.simple_framebuffer((W,H),components=4,samples=4)
        self.prog=self.ctx.program(vertex_shader=VS,fragment_shader=FS)
        self.meshes={}
        for name,arr in [('coin',cylinder(.49,.139,True)),('coinrim',cylinder(.43,.025)),('tag',tag()),('gear',gear())]:
            buf=self.ctx.buffer(np.asarray(arr,dtype='f4').tobytes());self.meshes[name]=self.ctx.vertex_array(self.prog,[(buf,'3f 3f 2f','p','n','uv')])
        self.textures={}
        for name,img in [('up',texture_tag('#7DE9BA','+20%')),('down',texture_tag('#F8C06C','−20%')),('g1',texture_gear('#94BBED')),('g2',texture_gear('#AE98F1'))]:
            t=self.ctx.texture(img.size,3,img.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes());t.build_mipmaps();self.textures[name]=t
    def draw(self,name,m,color,metallic=0.,tex=None):
        self.prog['model'].write(matbytes(m));self.prog['color'].value=tuple(color);self.prog['metallic'].value=metallic;self.prog['textured'].value=int(tex is not None)
        if tex:self.textures[tex].use(0)
        self.meshes[name].render()
    def frame(self,kind,t):
        self.msaa.use();self.msaa.clear(0,0,0,0,depth=1.)
        phase=t*math.tau/4;eye=np.array([1.1+.4*math.sin(phase),-9.5,4.85],dtype='f4')
        target=np.array([0,0,1.15] if kind==1 else [0,0,1.35],dtype='f4')
        self.prog['vp'].write(matbytes(ortho(7,4.375,.1,50)@view(eye,target)));self.prog['eye'].value=tuple(eye)
        if kind==1:
            for x,y,n,r in [(-2.15,-.12,5,0),(-1.1,-.6,3,.8),(-1.62,.8,7,1.6)]:
                for j in range(n):
                    z=.166*j
                    self.draw('coin',transform(x+.018*math.sin(j+r),y+.013*math.cos(j),z,rz=j*.1),(.83,.48,.13),.85)
                    self.draw('coinrim',transform(x,y,z+.140),(1.,.7,.22),.72)
            self.draw('tag',transform(.85,.35,2.12+.10*math.sin(phase),rz=-.12+.06*math.sin(phase),rx=.08),(0.22,.56,.42),.2,'up')
            self.draw('tag',transform(1.48,-.08,1.02+.08*math.sin(phase+1),rz=.07+.07*math.sin(phase+1),rx=-.08),(0.74,.43,.14),.25,'down')
        else:
            self.draw('gear',transform(-.98,.04,1.67,rz=-.05)@np.array([[math.cos(phase/6),0,math.sin(phase/6),0],[0,1,0,0],[-math.sin(phase/6),0,math.cos(phase/6),0],[0,0,0,1]],dtype='f4'),(.40,.60,.86),.55,'g1')
            self.draw('gear',transform(.81,-.12,.96,rz=.08)@np.array([[math.cos(-phase/6+.2),0,math.sin(-phase/6+.2),0],[0,1,0,0],[-math.sin(-phase/6+.2),0,math.cos(-phase/6+.2),0],[0,0,0,1]],dtype='f4'),(.59,.42,.84),.4,'g2')
        self.ctx.copy_framebuffer(self.fbo,self.msaa)
        return Image.frombytes('RGBA',(W,H),self.fbo.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
def main():
    OUT.mkdir(exist_ok=True);r=Renderer()
    for k in (1,2):
        for i in range(96):r.frame(k,i/24).save(OUT/f'{k}-{i:03}.png')
        print('Rendered native GL object loop',k,flush=True)
if __name__=='__main__':main()
