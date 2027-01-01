"""Reviewed, comment-keyed Exams content; no scheduled-slot side effects."""
import random
from collections import Counter
from bank import indexed_bank, original_id, choose_quiz_pair, quality_bank
from quality import KEYS, render_accepted as accepted, legacy_carousel_active, variant as quality_variant
from priority import TOPICS, eligible
from renewable import variant, TOPIC_KEYS, KEY_TOPICS
from reels import RULES, concept_plan, timed_plan, reel_caption
from render import mcq_carousel, page, promo, fit, calculation_panel, revealed_answer_notes, lesson_summary, does_not_disclose, NAVY, AMBER_DARK, MINT, GREEN, WHITE, LINE
from branding import NAME, DOMAIN, current_handle
from carousel_lessons import LESSONS,hindi_fit,translated_question,safe_carousel_group,answer_detail,source_reference,hindi_answer
import approved_template as t

COUNTS={"mcq":3,"concept":2,"visual":2,"quiz":2,"reel":1}
KINDS={"mcq":"carousel","concept":"carousel","visual":"carousel","quiz":"mcq_reel","reel":"concept_reel"}
# Original, independently checked diagrams illustrating only the named rule.
DIAGRAMS={
    "Percentage": ("Total value","Multiply by %","Divide by 100","Part of the total"),
    "Averages": ("Values","Add the values","Divide by count","Average"),
    "Ratio and proportion": ("Total amount","Add ratio parts","Find one part","Multiply by required parts"),
    "Profit and loss": ("Selling price","Subtract cost price","Divide by cost; multiply by 100","Profit percentage"),
    "Time and work": ("One worker's time","Count equal workers","Divide time by count","Time together"),
    "Number series": ("Term 1","Compare gaps","Apply same rule","Find next term"),
}

def _legacy_select(command,key,used,prior_stems):
    count=COUNTS[command]
    if command=="quiz":return choose_quiz_pair(None,used,prior_stems,manual_key=key)
    rng=random.Random("exams-manual-v1:"+key)
    used=set(used)
    stems=set(prior_stems)
    base=indexed_bank()
    consumed=Counter()
    for qid in used:
        original=original_id(qid)
        if original in base: consumed[base[original].topic]+=1
        elif original.startswith("renew-"):
            topic=KEY_TOPICS.get(original.split("-")[1])
            if topic: consumed[topic]+=1
    topics=[topic for topic in TOPICS
            if (command!="visual" or topic in DIAGRAMS)
            and (command not in ("concept","reel","visual") or topic in RULES)]
    rng.shuffle(topics)
    topics.sort(key=lambda topic:(consumed[topic]/TOPICS[topic][1],-TOPICS[topic][1]))
    for topic in topics:
        pool=[q for q in base.values() if q.topic==topic and q.id not in used and q.fingerprint not in stems]
        rng.shuffle(pool)
        if (len(pool)<count or command=='mcq' and safe_carousel_group(pool) is None) and topic in TOPIC_KEYS:
            for _ in range(80):
                q=variant(topic,rng)
                if q.id not in used and q.fingerprint not in stems and all(x.id!=q.id and x.fingerprint!=q.fingerprint for x in pool):
                    pool.append(q)
                if len(pool)>=count and (command!='mcq' or safe_carousel_group(pool) is not None):break
        distinct=[]
        for q in pool:
            if eligible(q) and all(x.id!=q.id and x.fingerprint!=q.fingerprint for x in distinct):
                distinct.append(q)
            if len(distinct)==count and command!='mcq':return distinct
        if command=='mcq':
            selected=safe_carousel_group(distinct)
            if selected is not None:return selected
    raise RuntimeError("No fresh reviewed Exams content available.")

