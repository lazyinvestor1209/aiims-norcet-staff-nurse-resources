"""SarkariPe Exams visual identity v2: deep navy, warm ivory and amber.
Every card uses the same fixed template family; Nursing artwork is untouched.
"""
from PIL import Image,ImageDraw
import approved_template as t
from bank import SUBJECTS
from priority import eligible

HANDLE="@sarkaripe.exams"
DOMAIN="sarkaripe.pages.dev"
LABEL="PAST-EXAM TOPIC"
PROVENANCE="ORIGINAL PRACTICE"
NAVY="#102B3D"; IVORY="#F9F6EE"; WHITE="#FFFFFF"; MUTED="#56636D"
AMBER="#F2B645"; AMBER_DARK="#8D5400"; MINT="#D8F1DF"; GREEN="#146746"; LINE="#DADDD7"
SOFT="#ECEDE7"; DEEP="#244456"

def page(number,topic=None):
    im=Image.new("RGB",(1080,1350),IVORY); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1080,156),fill=NAVY)
    d.rectangle((0,156,1080,166),fill=AMBER)
    t.paste_logo(im,58,39,73)
    t.tx(d,(150,42),"SarkariPe",47,WHITE,True)
    t.tx(d,(153,105),"E X A M S",19,AMBER,True)
    t.tx(d,(1020,48),"SSC CGL",29,WHITE,True,"rt")
    t.tx(d,(1020,93),"Government exam practice",23,"#DAE5E6",False,"rt")
    if topic:
        if not eligible(topic): raise ValueError("No supported historical topic.")
        t.rr(d,(60,199,424,251),18,AMBER)
        t.tx(d,(81,213),LABEL,24,NAVY,True)
        t.tx(d,(1020,214),PROVENANCE,22,MUTED,True,"rt")
        t.tx(d,(60,274),topic.topic.upper(),27,NAVY,True)
        difficulty=topic.difficulty
        fill,ink=(MINT,GREEN) if difficulty=="Easy" else ("#FCE6B9",AMBER_DARK)
        width=int(t.tw(d,difficulty,25,True))+36
        t.rr(d,(1020-width,262,1020,307),15,fill)
        t.tx(d,(1002,272),difficulty,25,ink,True,"rt")
    d.rectangle((0,1227,1080,1350),fill=NAVY)
    t.icon(d,60,1267,"instagram",34,WHITE,3)
    t.tx(d,(110,1266),HANDLE,30,WHITE,True)
    for i in range(6):
        t.rr(d,(802+i*25,1280,820+i*25,1287),3,AMBER if i==number-1 else "#57707E")
    t.tx(d,(1020,1271),f"{number}/6",23,WHITE,False,"rt")
    return im,d

def fit(d,x,y,text,width,height,sizes,fill,bold=False,lh=1.24):
    for size in sizes:
        lines=t.wrap(d,text,size,width,bold)
        if lines and max(t.tw(d,line,size,bold) for line in lines)<=width and len(lines)*size*lh<=height:
            return t.para(d,x,y,text,size,width,fill,bold,lh)
    raise ValueError("Text cannot fit approved readable type sizes.")

def question(q,num,number):
    im,d=page(number,q)
    t.tx(d,(60,331),"YOUR TURN" if num==3 else f"QUESTION {num:02}",26,AMBER_DARK,True)
    fit(d,60,386,q.stem,960,225,(55,51,47,43,40,37),NAVY,True,1.18)
    for i,opt in enumerate(q.options):
        y=638+i*111
        t.rr(d,(60,y,1020,y+95),16,WHITE,LINE,2)
        t.rr(d,(81,y+19,141,y+76),12,SOFT)
        t.tx(d,(111,y+47),"ABCD"[i],31,NAVY,True,"mm")
        fit(d,167,y+17,opt,825,73,(36,34,32,30,28),NAVY,True,1.12)
    t.rr(d,(60,1102,1020,1193),19,NAVY)
    t.tx(d,(87,1131),"Comment A, B, C or D!" if num==3 else "Choose your answer, then swipe.",29,WHITE,True)
    t.icon(d,962,1130,"arrow",32,AMBER,4)
    return im

def answer(q,num,number):
    im,d=page(number,q)
    t.tx(d,(60,331),f"ANSWER {num:02}",26,AMBER_DARK,True)
    t.rr(d,(60,384,1020,614),24,MINT)
    t.rr(d,(90,423,173,506),23,GREEN)
    t.icon(d,110,446,"check",43,WHITE,6)
    t.tx(d,(206,415),f"CORRECT ANSWER  {q.answer}",26,GREEN,True)
    fit(d,206,467,q.correct,782,128,(52,47,43,38,34),NAVY,True,1.16)
    t.tx(d,(60,660),"WHY IT IS CORRECT",26,AMBER_DARK,True)
    fit(d,60,716,q.explanation,960,267,(43,40,37,34,32,30),NAVY,False,1.28)
    t.rr(d,(60,1012,1020,1193),19,NAVY)
    t.tx(d,(89,1036),"QUICK REVISION",24,AMBER,True)
    fit(d,89,1082,q.tip,902,92,(36,33,30,28),WHITE,True,1.23)
    return im

def promo():
    im,d=page(6)
    t.tx(d,(60,205),"YOUR DAILY EXAM PRACTICE",25,AMBER_DARK,True)
    t.rr(d,(60,260,1020,601),30,NAVY)
    t.paste_logo(im,94,304,100)
    t.tx(d,(222,318),"Prepare smarter.",57,WHITE,True)
    t.tx(d,(222,395),"Build confidence",44,AMBER,True)
    t.tx(d,(222,455),"one question at a time.",36,WHITE)
    for i,(ico,label) in enumerate([("book","High-priority exam topics"),("chart","Simple step-by-step explanations"),("calendar","Daily practice and revision")]):
        y=638+i*102
        t.rr(d,(60,y,1020,y+82),19,WHITE,LINE,2)
        t.icon(d,89,y+22,ico,38,AMBER_DARK,3)
        t.tx(d,(148,y+24),label,31,NAVY,True)
    t.rr(d,(60,964,1020,1062),19,AMBER)
    t.tx(d,(88,993),"Follow for FREE practice",38,NAVY,True)
    t.icon(d,953,992,"arrow",38,NAVY,5)
    t.icon(d,64,1105,"globe",34,AMBER_DARK,3); t.tx(d,(117,1106),DOMAIN,31,NAVY,True)
    t.icon(d,64,1160,"instagram",34,AMBER_DARK,3); t.tx(d,(117,1160),HANDLE,29,NAVY,True)
    return im

def render(questions):
    if len(questions)!=3 or not all(eligible(q) for q in questions):
        raise ValueError("Exactly three historically supported topic questions required.")
    a,b,c=questions
    return [question(a,1,1),answer(a,1,2),question(b,2,3),answer(b,2,4),question(c,3,5),promo()]

def caption(questions,hour):
    return (f"SSC CGL-style {SUBJECTS[hour].lower()} | Past-exam topics • Original practice\n\n"
        "Try questions 1 and 2 before swiping to the answers. Comment your answer to Question 3: A, B, C or D. "
        "Save this post to revise later and follow @sarkaripe.exams for more.\n\n"
        "Original practice, not an official previous-year paper. The topics are selected from reported past patterns and the SSC syllabus. "
        "Independent exam preparation.\n"
        "#SSC #SSCCGL #SSCCHSL #GovernmentExams #SarkariPe #ExamPreparation")
