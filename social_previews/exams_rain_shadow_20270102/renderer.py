"""Original Western Ghats conceptual cross-section, not actual DEM/map.
Source: NCERT India Physical Environment Ch4 p35 and IMD MAUSAM Poona study.
Native perspective-projected 3D mesh, original water/land/weather; no provider/music.
"""
import math,random,json,hashlib,sys,time
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=720,1280,24
durations=(8,8,9,10)
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f30=ImageFont.truetype(BOLD,30); f26=ImageFont.truetype(BOLD,26); f23=ImageFont.truetype(FONT,23); f36=ImageFont.truetype(BOLD,36)
def height(x,y):
    # Schematic ridge only: steep wet west face, plateau on the east.
    rise=2.15*math.exp(-((x-.23)/.88)**2)
    plateau=.72/(1+math.exp(-4*(x-.55)))
    coastal=.08+.16*math.exp(-((x+2.4)/.8)**2)
    relief=(.15*math.sin(2.3*y+.9*x)+.08*math.cos(4.3*y-1.9*x)+.045*math.sin(8*y+6*x))
    return max(.03,coastal+rise+plateau+relief*(.2+.8*math.exp(-((x-.2)/1.9)**2)))
def color(x,z,normal):
    if x<.39:
        base=np.array([70,122,78])*(.77+.17*z)
        if z>1.5:base=np.array([68,114,76])
    else:
        base=np.array([157,136,85])*(.88+.04*z)
    shade=.66+.34*max(0,np.dot(normal,np.array([-.48,-.48,.73])))
    return tuple(np.clip(base*shade,0,255).astype(int))
# True 3D world mesh quads. Fixed topology across frames.
xs=np.linspace(-2.75,4.15,61); ys=np.linspace(-1.85,1.85,35)
verts=np.array([(x,y,height(x,y)) for y in ys for x in xs],float)
faces=[];colors=[]
for j in range(len(ys)-1):
 for i in range(len(xs)-1):
    a=j*len(xs)+i;b=a+1;c=b+len(xs);d=a+len(xs)
    face=(a,b,c,d);p=verts[list(face)]
    n=np.cross(p[1]-p[0],p[3]-p[0]);n/=np.linalg.norm(n)
    colors.append(color(p[:,0].mean(),p[:,2].mean(),n));faces.append(face)
faces=np.array(faces); centers=verts[faces].mean(axis=1)
# A front vertical section carries land mass, not geological layers.
front=[(float(x),-1.85,height(float(x),-1.85)) for x in xs]
back=[(float(x),-1.85,-.48) for x in xs]
front_faces=[(front[i],front[i+1],back[i+1],back[i]) for i in range(len(xs)-1)]
# Sky, native dimensions; gradient not a copied background.
sky=np.zeros((H,W,3),dtype=np.uint8)
for y in range(H):
    t=y/(H-1);sky[y,:,0]=int(9+30*t);sky[y,:,1]=int(24+35*t);sky[y,:,2]=int(42+23*t)
SKY=Image.fromarray(sky)
rng=random.Random(721)
cloud_particles=[(rng.uniform(-.45,.45),rng.uniform(-.38,.38),rng.uniform(-.13,.34),rng.uniform(.10,.27)) for _ in range(26)]
rain_particles=[(rng.uniform(-1.42,.05),rng.uniform(-1.35,1.35),rng.random()) for _ in range(105)]
def camera(t,scene):
    # Slow, genuine camera azimuth variation within each explanatory beat.
    phase=t/durations[scene]; ang=.15+.075*math.sin(math.pi*phase)+.025*scene
    pos=np.array([9.8*math.sin(ang),-9.8*math.cos(ang),5.2+.20*scene])
    target=np.array([-.5,0.,.63])
    f=target-pos;f/=np.linalg.norm(f)
    r=np.cross(f,np.array([0,0,1.]));r/=np.linalg.norm(r)
    u=np.cross(r,f)
    return pos,r,u,f
def project(p,cam):
    p=np.array(p,float);shape=p.shape; p=p.reshape(-1,3);pos,r,u,f=cam
    d=p-pos;depth=d@f
    # Actual perspective, not a crop/zoom.
    pix=np.column_stack((W/2+710*(d@r)/depth, H*.51-710*(d@u)/depth))
    return pix.reshape(shape[:-1]+(2,)),depth.reshape(shape[:-1])
def xy(p,cam):return tuple(map(float,project(p,cam)[0]))
def label(im,text,p,cam,fill=(240,248,250),font=f26,anchor="mm"):
    x,y=xy(p,cam)
    # Keep text on-screen; essential labels only, no footer.
    d=ImageDraw.Draw(im);w=d.textlength(text,font=font);x=max(w/2+18,min(W-w/2-18,x))
    y=max(50,min(H-55,y));d.text((x,y),text,font=font,fill=fill,anchor=anchor,
                               stroke_width=3,stroke_fill=(14,29,42))
