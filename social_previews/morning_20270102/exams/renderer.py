
from PIL import Image, ImageDraw, ImageFont
import math, functools, hashlib, json, subprocess, sys, os
from pathlib import Path
BASE=(540,960); SCALE=2; SIZE=(1080,1920)
FPS=10; OUTPUT_FPS=30
NAVY=(12,17,37); TEXT='#f3f7ff'; MUTED='#afbedc'; GOLD='#ffcb67'; BLUE='#80dcf2'; PURPLE='#a093ff'
SCENES=[
("Where the Narmada begins", "Amarkantak • Madhya Pradesh", "The Narmada rises in the Amarkantak region.", 5.5),
("What is a rift valley?", "Faults • a long depressed zone", "A long, lower valley formed by faulting.",12.5),
("Between two mountain ranges","Westward • toward the Arabian Sea","North: Vindhya. South: Satpura.",9),
("The mouth of the Narmada","Beyond Bharuch • Gulf of Khambhat","River water meets tidal seawater in an estuary.",12),
("The exam clue","Two major west-flowing rivers","Narmada and Tapi flow west to the Arabian Sea.",5.5)]
SOURCES=["https://cwc.gov.in/sites/default/files/volume-3.pdf#page=118",
"https://cdn.s3waas.gov.in/s31068c6e4c8051cfd4e9ea8072e3189e2/uploads/2023/05/2023051265.pdf#page=78",
"https://cwc.gov.in/sites/default/files/flood-appraisal-report-nbo-2024.pdf#page=17",
"https://cwc.gov.in/sites/default/files/admin/lower-narmada-amp-tapi-subzone-3b.pdf#page=16"]
@functools.lru_cache(None)
def font(n,b=False): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n*SCALE)
def xy(x,y): return round(x*SCALE),round(y*SCALE)
def polygon(d,points,**k): d.polygon([xy(*p) for p in points],**k)
def line(d,pts,fill,width=1): d.line([xy(*p) for p in pts],fill=fill,width=max(1,round(width*SCALE)),joint='curve')
def circle(d,x,y,r,fill,outline=None,width=1): d.ellipse([xy(x-r,y-r),xy(x+r,y+r)],fill=fill,outline=outline,width=width*SCALE)
def box(d,x0,y0,x1,y1,r,fill,outline=None,width=1): d.rounded_rectangle([xy(x0,y0),xy(x1,y1)],radius=r*SCALE,fill=fill,outline=outline,width=width*SCALE)
def label(d,x,y,s,n=17,c=TEXT,b=False,a='la'):
 f=font(n,b); bb=d.textbbox(xy(x,y),s,font=f,anchor=a)
 if bb[0]<0 or bb[2]>SIZE[0] or bb[1]<0 or bb[3]>SIZE[1]: raise RuntimeError(f'out-of-frame {s}: {bb}')
 d.text(xy(x,y),s,font=f,fill=c,anchor=a)
def arrow(d,a,b,color=BLUE,w=4,head=11):
 x0,y0=a;x1,y1=b;dx=x1-x0;dy=y1-y0;l=math.hypot(dx,dy)
 ux=dx/l;uy=dy/l;line(d,[a,b],color,w)
 polygon(d,[b,(x1-head*ux-head*.55*uy,y1-head*uy+head*.55*ux),(x1-head*ux+head*.55*uy,y1-head*uy-head*.55*ux)],fill=color)
def proj(x,y,z): return 83+x*74+(y-3)*14,449+y*49-z*40-(x-2.5)*18
def elev(x,y):
 return .10+(1.2*math.exp(-((y-1)/.55)**2)+1.0*math.exp(-((y-4.9)/.65)**2))*(1+.20*math.sin(x*3.8+y))+.16*x/5
def pwater(x):
 y=3+.1*math.sin(5*x);return proj(x,y,elev(x,y)+.035)
