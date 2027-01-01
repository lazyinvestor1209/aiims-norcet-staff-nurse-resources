"""SSC editorial release gate. Original questions anchored in the official syllabus.
Legacy IDs remain intact; only future, quality-reviewed selections are changed.
"""
from dataclasses import replace
from contextlib import contextmanager
from contextvars import ContextVar
from hashlib import sha256
from datetime import date
from math import gcd,lcm
from fractions import Fraction
from math_steps import Calculation, _fmt
from priority import SYLLABUS, eligible

# No independent date-based editorial activation. A narrated Reel request
# explicitly selects reviewed content after all program and voice gates pass.
# Scheduled carousels must not inherit quality policy merely from calendar time.
QUALITY_CUTOVER=None
_LEGACY_CAROUSEL=ContextVar("exams_legacy_carousel",default=False)

def legacy_carousel_active():
    return _LEGACY_CAROUSEL.get()

@contextmanager
def legacy_carousel_scope():
    token=_LEGACY_CAROUSEL.set(True)
    try:yield
    finally:_LEGACY_CAROUSEL.reset(token)

def render_accepted(q):
    return not legacy_carousel_active() and accepted(q)

KEYS={"Percentage":"appliedpercent","Averages":"appliedaverage","Ratio and proportion":"appliedratio",
      "Profit and loss":"appliedprofit","Time and work":"appliedwork","Number series":"appliedseries",
      "Number analogy":"appliedanalogy","Coding and decoding":"appliedcode","Grammar and error spotting":"appliedgrammar"}
STATIC_PREFIXES=("gk-polity-","gk-history-","gk-geography-","reason-blood-","en-oneword-")
# Explicit, substantive science facts; avoid primary-school trivia.
SCIENCE_IDS={4,5,14,15,16,18,26,27,28,31,34,35}
# The question source is the SSC topic syllabus, not a copied question.
def accepted(q):
    if not eligible(q) or q.difficulty not in ("Easy","Medium") or len(q.explanation)<95:
        return False
    anchor=q.revision_of or q.id
    return (anchor.startswith("renew-applied") and bool(q.evidence) or anchor.startswith("quality-") and bool(q.evidence) or
            anchor.startswith(STATIC_PREFIXES) or
            (anchor.startswith("gk-") and anchor[3:].isdigit() and int(anchor[3:]) in SCIENCE_IDS))

