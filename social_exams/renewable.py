"""Deterministic, indefinitely replenishable easy exercise templates.
New parameter combinations are checked by exact arithmetic or explicit grammar
rules. These are practice variants, never claimed to be new exam facts or PYQs.
"""
from dataclasses import replace
from random import Random
from hashlib import sha256
from bank import make
from math_steps import percentage, average, ratio, profit, work

TOPIC_KEYS={"Percentage":"percent","Averages":"average","Ratio and proportion":"ratio",
            "Profit and loss":"profit","Time and work":"work","Number series":"series",
            "Number analogy":"analogy","Coding and decoding":"code",
            "Grammar and error spotting":"grammar"}
from quality import KEYS as QUALITY_KEYS
KEY_TOPICS={v:k for k,v in TOPIC_KEYS.items()}
KEY_TOPICS.update({v:k for k,v in QUALITY_KEYS.items()})
MATH={"percent","average","ratio","profit","work"}
REASON={"series","analogy","code"}
WORDS=("CAT","DOG","HAT","PEN","SUN","MAP","KEY","BOX","CUP","FAN","BUS","JAR","BAG","INK","RAT",
       "LOG","NET","PIN","TAP","VAN","BEE","OWL","FOX","CAR","COW","EGG","TOY","BAT","POT","GEM",
       "JAM","JUG","ZIP","RUG","MUG","BOW","HEN","PIG","WEB","MOP","YAK","ANT","ELK","RAM")
PEOPLE=("The student","The teacher","My neighbour","The driver","The gardener","My friend","The child",
        "The athlete","The librarian","The artist","The musician","The cook","The manager","The farmer",
        "My sister","My brother","Our visitor","The shopkeeper","The reporter","The volunteer",
        "The students","The teachers","My neighbours","The drivers","The gardeners","My friends",
        "The children","The athletes","The librarians","The artists","The musicians","The cooks",
        "The managers","The farmers","My sisters","My brothers","Our visitors","The shopkeepers",
        "The reporters","The volunteers")
ACTIONS=(
    ("read","reads","reading","read a book"),("write","writes","writing","write a note"),
    ("check","checks","checking","check the time"),("visit","visits","visiting","visit the park"),
    ("walk","walks","walking","walk to the bus stop"),("listen","listens","listening","listen to music"),
    ("drink","drinks","drinking","drink water"),("play","plays","playing","play a game"),
    ("watch","watches","watching","watch the news"),("study","studies","studying","study English"),
    ("wash","washes","washing","wash a cup"),("carry","carries","carrying","carry a bag"),
    ("call","calls","calling","call a friend"),("open","opens","opening","open a window"),
    ("close","closes","closing","close the door"),("help","helps","helping","help a neighbour"),
    ("finish","finishes","finishing","finish a task"),("practice","practices","practicing","practice a skill"),
    ("learn","learns","learning","learn new words"),("answer","answers","answering","answer a message"),
)
TIMES=("every morning","every afternoon","every evening","each day","on Mondays","on weekends")

def _question(topic,key,params,stem,answer,wrong,explanation,tip,calculation=None):
    subject="Quantitative aptitude" if key in MATH else "Reasoning" if key in REASON else "English"
    identity=sha256(repr(params).encode()).hexdigest()[:24]
    return replace(make("renew-"+key+"-"+identity,subject,stem,answer,wrong,explanation,tip,calculation=calculation),topic=topic)