@functools.lru_cache(None)
def base(i):
 im=Image.new('RGB',SIZE,NAVY);d=ImageDraw.Draw(im)
 label(d,30,32,'JustMockAI',24,b=True);label(d,510,36,'EXAMS',16,PURPLE,True,'ra')
 box(d,30,77,510,84,4,'#2b3152')
 label(d,30,108,'INDIAN GEOGRAPHY',17,GOLD,True)
 label(d,30,150,SCENES[i][0],26,b=True)
 label(d,30,190,SCENES[i][1],17,MUTED)
 box(d,30,235,510,270,10,'#293752','#7182a7')
 label(d,270,252,'SCHEMATIC • NOT TO SCALE • NOT A MAP',15,'#ffe2a6',True,'mm')
 box(d,30,839,510,895,10,'#26334f','#455775')
 txt=SCENES[i][2]
 if len(txt)>48:
  words=txt.split(); q=''; lines=[]
  for w in words:
   trial=(q+' '+w).strip()
   if d.textlength(trial,font=font(16,True))>440*SCALE:
    lines.append(q);q=w
   else:q=trial
  if q:lines.append(q)
  for j,s in enumerate(lines):label(d,270,851+j*19,s,16,TEXT,True,'ma')
 else:label(d,270,867,txt,16,TEXT,True,'mm')
 label(d,30,924,'Original diagram • Sources: CWC & Dhar DSR',14,MUTED)
 if i in (0,2):
  # A purely conceptual heightfield. No actual elevations or river geometry are asserted.
  faces=[];n=50
  for a in range(n):
   for b in range(n):
    x0,x1=a*5/n,(a+1)*5/n;y0,y1=b*6/n,(b+1)*6/n
    q=[(x,y,elev(x,y)) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    faces.extend(((y0-.15*x0,(q[0],q[1],q[2])),(y0-.15*x0+.001,(q[0],q[2],q[3]))))
  for _,vs in sorted(faces,key=lambda z:z[0]):
   a,b,c=vs;u=[b[j]-a[j] for j in range(3)];v=[c[j]-a[j] for j in range(3)]
   norm=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);mag=math.sqrt(sum(v*v for v in norm))
   light=max(.2,(norm[0]*-.30+norm[1]*-.30+norm[2]*.905)/mag)
   z=sum(p[2] for p in vs)/3;shade=.53+.47*light
   rgb=tuple(int(v*shade) for v in (120+32*min(1,z),108+10*min(1,z),62+20*min(1,z)))
   polygon(d,[proj(*p) for p in vs],fill=rgb)
  river=[pwater(j*5/150) for j in range(151)]
  line(d,river,'#153b51',18);line(d,river,'#368dce',12);line(d,river,'#79d9ec',3)
  label(d,40,297,'W',21,TEXT,True);label(d,500,297,'E',21,TEXT,True,'ra')
  arrow(d,(423,312),(116,312),'#a5b9e9',2,7)
  label(d,270,301,'FLOW WEST',12,MUTED,True,'mm')
  label(d,270,350,'N • Vindhya range',16,'#f8eac7',True,'mm')
  label(d,270,786,'S • Satpura range',16,'#f8eac7',True,'mm')
  label(d,30,810,'Arabian Sea',16,BLUE,True);label(d,510,810,'Amarkantak',16,GOLD,True,'ra')
 return im
def faultblock(d,x0,x1,y0=560,z=0,top='#a48b5d',depth='#5d5140'):
 # projected crustal cuboid: front top x0..x1, back edge dx=50, dy=-64.
 h=130;dx,dy=46,-68; y=y0+z
 polygon(d,[(x0,y),(x1,y),(x1+dx,y+dy),(x0+dx,y+dy)],fill=top)
 polygon(d,[(x0,y),(x1,y),(x1,y+h),(x0,y+h)],fill=depth)
 polygon(d,[(x1,y),(x1+dx,y+dy),(x1+dx,y+dy+h),(x1,y+h)],fill='#3d382e')
 for off,c in ((32,'#917252'),(68,'#9b855e'),(103,'#887652')):
  line(d,[(x0,y+off),(x1,y+off)],c,3);line(d,[(x1,y+off),(x1+dx,y+dy+off)],'#6b5844',2)
