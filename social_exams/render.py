"""Six-card sky-blue SarkariPe Exams format. Existing Nursing template remains untouched."""
from PIL import ImageDraw
import approved_template as t
from bank import SUBJECTS

HANDLE="@sarkaripe.exams"
DOMAIN="sarkaripe.pages.dev"
LABEL="SSC-style practice"

def page(subject, number, dark=False):
    im=t.bg(); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1080,9),fill=t.BRAND)
    t.paste_logo(im,64,47,65); t.wordmark(d,147,45,44)
    t.tx(d,(149,101),"E X A M S",17,t.MUTED,True)
    t.tx(d,(1016,54),"SSC • Government Exams",24,t.BRAND,True,"rt")
    t.tx(d,(1016,89),subject.upper(),19,t.MUTED,False,"rt")
    d.line((64,150,1016,150),fill=t.BORDER,width=2)
    d.line((64,1218,1016,1218),fill=t.BORDER,width=2)
    t.icon(d,64,1252,"instagram",33,t.BRAND,3)
    t.tx(d,(110,1252),HANDLE,29,t.BRAND,True)
    for i in range(6):
        t.rr(d,(802+i*25,1265,820+i*25,1271),3,t.BRAND if i==number-1 else t.BORDER)
    t.tx(d,(1016,1259),f"{number}/6",22,t.BRAND,False,"rt")
    return im,d

def fit(d,x,y,text,width,height,sizes,fill,bold=False,lh=1.24):
    for size in sizes:
        lines=t.wrap(d,text,size,width,bold)
        if lines and max(t.tw(d,line,size,bold) for line in lines)<=width and len(lines)*size*lh<=height:
            return t.para(d,x,y,text,size,width,fill,bold,lh)
    raise ValueError("Text cannot fit the approved readable type sizes.")

def question(q,num,number):
    im,d=page(q.subject,number)
    t.exam_label(d,LABEL)
    t.tx(d,(1016,202),f"QUESTION {num:02}",22,t.MUTED,True,"rt")
    t.difficulty_badge(d,q.difficulty,243)
    fit(d,64,276,q.stem,952,232,(52,48,44,40,38),t.INK,True,1.20)
    for i,opt in enumerate(q.options):
        y=530+i*121
        t.rr(d,(64,y,1016,y+105),20,t.WHITE,t.BORDER,2)
        t.rr(d,(87,y+22,149,y+84),17,"#EAF5FF")
        t.tx(d,(118,y+53),"ABCD"[i],32,t.BRAND,True,"mm")
        fit(d,174,y+24,opt,790,85,(36,33,30,28,26),t.INK,True,1.12)
    t.tx(d,(64,1113),"Comment A, B, C or D." if num==3 else "Choose your answer, then swipe.",28,t.BRAND,True)
    if num!=3:t.icon(d,978,1111,"arrow",34,t.BRAND,4)
    return im

def answer(q,num,number):
    im,d=page(q.subject,number)
    t.rr(d,(36,166,1044,1191),32,t.DEEP)
    t.exam_label(d,LABEL,200,True)
    t.tx(d,(1016,215),f"ANSWER {num:02}",22,"#D2E9FC",True,"rt")
    t.difficulty_badge(d,q.difficulty,250,True)
    t.rr(d,(64,278,1016,490),26,t.AQUA)
    d.ellipse((96,328,176,408),fill=t.CHECK)
    t.icon(d,116,348,"check",41,t.WHITE,7)
    t.tx(d,(205,310),f"CORRECT ANSWER  {q.answer}",25,t.CHECK,True)
    fit(d,205,357,q.correct,770,120,(50,45,40,36,32),t.NAVY,True,1.12)
    t.tx(d,(64,550),"IN SIMPLE WORDS",25,"#BFE6FF",True)
    fit(d,64,607,q.explanation,940,285,(44,40,37,34,32),t.WHITE,False,1.31)
    t.rr(d,(64,914,1016,1127),23,"#245C89","#5489B2",2)
    t.tx(d,(91,942),"REMEMBER THIS",24,"#B9F4DF",True)
    fit(d,91,989,q.tip,893,125,(37,34,30,28),t.WHITE,True,1.26)
    return im

def promo():
    im,d=page("Your study partner",6)
    t.rr(d,(64,189,1016,485),28,t.DEEP)
    t.paste_logo(im,101,226,92)
    t.tx(d,(220,235),"Make every day count.",43,t.WHITE,True)
    t.tx(d,(220,294),"Government exam preparation",30,"#D1EDFF")
    t.tx(d,(101,382),"Study a little every day.",50,t.WHITE,True)
    cards=[("book","Easy practice questions"),("chart","Simple answer explanations"),("calendar","Build a daily study habit")]
    for i,(ico,label) in enumerate(cards):
        y=516+i*91
        t.rr(d,(64,y,1016,y+76),20,t.WHITE,t.BORDER,2)
        t.icon(d,91,y+21,ico,34,t.BRAND,3); t.tx(d,(145,y+21),label,31,t.INK,True)
    t.rr(d,(64,807,1016,909),22,t.BRAND)
    t.tx(d,(91,827),"Follow for FREE exam practice",36,t.WHITE,True)
    t.tx(d,(91,875),"Save this post for revision.",23,"#E1F0FF")
    t.icon(d,953,838,"arrow",38,t.WHITE,4)
    t.icon(d,69,1001,"globe",34,t.BRAND,3); t.tx(d,(119,1002),DOMAIN,29,t.BRAND,True)
    t.icon(d,69,1056,"instagram",34,t.BRAND,3); t.tx(d,(119,1057),HANDLE,28,t.BRAND,True)
    return im

def render(questions):
    if len(questions)!=3: raise ValueError("Exactly three questions required.")
    a,b,c=questions
    return [question(a,1,1),answer(a,1,2),question(b,2,3),answer(b,2,4),question(c,3,5),promo()]

def caption(questions,hour):
    return (f"SSC-style {SUBJECTS[hour].lower()} practice | Easy-first questions\n\n"
        "Try each question before swiping. Comment your answer to Question 3: A, B, C or D. "
        "Save this post to revise later and follow @sarkaripe.exams for more.\n\n"
        "Original practice, not an official previous-year paper. Independent exam preparation.\n"
        "#SSC #SSCCGL #SSCCHSL #GovernmentExams #SarkariPe #ExamPreparation")
