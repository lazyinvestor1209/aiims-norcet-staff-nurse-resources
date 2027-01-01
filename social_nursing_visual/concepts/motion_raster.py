"""Reference continuous motion raster adapter; local original graphics only.

Caches one vector background for each teaching step, then draws the moving
marker on a copy. No API, secrets, publishing, audio generation or external assets.
"""
import io
import re
import subprocess
from PIL import Image,ImageDraw
from motion import render_svg,state_at,motion_markers

class RasterMotion:
    def __init__(self,record,scenes,width=1080,*,narrated=False):
        if type(width) is not int or not 180<=width<=1080 or width%9:
            raise ValueError("Canvas must be an exact 9:16 portrait size.")
        self.record=record
        self.width=width
        self.height=width*16//9
        self.scale=width/1080
        self.backgrounds=[]
        for i in range(len(record["steps"])):
            svg=render_svg(record,scenes,i,0,narrated=narrated)
            svg,n=re.subn(r'<g id="motion-overlay">.*?</g>','',svg,count=1,flags=re.S)
            if n!=1:raise ValueError("Expected one motion overlay.")
            output=subprocess.run(["inkscape","--pipe","--export-type=png","--export-filename=-",
                f"--export-width={width}"],input=svg.encode(),capture_output=True,check=True,timeout=30).stdout
            with Image.open(io.BytesIO(output)) as im:
                if im.size!=(self.width,self.height):raise ValueError("Unexpected rendered diagram dimensions.")
                self.backgrounds.append(im.convert("RGB"))

    def xy(self,p):
        return ((p[0]+140)*self.scale,(p[1]+462)*self.scale)

    def frame(self,clock,index):
        step_index,t=state_at(clock,index)
        step=self.record["steps"][step_index]
        image=self.backgrounds[step_index].copy()
        d=ImageDraw.Draw(image)
        points,r=motion_markers(step,t)
        for path,p in zip(step["routes"],points):
            if step["mode"]=="flow":
                # Segment dashes reproduce the reviewed route geometry; not
                # an anatomic velocity, diagnosis or patient measurement.
                for a,b in zip(path,path[1:]):
                    x1,y1=self.xy(a);x2,y2=self.xy(b)
                    length=((x2-x1)**2+(y2-y1)**2)**.5
                    for start in range(0,int(length),max(1,round(21*self.scale))):
                        stop=min(length,start+12*self.scale)
                        if length:
                            u,v=start/length,stop/length
                            d.line((x1+(x2-x1)*u,y1+(y2-y1)*u,x1+(x2-x1)*v,y1+(y2-y1)*v),fill="#B98536",width=max(1,round(7*self.scale)))
            x,y=self.xy(p)
            for radius,fill,outline,w in ((r+6,None,"#D89B39",4),(r,"#F2C46D","#754B24",3)):
                radius*=self.scale
                d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=fill,outline=outline,width=max(1,round(w*self.scale)))
        return image
