"""SSC editorial release gate. Original questions anchored in the official syllabus.
Legacy IDs remain intact; only future, quality-reviewed selections are changed.
"""
from dataclasses import replace
from hashlib import sha256
from datetime import date
from math import gcd,lcm
from fractions import Fraction
from math_steps import Calculation, _fmt
from priority import SYLLABUS, eligible

QUALITY_CUTOVER=date(2027,1,1)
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
    def q(params,stem,answer,wrong,exp,tip,hi,hi_exp,difficulty="Easy",steps=None):
        identity=sha256(repr(params).encode()).hexdigest()[:24]
        return replace(make("renew-"+key+"-"+identity,subject,stem,answer,wrong,exp,tip,difficulty,
                            calculation=Calculation(str(answer),tuple(steps)) if steps else None),
                       topic=topic,hindi_stem=hi,hindi_explanation=hi_exp,evidence=SYLLABUS)
    if key=="appliedpercent":
        if rng.randrange(2)==0:
            base=rng.randrange(8,100)*10;rate=rng.choice((10,20,25,40,50));base=base*2;final=base*(100-rate)//100
            return q((base,rate,"discount"),f"After a discount of {rate}%, a jacket costs ₹{final}. What was its marked price?",base,
                     [final,final*(100+rate)//100,base+final//10],
                     f"The customer paid {100-rate}% of the marked price. That amount is ₹{final}. To recover the full price, multiply ₹{final} by 100 and divide by {100-rate}. The marked price is ₹{base}.",
                     "After a discount, paid price = marked price × remaining percentage.",
                     f"{rate}% छूट के बाद जैकेट ₹{final} की है। असली कीमत क्या थी?",
                     f"दी गई रकम असली कीमत का {100-rate}% है। पहले 1% फिर 100% निकालें।",
                     steps=[f"Paid fraction = 100% − {rate}% = {100-rate}%",f"₹{final} = marked price × {100-rate}/100",f"Marked price = ₹{final} × 100 ÷ {100-rate}",f"Marked price = ₹{base}"])
        old=rng.randrange(5,70)*400; rate=rng.choice((10,20,25,30,40,50)); drop=rng.choice((10,20,25,30,40,50))
        new=old*(100+rate)//100; final=new*(100-drop)//100
        return q((old,rate,drop),f"A price of ₹{old} rises by {rate}% and then falls by {drop}%. What is the final price?",final,
                 [old*(100+rate-drop)//100,new,old*(100-drop)//100],
                 f"First, increase ₹{old} by {rate}% to get ₹{new}. The discount is taken from this new price, not the original amount. After subtracting {drop}% of ₹{new}, the final price is ₹{final}.",
                 "Successive percentage changes use different bases.",
                 f"₹{old} की कीमत पहले {rate}% बढ़ी और फिर {drop}% घटी। आखिरी कीमत क्या है?",
                 f"पहले बढ़ी हुई कीमत निकालें: ₹{new}। अब इसी कीमत पर छूट लगाएँ।",
                 "Medium",["New price uses the increased base",f"₹{old} × {100+rate}/100 = ₹{new}",f"₹{new} × {100-drop}/100",f"Final price = ₹{final}"])
    if key=="appliedaverage":
        n=rng.randrange(5,16); avg=rng.randrange(22,80); inc=rng.choice((2,3,4,5)); after=avg+inc; score=(n+1)*after-n*avg
        return q((n,avg,after),f"The average of {n} scores is {avg}. After adding one score, the average becomes {after}. What is the added score?",score,
                 [after,avg+n*inc,avg+inc*n+2*inc],
                 f"The old total is {n} × {avg} = {n*avg}. There are now {n+1} scores, so the new total is {n+1} × {after} = {(n+1)*after}. The difference between the totals is {score}, the added score.",
                 "Added value = new total − old total.",
                 f"{n} अंकों का औसत {avg} है। एक अंक जोड़ने पर औसत {after} हुआ। नया अंक कितना है?",
                 f"पुराने और नए कुल का अंतर ही नया अंक है: {score}।",
                 steps=["Total = average × number of scores",f"Old total = {n} × {avg} = {n*avg}",f"New total = {n+1} × {after} = {(n+1)*after}",f"Added score = {(n+1)*after} − {n*avg} = {score}"])
    if key=="appliedratio":
        a,b=sorted(rng.sample(range(2,10),2))
        while gcd(a,b)>1:a,b=sorted(rng.sample(range(2,10),2))
        unit=rng.randrange(3,40)*10; diff=(b-a)*unit; ans=(a+b)*unit
        return q((a,b,unit),f"Two amounts are in the ratio {a}:{b}. Their difference is ₹{diff}. What is their sum?",ans,
                 [diff,a*unit,b*unit],
                 f"The difference represents {b-a} ratio parts. Divide ₹{diff} by {b-a} to find one part, ₹{unit}. The sum represents {a+b} parts, giving ₹{ans}.",
                 "When the difference is given, find one part using the difference in ratio terms.",
                 f"दो रकम का अनुपात {a}:{b} है। उनका अंतर ₹{diff} है। दोनों का जोड़ कितना है?",
                 f"अनुपात के अंतर से एक हिस्सा निकालें, फिर कुल हिस्सों से गुणा करें।",
                 steps=[f"Difference = {b} − {a} = {b-a} parts",f"One part = ₹{diff} ÷ {b-a} = ₹{unit}",f"Total parts = {a} + {b} = {a+b}",f"Sum = ₹{unit} × {a+b} = ₹{ans}"])
    if key=="appliedprofit":
        cost=rng.randrange(5,80)*100;pct=rng.choice((10,15,20,25,30,40));gain=cost*pct//100;sale=cost+gain
        # The cost is the unknown, not a direct difference exercise.
        return q((cost,pct),f"A shopkeeper sells an item for ₹{sale} at a profit of {pct}%. What was the cost price?",cost,
                 [sale-gain-(cost//20),sale,sale*(100-pct)//100],
                 f"The selling price includes the original cost plus {pct}% of the cost. So ₹{sale} is {100+pct}% of the cost, not simply {pct}% more of the selling price. Divide by {100+pct} and multiply by 100 to get ₹{cost}.",
                 "Recover cost price from selling price, not by subtracting a percentage of the sale.",
                 f"एक सामान ₹{sale} में बिकने पर {pct}% लाभ हुआ। खरीद की कीमत क्या थी?",
                 "बिक्री की कीमत खरीद की कीमत का 100% और लाभ प्रतिशत जोड़कर बनी है।",
                 steps=["Selling price = cost × (100 + profit %)/100",f"₹{sale} = cost × {100+pct}/100",f"Cost = ₹{sale} × 100 ÷ {100+pct}",f"Cost = ₹{cost}"])
    if key=="appliedwork":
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
                 "Easy" if duration.denominator<=3 and units<=360 else "Medium",steps=[f"Total work = LCM({a}, {b}) = {units} units",f"Daily work: {units//a} + {units//b} = {combined} units",f"Time = {units} ÷ {combined}",f"Together = {ans} days"])
    if key=="appliedseries":
        a=rng.randrange(3,75);d=rng.randrange(2,14);step=rng.randrange(2,8);seq=[a]
        for i in range(4):seq.append(seq[-1]+d+i*step)
        ans=seq[-1]+d+4*step
        return q((a,d,step),f"What number comes next: {', '.join(map(str,seq))}, ?",ans,
                 [seq[-1]+d+3*step,ans+step,seq[-1]+d],
                 f"The gaps are {d}, {d+step}, {d+2*step} and {d+3*step}. Each gap increases by {step}, so the next gap is {d+4*step}. Add it to {seq[-1]} to get {ans}.",
                 "Check changes in the differences, not just the first gap.",
                 f"अगली संख्या बताइए: {', '.join(map(str,seq))}, ?",
                 f"अंतर हर बार {step} बढ़ रहा है। अगला अंतर {d+4*step} जोड़ें।")
    if key=="appliedanalogy":
        a,b,c=rng.sample(range(3,30),3);n=rng.randrange(2,8);result=c*c+n
        return q((a,b,c,n),f"Using the same rule, {a} : {a*a+n} and {b} : {b*b+n}, then {c} : ?",result,
                 [c*c,c*c-n,c*c+n+1],
                 f"Square each first number and add {n}: {a}² + {n} = {a*a+n} and {b}² + {n} = {b*b+n}. Apply both steps to {c}. Its square is {c*c}; adding {n} gives {result}.",
                 "Check both example pairs before applying the rule.",
                 f"एक नियम से {a} : {a*a+n} और {b} : {b*b+n} हैं। तो {c} : ?",
                 f"पहले संख्या का वर्ग करें, फिर {n} जोड़ें। दोनों जोड़ियों में नियम जाँचें।","Easy")
    if key=="appliedcode":
        from renewable import WORDS
        a,b=rng.sample(WORDS,2);k=rng.randrange(1,12)
        def code(word,shift):return ''.join(chr(65+(ord(ch)-65+shift*(1 if i%2==0 else -1))%26) for i,ch in enumerate(word))
        ans=code(b,k)
        return q((a,b,k),f"Letters shift alternately by equal steps. If {a} is coded as {code(a,k)}, how is {b} coded?",ans,
                 [code(b,-k),code(b,k+1),code(b,k-1)],
                 f"In the first code, letters at odd positions move {k} steps forward, and letters at even positions move {k} steps backward. Apply those same alternating shifts to {b}, wrapping at A or Z if needed. The result is {ans}.",
                 "Check every position; odd and even positions may use different shifts.",
                 f"अक्षर बारी-बारी से बराबर दूरी बदलते हैं। {a} का कोड {code(a,k)} है। {b} का कोड क्या होगा?",
                 f"पहला और तीसरा अक्षर {k} आगे, दूसरा {k} पीछे करें।","Easy")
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
                 "Use the past perfect for the earlier completed action.","","")
    ans="was "+part
    return q((noun,p,verb,tail),f"Which form of {verb} completes 'The {noun} of {p} ___ {tail}'?",ans,
             ["were "+part,"is "+part,"have been "+part],
             f"The main subject is '{noun}', not the noun after 'of'. It is singular, and '{tail}' indicates a completed past event. The correct construction is the singular past passive, '{ans}'.",
             "Find the main subject; ignore the intervening 'of' phrase.","","")
