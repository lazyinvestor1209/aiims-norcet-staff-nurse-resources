import os, math, json, hashlib, subprocess, wave, re, sys
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
W,H=1080,1920
C=(241,245,252);M=(175,191,215);V=(189,169,255);A=(74,229,209);R=(255,119,105);Y=(255,202,124)
sections=[
 ("A pulse oximeter uses which principle?","A pulse oximeter uses which principle? जवाब है light absorption. ये छोटी मशीन oxygen का अंदाज़ा कैसे लगाती है?",0,12),
 ("RED + INFRARED","लाल और infrared light उंगली से होकर दूसरी तरफ detector तक जाती हैं। Oxygen वाला और बिना oxygen वाला haemoglobin इन lights को अलग तरह से absorb करते हैं।",12,25),
 ("SpO₂ + Pulse rate","हर pulse के साथ blood की मात्रा बदलती है। मशीन light signal पढ़कर SpO2 का अनुमान और pulse rate दिखाती है। ये blood test नहीं है।",25,37),
 ("Reading ≠ Diagnosis","ठंडी उंगली, कम blood flow, nail polish, हिलना और skin pigmentation accuracy पर असर डाल सकते हैं। सिर्फ reading नहीं, मरीज़ के लक्षण भी देखो।",37,51),
 ("Exam tip: LIGHT ABSORPTION","Exam के लिए याद रखो, light absorption. इसे save कर लो, revision में काम आएगा।",51,59)]
notes=[
 ["How does it estimate oxygen?","Think: without a blood sample"],
 ["Red light + near-infrared light","Detector on the opposite side"],
 ["Arterial pulses change light signal","Estimate, not a blood test"],
 ["Cold finger • poor blood flow","Nail polish • movement • skin pigmentation"],
 ["SpO₂ estimates oxygen saturation","Always assess the patient, not only the number"]]
@lru_cache(None)
def f(n,dev=False,b=True):
 p='/usr/share/fonts/truetype/noto/NotoSansDevanagari-'+('Bold' if b else 'Regular')+'.ttf' if dev else '/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf'
 return ImageFont.truetype(p,n,layout_engine=ImageFont.Layout.RAQM)
def runs(s):return [(m.group(),bool(re.search('[\u0900-\u097f]',m.group()))) for m in re.finditer(r'[\u0900-\u097f]+|[^\u0900-\u097f]+',s)]
def wd(d,s,n,b=True):return sum(d.textlength(t,font=f(n,v,b)) for t,v in runs(s))
def tx(d,s,x,y,n,c=C,b=True,center=False):
 if center:x-=wd(d,s,n,b)/2
 for t,dev in runs(s):
  d.text((x,y+n),t,font=f(n,dev,b),fill=c,anchor='ls');x+=d.textlength(t,font=f(n,dev,b))
def fit(d,s,x,y,w,n,c=C,b=True):
 size=n
 while size>=20 and wd(d,s,size,b)>w:size-=1
 assert wd(d,s,size,b)<=w,s
 tx(d,s,x,y,size,c,b)
def box(d,b,color=(23,35,56),outline=None,r=30):d.rounded_rectangle(b,radius=r,fill=color,outline=outline,width=3)
def arrow(d,x0,y0,x1,y1,col,width=8):
 d.line((x0,y0,x1,y1),fill=col,width=width);a=math.atan2(y1-y0,x1-x0)
 d.polygon([(x1,y1),(x1-23*math.cos(a-.5),y1-23*math.sin(a-.5)),(x1-23*math.cos(a+.5),y1-23*math.sin(a+.5))],fill=col)
bg=Image.new('RGB',(W,H));a=np.zeros((H,W,3),np.uint8)
for y in range(H):
 for k,(x,z) in enumerate(zip((15,20,38),(16,31,51))):a[y,:,k]=round(x+(z-x)*y/H)
