"""Pinned public DEM context for Western Ghats (no political boundaries).

Mapzen Terrarium tiles (GMTED2010/ETOPO1 regional source credit), native
perspective projection, original color grading, no remote video provider.
No imagery downloads other than these exact public data tiles.
"""
from __future__ import annotations
from pathlib import Path
import hashlib, io, math, time
from urllib import request,error
import numpy as np
from PIL import Image,ImageDraw,ImageFont

W,H,FPS=720,1280,24
PINNED={
    "6/44/28":("ead11d24c32da5f47bfb26b74fbba573dc04e05592234ee693c062b6f53f7c19",63809),
    "6/45/28":("bb33e53fa8d739c28ad546e53d95cd0f2d0113b611e59e7a926f566b0517410f",70919),
}
URL="https://elevation-tiles-prod.s3.amazonaws.com/terrarium/"
SOURCE_INFO={"terrain_tiles":"https://registry.opendata.aws/terrain-tiles/",
             "attribution":"https://github.com/tilezen/joerd/blob/master/docs/attribution.md",
             "data_sources":"https://github.com/tilezen/joerd/blob/master/docs/data-sources.md",
             "credit":"Mapzen Terrain Tiles; GMTED2010 courtesy USGS; ETOPO1 NOAA/NESDIS/NCEI.",
             "limitations":"Native rendered view of interpolated regional physical relief, approximate Web Mercator; elevation tinted, vertical exaggeration x8. No political border, satellite image, rainfall raster or survey-grade navigation."}
class TerrainError(RuntimeError):pass
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw): raise TerrainError("UNEXPECTED_TILE_REDIRECT")
def tile_bytes(key,*,opener=None,sleep=time.sleep):
    if key not in PINNED:raise TerrainError("UNPINNED_TILE")
    opener=opener or request.build_opener(NoRedirect())
    digest,size=PINNED[key]
    for attempt in range(3):
        try:
            req=request.Request(URL+key+".png",headers={"User-Agent":"JustMockAI-offline-native-geography/1"})
            with opener.open(req,timeout=20) as response:
                if response.status!=200:raise TerrainError("TILE_STATUS")
                data=response.read(size+1)
            if len(data)!=size or hashlib.sha256(data).hexdigest()!=digest:
                raise TerrainError("TILE_BYTES_DRIFT")
            return data
        except error.HTTPError as exc:
            if exc.code not in (429,500,502,503,504) or attempt==2:raise TerrainError("TILE_HTTP_"+str(exc.code)) from None
        except (TimeoutError,error.URLError) as exc:
            if attempt==2:raise TerrainError("TILE_TRANSIENT_EXHAUSTED") from None
        sleep(2**attempt)
    raise TerrainError("TILE_UNAVAILABLE")

def pixel(lon,lat):
    # Web Mercator tile-relative pixel coordinate. Both pinned z6 tiles span lon 67.5–78.75, lat near 17–22.
    n=64*256
    x=(lon+180)/360*n-44*256
    rad=np.radians(lat)
    y=(1-np.arcsinh(np.tan(rad))/np.pi)/2*n-28*256
    return x,y

def elevation(tiles):
    arr=[]
    for key in PINNED:
        data=tiles[key]
        dig,size=PINNED[key]
        if len(data)!=size or hashlib.sha256(data).hexdigest()!=dig:raise TerrainError("TILE_BYTES_DRIFT")
        with Image.open(io.BytesIO(data)) as im:
            if im.size!=(256,256) or im.format!="PNG":raise TerrainError("TILE_FORMAT")
            p=np.array(im.convert("RGB"),dtype=np.float64)
        arr.append(p[:,:,0]*256+p[:,:,1]+p[:,:,2]/256-32768)
    return np.concatenate(arr,axis=1)

# Actual geographic viewport (not an India outline). Map labels use measured coordinates.
WEST,EAST,SOUTH,NORTH=71.75,75.05,17.55,20.55
NX,NY=80,70
X,Y=np.meshgrid(np.linspace(WEST,EAST,NX),np.linspace(SOUTH,NORTH,NY))
px,py=pixel(X,Y)
x0,y0=pixel(WEST,SOUTH);x1,y1=pixel(EAST,NORTH)
XC,YC=(x0+x1)/2,(y0+y1)/2
scale=128.0 # rendering units only; horizontal geometry is derived from source pixels