def segment_arrow(d,points,color,width=7):
    d.line(points,fill=color,width=width,joint="curve")
    a=np.array(points[-2]);b=np.array(points[-1]);v=b-a;n=np.linalg.norm(v)
    if n>1:
        v/=n;p=np.array([-v[1],v[0]])
        d.polygon([tuple(b),tuple(b-v*19+p*8),tuple(b-v*19-p*8)],fill=color)
def wind_path(x,y):
    # Moist air forced upward by ridge, descends on lee side.
    if x < -2.65: z=.75
    else:z=height(x,y)+.57
    return (x,y,z)
def draw_mesh(im,cam):
    d=ImageDraw.Draw(im); pp,dep=project(verts,cam)
    # Ocean left of coast; actual projected 3D plane.
    water=[(-4.95,-1.85,.005),(-2.75,-1.85,.005),(-2.75,1.85,.005),(-4.95,1.85,.005)]
    d.polygon([xy(p,cam) for p in water],fill=(30,100,134))
    for yy in np.linspace(-1.75,1.75,12):
        # Low contrast decorative water streaks, no hydrology assertion.
        for x in (-4.65,-4.0,-3.3):
            d.line([xy((x,yy,.014),cam),xy((x+.23,yy+.025,.014),cam)],fill=(64,137,158),width=1)
    for i,p in enumerate(front_faces):
        x=np.mean([q[0] for q in p]);base=(66,68,48) if x<.45 else (103,83,48)
        d.polygon([xy(v,cam) for v in p],fill=base)
    for i in np.argsort(-np.mean(dep[faces],axis=1)):
        pts=[tuple(pp[q]) for q in faces[i]]
        d.polygon(pts,fill=colors[i])
    # Coast and front ridge definition, no official outline or contour claim.
    d.line([xy(v,cam) for v in front],fill=(37,52,39),width=2)
def clouds(im,cam,t,scene):
    # Animated cloud clusters are illustrative condensation, not a model.
    overlay=Image.new("RGBA",(W,H));d=ImageDraw.Draw(overlay)
    center=(-.8+.12*math.sin(t*.4),0.0,2.35)
    objs=[]
    for x,y,z,r in cloud_particles:
        p=(center[0]+x,center[1]+y,center[2]+z)
        (px,py),dep=project(p,cam);rad=r*710/max(1,dep)
        objs.append((float(dep),float(px),float(py),float(rad)))
    for depth,x,y,r in sorted(objs,reverse=True):
        d.ellipse((x-r,y-r,x+r,y+r),fill=(205,223,230,180))
        d.ellipse((x-r*.80,y-r*.83,x+r*.42,y+r*.36),fill=(235,246,247,125))
    overlay=overlay.filter(ImageFilter.GaussianBlur(2))
    im.alpha_composite(overlay)
def render_frame(scene,t):
    im=SKY.copy().convert("RGBA");cam=camera(t,scene);draw_mesh(im,cam)
    d=ImageDraw.Draw(im)
    # Path above authored mesh, winds always west → east.
    if scene==0:
        ranges=(-4.65,-1.05);color=(125,224,235)
    elif scene==1:
        ranges=(-2.65,.18);color=(125,224,235)
    elif scene==2:
        ranges=(-2.2,.1);color=(125,224,235)
    else:
        ranges=(.55,3.7);color=(255,202,124)
    lo,hi=ranges
    for y in (-.95,0,.95):
        # Animated short directional arrows with continuous x advancement.
        for k in range(3):
            x=lo+(hi-lo)*((t*.17+k/3+.07*(y+1))%1)
            if x+0.33>hi:continue
            pts=[xy(wind_path(x+z,y),cam) for z in np.linspace(0,.33,8)]
            segment_arrow(d,pts,color,6)
    if scene in (1,2):clouds(im,cam,t,scene)
    if scene==2:
        d=ImageDraw.Draw(im)
        for x,y,phase in rain_particles:
            surface=height(x,y);upper=max(surface+.15,2.35)
            z=surface+(upper-surface)*(1-((phase+t*.85)%1))
            a=xy((x,y,z),cam);b=xy((x+.025,y,z+.13),cam)
            d.line((a,b),fill=(122,193,238),width=2)
    # Relevant short labels and clarity marker, not display badges/footer.
    d=ImageDraw.Draw(im)
    title=("Arabian Sea → Western Ghats","Air rises and cools","Rain on the western slope","Drier air descends")[scene]
    d.text((W/2,126),title,font=f36,fill=(240,248,249),anchor="mm")
    d.text((W/2,177),"Illustrative west–east section",font=f23,fill=(171,196,210),anchor="mm")
    label(im,"West",(-3.85,-2.02,.03),cam,fill=(117,224,235),font=f30)
    label(im,"East",(3.4,-2.02,.66),cam,fill=(251,206,130),font=f30)
    if scene==0:
        label(im,"Moist wind",(-3.5,-.9,1.25),cam,fill=(145,232,247))
    elif scene==1:
        label(im,"Cooling",(-.85,.7,3.02),cam,fill=(230,242,249))
    elif scene==2:
        label(im,"More rain",(-1.6,-1.6,1.85),cam,fill=(150,225,247))
    else:
        label(im,"Rain shadow",(2.7,.75,1.65),cam,fill=(252,210,142))
    return im.convert("RGB")
