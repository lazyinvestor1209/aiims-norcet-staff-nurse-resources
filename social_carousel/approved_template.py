"""SarkariPe Nursing: v2 sky-blue 1080×1350 carousel template.
Use verified exam provenance, new questions, plain-English answers, approved logo.
Keep question, answer and final promotional backgrounds, layout and footer consistent.
Brand logo source: https://sarkaripe.pages.dev/favicon.svg?v=2-sarkaripe
"""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import os,subprocess,tempfile,math
from functools import lru_cache
OUT=Path(__file__).parent
W,H=1080,1350
FONT=Path('/usr/share/fonts/truetype/artifacts/inter')
NAVY='#162B42'; BRAND='#245EA7'; SKY='#E7F5FF'; SKY2='#C8E8FD'
DEEP='#164F80'; WHITE='#FFFFFF'; INK=NAVY; MUTED='#465C73'; BORDER='#C8DEED'
BLUE='#245EA7'; AQUA='#B9F4DF'; CHECK='#127B61'; DARK_LINE='#3B7199'
IG='@sarkaripe.nursing'; DOMAIN='sarkaripe.pages.dev'; TG='t.me/sarkaripenursing'
LOGO_SVG='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-labelledby="title"><title id="title">SarkariPe</title><rect width="64" height="64" rx="15" fill="#245EA7"/><path fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" d="M31 43c-6-5-13-7-21-6V16c8-1 15 1 21 6v21Zm0 0c6-5 13-7 21-6v-9M31 22c5-4 10-6 16-6"/><path fill="none" stroke="#B9F4DF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" d="m40 25 5 5 10-12"/></svg>'''
@lru_cache(maxsize=2)
def font_path(bold):
    explicit = os.environ.get('SARKARIPE_FONT_BOLD' if bold else 'SARKARIPE_FONT_REGULAR')
    if explicit:
        return explicit
    local = FONT/('Inter_700Bold.ttf' if bold else 'Inter_400Regular.ttf')
    if local.exists():
        return str(local)
    return subprocess.check_output(['fc-match','-f','%{file}','Inter:style='+('Bold' if bold else 'Regular')],text=True).strip()
@lru_cache(maxsize=128)
def F(size,bold=False):
    return ImageFont.truetype(font_path(bold),size)
def tx(d,xy,s,size,fill=INK,bold=False,anchor='lt'):
    d.text(xy,s,font=F(size,bold),fill=fill,anchor=anchor)
def tw(d,s,size,bold=False):return d.textlength(s,font=F(size,bold))
def wrap(d,s,size,mw,bold=False):
    a=[]; line=''
    for word in s.split():
        w=(line+' '+word).strip()
        if line and tw(d,w,size,bold)>mw:a.append(line);line=word
        else:line=w
    if line:a.append(line)
    return a
def para(d,x,y,s,size,mw,fill=INK,bold=False,lh=1.26):
    lines=wrap(d,s,size,mw,bold)
    for i,line in enumerate(lines): tx(d,(x,y+round(i*size*lh)),line,size,fill,bold)
    return y+round(len(lines)*size*lh)