bg=Image.fromarray(a)
probes=[Image.open('probe-%d.png'%i).convert('RGBA') for i in range(3)]
def frame(t):
 i=next((j for j,z in enumerate(sections) if z[2]<=t<z[3]),4);local=t-sections[i][2];im=bg.copy();d=ImageDraw.Draw(im)
 tx(d,'JUSTMOCKAI',66,86,37,C);tx(d,'NURSING  •  EXAM CONCEPT',66,142,26,V)
 d.line((66,195,1014,195),fill=(69,78,110),width=2)
 tx(d,'%02d / 05'%(i+1),66,225,26,M)
 if i==0:
  tx(d,'Pulse Oximeter',66,281,63)
  tx(d,'कैसे काम करता है?',66,363,53,V)
 else:fit(d,sections[i][0],66,281,950,56)
 box(d,(66,470,1014,1050),(25,39,61),(77,91,123),r=34)
 # Teaching model: 3D product perspective crossfade + modest digital movement, not patient footage.
 p=probes[(0,1,2,0,1)[i]];px=66+int(5*math.sin(local*.9));src=p.resize((944,573),Image.Resampling.LANCZOS);im.paste(src,(px,475),src)
 box(d,(110,985,970,1037),(11,20,39),r=18);tx(d,'Illustrative device • example values, not a patient reading',540,995,23,M,False,True)
 box(d,(66,1095,1014,1645),(16,29,48),(64,82,112),r=34)
 if i==0:
  tx(d,'Which principle?',116,1130,39,C)
  for j,(label,ans) in enumerate([('A  Light absorption',True),('B  Sound waves',False),('C  Body temperature',False)]):
   yy=1211+j*110;active=ans and local>4
   box(d,(116,yy,964,yy+83),(21,80,78) if active else (31,48,71),A if active else (60,75,103),r=18)
   tx(d,label,153,yy+16,32,A if active else C)
 elif i==1:
  tx(d,'LIGHT TRANSMISSION',116,1130,32,C)
  box(d,(250,1210,830,1300),(41,55,75),r=25)
  tx(d,'RED + INFRARED LED',540,1228,33,C,True,True)
  box(d,(205,1340,875,1435),(134,81,65),r=46)
  tx(d,'FINGERTIP',540,1364,30,C,True,True)
  box(d,(250,1485,830,1575),(36,67,77),r=25);tx(d,'PHOTODETECTOR',540,1505,31,A,True,True)
  for x,col in [(410,R),(650,V)]:
   arrow(d,x,1300,x,1480,col,8)
   for j in range(3):
    y=1302+((local*90+j*61)%174);d.ellipse((x-8,y-8,x+8,y+8),fill=col)
  tx(d,'Infrared shown in violet for teaching',540,1605,23,M,False,True)
 elif i==2:
  tx(d,'PULSATILE LIGHT SIGNAL',116,1135,33,C)
  pts=[]
  for x in range(130,955,3):
   t1=(x-130)/170 + local*2
   y=1360-95*(max(0,math.sin(2*math.pi*t1))**4)-22*max(0,math.sin(2*math.pi*t1-1.4))
   pts.append((x,y))
  d.line(pts,fill=A,width=7);d.line((130,1390,950,1390),fill=(76,92,120),width=2)
  box(d,(116,1460,520,1580),(27,69,73),r=18);box(d,(560,1460,964,1580),(33,46,77),r=18);tx(d,'SpO₂ estimate',318,1490,30,A,True,True);tx(d,'Pulse rate',762,1490,30,V,True,True)
 elif i==3:
  tx(d,'Factors affecting accuracy',116,1135,35,C)
  labels=['Cold finger / low blood flow','Nail polish / movement','Skin pigmentation']
  for j,label in enumerate(labels):
   yy=1210+j*104;box(d,(116,yy,964,yy+82),(40,47,66),r=20)
   tx(d,'!',144,yy+15,37,Y);fit(d,label,195,yy+20,735,30)
  tx(d,'Assess symptoms and clinical status',540,1540,32,Y,True,True)
 else:
  tx(d,'EXAM REVISION',540,1140,34,V,True,True)
  tx(d,'LIGHT ABSORPTION',540,1240,51,A,True,True)
  tx(d,'SpO₂ is an estimate',540,1340,39,C,True,True)
  box(d,(200,1450,880,1560),(37,66,72),r=24);tx(d,'Revision के लिए save करो',540,1480,36,A,True,True)
 fit(d,notes[i][0],66,1685,950,35,C)
 fit(d,notes[i][1],66,1745,950,28,M,False)
 d.rectangle((66,1834,1014,1841),fill=(48,62,87));d.rectangle((66,1834,66+int(948*t/59),1841),fill=V)
 tx(d,'Source: FDA + NIH  •  Educational illustration',66,1858,23,M,False)
 return im
if __name__=='__main__':
 manifest={'lesson_id':'nursing-pulse-oximetry-light-absorption-20270102','source_id':'nursing-pulse-ox-fda-nih-original-v1','sources':['https://www.fda.gov/consumers/consumer-updates/pulse-oximeter-basics','https://www.nhlbi.nih.gov/news/2023/updating-pulse-oximeters'],'transcript':' '.join(x[1] for x in sections),'sections':[{'title':x[0],'words':len(x[1].split()),'script':x[1],'provisional_start_sec':x[2],'provisional_end_sec':x[3]} for x in sections],'visual_rights':'Original Blender geometric model and original PIL diagram; no third party footage, images or music; generic training illustration, not branded medical product. Infrared trace false-color educational representation.','timing':'Provisional only; no voice yet, require actual Kore audio duration and alignment before publishing.'}
 manifest['transcript_sha256']=hashlib.sha256(manifest['transcript'].encode()).hexdigest();open('manifest.json','w').write(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 sheet=Image.new('RGB',(5*270,480))
 for j,x in enumerate(sections):sheet.paste(frame((x[2]+x[3])/2).resize((270,480),Image.Resampling.LANCZOS),(270*j,0))
 sheet.save('morning-contact.jpg',quality=95)
 if '--still' in sys.argv:sys.exit(0)
 fps=15
 p=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-framerate',str(fps),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart','nursing-pulse-ox-visual-only-REVIEW.mp4'],stdin=subprocess.PIPE)
 for k in range(59*fps):p.stdin.write(frame(k/fps).tobytes())
 p.stdin.close();assert p.wait()==0
