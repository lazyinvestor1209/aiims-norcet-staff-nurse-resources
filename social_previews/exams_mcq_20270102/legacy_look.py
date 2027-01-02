"""Offline parity adapter for the existing already-approved SSC voiced MCQ layout.

This isolated preview does not enter the real candidate registry or publisher.
The standard legacy question/read/timer/answer/CTA functions remain unchanged.
A separate 3D calculation module has the same existing frame, colors and typography
and is only a reviewable optional enhancement, never required for regular quiz.
"""
import math,sys
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2]
for d in (ROOT,ROOT/'social_carousel',ROOT/'social_exams'):
    if str(d) not in sys.path:sys.path.insert(0,str(d))
import approved_template as t
from bank import Question,quiz_pair_distinct
from priority import SYLLABUS
from quality import accepted
from reels import question_frame,answer_frame,promo_frame,base,NAVY,WHITE,AMBER
from voice_reels import listening,labeled
from render import MINT,GREEN,LINE,IVORY,AMBER_DARK,MUTED
SCRIPT=[
    "Quick SSC challenge! A price is increased by twenty percent and then decreased by twenty percent. What is the net change? Option A. Four percent increase. Option B. Four percent decrease. Option C. No change. Option D. Eight percent decrease. पंद्रह सेकंड हैं, सोच कर बताओ!",
    "अगर आपने no change सोचा, तो ध्यान दो। सौ रुपये से शुरू करो। बीस प्रतिशत बढ़ा तो एक सौ बीस। अब बीस प्रतिशत घटाओ—चौबीस रुपये कम हुए। बचा छियानवे। यानी चार प्रतिशत decrease। सही जवाब B है।",
    "अब आपकी बारी। A and B can complete a job in twelve and eighteen days respectively. How many days will they take working together? Option A. Six days. Option B. Seven point two days. Option C. Eight days. Option D. Ten days. अपना जवाब comment में बताओ!",
    "ऐसे और सवालों के लिए follow कर लो!"
]
Q1=Question(id='quality-preview-ssc-mcq-20270102-percent',subject='Quantitative aptitude',
    stem='A price is increased by 20% and then decreased by 20%. What is the net change?',
    options=('4% increase','4% decrease','No change','8% decrease'),answer='B',
    explanation='Start with an illustrative price of Rs 100. Increasing it by 20% gives Rs 120. Decreasing the new amount by 20% subtracts Rs 24, leaving Rs 96. The original Rs 100 fell by 4%.',
    tip='Successive percentages use different bases. Do not simply cancel opposite percentages.',
    difficulty='Medium',topic='Percentage',
    calculation=('Start with ₹100.','Increase: 100 × 1.20 = ₹120.','Decrease: 120 × 0.20 = ₹24.','120 − 24 = ₹96; net decrease = 4%.'),
    hindi_stem='किसी कीमत में पहले 20% वृद्धि और फिर 20% कमी होती है। कुल बदलाव क्या होगा?',
    hindi_explanation='पहले 100 से 120। फिर 120 का 20% यानी 24 घटाएँ। 96 बचा, यानी 4% कमी।',
    hindi_options=('4% वृद्धि','4% कमी','कोई बदलाव नहीं','8% कमी'),
    evidence=SYLLABUS,quality_pattern='preview successive percentage, exact arithmetic')
Q2=Question(id='quality-preview-ssc-mcq-20270102-work',subject='Quantitative aptitude',
    stem='A and B can complete a job in 12 and 18 days respectively. How many days will they take working together?',
    options=('6 days','7.2 days','8 days','10 days'),answer='B',
    explanation='A contributes 1/12 and B contributes 1/18 of the job per day. The sum is 5/36 of the job per day. The reciprocal gives 36/5 days, or 7.2 days, working together.',
    tip='Add the daily work rates, not the days needed by each person.',
    difficulty='Medium',topic='Time and work',
    calculation=('A: 1/12 job per day.','B: 1/18 job per day.','Together: (3 + 2)/36 = 5/36.','Time: 36/5 = 7.2 days.'),
    hindi_stem='A और B एक काम 12 और 18 दिन में कर सकते हैं। साथ मिलकर कितने दिन लगेंगे?',
    hindi_explanation='दोनों की एक दिन की कार्य दर जोड़ें, फिर कुल काम को संयुक्त दर से भाग दें।',
    hindi_options=('6 दिन','7.2 दिन','8 दिन','10 दिन'),evidence=SYLLABUS,
    quality_pattern='preview combined work rates, exact arithmetic')