def rr(d,box,r,fill,outline=None,width=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def make_logo():
    with tempfile.TemporaryDirectory() as td:
        p=Path(td);(p/'logo.svg').write_text(LOGO_SVG)
        subprocess.run(['inkscape',str(p/'logo.svg'),'--export-filename='+str(p/'logo.png'),'--export-width=512','--export-height=512'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
        return Image.open(p/'logo.png').convert('RGBA').copy()
LOGO=make_logo()
def icon(d,x,y,kind,size=34,color=BRAND,width=3):
    # Simple vector-style glyphs; consistent strokes across the design.
    s=size
    if kind=='instagram':
        d.rounded_rectangle((x,y,x+s,y+s),radius=round(s*.25),outline=color,width=width)
        d.ellipse((x+s*.25,y+s*.25,x+s*.75,y+s*.75),outline=color,width=width)
        d.ellipse((x+s*.73,y+s*.13,x+s*.86,y+s*.26),fill=color)
    elif kind=='telegram':
        d.polygon([(x,y+s*.42),(x+s,y),(x+s*.72,y+s),(x+s*.49,y+s*.61),(x+s*.21,y+s*.74),(x+s*.28,y+s*.48)],fill=color)
        d.line((x+s*.28,y+s*.48,x+s*.82,y+s*.13,x+s*.49,y+s*.61),fill=WHITE,width=max(1,width-1))
    elif kind=='globe':
        d.ellipse((x,y,x+s,y+s),outline=color,width=width)
        d.ellipse((x+s*.29,y,x+s*.71,y+s),outline=color,width=width)
        d.line((x,y+s*.50,x+s,y+s*.50),fill=color,width=width)
    elif kind=='check':
        d.line((x,y+s*.50,x+s*.35,y+s*.83,x+s,y+s*.1),fill=color,width=max(3,width),joint='curve')
    elif kind=='arrow':
        d.line((x,y+s*.5,x+s*.9,y+s*.5),fill=color,width=width)
        d.line((x+s*.51,y+s*.15,x+s*.92,y+s*.50,x+s*.51,y+s*.86),fill=color,width=width,joint='curve')
    elif kind=='arrow-up-right':
        d.line((x+s*.17,y+s*.83,x+s*.83,y+s*.17),fill=color,width=width)
        d.line((x+s*.17,y+s*.17,x+s*.83,y+s*.17,x+s*.83,y+s*.83),fill=color,width=width,joint='curve')
    elif kind=='book':
        d.line((x+s*.5,y+s*.25,x+s*.5,y+s*.93),fill=color,width=width)
        d.polygon([(x,y+s*.07),(x+s*.50,y+s*.25),(x+s,y+s*.07),(x+s,y+s*.74),(x+s*.50,y+s*.93),(x,y+s*.74)],outline=color,width=width)
    elif kind=='chart':
        d.line((x,y,x,y+s,x+s,y+s),fill=color,width=width)
        d.line((x+s*.13,y+s*.72,x+s*.38,y+s*.52,x+s*.57,y+s*.62,x+s*.91,y+s*.16),fill=color,width=width,joint='curve')
    elif kind=='calendar':
        d.rounded_rectangle((x,y+s*.12,x+s,y+s),radius=5,outline=color,width=width)
        d.line((x,y+s*.39,x+s,y+s*.39),fill=color,width=width)
        d.line((x+s*.25,y,x+s*.25,y+s*.23),fill=color,width=width)
        d.line((x+s*.75,y,x+s*.75,y+s*.23),fill=color,width=width)
        d.line((x+s*.27,y+s*.70,x+s*.45,y+s*.83,x+s*.76,y+s*.53),fill=color,width=width)
def bg():
    im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    c1=(246,251,255);c2=(215,239,255)
    for y in range(H):
        q=y/H
        d.line((0,y,W,y),fill=tuple(round(a*(1-q)+b*q) for a,b in zip(c1,c2)))
    return im
def paste_logo(im,x,y,size):
    a=LOGO.resize((size,size),Image.Resampling.LANCZOS);im.paste(a,(x,y),a)
def wordmark(d,x,y,size=44):
    tx(d,(x,y),'Sarkari',size,NAVY,True)
    tx(d,(x+tw(d,'Sarkari',size,True),y),'Pe',size,BRAND,True)
def header(im,d,subject='CHILD HEALTH NURSING'):
    # Exact live-site colours, logo and font.
    d.rectangle((0,0,W,9),fill=BRAND)
    paste_logo(im,64,47,65)
    wordmark(d,147,45,44)
    tx(d,(149,101),'N U R S I N G',17,MUTED,True)
    tx(d,(1016,57),'NORCET PRACTICE',20,BRAND,True,'rt')
    tx(d,(1016,89),subject.upper(),19,MUTED,False,'rt')
    d.line((64,150,1016,150),fill=BORDER,width=2)
def footer(d,page,dark=False):
    color=WHITE if dark else BRAND; line=DARK_LINE if dark else BORDER
    d.line((64,1218,1016,1218),fill=line,width=2)
    icon(d,64,1252,'instagram',33,color,3)
    tx(d,(110,1252),IG,29,color,True)
    for i in range(5): rr(d,(812+i*25,1265,830+i*25,1271),3,('#93D0FC' if dark else BRAND) if i==page-1 else line)
    tx(d,(1016,1259),f'{page}/5',22,color,False,'rt')
def exam_label(d,exam,y=188,dark=False):
    # Small factual label, not a loud decorative badge.
    size=22
    fill='#3274A4' if dark else '#DCEEFF'
    txt=WHITE if dark else BRAND
    width=int(tw(d,exam,size,True))+42
    assert width<=735, ('exam label too long', exam)
    rr(d,(64,y,64+width,y+49),24,fill)
    tx(d,(85,y+13),exam,size,txt,True)
def difficulty_badge(d,difficulty,y,dark=False):
    colors={'Easy':('#DDF6E8','#176445'),'Medium':('#FFF0D4','#815316'),
            'Difficult':('#FBE2E6','#9A3042')}
    if difficulty not in colors: raise ValueError("Explicit difficulty required.")
    fill,ink=colors[difficulty]
    size=17; width=int(tw(d,difficulty,size,True))+30
    rr(d,(1016-width,y,1016,y+27),13,fill)
    tx(d,(1001,y+5),difficulty,size,ink,True,'rt')
def question(page,num,exam,stem,opts,subject,challenge=False,difficulty=None):
    if challenge and (page,num)!=(5,3): raise ValueError("Comment challenge must be question 3 on slide 5.")
    im=bg();d=ImageDraw.Draw(im);header(im,d,subject)
    exam_label(d,exam)
    tx(d,(1016,202),f'QUESTION {num:02}',22,MUTED,True,'rt')
    difficulty_badge(d,difficulty,243)
    stem_size=next((z for z in (52,48,44,40,38) if len(wrap(d,stem,z,952,True))*z*1.2<=240),None)
    assert stem_size, ('stem too long',stem)
    ey=para(d,64,276,stem,stem_size,952,INK,True,1.20)
    y=max(ey+28,530)
    rowh=105;gap=16
    for i,o in enumerate(opts):
        rr(d,(64,y,1016,y+rowh),20,WHITE,BORDER,2)
        rr(d,(87,y+22,149,y+84),17,'#EAF5FF')
        tx(d,(118,y+53),'ABCD'[i],32,BRAND,True,'mm')
        sizes=[z for z in (36,33,30,28,26) if len(wrap(d,o,z,790,True))*z*1.12<=90 and max(tw(d,line,z,True) for line in wrap(d,o,z,790,True))<=790]
        assert sizes, ('option too long',o)
        z=sizes[0]; lines=wrap(d,o,z,790,True)
        para(d,174,y+int((105-len(lines)*z*1.12)/2)+3,o,z,790,INK,True,1.12)
        y+=rowh+gap
    assert y<=1095,(y,stem)
    if challenge:
        tx(d,(64,1098),'Your turn! Comment Q3: A, B, C or D.',28,BRAND,True)
        tx(d,(64,1135),'Share & save this post for future revision.',23,MUTED,True)
        tx(d,(64,1167),DOMAIN+' · Link in bio',22,BRAND,True)
        tx(d,(64,1193),'Telegram: '+TG,18,MUTED)
        rr(d,(760,1148,1016,1208),20,BRAND)
        icon(d,781,1161,'instagram',32,WHITE,3)
        tx(d,(828,1166),'Follow us',25,WHITE,True)
        icon(d,969,1164,'arrow-up-right',27,WHITE,4)
    else:
        tx(d,(64,1114),'Think of your answer, then swipe.',27,BRAND,True)
        icon(d,978,1111,'arrow',34,BRAND,4)
    footer(d,page)
    return im
def answer(page,num,exam,letter,title,explain,tip,subject,difficulty=None):
    im=bg();d=ImageDraw.Draw(im);header(im,d,subject)
    rr(d,(36,166,1044,1191),32,DEEP)
    exam_label(d,exam,200,True)
    tx(d,(1016,215),f'ANSWER {num:02}',22,'#D2E9FC',True,'rt')
    difficulty_badge(d,difficulty,250,True)
    # Mint success creates a semantic difference without changing the brand palette.
    rr(d,(64,278,1016,490),26,AQUA)
    d.ellipse((96,328,176,408),fill=CHECK)
    icon(d,116,348,'check',41,WHITE,7)
    tx(d,(205,310),f'CORRECT ANSWER  {letter}',25,CHECK,True)
    title_size=next((z for z in (50,45,40,36,32) if len(wrap(d,title,z,770,True))*z*1.12<=120),None)
    assert title_size, ('answer too long',title)
    end=para(d,205,357,title,title_size,770,NAVY,True,1.12)
    assert end<=478
    tx(d,(64,550),'IN SIMPLE WORDS',25,'#BFE6FF',True)
    exp_size=next((z for z in (44,40,37,34,32) if len(wrap(d,explain,z,940))*z*1.31<=285),None)
    assert exp_size, ('explanation too long',explain)
    ey=para(d,64,607,explain,exp_size,940,WHITE,False,1.31)
    assert ey<=892,(ey,explain)
    rr(d,(64,914,1016,1127),23,'#245C89','#5489B2',2)
    tx(d,(91,942),'REMEMBER THIS',24,'#B9F4DF',True)
    tip_size=next((z for z in (37,34,30,28) if len(wrap(d,tip,z,893,True))*z*1.26<=125),None)
    assert tip_size, ('tip too long',tip)
    para(d,91,989,tip,tip_size,893,WHITE,True,1.26)
    footer(d,page)
    return im
def promo(page=5,stats=None):
    im=bg();d=ImageDraw.Draw(im);header(im,d,'YOUR STUDY PARTNER')
    # Same sky-blue background and branded header; an uncluttered promotional hero.
    rr(d,(64,189,1016,474),28,DEEP)
    paste_logo(im,101,226,92)
    tx(d,(220,226),'Make every day count.',43,WHITE,True)
    tx(d,(220,283),'Free nursing exam preparation',30,'#D1EDFF',False)
    if stats:
        tx(d,(101,365),stats['questions'],72,WHITE,True)
        tx(d,(439,390),'practice & mock question slots',29,'#D1EDFF',True)
    else:
        tx(d,(101,371),'Practice MCQs + mock tests',48,WHITE,True)
    # Two verified current mock counts.
    rr(d,(64,495,530,629),23,WHITE,BORDER,2)
    rr(d,(550,495,1016,629),23,WHITE,BORDER,2)
    if stats:
        tx(d,(89,516),stats['chapter_mocks'],51,BRAND,True);tx(d,(89,583),'Chapter mocks',25,INK,True)
        tx(d,(575,516),stats['full_mocks'],51,BRAND,True);tx(d,(575,583),'Full NORCET mocks',25,INK,True)
    else:
        tx(d,(89,526),'Chapter mocks',34,BRAND,True);tx(d,(89,583),'Topic-wise practice',25,INK,True)
        tx(d,(575,526),'NORCET mocks',34,BRAND,True);tx(d,(575,583),'Exam-style practice',25,INK,True)
    cards=[('calendar','Daily study streaks'),('chart','Track marks & progress'),('book','Notes & PYQ practice')]
    for i,(ico,label) in enumerate(cards):
        y=653+i*76
        rr(d,(64,y,1016,y+64),16,'#F4FAFF',BORDER,2)
        icon(d,88,y+16,ico,32,BRAND,3)
        tx(d,(138,y+18),label,29,INK,True)
    rr(d,(64,901,1016,1000),22,BRAND)
    tx(d,(91,920),'Start practising for FREE',32,WHITE,True)
    tx(d,(91,960),'Link in bio',23,'#E1F0FF',False)
    icon(d,953,934,'arrow',38,WHITE,4)
    icon(d,69,1029,'globe',34,BRAND,3);tx(d,(119,1030),DOMAIN,29,BRAND,True)
    icon(d,69,1082,'instagram',34,BRAND,3);tx(d,(119,1083),IG,28,BRAND,True)
    icon(d,69,1136,'telegram',34,BRAND,3);tx(d,(119,1137),TG,28,BRAND,True)
    tx(d,(1016,1165),'FOLLOW US',23,BRAND,True,'rt')
    d.line((64,1218,1016,1218),fill=BORDER,width=2)
    tx(d,(64,1254),'Comment your score: 0/2 · 1/2 · 2/2',26,BRAND,True)
    for i in range(5): rr(d,(812+i*25,1265,830+i*25,1271),3,BRAND if i==page-1 else BORDER)
    tx(d,(1016,1259),f'{page}/5',22,BRAND,False,'rt')
    return im