def variant(topic,rng):
    """Rule-checked original applied variants with plausible error distractors.
    Parameters, answer, choices and every source-specific arithmetic step
    come from one exact computation. Difficulty describes the actual task.
    """
    from bank import make
    key=KEYS[topic]
    subject="Quantitative aptitude" if key in {"appliedpercent","appliedaverage","appliedratio","appliedprofit","appliedwork"} else "English" if key=="appliedgrammar" else "Reasoning"
    def q(params,stem,answer,wrong,exp,tip,hi,hi_exp,difficulty="Easy",steps=None,pattern=""):
        identity=sha256(repr(params).encode()).hexdigest()[:24]
        return replace(make("renew-"+key+"-"+identity,subject,stem,answer,wrong,exp,tip,difficulty,
                            calculation=Calculation(str(answer),tuple(steps)) if steps else None),
                       topic=topic,hindi_stem=hi,hindi_explanation=hi_exp,evidence=SYLLABUS,quality_pattern=pattern or key)
    if key=="appliedpercent":
        family=rng.randrange(3)
        if family==0:
            old=rng.randrange(20,600)*20;rate=rng.choice((10,15,20,25,30,40,50));new=old*(100+rate)//100
            increase=new-old
            return q(("rise",old,rate),f"A monthly fee rises from ₹{old} to ₹{new}. What is the percentage increase?",f"{rate}%",
                     [f"{rate+5}%",f"{rate+10}%",f"{rate-5}%"],
                     f"The increase is ₹{new} − ₹{old} = ₹{increase}. Divide the increase by the ORIGINAL fee, not the new fee, and multiply by 100. The percentage increase is {rate}%.",
                     "Percentage change always uses the original value as its base.",
                     f"मासिक फीस ₹{old} से ₹{new} हो गई। कितने प्रतिशत बढ़ी?",
                     "पहले बढ़ी हुई रकम निकालें, फिर पुरानी फीस से भाग देकर 100 से गुणा करें।",
                     steps=["Increase % = increase ÷ original × 100",f"Increase = ₹{new} − ₹{old} = ₹{increase}",f"Increase % = {increase} × 100 ÷ {old}",f"Increase = {rate}%"],pattern="percent-change")
        if family==1:
            base=rng.randrange(8,1000)*10;rate=rng.choice((10,20,25,40,50));base=base*2;final=base*(100-rate)//100
            return q((base,rate,"discount"),f"After a discount of {rate}%, a jacket costs ₹{final}. What was its marked price?",base,
                     [final,final*(100+rate)//100,base+final//10],
                     f"The customer paid {100-rate}% of the marked price. That amount is ₹{final}. To recover the full price, multiply ₹{final} by 100 and divide by {100-rate}. The marked price is ₹{base}.",
                     "After a discount, paid price = marked price × remaining percentage.",
                     f"{rate}% छूट के बाद जैकेट ₹{final} की है। असली कीमत क्या थी?",
                     f"दी गई रकम असली कीमत का {100-rate}% है। पहले 1% फिर 100% निकालें।",
                     steps=[f"Paid fraction = 100% − {rate}% = {100-rate}%",f"₹{final} = marked price × {100-rate}/100",f"Marked price = ₹{final} × 100 ÷ {100-rate}",f"Marked price = ₹{base}"],pattern="reverse-discount")
        old=rng.randrange(5,70)*400; rate=rng.choice((10,20,25,30,40,50)); drop=rng.choice((10,20,25,30,40,50))
        new=old*(100+rate)//100; final=new*(100-drop)//100
        return q((old,rate,drop),f"A price of ₹{old} rises by {rate}% and then falls by {drop}%. What is the final price?",final,
                 [old*(100+rate-drop)//100,new,old*(100-drop)//100],
                 f"First, increase ₹{old} by {rate}% to get ₹{new}. The discount is taken from this new price, not the original amount. After subtracting {drop}% of ₹{new}, the final price is ₹{final}.",
                 "Successive percentage changes use different bases.",
                 f"₹{old} की कीमत पहले {rate}% बढ़ी और फिर {drop}% घटी। आखिरी कीमत क्या है?",
                 f"पहले बढ़ी हुई कीमत निकालें: ₹{new}। अब इसी कीमत पर छूट लगाएँ।",
                 "Medium",["New price uses the increased base",f"₹{old} × {100+rate}/100 = ₹{new}",f"₹{new} × {100-drop}/100",f"Final price = ₹{final}"],pattern="successive-percent")
    if key=="appliedaverage":
        family=rng.randrange(3)
        if family==0:
            n=rng.randrange(5,21);avg=rng.randrange(25,76);wrong_score=rng.randrange(22,80);delta=rng.randrange(1,5)
            correct_score=wrong_score+n*delta;answer=avg+delta
            return q(("correct",n,avg,wrong_score,correct_score),f"The average of {n} scores is {avg}, but {wrong_score} was entered instead of {correct_score}. What is the corrected average?",answer,
                     [avg,avg+n*delta,avg-delta],
                     f"The total was short by {correct_score} − {wrong_score} = {n*delta}. Spread this correction across all {n} scores, not just one score. The average increases by {delta}, giving {answer}.",
                     "Correct the total first; divide the correction by the count.",
                     f"{n} अंकों का औसत {avg} है। {correct_score} की जगह {wrong_score} लिखा गया। सही औसत क्या है?",
                     f"अंकों का अंतर {n*delta} है। इसे {n} से भाग देकर पुराने औसत में जोड़ें।",
                     steps=[f"Correction = {correct_score} − {wrong_score} = {n*delta}",f"Correction per score = {n*delta} ÷ {n} = {delta}",f"Correct average = {avg} + {delta}",f"Correct average = {answer}"],pattern="average-correction")
        if family==1:
            a,b=rng.sample(range(4,19),2);first=rng.randrange(30,75);second=first+(a+b)//gcd(a,b)*rng.randrange(1,3)
            total=a*first+b*second;answer=total//(a+b)
            return q(("combined",a,b,first,second),f"{a} students average {first} marks and {b} students average {second} marks. What is the combined average?",answer,
                     [_fmt(Fraction(first+second,2)),first,second],
                     f"The groups have different sizes, so a simple mean of {first} and {second} is wrong. Their total marks are {a*first} and {b*second}; combined marks are {total}. Divide by {a+b} students to get {answer}.",
                     "Weight each group average by its number of students.",
                     f"{a} छात्रों का औसत {first} और {b} छात्रों का {second} है। सबका औसत क्या है?",
                     "दोनों समूह के कुल अंक जोड़ें, फिर कुल छात्रों की संख्या से भाग दें।",
                     steps=[f"Group totals = {a} × {first} and {b} × {second}",f"Total = {a*first} + {b*second} = {total}",f"Combined average = {total} ÷ {a+b}",f"Combined average = {answer}"],pattern="weighted-average")
        n=rng.randrange(5,16); avg=rng.randrange(22,80); inc=rng.choice((2,3,4,5)); after=avg+inc; score=(n+1)*after-n*avg
        return q((n,avg,after),f"The average of {n} scores is {avg}. After adding one score, the average becomes {after}. What is the added score?",score,
                 [after,avg+n*inc,avg+inc*n+2*inc],
                 f"The old total is {n} × {avg} = {n*avg}. There are now {n+1} scores, so the new total is {n+1} × {after} = {(n+1)*after}. The difference between the totals is {score}, the added score.",
                 "Added value = new total − old total.",
                 f"{n} अंकों का औसत {avg} है। एक अंक जोड़ने पर औसत {after} हुआ। नया अंक कितना है?",
                 f"पुराने और नए कुल का अंतर ही नया अंक है: {score}।",
                 steps=["Total = average × number of scores",f"Old total = {n} × {avg} = {n*avg}",f"New total = {n+1} × {after} = {(n+1)*after}",f"Added score = {(n+1)*after} − {n*avg} = {score}"],pattern="added-score")
    if key=="appliedratio":
        a,b=sorted(rng.sample(range(2,10),2))
        while gcd(a,b)>1:a,b=sorted(rng.sample(range(2,10),2))
        unit=rng.randrange(3,300)*10; diff=(b-a)*unit; ans=(a+b)*unit
        if rng.randrange(2)==0:
            first=a*unit;second=b*unit
            return q(("share",a,b,unit),f"Two amounts are in the ratio {a}:{b}. The first amount is ₹{first}. What is the second amount?",second,
                     [first,first+second,diff],
                     f"The first amount represents {a} equal parts. Divide ₹{first} by {a} to find ₹{unit} per part. The second amount has {b} parts, so multiply by {b} to get ₹{second}.",
                     "Use the known share to find the value of one ratio part.",
                     f"दो रकम का अनुपात {a}:{b} है। पहली रकम ₹{first} है। दूसरी रकम क्या है?",
                     "पहली रकम से एक हिस्से की कीमत निकालें। फिर दूसरे के हिस्सों से गुणा करें।",
                     steps=[f"First share = {a} parts",f"One part = ₹{first} ÷ {a} = ₹{unit}",f"Second share = {b} × ₹{unit}",f"Second share = ₹{second}"],pattern="known-ratio-share")
        return q((a,b,unit),f"Two amounts are in the ratio {a}:{b}. Their difference is ₹{diff}. What is their sum?",ans,
                 [diff,a*unit,b*unit],
                 f"The difference represents {b-a} ratio parts. Divide ₹{diff} by {b-a} to find one part, ₹{unit}. The sum represents {a+b} parts, giving ₹{ans}.",
                 "When the difference is given, find one part using the difference in ratio terms.",
                 f"दो रकम का अनुपात {a}:{b} है। उनका अंतर ₹{diff} है। दोनों का जोड़ कितना है?",
                 f"अनुपात के अंतर से एक हिस्सा निकालें, फिर कुल हिस्सों से गुणा करें।",
                 steps=[f"Difference = {b} − {a} = {b-a} parts",f"One part = ₹{diff} ÷ {b-a} = ₹{unit}",f"Total parts = {a} + {b} = {a+b}",f"Sum = ₹{unit} × {a+b} = ₹{ans}"],pattern="ratio-difference")
    if key=="appliedprofit":
        if rng.randrange(2)==0:
            cost=rng.randrange(5,200)*400;markup=rng.choice((25,40,50,60));discount=rng.choice((10,20,25))
            while (100+markup)*(100-discount)<=10000:markup=rng.choice((25,40,50,60));discount=rng.choice((10,20,25))
            marked=cost*(100+markup)//100;sale=marked*(100-discount)//100;gain=sale-cost
            rate=_fmt(Fraction(gain*100,cost))
            return q(("marked",cost,markup,discount),f"An item costing ₹{cost} is marked {markup}% above cost and sold at {discount}% discount. What is the profit percentage?",rate+"%",
                     [f"{markup}%",f"{markup-discount}%",f"{markup+discount}%"],
                     f"The marked price is ₹{marked}. The discount applies to that marked price, so the sale price is ₹{sale}. Profit is ₹{gain}. Compare it with the cost price ₹{cost}, giving {rate}%.",
                     "Discount uses marked price; profit uses cost price.",
                     f"₹{cost} के सामान की कीमत {markup}% बढ़ाकर रखी गई। {discount}% छूट पर बेचा। लाभ प्रतिशत क्या है?",
                     "छूट अंकित कीमत पर लगती है। लाभ प्रतिशत खरीद की कीमत से निकालें।",
                     "Easy" if Fraction(gain*100,cost).denominator==1 and discount in (10,20) else "Medium",steps=[f"Marked price = ₹{cost} × {100+markup}/100 = ₹{marked}",f"Sale price = ₹{marked} × {100-discount}/100 = ₹{sale}",f"Profit = ₹{sale} − ₹{cost} = ₹{gain}",f"Profit % = {gain} × 100 ÷ {cost} = {rate}%"],pattern="markup-discount")
        cost=rng.randrange(5,1200)*100;pct=rng.choice((10,15,20,25,30,40));gain=cost*pct//100;sale=cost+gain
        # The cost is the unknown, not a direct difference exercise.
        return q((cost,pct),f"A shopkeeper sells an item for ₹{sale} at a profit of {pct}%. What was the cost price?",cost,
                 [sale-gain-(cost//20),sale,sale*(100-pct)//100],
                 f"The selling price includes the original cost plus {pct}% of the cost. So ₹{sale} is {100+pct}% of the cost, not simply {pct}% more of the selling price. Divide by {100+pct} and multiply by 100 to get ₹{cost}.",
                 "Recover cost price from selling price, not by subtracting a percentage of the sale.",
                 f"एक सामान ₹{sale} में बिकने पर {pct}% लाभ हुआ। खरीद की कीमत क्या थी?",
                 "बिक्री की कीमत खरीद की कीमत का 100% और लाभ प्रतिशत जोड़कर बनी है।",
                 steps=["Selling price = cost × (100 + profit %)/100",f"₹{sale} = cost × {100+pct}/100",f"Cost = ₹{sale} × 100 ÷ {100+pct}",f"Cost = ₹{cost}"],pattern="reverse-profit")
    if key=="appliedwork":
        if rng.randrange(2)==0:
            u=rng.randrange(1,6);v=rng.randrange(u+1,10)
            while v==2*u:u=rng.randrange(1,6);v=rng.randrange(u+1,10)
            scale=rng.randrange(1,max(2,200//max(u*v,v*(v-u))+1));k=(v-u)*scale;t=u*k;a=v*k;b=u*v*scale
            return q(("remaining-worker",t,a),f"A and B together finish a job in {t} hours. A alone takes {a} hours. How many hours does B alone take?",b,
                     [t,a,a-t],
                     f"Together they complete 1/{t} of the job per hour. A completes 1/{a} per hour. Subtract A's rate to get B's rate, then take its reciprocal. B alone takes {b} hours.",
                     "Subtract the known worker's rate from the combined rate.",
                     f"A और B साथ काम {t} घंटे में करते हैं। A अकेले {a} घंटे लेता है। B अकेले कितने घंटे लेगा?",
                     "कुल काम की दर से A की दर घटाएँ। B की दर से उसका समय निकालें।",
                     steps=[f"Together = 1/{t} job/hour",f"A = 1/{a} job/hour",f"B = 1/{t} − 1/{a} = 1/{b} job/hour",f"B alone = {b} hours"],pattern="remaining-worker")
        # Keep the mental arithmetic realistic: small coprime ratios and
        # manageable denominators instead of unrelated large prime durations.
        p,r=sorted(rng.sample(range(1,9),2))
        while gcd(p,r)>1:p,r=sorted(rng.sample(range(1,9),2))
        scale=rng.randrange(6,121//r+1)
        a,b=p*scale,r*scale
        units=lcm(a,b);combined=units//a+units//b
        duration=Fraction(units,combined);ans=_fmt(duration)
        return q((a,b),f"A can finish a job in {a} days and B in {b} days. How many days will they take working together?",ans,
                 [a,b,_fmt(Fraction(a+b,2))],
                 f"Take the whole job as {units} units. A does {units//a} units each day and B does {units//b}. Together they do {combined} units per day. Dividing the whole job by their combined daily work gives {ans} days.",
                 "Add daily work rates, not the number of days.",
                 f"A एक काम {a} दिन में और B {b} दिन में करता है। साथ काम करने पर कितने दिन लगेंगे?",
                 f"दोनों का रोज़ का काम जोड़ें, फिर कुल काम को उससे भाग दें।",
                 "Easy" if duration.denominator<=3 and units<=360 else "Medium",steps=[f"Total work = LCM({a}, {b}) = {units} units",f"Daily work: {units//a} + {units//b} = {combined} units",f"Time = {units} ÷ {combined}",f"Together = {ans} days"],pattern="unequal-rates")
    if key=="appliedseries":
        if rng.randrange(2)==0:
            start=rng.randrange(3,65);add=rng.randrange(2,12);factor=rng.choice((2,3));seq=[start]
            for i in range(5):seq.append(seq[-1]+add if i%2==0 else seq[-1]*factor)
            ans=seq[-1]*factor
            return q(("alternate",start,add,factor),f"Which number comes next: {', '.join(map(str,seq))}, ?",ans,
                     [seq[-1]+add,ans-add,ans+add],
                     f"The steps alternate between adding {add} and multiplying by {factor}. The final step shown adds {add}, so multiply {seq[-1]} by {factor}. This gives {ans}, which continues the same alternating rule.",
                     "If the gaps vary, check two alternating operations.",
                     f"अगली संख्या क्या है: {', '.join(map(str,seq))}, ?",
                     f"पहले {add} जोड़ें, फिर {factor} से गुणा करें। अब {seq[-1]} को {factor} से गुणा करें।",pattern="alternating-series")
        a=rng.randrange(3,75);d=rng.randrange(2,14);step=rng.randrange(2,8);seq=[a]
        for i in range(4):seq.append(seq[-1]+d+i*step)
        ans=seq[-1]+d+4*step
        return q((a,d,step),f"What number comes next: {', '.join(map(str,seq))}, ?",ans,
                 [seq[-1]+d+3*step,ans+step,seq[-1]+d],
                 f"The gaps are {d}, {d+step}, {d+2*step} and {d+3*step}. Each gap increases by {step}, so the next gap is {d+4*step}. Add it to {seq[-1]} to get {ans}.",
                 "Check changes in the differences, not just the first gap.",
                 f"अगली संख्या बताइए: {', '.join(map(str,seq))}, ?",
                 f"अंतर हर बार {step} बढ़ रहा है। अगला अंतर {d+4*step} जोड़ें।",pattern="changing-differences")
    if key=="appliedanalogy":
        if rng.randrange(2)==0:
            a,b,c=rng.sample(range(3,40),3);delta=rng.choice((1,2,3,4));result=c*(c+delta)
            return q(("product",a,b,c,delta),f"If {a} relates to {a*(a+delta)} and {b} relates to {b*(b+delta)}, what relates to {c} by the same rule?",result,
                     [c*c,c*(c+delta-1) if delta!=1 else c*(c-1),c*(c+delta+1)],
                     f"Divide the output in each pair by its input. The multipliers are {a+delta} and {b+delta}, each {delta} more than its input. Apply the same rule: {c} × {c+delta} = {result}.",
                     "Compare the multiplier in both example pairs.",
                     f"अगर {a} से {a*(a+delta)} और {b} से {b*(b+delta)} बने, तो {c} से क्या बनेगा?",
                     f"हर संख्या में {delta} जोड़कर मूल संख्या से गुणा करें।",pattern="number-product")
        a,b,c=rng.sample(range(3,30),3);n=rng.randrange(2,8);result=c*c+n
        return q((a,b,c,n),f"Using the same rule, {a} : {a*a+n} and {b} : {b*b+n}, then {c} : ?",result,
                 [c*c,c*c-n,c*c+n+1],
                 f"Square each first number and add {n}: {a}² + {n} = {a*a+n} and {b}² + {n} = {b*b+n}. Apply both steps to {c}. Its square is {c*c}; adding {n} gives {result}.",
                 "Check both example pairs before applying the rule.",
                 f"एक नियम से {a} : {a*a+n} और {b} : {b*b+n} हैं। तो {c} : ?",
                 f"पहले संख्या का वर्ग करें, फिर {n} जोड़ें। दोनों जोड़ियों में नियम जाँचें।","Easy",pattern="square-plus")
    if key=="appliedcode":
        from renewable import WORDS
        a,b=rng.sample(WORDS,2);k=rng.randrange(1,12)
        if rng.randrange(2)==0:
            def shift(word,n):return "".join(chr(65+(ord(ch)-65+n)%26) for ch in word)
            while a==a[::-1] or b==b[::-1]:a,b=rng.sample(WORDS,2)
            ans=shift(b[::-1],k)
            return q(("reverse-shift",a,b,k),f"If {a} is coded as {shift(a[::-1],k)}, using reversal and an equal forward shift, how is {b} coded?",ans,
                     [shift(b,k),b[::-1],shift(b[::-1],k+1)],
                     f"Reverse {a} to get {a[::-1]}, then move each letter {k} places ahead. Reverse {b} to get {b[::-1]} and move every letter {k} places ahead. The new code is {ans}.",
                     "Check letter order before matching the alphabet shift.",
                     f"{a} का कोड {shift(a[::-1],k)} है। अक्षर उलटकर बराबर आगे खिसकाए गए हैं। {b} का कोड क्या है?",
                     f"पहले {b} के अक्षर उलटें, फिर हर अक्षर {k} जगह आगे बढ़ाएँ।",pattern="reverse-shift")
        def code(word,shift):return ''.join(chr(65+(ord(ch)-65+shift*(1 if i%2==0 else -1))%26) for i,ch in enumerate(word))
        ans=code(b,k)
        return q((a,b,k),f"Letters shift alternately by equal steps. If {a} is coded as {code(a,k)}, how is {b} coded?",ans,
                 [code(b,-k),code(b,k+1),code(b,k-1)],
                 f"In the first code, letters at odd positions move {k} steps forward, and letters at even positions move {k} steps backward. Apply those same alternating shifts to {b}, wrapping at A or Z if needed. The result is {ans}.",
                 "Check every position; odd and even positions may use different shifts.",
                 f"अक्षर बारी-बारी से बराबर दूरी बदलते हैं। {a} का कोड {code(a,k)} है। {b} का कोड क्या होगा?",
                 f"पहला और तीसरा अक्षर {k} आगे, दूसरा {k} पीछे करें।","Easy",pattern="alternating-shift")
    # Contextual agreement with an intervening noun in the phrase.
    # Full verb choices prevent repeated 'was/were' bonus answers from leaking.
    contexts=(
        ("list",("candidates","students","applicants","winners","participants","names"),("publish","issue","display","review","check","prepare","approve","upload","print","revise","release")),
        ("report",("findings","results","expenses","transactions","observations"),("publish","review","check","prepare","approve","file","upload","print","revise","complete","sign","release")),
        ("schedule",("meetings","examinations","interviews","classes","events","appointments"),("publish","issue","announce","display","review","check","prepare","approve","upload","print","revise","release")),
        ("bundle",("documents","books","papers","letters","files"),("check","collect","deliver","receive")),
        ("collection",("books","photographs","letters","paintings","documents"),("display","review","check","deliver","receive")),
        ("record",("entries","transactions","payments","results","observations"),("publish","review","check","prepare","approve","file","upload","print","revise","complete","sign","release")),
    )
    noun,plurals,verbs=rng.choice(contexts);p=rng.choice(plurals)
    verb=rng.choice(verbs);part=verb+("d" if verb.endswith("e") else "ed")
    tail=rng.choice(("yesterday","last week","last Monday","two days ago","last month"))
    # The singular head is separated from the plural noun. Distractors expose
    # attraction to the nearby plural noun, or choosing the wrong tense.
    if rng.randrange(2)==0:
        actors=("the clerk","the assistant","the teacher","the officer","the manager","the secretary","the librarian")
        actor=rng.choice(actors)
        later=rng.choice(("the office closed","the meeting began","the supervisor arrived","the deadline passed","the inspection began"))
        obj=f"the {noun} of {p}"
        ans="had "+part
        return q((actor,noun,p,verb,later),f"Which form of {verb} completes 'Before {later}, {actor} ___ {obj}'?",ans,
                 ["has "+part,"will have "+part,"is "+part],
                 f"The clause 'before {later}' places both events in the past. The action of the {actor[4:]} happened first and was completed before the later event. The past perfect uses had plus the past participle, so '{ans}' fits.",
                 "Use the past perfect for the earlier completed action.","","",pattern="past-perfect-context")
    ans="was "+part
    return q((noun,p,verb,tail),f"Which form of {verb} completes 'The {noun} of {p} ___ {tail}'?",ans,
             ["were "+part,"is "+part,"have been "+part],
             f"The main subject is '{noun}', not the noun after 'of'. It is singular, and '{tail}' indicates a completed past event. The correct construction is the singular past passive, '{ans}'.",
             "Find the main subject; ignore the intervening 'of' phrase.","","",pattern="head-noun-agreement")