QUESTIONS=(Q1,Q2)
def assert_pair():
    # Structural existing bank acceptance + exact original source checks in
    # modular_check. This is not actual admission to production or proof of
    # current key/project eligibility.
    assert all(accepted(q) for q in QUESTIONS) and quiz_pair_distinct(*QUESTIONS)
def question(which,remaining=None):
    q=QUESTIONS[which-1];challenge=which==2
    if remaining is None:return listening(q,challenge)
    return labeled(question_frame(q,remaining,challenge))
def answer():
    return labeled(answer_frame(Q1,Q2))
def cta():
    return labeled(promo_frame(save_tip=True))
def math_module(tsec,hero=None):
    # Use original approved layout/chrome/colors, not an alternate dark
    # template. This supplemental answer-stage card is held for review only.
    # No second challenge answers or new visible promotional claims.
    im,d=base(Q1,"STEP-BY-STEP CALCULATION")
    t.rr(d,(64,521,944,1320),24,WHITE,LINE,2)
    t.tx(d,(94,546),"Percentages use different bases",34,NAVY,True)
    if hero is not None:
        hero=hero.resize((430,269),Image.Resampling.LANCZOS)
        im.paste(hero,(283,600),hero)
    t.tx(d,(91,884),"Start with ₹100",30,NAVY,True)
    d.line((100,1225,904,1225),fill=LINE,width=3)
    def ease(x):
        x=max(0,min(1,x));return x*x*(3-2*x)
    phases=[(122,100,0.2,'#6E8FCC','₹100'),(386,120,2.2,'#5BAA8A','₹120'),(650,96,4.2,'#E6AC65','₹96')]
    for x,n,start,col,number in phases:
        p=ease((tsec-start)/1.2)
        if p<=0:continue
        h=max(2,2.1*n*p);dep=43;dx=dep*.62;dy=-dep*.36;y=1225;w=166
        rgb=tuple(int(col[i:i+2],16)for i in (1,3,5))
        dark=tuple(int(v*.70)for v in rgb);light=tuple(min(255,int(v*1.18))for v in rgb)
        d.polygon([(x+w,y),(x+w+dx,y+dy),(x+w+dx,y-h+dy),(x+w,y-h)],fill=dark)
        d.polygon([(x,y-h),(x+w,y-h),(x+w+dx,y-h+dy),(x+dx,y-h+dy)],fill=light)
        d.rectangle((x,y-h,x+w,y),fill=col)
        if p>.86:t.tx(d,(x+w/2,y-h-34),number,31,NAVY,True,"mt")
        if p>.86:t.tx(d,(x+w/2,y+18),("START" if n==100 else "+20%" if n==120 else "−20%"),24,MUTED,True,"mt")
    t.rr(d,(64,1350,944,1535),22,NAVY)
    if tsec<2.2:
        t.tx(d,(94,1377),"100 × 1.20 = 120",37,WHITE,True)
        t.tx(d,(94,1440),"20% of ₹100 is ₹20.",31,AMBER)
    elif tsec<4.2:
        t.tx(d,(94,1377),"20% of 120 = 24",37,WHITE,True)
        t.tx(d,(94,1440),"The new base is ₹120.",31,AMBER)
    elif tsec<6.2:
        t.tx(d,(94,1377),"120 − 24 = 96",37,WHITE,True)
        t.tx(d,(94,1440),"Compare with original ₹100.",31,AMBER)
    else:
        t.tx(d,(94,1377),"CORRECT ANSWER B",30,AMBER,True)
        t.tx(d,(94,1435),"4% decrease",48,WHITE,True)
    return labeled(im)