def select(command,key,used,prior_stems):
    if legacy_carousel_active():return _legacy_select(command,key,used,prior_stems)
    count=COUNTS[command]
    if command=="quiz":return choose_quiz_pair(None,used,prior_stems,manual_key=key)
    rng=random.Random("exams-manual-v1:"+key)
    used=set(used)
    stems=set(prior_stems)
    base={k:q for k,q in quality_bank().items() if q.difficulty=="Easy"}
    consumed=Counter()
    for qid in used:
        original=original_id(qid)
        if original in base: consumed[base[original].topic]+=1
        elif original.startswith("renew-"):
            topic=KEY_TOPICS.get(original.split("-")[1])
            if topic: consumed[topic]+=1
    topics=[topic for topic in TOPICS
            if (command!="visual" or topic in DIAGRAMS)
            and (command not in ("concept","reel","visual") or topic in RULES)]
    rng.shuffle(topics)
    topics.sort(key=lambda topic:(consumed[topic]/TOPICS[topic][1],-TOPICS[topic][1]))
    for topic in topics:
        pool=[q for q in base.values() if q.topic==topic and q.id not in used and q.fingerprint not in stems]
        rng.shuffle(pool)
        if (len(pool)<count or command=='mcq' and safe_carousel_group(pool) is None) and topic in KEYS:
            for _ in range(80):
                q=quality_variant(topic,rng)
                if q.difficulty=="Easy" and accepted(q) and q.id not in used and q.fingerprint not in stems and all(x.id!=q.id and x.fingerprint!=q.fingerprint for x in pool):
                    pool.append(q)
                if len(pool)>=count and (command!='mcq' or safe_carousel_group(pool) is not None):break
        distinct=[]
        for q in pool:
            if accepted(q) and all(x.id!=q.id and x.fingerprint!=q.fingerprint for x in distinct):
                distinct.append(q)
            if len(distinct)==count and command!='mcq':return distinct
        if command=='mcq':
            selected=safe_carousel_group(distinct)
            if selected is not None:return selected
    raise RuntimeError("No fresh reviewed Exams content available.")

def _legacy_teaching_card(number,q,heading,title,copy,tip=None,worked=False):
    im,d=page(number,q)
    t.tx(d,(60,331),heading,25,AMBER_DARK,True)
    lesson=LESSONS[q.topic]
    translation=translated_question(q) if worked else None
    if number==1 and lesson.hindi_title:
        fit(d,60,390,title,960,123,(53,48,43,39,36),NAVY,True,1.18)
        hindi_fit(d,60,532,lesson.hindi_title,960,75,(41,38,35),NAVY,True)
    elif translation:
        fit(d,60,390,title,960,150,(48,44,40,36,32),NAVY,True,1.18)
        hindi_fit(d,60,555,translation[0],960,73,(34,31,28),NAVY)
    else:fit(d,60,390,title,960,235,(53,48,43,39,36),NAVY,True,1.18)
    t.rr(d,(60,638,1020,996),22,WHITE,LINE,2)
    if worked and q.calculation:
        calculation_panel(d,q,89,670,902,300,(38,35,32,30,28),NAVY)
    else:
        if worked:copy=answer_detail(q)
        fit(d,89,670,copy,902,300,(42,38,35,32,30),NAVY,False,1.24)
    if number==1 and lesson.hindi_short:
        t.rr(d,(60,1020,1020,1193),20,MINT)
        hindi_fit(d,89,1060,lesson.hindi_short,902,112,(40,37,34),GREEN,True)
    elif tip:
        t.rr(d,(60,1020,1020,1193),20,MINT)
        hindi=hindi_answer(q) if worked else ""
        if hindi:
            fit(d,89,1040,tip,902,48,(32,30,28),GREEN,True,1.15)
            hindi_fit(d,89,1095,hindi,902,90,(34,32,30,28),GREEN)
        else:fit(d,89,1055,tip,902,113,(32,30,28),GREEN,True,1.2)
    return im

def teaching_card(number,q,heading,title,copy,tip=None,worked=False):
    if legacy_carousel_active():return _legacy_teaching_card(number,q,heading,title,copy,tip,worked)
    im,d=page(number,q)
    t.tx(d,(60,331),heading,25,AMBER_DARK,True)
    lesson=LESSONS[q.topic]
    translation=translated_question(q) if worked else None
    if number==1 and lesson.hindi_title:
        fit(d,60,390,title,960,123,(53,48,43,39,36),NAVY,True,1.18)
        hindi_fit(d,60,532,lesson.hindi_title,960,75,(41,38,35),NAVY,True)
    elif translation:
        fit(d,60,390,title,960,150,(48,44,40,36,32),NAVY,True,1.18)
        hindi_fit(d,60,555,translation[0],960,73,(34,31,28),NAVY)
    else:fit(d,60,390,title,960,235,(53,48,43,39,36),NAVY,True,1.18)
    t.rr(d,(60,638,1020,996),22,WHITE,LINE,2)
    if worked and q.calculation:
        calculation_panel(d,q,89,670,902,300,(38,35,32,30,28),NAVY)
    else:
        if worked:copy=answer_detail(q)
        fit(d,89,670,copy,902,300,(42,38,35,32,30),NAVY,False,1.24)
    if number==1 and (q.hindi_explanation or lesson.hindi_short):
        t.rr(d,(60,1020,1020,1193),20,MINT)
        # Keep full source explanation in caption if it cannot fit at a legible size.
        try:hindi_fit(d,89,1060,q.hindi_explanation or lesson.hindi_short,902,112,(40,37,34,31,28),GREEN,True)
        except ValueError:
            if not q.hindi_explanation:raise
            hindi_fit(d,89,1060,lesson.hindi_title,902,112,(40,37,34),GREEN,True)
    elif tip:
        t.rr(d,(60,1020,1020,1193),20,MINT)
        hindi=hindi_answer(q) if worked else ""
        if hindi:
            fit(d,89,1040,tip,902,48,(32,30,28),GREEN,True,1.15)
            hindi_fit(d,89,1095,hindi,902,90,(34,32,30,28),GREEN)
        else:fit(d,89,1055,tip,902,113,(32,30,28),GREEN,True,1.2)
    return im

