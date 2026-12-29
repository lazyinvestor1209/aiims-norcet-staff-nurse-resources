"""SarkariPe Exams visual identity v2: deep navy, warm ivory and amber.
Every card uses the same fixed template family; Nursing artwork is untouched.
"""
from PIL import Image,ImageDraw
from hashlib import sha256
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

# Clear formulas are static teaching anchors; each worked number below comes
# from the checked question calculation, never free-form Gemini arithmetic.
FORMULAS={
 "Percentage":("A percentage expresses a part out of 100.","Use it to find a fraction of a known total.","Do not divide the percentage by the total; divide by 100."),
 "Averages":("The mean shares the sum equally among all values.","Use when finding the average of the given values.","Add first, then divide by the number of values, not by their sum."),
 "Ratio and proportion":("A ratio compares amounts in a common unit.","Use it to divide a total into proportional shares.","Divide by the sum of all ratio parts, not only the required share."),
 "Profit and loss":("Profit is selling price minus cost price.","Use the profit percentage formula when selling price exceeds cost.","Use the cost price as the percentage base, not the selling price."),
 "Time and work":("Work rate is the portion of one task completed per day.","Division by worker count is valid for equal-rate workers on the same task.","Do not use the shortcut if the workers have different rates."),
}

def formula_mode(questions):
    # Stable sample-ID choice rotates scheduled formula lessons, not manual mcq.
    return (len(questions)==3 and all(q.topic==questions[0].topic and q.calculation for q in questions)
            and questions[0].topic in FORMULAS
            and int(sha256(questions[0].id.encode()).hexdigest()[:8],16)%3==0)

def calculation_panel(d,q,x,y,width,height,sizes,fill):
    """Draw every arithmetic operation as its own readable line on the image."""
    if len(q.calculation)!=4: raise ValueError("Missing checked calculation.")
    gap=5
    row=(height-gap*3)//4
    for i,step in enumerate(q.calculation):
        fit(d,x,y+i*(row+gap),step,width,row,sizes,fill,i in (0,3),1.14)

def formula_prompt(q):
    return "Comment: which "+q.topic.lower()+" step comes first?"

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
    t.tx(d,(60,660),"STEP-BY-STEP CALCULATION" if q.calculation else "WHY IT IS CORRECT",26,AMBER_DARK,True)
    if q.calculation:
        calculation_panel(d,q,60,716,960,267,(34,32,30,28,26),NAVY)
    else:
        fit(d,60,716,q.explanation,960,267,(43,40,37,34,32,30),NAVY,False,1.28)
    t.rr(d,(60,1012,1020,1193),19,NAVY)
    t.tx(d,(89,1036),"QUICK REVISION",24,AMBER,True)
    fit(d,89,1082,q.tip,902,92,(36,33,30,28),WHITE,True,1.23)
    return im

def promo(prompt="Comment your Q3 answer: A, B, C or D!"):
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
    # Show the currently usable SSC streak separately from upcoming question features.
    t.rr(d,(60,647,1020,765),22,MINT)
    t.icon(d,91,686,"calendar",41,GREEN,4)
    t.tx(d,(155,668),"Start your daily study streak",34,NAVY,True)
    t.tx(d,(155,712),"Check in every day and build consistency.",26,GREEN)
    t.tx(d,(60,798),"FREE SSC PRACTICE",28,AMBER_DARK,True)
    text="AVAILABLE NOW"
    w=int(t.tw(d,text,22,True))+36
    t.rr(d,(1020-w,784,1020,827),14,AMBER)
    t.tx(d,(1002,795),text,22,NAVY,True,"rt")
    for i,(ico,label) in enumerate([("book","Free MCQs & full mock tests"),("calendar","Daily question practice"),("chart","Accuracy & practice history")]):
        y=846+i*79
        t.rr(d,(60,y,1020,y+68),16,WHITE,LINE,2)
        t.icon(d,86,y+17,ico,34,t.BRAND,3)
        t.tx(d,(142,y+18),label,31,NAVY,True)
    t.rr(d,(60,1095,1020,1193),19,NAVY)
    fit(d,88,1109,prompt,843,43,(30,28,26,24),WHITE,True,1.13)
    t.tx(d,(88,1154),"Follow and try free mocks on SarkariPe.",23,"#DCEAF1")
    t.icon(d,946,1127,"arrow",34,AMBER,4)
    return im

def mcq_carousel(questions):
    if len(questions)!=3 or not all(eligible(q) for q in questions):
        raise ValueError("Exactly three historically supported topic questions required.")
    a,b,c=questions
    return [question(a,1,1),answer(a,1,2),question(b,2,3),answer(b,2,4),question(c,3,5),promo()]

def formula_card(q,number,heading,title,copy=None,worked=False):
    im,d=page(number,q)
    t.tx(d,(60,331),heading,26,AMBER_DARK,True)
    fit(d,60,389,title,960,219,(55,50,46,42,38),NAVY,True,1.18)
    t.rr(d,(60,636,1020,1000),22,WHITE,LINE,2)
    if worked:
        calculation_panel(d,q,90,667,900,302,(38,35,32,30,28),NAVY)
    else:
        fit(d,89,668,copy,902,304,(43,40,37,34,32),NAVY,False,1.23)
    t.rr(d,(60,1020,1020,1193),19,MINT)
    tip="Answer: "+q.correct if worked else q.tip
    fit(d,89,1051,tip,901,115,(36,33,30,28),GREEN,True,1.2)
    return im

def formula_carousel(questions):
    if len(questions)!=3 or any(q.topic!=questions[0].topic or not q.calculation for q in questions):
        raise ValueError("Three same-topic worked examples required.")
    a,b,c=questions
    definition,use,mistake=FORMULAS[a.topic]
    return [formula_card(a,1,"FORMULA REVISION",definition,use),
            formula_card(a,2,"WORKED CALCULATION 01",a.stem,worked=True),
            formula_card(b,3,"WORKED CALCULATION 02",b.stem,worked=True),
            formula_card(c,4,"WORKED CALCULATION 03",c.stem,worked=True),
            formula_card(c,5,"EXAM TIP","Common mistake to avoid",mistake),
            promo(formula_prompt(a))]

def render(questions):
    if formula_mode(questions):return formula_carousel(questions)
    return mcq_carousel(questions)

def caption(questions,hour,day=None):
    from datetime import date
    day=day or date.today()
    revision=any(q.revision_of for q in questions)
    provenance="Spaced revision" if revision else "Original practice"
    lead=(f"Learn the {questions[0].topic.lower()} formula, when to use it and three worked calculations. Comment: which step comes first? "
          if formula_mode(questions) else
          "Try questions 1 and 2 before swiping to the answers. Comment your answer to Question 3: A, B, C or D. ")
    return (f"SSC CGL-style {subject_for(hour,day).lower()} | Past-exam topics • {provenance}\n\n"
        +lead+
        "Save this post to revise later and follow @sarkaripe.exams for more. Visit sarkaripe.pages.dev to explore the free study workspace.\n\n"
        f"{provenance}, not an official previous-year paper. The topics are selected from reported past patterns and the SSC syllabus. "
        "Independent exam preparation.\n"
        "#SSC #SSCCGL #SSCCHSL #GovernmentExams #SarkariPe #ExamPreparation")
