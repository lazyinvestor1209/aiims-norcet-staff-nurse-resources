"""Offline native GLES/OpenGL rasterizer for the exact local GLB proof.
Supports a deliberately bounded glTF subset exported by our Blender scene:
embedded images, TRS nodes, baked STEP/LINEAR keyframes, two weighted skins,
triangle meshes and base-color textures. No networking or media publishing.
"""
import json,struct,io,time,math,hashlib,os,sys
from pathlib import Path
import numpy as np
from PIL import Image
import moderngl
DTYPES={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
WIDTHS={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def unit(v):return v/max(1e-9,np.linalg.norm(v))
def qmat(q):
 x,y,z,w=unit(q);return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),0],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),0],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),0],[0,0,0,1]],np.float32)
def trs(t,r,s):
 m=qmat(r);m[:3,:3]*=s[None,:];m[:3,3]=t;return m
def lookat(eye,target):
 f=unit(np.asarray(eye)-target);right=unit(np.cross([0,1,0],f));up=np.cross(f,right);m=np.eye(4,dtype=np.float32);m[:3,:3]=[right,up,f];m[:3,3]=-m[:3,:3]@eye;return m
def perspective(yfov,ratio,near,far):
 f=1/math.tan(yfov/2);m=np.zeros((4,4),np.float32);m[0,0]=f/ratio;m[1,1]=f;m[2,2]=(far+near)/(near-far);m[2,3]=2*far*near/(near-far);m[3,2]=-1;return m
def orthographic(size,near,far):
 m=np.eye(4,dtype=np.float32);m[0,0]=m[1,1]=1/size;m[2,2]=-2/(far-near);m[2,3]=-(far+near)/(far-near);return m
def mbytes(m):return np.asarray(m.T,dtype=np.float32).tobytes()
class GLB:
 def __init__(self,path):
  raw=Path(path).read_bytes();magic,v,size=struct.unpack_from('<4sII',raw)
  if magic!=b'glTF' or v!=2 or size!=len(raw) or size>100_000_000:raise ValueError('invalid glb')
  l,t=struct.unpack_from('<II',raw,12)
  if t!=0x4E4F534A:raise ValueError('invalid json chunk')
  self.d=json.loads(raw[20:20+l]);o=20+l;bl,bt=struct.unpack_from('<II',raw,o)
  if bt!=0x004E4942 or o+8+bl!=len(raw):raise ValueError('invalid bin chunk')
  self.binary=raw[o+8:];self.nodes=self.d['nodes'];self.cache={}
  if any('uri' in x for x in self.d.get('buffers',[])+self.d.get('images',[])):raise ValueError('external assets prohibited')
  self.cam=next(j for j,n in enumerate(self.nodes) if 'camera'in n)
  self.chans=[]
  for anim in self.d['animations']:
   for ch in anim['channels']:
    s=anim['samplers'][ch['sampler']];target=ch['target'];prop=target['path']
    if prop=='weights' and not any(p.get('targets') for p in self.d['meshes'][self.nodes[target['node']]['mesh']]['primitives']):continue # Blender export_apply leaves no morph data
    if prop not in ('translation','rotation','scale') or s.get('interpolation','LINEAR') not in ('STEP','LINEAR'):raise ValueError('animation subset')
    self.chans.append((target['node'],prop,self.access(s['input']).ravel(),self.access(s['output']),s.get('interpolation','LINEAR')))
  self.skins=[]
  for sk in self.d['skins']:
   self.skins.append((sk['joints'],self.access(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).copy()))
 def access(self,i):
  if i in self.cache:return self.cache[i]
  a=self.d['accessors'][i];v=self.d['bufferViews'][a['bufferView']]
  if 'sparse'in a or v.get('byteStride'):raise ValueError('accessor subset')
  k=WIDTHS[a['type']];dtype=np.dtype(DTYPES[a['componentType']]);start=v.get('byteOffset',0)+a.get('byteOffset',0)
  ar=np.frombuffer(self.binary,dtype=dtype,count=a['count']*k,offset=start).reshape(-1,k)
  if a.get('normalized'):
   ar=ar.astype(np.float32)/np.iinfo(dtype).max
  self.cache[i]=ar;return ar
 def pose(self,t):
  local=[{k:np.array(n.get(k,default),np.float32) for k,default in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])]} for n in self.nodes]
  for node,prop,ts,vals,mode in self.chans:
   j=int(np.clip(np.searchsorted(ts,t,side='right')-1,0,len(ts)-1));a=vals[j].astype(np.float32)
   if mode=='LINEAR' and j<len(ts)-1:
    u=float(np.clip((t-ts[j])/max(1e-8,ts[j+1]-ts[j]),0,1));b=vals[j+1].astype(np.float32)
    if prop=='rotation' and np.dot(a,b)<0:b=-b
    a=a+(b-a)*u
   local[node][prop]=a
  worlds={}
  def walk(i,parent):
   d=local[i];worlds[i]=parent@trs(d['translation'],d['rotation'],d['scale'])
   for j in self.nodes[i].get('children',[]):walk(j,worlds[i])
  for i in self.d['scenes'][self.d.get('scene',0)]['nodes']:walk(i,np.eye(4,dtype=np.float32))
  skinm=[np.array([worlds[j] for j in joints])@inv for joints,inv in self.skins]
  return worlds,skinm