def _mesh(data):
    ix=np.floor(px).astype(int);iy=np.floor(py).astype(int)
    if ix.min()<0 or iy.min()<0 or ix.max()+1>=data.shape[1] or iy.max()+1>=data.shape[0]:
        raise TerrainError("REGION_OUTSIDE_PINNED_TILES")
    fx,fy=px-ix,py-iy
    z=(data[iy,ix]*(1-fx)*(1-fy)+data[iy,ix+1]*fx*(1-fy)
       +data[iy+1,ix]*(1-fx)*fy+data[iy+1,ix+1]*fx*fy)
    # Approx at 19°N ~2.3 km source pixel; x8 exaggerated elevation, sea surface clipped to Z=0.
    verts=np.stack(((px-XC)/scale,(YC-py)/scale,np.maximum(z,0)*8/(2300*scale)),axis=-1).reshape(-1,3)
    i=np.arange(NX*NY).reshape(NY,NX);faces=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],axis=-1).reshape(-1,4)
    q=verts[faces];norm=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=-1,keepdims=True),1e-10)
    light=np.maximum(0,norm@np.array([-.44,.22,.87]))
    h=z.reshape(-1)[faces].mean(axis=1)
    stops=[-1800,-10,0,50,350,700,1400,2200]
    palette=np.array([[16,44,69],[48,101,118],[66,112,75],[70,120,76],[101,135,78],[139,147,99],[175,159,118],[204,184,150]])
    rgb=np.stack([np.interp(h,stops,palette[:,k]) for k in range(3)],axis=1)*(.66+.34*light[:,None])
    return verts,faces,np.clip(rgb,0,255).astype(int)

def _cam(t):
    u=min(1,max(0,(t-.30)/5.2));u=u*u*(3-2*u)
    target=np.array([0.,.0,.0])* (1-u)+u*np.array([.07,.04,.02])
    ang=math.radians(9+u*30)
    dist=2.65-u*.7
    pos=target+np.array([.10,-math.sin(ang)*dist,math.cos(ang)*dist])
    f=target-pos;f/=np.linalg.norm(f)
    right=np.cross(f,np.array([0,1.,0]));right/=np.linalg.norm(right)
    up=np.cross(right,f)
    return pos,right,up,f

def _project(points,cam):
    pos,right,up,f=cam;delta=np.asarray(points)-pos;dep=delta@f
    screen=np.column_stack((W/2+880*(delta@right)/dep,H*.50-880*(delta@up)/dep))
    return screen,dep
def _anchor(lon,lat,z=0.04):
    x,y=pixel(lon,lat)
    return [(x-XC)/scale,(YC-y)/scale,z]

def build_renderer(tiles):
    verts,faces,colors=_mesh(elevation(tiles))
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    title=ImageFont.truetype(font,36);label_font=ImageFont.truetype(font,24);small=ImageFont.truetype(font,16)
    bg=Image.new("RGB",(W,H),(11,24,37))
    def frame(t):
        cam=_cam(t);im=bg.copy();d=ImageDraw.Draw(im)
        screen,depth=_project(verts,cam)
        for idx in np.argsort(-depth[faces].mean(axis=1)):
            d.polygon([tuple(v) for v in screen[faces[idx]]],fill=tuple(colors[idx]))
        d.text((35,75),"West coast of India",font=title,fill=(250,251,250),stroke_width=2,stroke_fill=(15,28,38))
        for label,lon,lat,z,offset in (("Arabian Sea",72.25,18.9,.005,(-60,45)),
                                       ("Western Ghats",73.58,19.,.04,(18,-32)),
                                       ("East / inland",74.48,18.8,.03,(10,44))):
            screen0,_=_project([_anchor(lon,lat,z)],cam);x,y=map(float,screen0[0]);tx,ty=x+offset[0],y+offset[1]
            sw=d.textlength(label,font=label_font);tx=min(W-sw/2-20,max(sw/2+20,tx));ty=min(H-100,max(140,ty))
            d.line([(x,y),(tx,ty)],fill=(248,248,246),width=2)
            d.text((tx,ty),label,anchor="mm",font=label_font,fill=(248,248,246),stroke_width=2,stroke_fill=(13,24,34))
        d.text((W-50,85),"N",anchor="mm",font=label_font,fill=(248,248,246));d.polygon([(W-50,95),(W-57,113),(W-50,108),(W-43,113)],fill=(248,248,246))
        d.text((W/2,H-53),"Mapzen / USGS / NOAA • Relief ×8",anchor="mm",font=small,fill=(248,248,246),stroke_width=2,stroke_fill=(13,24,34))
        return im
    receipt={**SOURCE_INFO,"tiles":[{"tile":k,"url":URL+k+".png","sha256":v[0],"bytes":v[1]} for k,v in PINNED.items()],
             "bounds_deg":[WEST,SOUTH,EAST,NORTH],"vertices":len(verts),"quads":len(faces),
             "source_pixels_approx_m":2300,"vertical_exaggeration":8}
    return frame,receipt