def diagram(q,number):
    im,d=page(number,q)
    t.tx(d,(60,330),"VISUAL METHOD",26,AMBER_DARK,True)
    for index,label in enumerate(q.calculation if accepted(q) and q.calculation else DIAGRAMS[q.topic]):
        y=398+index*195
        t.rr(d,(100,y,980,y+132),20,MINT if index==3 else WHITE,LINE,2)
        t.tx(d,(136,y+22),f"STEP {index+1}",24,AMBER_DARK,True)
        fit(d,136,y+70,label,790,58,(37,34,31,28),NAVY,True,1.15)
        if index!=3:
            d.line((540,y+137,540,y+170),fill=NAVY,width=5)
            d.polygon(((525,y+168),(555,y+168),(540,y+185)),fill=NAVY)
    return im

def teaching(questions,visual=False):
    a,b=questions
    if a.topic!=b.topic or a.id==b.id:raise ValueError("Distinct same-topic examples required.")
    lesson=LESSONS[a.topic]
    upgraded=accepted(a) and bool(a.evidence)
    return [teaching_card(1,a,"TODAY'S CONCEPT",a.topic,a.tip if upgraded else lesson.intro),
            diagram(a,2) if visual else teaching_card(2,a,"STEP-BY-STEP METHOD","Remember this method",a.explanation if upgraded else lesson.method),
            teaching_card(3,a,"WORKED EXAMPLE 01",a.stem,a.explanation,"Answer: "+a.correct,worked=True),
            teaching_card(4,b,"WORKED EXAMPLE 02",b.stem,b.explanation,"Answer: "+b.correct,worked=True),
            lesson_summary(b,5),
            promo("Comment one rule about "+a.topic.lower()+".")]

def renderer(command):
    return {"mcq":mcq_carousel,"concept":teaching,"visual":lambda q:teaching(q,True),
            "quiz":timed_plan,"reel":concept_plan}[command]

def manual_caption(questions,command):
    if command in ("quiz","reel"):return reel_caption(questions,KINDS[command])
    topic=questions[0].topic
    lead=({"mcq":"Try questions 1 and 2 before swiping to the answers. Comment your answer to Question 3: A, B, C or D. Save this for your next revision.",
           "concept":f"Read the simple concept and two worked examples. Comment one {topic.lower()} rule you will remember. Save this for revision.",
           "visual":f"Follow the illustrated method and two worked examples. Comment which {topic.lower()} step you would use first."}[command])
    notes=revealed_answer_notes(questions[:2],questions[2] if command=="mcq" and len(questions)>2 else None)
    provenance="Spaced revision" if any(q.revision_of for q in questions) else "Original practice"
    lesson=LESSONS[topic]
    additional=("Remember: "+questions[0].tip) if accepted(questions[0]) else ("Concept: "+lesson.intro+"\nMethod: "+lesson.method+"\nCommon mistake: "+lesson.mistake) if command!="mcq" else "Method: "+lesson.method+"\nCommon mistake: "+lesson.mistake
    if accepted(questions[0]) and questions[0].hindi_explanation:additional+="\nआसान हिंदी: "+questions[0].hindi_explanation
    elif lesson.hindi and not accepted(questions[0]):additional+="\nआसान हिंदी: "+lesson.hindi
    bonus=questions[2] if command=="mcq" and len(questions)>2 else None
    if not does_not_disclose(additional,bonus):additional=""
    topic_label="Past-exam topic" if legacy_carousel_active() else "SSC syllabus topic"
    beginning=f"SSC CGL-style {topic} | {topic_label} • {provenance}\n\n{lead}\n\n{notes}\n\n"
    citation=source_reference(questions[0]);citation=citation if does_not_disclose(citation,bonus) else "Topic reference: official SSC syllabus."
    ending=(citation+"\n\n"+f"Follow {current_handle()} for daily revision. Visit {DOMAIN} for free {NAME} practice.\n\n"
            f"{provenance}, not an official previous-year paper. Independent exam preparation.\n"
            "#SSC #SSCCGL #SSCCHSL #GovernmentExams #JustMockAI #ExamPreparation")
    if len(beginning)+len(additional)+len(ending)+2>2200:additional=""
    return beginning+(additional+"\n\n" if additional else "")+ending