VS='''#version 330
in vec3 in_pos;in vec3 in_norm;in vec2 in_uv;
uniform mat4 uModel,uVP,uLightP;
out vec3 vN,vW;out vec2 vUV;out vec4 vShadow;
void main(){vec4 p=uModel*vec4(in_pos,1);vN=normalize(transpose(inverse(mat3(uModel)))*in_norm);vW=p.xyz;vUV=in_uv;vShadow=uLightP*p;gl_Position=uVP*p;}'''
FS='''#version 330
in vec3 vN,vW;in vec2 vUV;in vec4 vShadow;
uniform sampler2D uTex,uNormal;uniform int uHasNormal;uniform sampler2DShadow uShadow;uniform vec4 uBase;uniform vec3 uEye,uL;uniform float uRough;uniform int uAlpha;
out vec4 frag;
void main(){vec4 tx=texture(uTex,vUV);float alpha=tx.a*uBase.a;if(uAlpha==1&&alpha<.30)discard;
 vec3 albedo=pow(max(tx.rgb,vec3(.0001)),vec3(2.2))*uBase.rgb;
 vec3 N=normalize(vN),L=normalize(uL);
 if(uHasNormal==1){
 vec3 Q1=dFdx(vW),Q2=dFdy(vW);vec2 st1=dFdx(vUV),st2=dFdy(vUV);
 vec3 T=Q1*st2.y-Q2*st1.y;vec3 B=-Q1*st2.x+Q2*st1.x;
 if(length(T)>.00001&&length(B)>.00001){T=normalize(T);B=normalize(B);vec3 n=texture(uNormal,vUV).xyz*2.-1.;N=normalize(mat3(T,B,N)*n);}
 }
 float dif=max(dot(N,L),0),fill=max(dot(N,normalize(vec3(.65,.45,-.5))),0);
 vec3 sh=vShadow.xyz/vShadow.w*.5+.5;float shadow=1.;
 if(sh.x>0&&sh.x<1&&sh.y>0&&sh.y<1&&sh.z>0&&sh.z<1){
  shadow=0.;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
   shadow+=texture(uShadow,vec3(sh.xy+vec2(i,j)/1024.,sh.z-.0025))/9.;
 }
 vec3 H=normalize(L+normalize(uEye-vW));float spec=pow(max(dot(N,H),0),mix(60.,9.,uRough))*.11*shadow;
 vec3 V=normalize(uEye-vW);float rim=.06*pow(1.-max(dot(N,V),0.),3.)*fill;
 vec3 lighting=vec3(.20,.20,.205)+vec3(1.,.88,.75)*.86*dif*(.2+.8*shadow)+vec3(.62,.81,1.)*.30*fill;
 vec3 lin=albedo*lighting+vec3(spec)+vec3(.56,.77,1.)*rim;
 frag=vec4(pow(clamp(lin,0.,1.),vec3(1./2.2)),uAlpha==1?clamp(alpha,0.,1.):1.);
}'''
DEPTH_VS='''#version 330
in vec3 in_pos;in vec2 in_uv;uniform mat4 uMVP;out vec2 vUV;
void main(){vUV=in_uv;gl_Position=uMVP*vec4(in_pos,1);}'''
DEPTH_FS='''#version 330
in vec2 vUV;uniform sampler2D uTex;uniform int uAlpha;
void main(){if(uAlpha==1&&texture(uTex,vUV).a<.30)discard;}'''
class Raster:
 def __init__(self,model,w):
  self.g=model;self.w=w;self.h=w*16//9;ctx=moderngl.create_standalone_context(backend='egl',require=330);self.ctx=ctx;self.renderer=ctx.info.get('GL_RENDERER')
  self.prog=ctx.program(vertex_shader=VS,fragment_shader=FS);self.dep=ctx.program(vertex_shader=DEPTH_VS,fragment_shader=DEPTH_FS)
  self.color=ctx.texture((w,self.h),3);self.depth=ctx.depth_renderbuffer((w,self.h));self.fbo=ctx.framebuffer(self.color,self.depth)
  self.shadow=ctx.depth_texture((1024,1024));self.shadow.compare_func='<=';self.sfbo=ctx.framebuffer(depth_attachment=self.shadow)
  self.white=ctx.texture((1,1),4,b'\xff'*4);self.textures=[]
  for tex in model.d.get('textures',[]):
   im=model.d['images'][tex['source']];bv=model.d['bufferViews'][im['bufferView']];start=bv.get('byteOffset',0)
   a=Image.open(io.BytesIO(model.binary[start:start+bv['byteLength']])).convert('RGBA')
   v=ctx.texture(a.size,4,a.tobytes());v.build_mipmaps();v.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);self.textures.append(v)
  self.items=[]
  for node_id,n in enumerate(model.nodes):
   if 'mesh'not in n:continue
   for p in model.d['meshes'][n['mesh']]['primitives']:
    if p.get('mode',4)!=4:raise ValueError('triangles only')
    a=p['attributes'];pos=model.access(a['POSITION']).astype(np.float32);norm=model.access(a['NORMAL']).astype(np.float32);uv=model.access(a['TEXCOORD_0']).astype(np.float32) if 'TEXCOORD_0'in a else np.zeros((len(pos),2),np.float32)
    j=model.access(a['JOINTS_0']).astype(np.int32) if 'JOINTS_0'in a else None;weights=model.access(a['WEIGHTS_0']).astype(np.float32) if j is not None else None
    idx=model.access(p['indices']).ravel().astype(np.int32);vbo=ctx.buffer(np.ascontiguousarray(np.column_stack([pos,norm,uv]),np.float32).tobytes(),dynamic=j is not None)
    ibo=ctx.buffer(idx.tobytes());vao=ctx.vertex_array(self.prog,[(vbo,'3f 3f 2f','in_pos','in_norm','in_uv')],ibo,index_element_size=4)
    dvao=ctx.vertex_array(self.dep,[(vbo,'3f 12x 2f','in_pos','in_uv')],ibo,index_element_size=4)
    mat=model.d['materials'][p['material']] if 'material'in p else {};pbr=mat.get('pbrMetallicRoughness',{});tid=pbr.get('baseColorTexture',{}).get('index');nt=mat.get('normalTexture',{}).get('index')
    self.items.append(dict(node=node_id,skin=n.get('skin'),pos=pos,norm=norm,uv=uv,j=j,weights=weights,vbo=vbo,vao=vao,dvao=dvao,tex=self.textures[tid] if tid is not None else self.white,normal_tex=self.textures[nt] if nt is not None else None,base=pbr.get('baseColorFactor',[1,1,1,1]),alpha=1 if mat.get('alphaMode')in ('BLEND','MASK') else 0,rough=pbr.get('roughnessFactor',.5)))
  ctx.enable(moderngl.DEPTH_TEST|moderngl.BLEND);ctx.blend_func=moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA
  self.light=np.array([-2.8,4.6,3.2],np.float32);self.lightp=orthographic(3.7,.1,10)@lookat(self.light,np.array([0,1,0],np.float32))
 def render(self,t):
  worlds,skins=self.g.pose(t);I=np.eye(4,dtype=np.float32)
  for a in self.items:
   if a['j'] is not None:
    pos=a['pos'];n=a['norm'];m=skins[a['skin']][a['j']];w=a['weights']
    p=np.einsum('vjab,vb->vja',m,np.column_stack((pos,np.ones(len(pos),np.float32))))[:,:,:3]
    nv=np.einsum('vjab,vb->vja',m[:,:,:3,:3],n)
    posout=np.einsum('vj,vja->va',w,p);nout=np.einsum('vj,vja->va',w,nv)
    a['vbo'].write(np.ascontiguousarray(np.column_stack([posout,nout,a['uv']]),np.float32).tobytes());a['M']=I
   else:a['M']=worlds[a['node']]
  self.sfbo.use();self.ctx.viewport=(0,0,1024,1024);self.sfbo.clear(depth=1)
  self.ctx.disable(moderngl.BLEND)
  for a in self.items:
   self.dep['uMVP'].write(mbytes(self.lightp@a['M']));a['tex'].use(0);self.dep['uTex'].value=0;self.dep['uAlpha'].value=a['alpha'];a['dvao'].render()
  self.ctx.enable(moderngl.BLEND)
  cam=worlds[self.g.cam];cp=self.g.d['cameras'][self.g.nodes[self.g.cam]['camera']]['perspective'];vp=perspective(cp['yfov'],self.w/self.h,cp['znear'],cp.get('zfar',1000))@np.linalg.inv(cam)
  self.fbo.use();self.ctx.viewport=(0,0,self.w,self.h);self.fbo.clear(.72,.78,.75,1,depth=1)
  self.prog['uVP'].write(mbytes(vp));self.prog['uLightP'].write(mbytes(self.lightp));self.prog['uEye'].value=tuple(cam[:3,3]);self.prog['uL'].value=tuple(unit(self.light));self.shadow.use(1);self.prog['uShadow'].value=1
  for a in sorted(self.items,key=lambda a:a['alpha']):
   self.prog['uModel'].write(mbytes(a['M']));self.prog['uBase'].value=tuple(a['base']);self.prog['uAlpha'].value=a['alpha'];self.prog['uRough'].value=a['rough'];a['tex'].use(0);self.prog['uTex'].value=0;self.prog['uHasNormal'].value=int(a['normal_tex'] is not None);(a['normal_tex'] if a['normal_tex'] is not None else self.white).use(2);self.prog['uNormal'].value=2;a['vao'].render()
  raw=self.fbo.read(components=3,alignment=1);return Image.frombytes('RGB',(self.w,self.h),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
def main():
 asset=Path(sys.argv[1]);out=Path(sys.argv[2]);w=int(sys.argv[3]);n=int(sys.argv[4]);step=float(sys.argv[5]) if len(sys.argv)>5 else 1/24
 if w not in (360,540,720,1080) or not 2<=n<=360 or not math.isfinite(step) or not 0<step<=1:raise ValueError('bounded offline proof settings')
 out.mkdir(exist_ok=False,parents=True);load=time.monotonic();r=Raster(GLB(asset),w);load=time.monotonic()-load
 times=[];hashes=[]
 for i in range(n):
  st=time.monotonic();im=r.render(i*step);p=out/f'frame-{i:04d}.png';im.save(p,compress_level=1);times.append(time.monotonic()-st);hashes.append(hashlib.sha256(p.read_bytes()).hexdigest())
  if i==0 or i%12==0:print('FIRST_NATIVE',times[-1],flush=True)
 receipt={'native':[r.w,r.h],'frames':n,'unique_frames':len(set(hashes)),'step_seconds':step,'load_seconds':load,'mean_frame_seconds':sum(times)/n,'renderer':r.renderer,'skinned_meshes':sum(a['j'] is not None for a in r.items),'primitive_count':len(r.items),'asset_sha256':hashlib.sha256(asset.read_bytes()).hexdigest(),'preview_only':True,'actual_tts':False,'publication_allowed':False}
 (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if __name__=='__main__':main()