def variant(topic,rng):
    key=TOPIC_KEYS[topic]
    def q(params,stem,answer,wrong,exp,tip,calculation=None):return _question(topic,key,params,stem,answer,wrong,exp,tip,calculation)
    if key=="percent":
        n=rng.randrange(1,900)*100; pct=rng.choice((5,10,20,25,40,50,60,75,80))
        a=n*pct//100
        return q((n,pct),f"A shop has {n} items. What is {pct}% of that total?",a,[a+5,a+10,a+20],
                 f"Multiply {n} by {pct}, then divide by 100. The result is {a}.","Percentage = value × percent ÷ 100.",percentage(n,pct,"items"))
    if key=="average":
        a,b=sorted(rng.sample(range(10,300),2)); c=(a+b)/2
        return q((a,b),f"Two students score {a} and {b} points. What is their average score?",f"{c:g}",
                 [f"{c+i:g}" for i in (2,4,6)],f"Add {a} and {b} to get {a+b}. Divide by 2 to get {c:g}.","Average = total ÷ number of values.",average(a,b,"points"))
    if key=="ratio":
        from math import gcd
        a,b=rng.sample(range(1,10),2)
        while gcd(a,b)>1: a,b=rng.sample(range(1,10),2)
        scale=rng.randrange(2,201); total=(a+b)*scale; result=a*scale
        return q((a,b,scale),f"Two people share ₹{total} in the ratio {a}:{b}. How much does the first person receive?",result,
                 [result+3,result+6,result+9],f"Add {a} and {b} to get {a+b} parts. Divide {total} by {a+b} to get {scale} per part. Multiply by {a} to get {result}.",
                 "First share = total × first ratio part ÷ all parts.",ratio(total,a,b,"₹"))
    if key=="profit":
        cost=rng.randrange(1,201)*100; pct=rng.choice((5,10,15,20,25,30,40,50))
        gain=cost*pct//100; sale=cost+gain
        return q((cost,pct),f"A trader buys an item for ₹{cost} and sells it for ₹{sale}. What is the profit percentage?",f"{pct}%",
                 [f"{pct+i}%" for i in (5,10,15)],f"The profit is {sale} minus {cost}, or {gain}. Divide {gain} by {cost} and multiply by 100 to get {pct}%.",
                 "Profit percentage uses the cost price, not the selling price.",profit(cost,sale))
    if key=="work":
        workers=rng.randrange(2,11); days=rng.randrange(2,121); alone=workers*days
        return q((workers,days),f"{workers} workers work at the same rate. Each could finish a job alone in {alone} days. How many days together?",days,
                 [days+i for i in (1,2,3)],f"Together they work {workers} times as fast as one worker. Divide {alone} by {workers} to get {days} days.",
                 "For equal workers, divide one worker's time by the worker count.",work(workers,alone))
    if key=="series":
        start=rng.randrange(1,500); step=rng.randrange(2,20); seq=[start+i*step for i in range(4)]; result=start+4*step
        return q((start,step),"Find the next number: "+", ".join(map(str,seq))+", ...?",result,
                 [result+i for i in (1,2,3)],f"Each term is {step} higher than the last. Add {step} to {seq[-1]} to get {result}.",
                 "Check the difference between each pair.")
    if key=="analogy":
        a,b=rng.sample(range(2,100),2); m=rng.randrange(2,10); result=b*m
        return q((a,b,m),f"{a} relates to {a*m} by multiplication. Using the same rule, what number relates to {b}?",result,
                 [result+i for i in (2,4,6)],f"Divide {a*m} by {a} to find the multiplier {m}. Multiply {b} by {m} to get {result}.",
                 "Find the rule in the first pair and apply it to the second.")
    if key=="code":
        a,b=rng.sample(WORDS,2); shift=rng.randrange(1,15)
        code=lambda word,k:"".join(chr(65+(ord(ch)-65+k)%26) for ch in word)
        result=code(b,shift)
        return q((a,b,shift),f"Every letter shifts forward by the same number of places. If {a} becomes {code(a,shift)}, what does {b} become?",
                 result,[code(b,shift+i) for i in (1,2,3)],f"Each letter moves {shift} places forward, wrapping after Z. Apply that shift to {b} to get {result}.",
                 "Use the same alphabet shift for every letter.")
    person=rng.randrange(len(PEOPLE)); action=rng.randrange(len(ACTIONS)); time=rng.randrange(len(TIMES))
    base,third,ing,phrase=ACTIONS[action]; plural=person>=len(PEOPLE)//2
    answer=base if plural else third; wrong=[third if plural else base,ing,"to "+base]
    tail=phrase[len(base):]
    return q((person,action,time),f"In the simple present tense, which verb completes '{PEOPLE[person]} ___{tail} {TIMES[time]}'?",
             answer,wrong,f"'{PEOPLE[person]}' is {'plural' if plural else 'singular'}. Choose '{answer}' in the simple present tense. The other forms do not agree with the subject or tense.",
             "Check whether the subject is singular or plural.")

def candidates(topic,day,hour):
    if topic not in TOPIC_KEYS: return []
    rng=Random(f"exams-renew-v1:{topic}:{day.isoformat()}:{hour}")
    seen={}
    for _ in range(18):
        question=variant(topic,rng);seen[question.id]=question
    return list(seen.values())
