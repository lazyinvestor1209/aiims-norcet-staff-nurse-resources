"""SarkariPe Exams visual identity v2: deep navy, warm ivory and amber.
Every card uses the same fixed template family; Nursing artwork is untouched.
"""
from PIL import Image,ImageDraw
import approved_template as t
from bank import subject_for
from priority import eligible

HANDLE="@sarkaripe.exams"
DOMAIN="sarkaripe.pages.dev"
LABEL="CGL PAST-EXAM TOPIC"
PROVENANCE="ORIGINAL PRACTICE"
NAVY="#102B3D"; IVORY="#F9F6EE"; WHITE="#FFFFFF"; MUTED="#56636D"
AMBER="#F2B645"; AMBER_DARK="#8D5400"; MINT="#D8F1DF"; GREEN="#146746"; LINE="#DADDD7"
SOFT="#ECEDE7"; DEEP="#244456"

def page(number,topic=None):
    im=Image.new("RGB",(1080,1350),IVORY); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1080,156),fill=NAVY)
    d.rectangle((0,156,1080,166),fill=AMBER)
    t.paste_logo(im,58,39,73)
    t.tx(d,(150,42),"Sarkari",47,WHITE,True)
    t.tx(d,(150+t.tw(d,"Sarkari",47,True),42),"Pe",47,"#70B9FF",True)
    t.tx(d,(153,105),"E X A M S",19,AMBER,True)
    t.tx(d,(1020,48),"SSC CGL · CHSL · MTS",27,WHITE,True,"rt")
    t.tx(d,(1020,93),"Government exam practice",23,"#DAE5E6",False,"rt")
    if topic:
        if not eligible(topic): raise ValueError("No supported historical topic.")
        t.rr(d,(60,199,424,251),18,AMBER)
        t.tx(d,(81,213),LABEL,24,NAVY,True)
        t.tx(d,(1020,214),("SPACED REVISION" if topic.revision_of else PROVENANCE),22,MUTED,True,"rt")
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
    # Website-first hero, using the existing blue logo and official brand colours.
    t.rr(d,(60,199,1020,482),28,WHITE,LINE,2)
    t.paste_logo(im,91,249,128)
    t.tx(d,(253,229),"VISIT OUR WEBSITE",25,AMBER_DARK,True)
    t.wordmark(d,247,279,75)
    t.tx(d,(253,381),"Your free exam preparation hub",33,NAVY,True)
    t.rr(d,(60,506,1020,619),22,t.BRAND)
    t.icon(d,92,543,"globe",39,WHITE,4)
    t.tx(d,(153,536),DOMAIN,44,WHITE,True)
    t.icon(d,947,543,"arrow-up-right",40,WHITE,4)
    # Show verified SSC practice and study streak features.
    t.rr(d,(60,647,1020,765),22,MINT)
    t.icon(d,91,686,"calendar",41,GREEN,4)
    t.tx(d,(155,668),"Start your daily study streak",34,NAVY,True)
    t.tx(d,(155,712),"Check in every day and build consistency.",26,GREEN)
    t.tx(d,(60,798),"FREE SSC PRACTICE",28,AMBER_DARK,True)
    text="AVAILABLE NOW"
    w=int(t.tw(d,text,22,True))+36
    t.rr(d,(1020-w,784,1020,827),14,AMBER)
    t.tx(d,(1002,795),text,22,NAVY,True,"rt")
    for i,(ico,label) in enumerate([("book","Free SSC MCQs"),("calendar","Full SSC mock tests"),("chart","Chapter-wise practice")]):
        y=846+i*79
        t.rr(d,(60,y,1020,y+68),16,WHITE,LINE,2)
        t.icon(d,86,y+17,ico,34,t.BRAND,3)
        t.tx(d,(142,y+18),label,31,NAVY,True)
    t.rr(d,(60,1095,1020,1193),19,NAVY)
    t.tx(d,(88,1112),"Follow for daily SSC questions.",30,WHITE,True)
    t.tx(d,(88,1154),"Visit SarkariPe to explore your study workspace.",23,"#DCEAF1")
    t.icon(d,946,1127,"arrow",34,AMBER,4)
    return im

def render(questions):
    if len(questions)!=3 or not all(eligible(q) for q in questions):
        raise ValueError("Exactly three historically supported topic questions required.")
    a,b,c=questions
    return [question(a,1,1),answer(a,1,2),question(b,2,3),answer(b,2,4),question(c,3,5),promo()]

def caption(questions,hour,day=None):
    from datetime import date
    day=day or date.today()
    revision=any(q.revision_of for q in questions)
    provenance="Spaced revision" if revision else "Original practice"
    return (f"SSC CGL-style {subject_for(hour,day).lower()} | Past-exam topics • {provenance}\n\n"
        "Try questions 1 and 2 before swiping to the answers. Comment your answer to Question 3: A, B, C or D. "
        "Save this post to revise later and follow @sarkaripe.exams for more. Visit sarkaripe.pages.dev to explore the free study workspace.\n\n"
        f"{provenance}, not an official previous-year paper. The topics are selected from reported past patterns and the SSC syllabus. "
        "Independent exam preparation.\n"
        "#SSC #SSCCGL #SSCCHSL #GovernmentExams #SarkariPe #ExamPreparation")

def concept_card(q,number,section,headline,copy,highlight=None):
    im,d=page(number,q)
    t.tx(d,(60,331),section,26,AMBER_DARK,True)
    fit(d,60,386,headline,960,170,(52,48,44,40,36),NAVY,True,1.18)
    t.rr(d,(60,585,1020,970),22,WHITE,LINE,2)
    fit(d,89,627,copy,902,294,(43,40,37,34,31,28),NAVY,False,1.24)
    if highlight:
        t.rr(d,(60,991,1020,1193),19,MINT)
        fit(d,89,1030,highlight,902,128,(38,35,32,29),GREEN,True,1.22)
    return im

def render_concept(questions):
    # Import only at invocation, after render and reels are both loaded.
    from reels import RULES
    if len(questions)!=1 or not eligible(questions[0]):
        raise ValueError("Exactly one reviewed concept example required.")
    q=questions[0]
    intro,rule=RULES[q.topic]
    return [concept_card(q,1,"CONCEPT IN SIMPLE ENGLISH",q.topic,intro),
            concept_card(q,2,"RULE / FORMULA","The method to remember",rule),
            concept_card(q,3,"WORKED EXAMPLE","Try this example",q.stem),
            concept_card(q,4,"SOLUTION","Answer: "+q.correct,q.explanation),
            concept_card(q,5,"QUICK REVISION","Remember this",q.tip),
            promo()]

def concept_caption(questions,hour,day=None):
    q=questions[0]
    provenance="Spaced revision" if q.revision_of else "Original practice"
    return (f"SSC CGL-style {q.topic.lower()} | Concept revision • {provenance}\n\n"
            "Swipe for the rule, worked example, solution and quick revision. Save for later and follow @sarkaripe.exams. "
            "Visit sarkaripe.pages.dev to explore the study workspace.\n\n"
            f"{provenance}, not an official previous-year paper. Independent exam preparation.\n"
            "#SSC #SSCCGL #SSCCHSL #GovernmentExams #SarkariPe #ExamPreparation")