def frame(i,t):
 if i not in range(5) or not 0<=t<=1:raise ValueError('scene/progress')
 im=base(i).copy();d=ImageDraw.Draw(im)
 box(d,30,77,max(34,30+round(480*(i+t)/5)),84,4,PURPLE)
 if i==0:
  x,y=pwater(4.94);r=14+4*math.sin(t*math.tau)
  circle(d,x,y,r,'#ffffff',GOLD,2);circle(d,x,y,6,BLUE)
  label(d,505,375,'Source region',17,GOLD,True,'ra')
  line(d,[(475,395),(466,410),(x,y-14)],GOLD,2)
  label(d,270,725,'Conceptual spring → river valley',16,TEXT,True,'mm')
 elif i==1:
  # side view, no geographic axes here. This is a generalised fault diagram.
  label(d,270,320,'CROSS-SECTION: FAULTING',18,GOLD,True,'mm')
  faultblock(d,68,197);faultblock(d,323,439)
  offset=50*(.15+.85*t*t*(3-2*t))
  faultblock(d,202,318,z=offset,top='#b19a6e')
  line(d,[(198,555),(198,690)],'#ffca8e',3);line(d,[(319,555),(319,690)],'#ffca8e',3)
  arrow(d,(259,397),(259,495+offset),BLUE,4)
  label(d,259,375,'Downward relative movement',15,BLUE,True,'mm')
  label(d,125,741,'Higher block',16,TEXT,True,'mm')
  label(d,270,770,'Rift valley',18,GOLD,True,'mm')
  label(d,389,741,'Higher block',16,TEXT,True,'mm')
  label(d,270,803,'Generalised crustal section',15,MUTED,False,'mm')
 elif i==2:
  for j in range(6):
   x=5-((t*2.3+j*.83)%5);px,py=pwater(x)
   # path-tangent to west regardless meander (decrease x).
   qx,qy=pwater(max(0,x-.12));rx,ry=pwater(min(5,x+.12))
   if (rx,ry)!=(qx,qy): arrow(d,(rx,ry),(qx,qy),'#c4faff',3,7)
 elif i==3:
  # Original conceptual estuary with no actual coastline or location outline.
  label(d,45,312,'SEA',18,BLUE,True);label(d,495,312,'RIVER',18,GOLD,True,'ra')
  polygon(d,[(43,392),(495,392),(495,567),(416,580),(310,604),(195,639),(43,674)],fill='#695b41')
  polygon(d,[(43,674),(195,639),(310,604),(416,580),(495,567),(495,742),(43,742)],fill='#2c7fa9')
  # Wider sea side, meeting a narrower river channel at right; no exact geometry claimed.
  polygon(d,[(43,454),(195,510),(305,546),(408,574),(495,585),(495,622),(407,635),(305,662),(195,700),(43,744)],fill='#246c91')
  polygon(d,[(43,454),(195,510),(305,546),(408,574),(495,585),(495,622),(407,635),(305,662),(195,700),(43,744)],outline='#83c7cf')
  polygon(d,[(43,490),(195,540),(305,565),(405,585),(495,595),(495,612),(407,620),(305,643),(195,671),(43,717)],fill='#539da9')
  for j in range(3):
   x=470-((t*180+j*102)%400);arrow(d,(x,599),(x-38,599),'#b8fcff',3,9)
   x=76+((t*150+j*110)%365);arrow(d,(x,625),(x+27,625),'#ffcf7b',3,9)
  label(d,270,363,'Widening river mouth',20,TEXT,True,'mm')
  box(d,45,755,495,813,9,'#202e48')
  label(d,65,774,'← River flow',16,BLUE,True)
  label(d,477,774,'Tidal inflow →',16,GOLD,True,'ra')
  label(d,270,798,'Arrows show opposite water movement',13,MUTED,False,'mm')
 elif i==4:
  label(d,42,315,'WEST',16,BLUE,True);label(d,498,315,'EAST',16,GOLD,True,'ra')
  for k,(name,cy) in enumerate((('NARMADA',460),('TAPI',655))):
   box(d,44,cy-65,496,cy+65,18,'#26334f','#4c607f')
   label(d,268,cy-36,name,26,TEXT,True,'mm')
   line(d,[(440,cy+16),(95,cy+16)],'#478cb6',15)
   for j in range(5):
    x=430-((t*220+j*65)%310);arrow(d,(x,cy+16),(x-25,cy+16),'#c6efff',3,8)
   label(d,270,cy+41,'West-flowing',15,BLUE,True,'mm')
  label(d,270,780,'Recall both for exam revision',19,GOLD,True,'mm')
 return im
def qa():
 rows=[]
 for i in range(5):
  a=frame(i,.12);b=frame(i,.83)
  assert a.size==SIZE and b.size==SIZE
  ha=hashlib.sha256(a.tobytes()).hexdigest();hb=hashlib.sha256(b.tobytes()).hexdigest()
  assert ha!=hb
  rows.append({'scene':i,'first_hash':ha,'second_hash':hb,'motion_distinct':True,'duration_seconds':SCENES[i][3]})
 return rows
def render(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 qa_result=qa()
 for i in range(5):frame(i,.53).resize((540,960),Image.Resampling.LANCZOS).save(out/f'scene-{i+1}.png')
 contact=Image.new('RGB',(5*324,576),NAVY)
 for i in range(5):contact.paste(frame(i,.53).resize((324,576),Image.Resampling.LANCZOS),(i*324,0))
 contact.save(out/'contact-sheet.png')
 vid=out/'narmada-visual-only-REVIEW.mp4'
 args=['ffmpeg','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','pipe:0','-an','-vf','fps=30','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','20','-movflags','+faststart',str(vid)]
 p=subprocess.Popen(args,stdin=subprocess.PIPE)
 frames=0
 for i,(_,_,_,seconds) in enumerate(SCENES):
  n=round(seconds*FPS)
  for j in range(n):p.stdin.write(frame(i,j/max(1,n-1)).tobytes());frames+=1
 p.stdin.close();assert p.wait()==0
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(vid)]))
 v=[s for s in info['streams'] if s['codec_type']=='video'];assert len(v)==1 and v[0]['width']==1080 and v[0]['height']==1920
 assert not any(s['codec_type']=='audio' for s in info['streams'])
 duration=float(info['format']['duration']);assert abs(duration-sum(s[3] for s in SCENES))<.1
 receipt={'status':'HELD visual-only; no narration, no production admission','source_urls':SOURCES,'original_shapes_only':True,'no_geographic_geometry':True,'motion_qa':qa_result,'render_samples':frames,'duration_seconds':duration,'video_dimensions':list(SIZE),'output_fps':v[0]['r_frame_rate'],'audio_streams':0,'video_sha256':hashlib.sha256(vid.read_bytes()).hexdigest()}
 (out/'review-receipt.json').write_text(json.dumps(receipt,indent=2))
 print(json.dumps(receipt,indent=2))
if __name__=='__main__':render(sys.argv[1])
