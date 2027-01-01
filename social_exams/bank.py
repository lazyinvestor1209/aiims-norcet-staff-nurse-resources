"""Original, source-bound SSC-style practice. Nothing is labelled an official PYQ."""
from dataclasses import dataclass, replace
from functools import lru_cache
from datetime import date as Date
from hashlib import sha256
import random
import re
import sys
from pathlib import Path as _ProgramPath
sys.path.insert(0,str(_ProgramPath(__file__).resolve().parents[1]))
import social_program as program
from math_steps import percentage, average, ratio, profit, work

@dataclass(frozen=True)
class Question:
    id: str
    subject: str
    stem: str
    options: tuple
    answer: str
    explanation: str
    tip: str
    difficulty: str = "Easy"
    topic: str = ""
    revision_of: str = ""
    calculation: tuple = ()
    hindi_stem: str = ""
    hindi_explanation: str = ""
    hindi_options: tuple = ()
    evidence: str = ""
    quality_pattern: str = ""

    @property
    def correct(self):
        return self.options["ABCD".index(self.answer)]

    @property
    def fingerprint(self):
        return sha256(re.sub(r"\W+", " ", self.stem.lower()).strip().encode()).hexdigest()

def make(id, subject, stem, correct, wrong, explanation, tip, difficulty="Easy", *, calculation=None):
    opts = [str(correct), *map(str, wrong)]
    if len(set(opts)) != 4 or not stem.endswith("?"):
        raise ValueError("Invalid reviewed original.")
    random.Random(id).shuffle(opts)
    if subject=="Quantitative aptitude":
        if calculation is None or calculation.answer!=str(correct) or len(calculation.steps)!=4:
            raise ValueError("A checked step-by-step arithmetic calculation is required.")
    elif calculation is not None:
        raise ValueError("Calculation supplied for a non-quantitative question.")
    return Question(id, subject, stem, tuple(opts), "ABCD"[opts.index(str(correct))],
                    explanation, tip, difficulty, calculation=calculation.steps if calculation else ())

# Stable, simple, independently answerable science and general-knowledge facts.
# No current-affairs claim, exam year or copied paper. Each tuple is one fact.
GK = [
 ("Which gas do plants absorb for photosynthesis?", "Carbon dioxide", ["Oxygen","Nitrogen","Helium"], "Plants take in carbon dioxide and use sunlight and water to make sugars. Oxygen is released in the process.", "Photosynthesis uses carbon dioxide."),
 ("Which organ pumps blood around the body?", "Heart", ["Liver","Lungs","Kidneys"], "The heart contracts to push blood through blood vessels. Blood carries oxygen and nutrients to tissues.", "The heart acts as a pump."),
 ("Which part of a plant mainly absorbs water from soil?", "Roots", ["Flowers","Fruits","Leaves"], "Roots absorb water and dissolved minerals from soil. Tiny root hairs increase the area through which water can enter.", "Roots absorb water and minerals."),
 ("What is the SI unit of electric current?", "Ampere", ["Volt","Watt","Ohm"], "An ampere measures the rate at which electric charge flows. A volt measures potential difference, a watt power and an ohm resistance.", "Current is measured in amperes."),
 ("What is the SI unit of force?", "Newton", ["Joule","Pascal","Watt"], "A newton measures force. One newton accelerates a mass of one kilogram by one metre per second squared.", "Force is measured in newtons."),
 ("Which planet is closest to the Sun?", "Mercury", ["Earth","Mars","Saturn"], "Mercury has the smallest orbital distance from the Sun among the planets. Earth orbits farther away.", "Mercury is the innermost planet."),
 ("Which planet is largest in the Solar System?", "Jupiter", ["Earth","Neptune","Venus"], "Jupiter is the largest planet by both mass and diameter. It is a gas giant made largely of hydrogen and helium.", "Largest planet: Jupiter."),
 ("Which natural satellite orbits Earth?", "Moon", ["Mars","Sun","Venus"], "The Moon travels around Earth. The Sun is a star, while Mars and Venus are planets.", "The Moon is Earth's natural satellite."),
 ("Which ocean is the largest by area?", "Pacific Ocean", ["Atlantic Ocean","Indian Ocean","Arctic Ocean"], "The Pacific covers more area than any other ocean. It stretches between Asia and Australia on one side and the Americas on the other.", "Pacific is the largest ocean."),
 ("Which instrument measures temperature?", "Thermometer", ["Barometer","Compass","Ammeter"], "A thermometer measures how hot or cold something is. A barometer measures air pressure, and an ammeter measures electric current.", "Thermometer measures temperature."),
 ("Which instrument measures atmospheric pressure?", "Barometer", ["Thermometer","Voltmeter","Stopwatch"], "A barometer measures the pressure exerted by the atmosphere. Changes in air pressure can help indicate changes in weather.", "Barometer measures air pressure."),
 ("What is the chemical formula of water?", "H2O", ["CO2","O2","NaCl"], "Each water molecule contains two hydrogen atoms and one oxygen atom. This is why its formula is H2O.", "Water has hydrogen and oxygen."),
 ("Which metal has the chemical symbol Fe?", "Iron", ["Copper","Silver","Gold"], "Fe is the chemical symbol for iron. Copper is Cu, silver is Ag and gold is Au.", "Fe means iron."),
 ("Which gas makes up most of Earth's atmosphere?", "Nitrogen", ["Oxygen","Carbon dioxide","Hydrogen"], "Nitrogen is the most abundant gas in the atmosphere. Oxygen is the next most abundant major gas.", "Air is mostly nitrogen."),
 ("Which process changes a liquid into a gas at its surface?", "Evaporation", ["Freezing","Condensation","Melting"], "During evaporation, molecules escape from the liquid surface and become gas. Condensation is the reverse change.", "Evaporation: liquid to gas."),
 ("Which process changes water vapour into liquid water?", "Condensation", ["Evaporation","Sublimation","Melting"], "When water vapour cools enough, it forms liquid droplets. This process is called condensation.", "Condensation: gas to liquid."),
 ("What is the basic structural unit of living organisms?", "Cell", ["Atom","Organ","Tissue"], "A cell is the basic unit of life. Tissues are groups of cells, and organs combine different tissues.", "Cells form tissues and organs."),
 ("Which blood cells mainly carry oxygen?", "Red blood cells", ["White blood cells","Platelets","Nerve cells"], "Red blood cells contain haemoglobin, a protein that binds oxygen. They carry oxygen from the lungs to body tissues.", "Haemoglobin carries oxygen."),
 ("Which part of a computer stores data temporarily while programs run?", "RAM", ["Keyboard","Printer","Monitor"], "RAM holds information that active programs need quickly. Its contents usually disappear when power is turned off.", "RAM is working memory."),
 ("Which device converts digital documents into paper copies?", "Printer", ["Scanner","Mouse","Speaker"], "A printer produces a physical copy of digital material. A scanner performs the opposite task by capturing a digital image of paper.", "Printer gives paper output."),
 ("Which branch of science studies living organisms?", "Biology", ["Geology","Astronomy","Mechanics"], "Biology studies living things and how they function. Geology studies Earth materials, and astronomy studies objects in space.", "Biology is the study of life."),
 ("Which material is strongly attracted by an ordinary magnet?", "Iron", ["Wood","Glass","Paper"], "Iron is a ferromagnetic material, meaning its magnetic regions can align strongly with an external magnetic field.", "Iron is magnetic."),
 ("Which energy source is renewable?", "Sunlight", ["Coal","Petroleum","Natural gas"], "Sunlight is continually supplied by the Sun. Coal, petroleum and natural gas are finite fossil fuels formed over very long periods.", "Solar energy is renewable."),
 ("Which Indian city is the national capital?", "New Delhi", ["Mumbai","Chennai","Kolkata"], "New Delhi is the national capital of India. It is the seat of the Union government.", "National capital: New Delhi."),
 ("Which direction does a compass needle generally indicate?", "Magnetic north", ["East only","West only","The Sun"], "A compass needle aligns with Earth's magnetic field. Its north-seeking end generally points toward magnetic north.", "Compass follows Earth's magnetic field."),
 ("Which quantity is measured in joules?", "Energy", ["Electric current","Force","Temperature"], "A joule is the SI unit of energy and work. Current uses amperes, force uses newtons and temperature uses kelvin.", "Energy uses joules."),
 ("Which sound property mainly determines whether a note is high or low?", "Frequency", ["Mass","Distance","Colour"], "Frequency counts vibrations per second. A higher frequency usually produces a higher pitch.", "Pitch depends on frequency."),
 ("Which simple machine is a seesaw an example of?", "Lever", ["Pulley","Screw","Wedge"], "A seesaw rotates around a support called a fulcrum. A rigid bar turning around a fulcrum is a lever.", "A lever turns around a fulcrum."),
 ("What is the solid form of water called?", "Ice", ["Steam","Mist","Vapour"], "When liquid water freezes, its molecules arrange into a solid structure called ice.", "Freezing changes liquid into solid."),
 ("Which animal is a mammal?", "Dolphin", ["Shark","Octopus","Goldfish"], "Dolphins breathe air with lungs and feed their young milk. These characteristics identify them as mammals, even though they live in water.", "Mammals feed young with milk."),
 ("Which layer of Earth lies directly below the crust?", "Mantle", ["Inner core","Outer core","Atmosphere"], "The mantle is the thick rocky layer beneath Earth's crust. The core lies deeper inside the planet.", "Crust, mantle, core."),
 ("Which device measures elapsed time?", "Stopwatch", ["Compass","Barometer","Balance"], "A stopwatch starts and stops on command to measure an interval of time. A balance measures mass.", "A stopwatch measures time intervals."),
 ("Which gas is needed by most animals for aerobic respiration?", "Oxygen", ["Helium","Nitrogen","Argon"], "Cells use oxygen during aerobic respiration to release usable energy from food. Breathing helps supply that oxygen.", "Aerobic means using oxygen."),
 ("Which part of the eye controls how much light enters through the pupil?", "Iris", ["Retina","Cornea","Optic nerve"], "The iris changes the pupil's size. A smaller pupil lets in less light, while a larger pupil lets in more.", "Iris controls pupil size."),
 ("Which part of the plant usually makes seeds?", "Flower", ["Root hair","Stem bark","Leaf vein"], "In flowering plants, reproduction takes place in flowers. After fertilisation, ovules develop into seeds.", "Flowers are reproductive structures."),
 ("Which organ is mainly responsible for breathing air in humans?", "Lungs", ["Stomach","Pancreas","Spleen"], "The lungs contain small air sacs where oxygen passes into the blood and carbon dioxide leaves it.", "Lungs exchange gases."),
]

EN = [
 ("Which word is closest in meaning to 'rapid'?", "Fast", ["Slow","Quiet","Weak"], "Rapid means happening or moving quickly. Fast has the same meaning in this context.", "Synonyms have similar meanings."),
 ("Which word is the opposite of 'ancient'?", "Modern", ["Old","Historic","Early"], "Ancient refers to a very distant past. Modern refers to recent or present times, so it is the opposite.", "Antonyms have opposite meanings."),
 ("Which spelling of the word meaning needed is correct?", "Necessary", ["Neccessary","Necesary","Neccesary"], "Necessary has one c and two s letters. The other spellings add or remove a letter.", "One c, two s: necessary."),
 ("Which word is an adjective?", "Beautiful", ["Quickly","Run","Joy"], "Beautiful describes a noun, as in a beautiful garden. Quickly describes an action, and joy names a feeling.", "Adjectives describe nouns."),
 ("Which word is an adverb?", "Carefully", ["Care","Careful","Carer"], "Carefully tells us how an action is done. For example, she reads carefully.", "Adverbs often describe actions."),
 ("Which plural form of 'child' is correct?", "Children", ["Childs","Childes","Childrens"], "Child has an irregular plural: children. It does not take a regular s ending.", "Child → children."),
 ("Which past-tense form of 'go' is correct?", "Went", ["Goed","Goes","Going"], "Go is an irregular verb. Its simple past form is went, as in I went to school yesterday.", "Go → went."),
 ("Which article completes 'She bought ___ umbrella'?", "An", ["A","The a","No article"], "Use an before a vowel sound. Umbrella begins with a vowel sound, so an umbrella is correct.", "A or an depends on sound."),
 ("Which article completes 'He studies at ___ university'?", "A", ["An","Some","Any"], "University begins with a consonant-like y sound. We say a university, even though the written word begins with u.", "Listen to the first sound."),
 ("Which word is the opposite of 'expand'?", "Contract", ["Grow","Extend","Enlarge"], "Expand means to become larger. Contract means to become smaller, so the two are opposites.", "Expand grows; contract shrinks."),
 ("Which word is closest in meaning to 'generous'?", "Giving", ["Greedy","Careless","Silent"], "A generous person is willing to give or share. Giving is the closest meaning among the options.", "Generous means willing to give."),
 ("Which word is closest in meaning to 'assist'?", "Help", ["Hinder","Ignore","Hide"], "To assist someone means to help that person. To hinder is to make their task more difficult.", "Assist means help."),
 ("Which spelling of the word meaning apart is correct?", "Separate", ["Seperate","Separete","Separatte"], "Separate contains the sequence para in its middle. It is spelled s-e-p-a-r-a-t-e.", "Separate has 'par' in the middle."),
 ("Which pronoun completes 'Rita and I went home. ___ were tired'?", "We", ["He","She","It"], "We refers to the speaker and another person. Rita and I therefore become we in the next sentence.", "I + another person = we."),
 ("Which preposition completes 'The keys are ___ the table' in the usual surface meaning?", "On", ["At","By","From"], "On describes position on the surface of something. We say the keys are on the table.", "On is used for surfaces."),
 ("Which conjunction expresses a contrast?", "But", ["And","Because","So"], "But connects contrasting ideas, such as it was cold but sunny. And usually adds information.", "But shows contrast."),
 ("Which suffix turns 'kind' into a noun meaning the quality of being kind?", "-ness", ["-ly","-est","-er"], "Kindness is the noun for the quality of being kind. Adding -ness to some adjectives forms a noun.", "Kind + ness = kindness."),
 ("Which prefix makes 'possible' mean its opposite?", "Im-", ["Re-","Pre-","Post-"], "Impossible means not possible. The negative prefix im- is used before the p in possible.", "Im + possible = impossible."),
 ("Which word correctly completes 'She has ___ her homework'?", "Done", ["Do","Did","Doing"], "Has must be followed by a past participle in the present perfect tense. The past participle of do is done.", "Has + past participle."),
 ("Which word is the comparative form of 'good'?", "Better", ["Gooder","Best","Goodest"], "Good has irregular comparison forms: good, better and best. Better compares two things.", "Good → better → best."),
 ("Which word means 'a person who writes books'?", "Author", ["Reader","Actor","Pilot"], "An author is a person who writes a book or another written work. A reader reads it.", "An author writes."),
 ("Which word is the opposite of 'visible'?", "Invisible", ["Bright","Clear","Obvious"], "Visible means able to be seen. Invisible means unable to be seen.", "In- can mean not."),
 ("Which word is closest in meaning to 'brief'?", "Short", ["Long","Heavy","Late"], "Brief describes something that lasts a short time or uses few words. Short is the closest meaning.", "Brief means short."),
 ("Which word is the correct plural of 'tooth'?", "Teeth", ["Tooths","Toothes","Teeths"], "Tooth is an irregular noun. Its plural changes the vowel and becomes teeth.", "Tooth → teeth."),
 ("Which word means the opposite of 'arrival'?", "Departure", ["Entrance","Visit","Return"], "Arrival means reaching a place. Departure means leaving a place.", "Arrival and departure are opposites."),
 ("Which spelling of the word meaning to get something is correct?", "Receive", ["Recieve","Receve","Recive"], "Receive is spelled r-e-c-e-i-v-e. The e comes before the i after c in this word.", "Receive: e before i."),
 ("Which word correctly completes 'This is ___ book' when it belongs to me?", "My", ["Me","Mine","I"], "My is a possessive determiner that comes before a noun. Mine stands alone, as in the book is mine.", "My + noun."),
 ("Which sentence uses the apostrophe for possession correctly?", "The girl's bag", ["The girls bag","The girl bag's","The girls' bag's"], "The girl's bag means the bag belongs to one girl. The apostrophe before s marks singular possession.", "One owner: apostrophe + s."),
 ("Which punctuation mark ends a direct question?", "Question mark", ["Comma","Colon","Hyphen"], "A direct question asks for information and normally ends with a question mark.", "Direct question → question mark."),
 ("Which word means 'not often'?", "Rarely", ["Always","Usually","Frequently"], "Rarely means something happens infrequently. Always and frequently refer to much more often.", "Rarely means infrequently."),
]

def additions():
    from editorial import POLITY,HISTORY,GEOGRAPHY,VOCAB,ONEWORD,GRAMMAR,BLOOD
    rows=[]
    for prefix,topic,items in (("polity","Indian polity",POLITY),("history","Indian history",HISTORY),("geography","Indian geography",GEOGRAPHY)):
        rows.extend(make(f"gk-{prefix}-{i}","General awareness",*r) for i,r in enumerate(items,1))
    for i,(word,correct,*wrong) in enumerate(VOCAB,1):
        rows.append(make(f"en-vocab-{i}","English",f"Which word is closest in meaning to '{word}'?",correct,wrong,
            f"'{word.capitalize()}' means {correct.lower()} in this context. The other choices describe different or opposite ideas.",
            f"Remember: {word} = {correct.lower()}."))
    for i,(phrase,correct,wrong,exp) in enumerate(ONEWORD,1):
        rows.append(make(f"en-oneword-{i}","English",f"Which word best describes {phrase}?",correct,wrong,exp,
            "Match the complete definition to the word."))
    for i,(stem,correct,wrong,exp) in enumerate(GRAMMAR,1):
        rows.append(make(f"en-grammar-{i}","English",stem.replace("Choose the correct form: ", "Which option completes ")+"?",correct,wrong,exp,
            "Read the full sentence and check subject, tense and usage."))
    for i,(stem,correct,wrong,exp) in enumerate(BLOOD,1):
        rows.append(make(f"reason-blood-{i}","Reasoning",stem,correct,wrong,exp,
            "Trace one family relationship at a time."))
    for i in range(1,101):
        # Independently generated arithmetic variants with exact formula-derived keys.
        a,b=2+i%5,3+i%7
        scale=i+4
        total=(a+b)*scale; first=a*scale
        rows.append(make(f"math-ratio-{i}","Quantitative aptitude",f"A total of {total} is divided in the ratio {a}:{b}. What is the first share?",first,
            [first+2,first+4,first+6],f"Add the ratio parts: {a} + {b} = {a+b}. Each part is {total} divided by {a+b}, which is {scale}. Multiply by {a} to get {first}.",
            "Individual share = total × share parts ÷ all parts.",calculation=ratio(total,a,b)))
        cost=100+20*i
        pct=(5,10,15,20,25)[i%5]
        sale=cost+cost*pct//100
        rows.append(make(f"math-profit-{i}","Quantitative aptitude",f"An item costs ₹{cost} and sells for ₹{sale}. What is the profit percentage?",f"{pct}%",
            [f"{pct+j}%" for j in (5,10,15)],f"Profit = {sale} − {cost} = {sale-cost}. Divide profit by cost price and multiply by 100. This gives {pct}%.",
            "Profit percentage is calculated on the cost price.",calculation=profit(cost,sale)))
        # Keep the total working days positive and exact.
        days=2*(i+2)
        rows.append(make(f"math-work-{i}","Quantitative aptitude",f"Two workers each take {days} days to finish a job alone. How many days do they take together?",days//2,
            [days//2+j for j in (1,2,3)],f"Both work at the same speed. Together they complete twice as much work per day. Divide {days} by 2 to get {days//2} days.",
            "Two equal workers halve the time.",calculation=work(2,days)))
        n=i+2; mult=2+i%6; other=n+3
        rows.append(make(f"reason-analogy-{i}","Reasoning",f"If {n} is related to {n*mult} by multiplication, then {other} is related to which number using the same rule?",other*mult,
            [other*mult+j for j in (2,4,6)],f"Divide {n*mult} by {n} to find the multiplier {mult}. Apply the same rule: {other} × {mult} = {other*mult}.",
            "Find the rule in the first pair and apply it to the second."))
    words=("CAT","DOG","HAT","PEN","SUN","MAP","KEY","BOX","CUP","FAN","BUS","JAR","BAG","INK","RAT","LOG","NET","PIN","TAP","VAN")
    for i in range(1,81):
        base=words[(i-1)%len(words)]; target=words[(i+6)%len(words)]; shift=1+(i-1)//len(words)
        code=lambda w,k: "".join(chr(65+(ord(ch)-65+k)%26) for ch in w)
        result=code(target,shift)
        rows.append(make(f"reason-code-{i}","Reasoning",f"If {base} is coded as {code(base,shift)} by shifting every letter the same distance, how is {target} coded?",result,
            [code(target,shift+j) for j in (1,2,3)],f"Every letter moves {shift} places forward in the alphabet, wrapping after Z. Shift each letter of {target} the same way to get {result}.",
            "Use the same letter shift for every position."))
    return rows

@lru_cache(maxsize=1)
def bank():
    rows = [make(f"gk-{i:03}", "General awareness", *r) for i,r in enumerate(GK,1)]
    rows += [make(f"en-{i:03}", "English", *r) for i,r in enumerate(EN,1)]
    for i in range(1,121):
        n = 20 + i*10
        pct = (10,20,40,60,80)[i%5]
        ans = n*pct//100
        rows.append(make(f"math-percent-{i}", "Quantitative aptitude", f"What is {pct}% of {n}?", ans,
            [ans+5,ans+10,ans+15], f"Percent means out of 100. Multiply {n} by {pct}, then divide by 100. That gives {ans}.",
            "Percentage of a value = value × percentage ÷ 100.",calculation=percentage(n,pct)))
        a,b = i+12, 2*i+20
        rows.append(make(f"math-average-{i}", "Quantitative aptitude", f"What is the average of {a} and {b}?", f"{(a+b)/2:g}",
            [f"{(a+b)/2+j:g}" for j in (3,6,9)], f"Add the two numbers: {a} + {b} = {a+b}. Divide the total by 2 to get {(a+b)/2:g}.",
            "Average = total ÷ number of values.", "Medium" if i%4==0 else "Easy",calculation=average(a,b)))
        start,step = i+4, i%9+3
        seq=[start+j*step for j in range(4)]
        ans=start+4*step
        rows.append(make(f"reason-series-{i}", "Reasoning", "Which number comes next in the series "+", ".join(map(str,seq))+"?", ans,
            [ans+1,ans+2,ans+3], f"Each new term is {step} more than the previous term. Add {step} to {seq[-1]} to get {ans}.",
            "Look at the difference between each pair."))
    grammar=[("The teacher","explain","the lesson"),("The child","play","outside"),("My friend","read","a book"),("The driver","stop","at the signal"),("The shopkeeper","open","the store"),("The bird","sing","in the morning"),("The student","study","English"),("The gardener","water","the plants"),("The dog","bark","at strangers"),("The artist","paint","a picture"),("The cook","prepare","lunch"),("The farmer","work","in the field"),("The nurse","help","patients"),("The athlete","train","at the gym"),("The musician","perform","on stage"),("The manager","check","the reports")]
    for i,(subject,verb,tail) in enumerate(grammar,1):
        third = verb[:-1]+"ies" if verb.endswith("dy") else verb+"s"
        # Explicit tense rule avoids a plausible habitual past-tense alternative.
        rows.append(make(f"en-agreement-{i}","English",f"In the simple present tense, which verb completes '{subject} ___ {tail} every day'?",third,
            [verb,verb+"ing",verb+"ed"],f"'{subject}' is singular. In the simple present tense, use the singular verb form '{third}' to describe a regular action.",
            "A singular subject usually takes a verb ending in s."))
    from priority import classify
    rows=[classify(q) for q in rows+additions()]
    ids=[q.id for q in rows]; hashes=[q.fingerprint for q in rows]
    if len(set(ids))!=len(ids) or len(set(hashes))!=len(hashes):
        raise ValueError("Duplicate original source identity.")
    return tuple(rows)

# A full cycle covers all four official SSC CGL Tier-I sections, without
# pretending editorial topic weights are official exam frequencies.
SUBJECTS=("Quantitative aptitude","Reasoning","English","General awareness")
# Preserve every nominal slot and format before the coordinated owner cutover.
SCHEDULE_CUTOVER=Date(2026,12,31)
THREE_REELS_CUTOVER=Date(2027,1,1)
SLOTS={6:"carousel",10:"concept_reel",14:"carousel",18:"mcq_reel"}
NEW_SLOTS={6:"mcq_reel",10:"carousel",14:"carousel",18:"mcq_reel",20:"mcq_reel",22:"concept_reel"}
THREE_REEL_SLOTS={6:"mcq_reel",10:"carousel",16:"mcq_reel",20:"concept_reel"}
CRONS={"30 0 * * *":6,"30 4 * * *":10,"30 8 * * *":14,"30 10 * * *":16,"30 12 * * *":18,"30 14 * * *":20,"30 16 * * *":22,"30 13 * * *":19}

def slots_for(day):
    if program.active(day):return program.EXAMS_SLOTS
    if day>=THREE_REELS_CUTOVER:return THREE_REEL_SLOTS
    return NEW_SLOTS if day>=SCHEDULE_CUTOVER else SLOTS

def subject_for(hour,day):
    if hour not in slots_for(day): raise ValueError("Unknown Exams slot.")
    # Preserve the historical four-slot subject resolution exactly.
    cycle,offset=divmod(day.toordinal(),len(SUBJECTS))
    order=list(SUBJECTS)
    random.Random(f"exams-subject-v5:{cycle}").shuffle(order)
    if day<SCHEDULE_CUTOVER:return order[(offset+list(SLOTS).index(hour))%len(SUBJECTS)]
    if program.active(day):return order[(offset+list(program.EXAMS_SLOTS).index(hour))%len(SUBJECTS)]
    if day>=THREE_REELS_CUTOVER:return order[(offset+list(THREE_REEL_SLOTS).index(hour))%len(SUBJECTS)]
    challenge=("Quantitative aptitude","Reasoning")[day.toordinal()%2]
    if hour==20:return challenge
    if hour==22:
        # A second subject repeats only once, and not the fixed 20:00 challenge.
        return next(order[(offset+i)%len(order)] for i in range(len(order)) if order[(offset+i)%len(order)]!=challenge)
    # 06/10/14/18 cover all four subjects every day, rotating each slot.
    return order[(offset+(6,10,14,18).index(hour))%len(SUBJECTS)]

def format_for(hour,day):
    kind=slots_for(day)[hour]
    if day<SCHEDULE_CUTOVER or kind!="carousel":return kind
    if hour==14:return "mcq_carousel"
    # Formula-only teaching appears on alternating quantitative cycles,
    # not on every concept carousel, and never in the MCQ slot.
    return "formula_carousel" if subject_for(hour,day)=="Quantitative aptitude" and (day.toordinal()//4)%2==0 else "concept_carousel"

REVISION_COOLDOWN=14

def original_id(qid):
    if qid.startswith("revision--"):
        parts=qid.split("--")
        if len(parts)==3: return parts[1]
    return qid

def history_dates(slots):
    seen={}
    for slot,entry in slots.items():
        when=Date.fromisoformat(slot[:10])
        for qid in entry.get("questions",[]):
            anchor=original_id(qid)
            seen[anchor]=max(when,seen.get(anchor,when))
    return seen

@lru_cache(maxsize=1)
def indexed_bank():
    from priority import eligible
    return {q.id:q for q in bank() if eligible(q) and q.difficulty=="Easy"}

@lru_cache(maxsize=1)
def reel_bank():
    from priority import eligible
    return {q.id:q for q in bank() if eligible(q) and q.difficulty in ("Easy","Medium")}

@lru_cache(maxsize=1)
def quality_bank():
    from quality import accepted
    from quality_rows import reviewed_rows
    from priority import SYLLABUS,CONSTITUTION,HISTORY,GEOGRAPHY
    source={"Indian polity":CONSTITUTION,"Indian history":HISTORY,"Indian geography":GEOGRAPHY}
    rows=[replace(q,evidence=source.get(q.topic,SYLLABUS)) for q in reel_bank().values() if accepted(q)]
    rows.extend(reviewed_rows())
    if len({q.id for q in rows})!=len(rows) or len({q.fingerprint for q in rows})!=len(rows):
        raise ValueError("Duplicate reviewed quality anchor.")
    return {q.id:q for q in rows if accepted(q)}

def _quiz_words(text):
    return re.sub(r"\W+"," ",text.casefold()).strip()

@lru_cache(maxsize=4096)
def _quiz_revealed(q):
    return " "+_quiz_words(" ".join((q.topic,q.stem,*q.options,q.explanation,q.tip,*q.calculation)))+" "

def quiz_pair_distinct(first,second):
    if (first.id==second.id or first.fingerprint==second.fingerprint
            or first.topic==second.topic or first.subject!=second.subject):
        return False
    # Even an answer printed in Q1's options or worked calculation can
    # compromise the unanswered challenge. Recheck after Gemini rewording.
    answer=_quiz_words(second.correct)
    from carousel_lessons import bonus_safe
    return bool(answer) and (" "+answer+" ") not in _quiz_revealed(first) and bonus_safe(first,second)

def topics_used_on(day,history,*,include_reviewed=False):
    from renewable import KEY_TOPICS
    base={**reel_bank(),**quality_bank()} if include_reviewed else reel_bank()
    seen=set()
    for qid,when in history.items():
        if when!=day:continue
        anchor=original_id(qid)
        topic=base[anchor].topic if anchor in base else KEY_TOPICS.get(anchor.split("-")[1]) if anchor.startswith("renew-") else None
        if topic:seen.add(topic)
    return seen

def choose_quiz_pair(day,used,prior_stems=(),history=None,*,hour=18,manual_key=None,force_quality=False):
    """Fresh-first distinct topic pair. Scheduled only: labelled cooldown revision.
    Manual quiz never revisits an anchor. No changes to the original source IDs.
    """
    from collections import Counter
    from priority import TOPICS
    from renewable import candidates, variant, KEY_TOPICS
    from quality import KEYS, accepted, variant as quality_variant
    upgraded=bool(force_quality or manual_key)
    base=quality_bank() if upgraded else reel_bank()
    rng=random.Random("exams-quiz-pair-v1:"+str(manual_key or f"{day.isoformat()}-{hour}"))
    used=set(used);prior=set(prior_stems);history=history or {}
    subject=None if manual_key else subject_for(hour,day)
    today_topics=topics_used_on(day,history,include_reviewed=upgraded) if not manual_key and day>=SCHEDULE_CUTOVER else set()
    consumed=Counter()
    for qid in used:
        original=original_id(qid)
        if original in base:consumed[base[original].topic]+=1
        elif original.startswith("renew-"):
            topic=KEY_TOPICS.get(original.split("-")[1])
            if topic:consumed[topic]+=1
    # Prefer Easy; occasionally permit a reviewed Medium Q1 when available.
    medium_first=rng.randrange(5)==0
    groups={}
    for topic,(section,weight,_) in TOPICS.items():
        if subject is not None and section!=subject:continue
        fresh=[q for q in base.values() if q.topic==topic and q.id not in used and q.fingerprint not in prior]
        if not any(q.difficulty=="Easy" for q in fresh):
            if upgraded:
                generated=[quality_variant(topic,rng) for _ in range(24)] if topic in KEYS else []
                generated=[q for q in generated if accepted(q)]
            elif manual_key:
                from renewable import TOPIC_KEYS
                generated=[variant(topic,rng) for _ in range(18)] if topic in TOPIC_KEYS else []
            else:
                generated=candidates(topic,day,hour)
            fresh.extend(q for q in generated if q.id not in used and q.fingerprint not in prior)
        rng.shuffle(fresh)
        # Limit pair combinations without biasing a particular answer position.
        pool=[];seen_id=set();seen_stem=set()
        for difficulty in ("Easy","Medium"):
            selected=[q for q in fresh if q.difficulty==difficulty]
            for q in selected:
                if q.id not in seen_id and q.fingerprint not in seen_stem:
                    pool.append(q);seen_id.add(q.id);seen_stem.add(q.fingerprint)
                    if sum(x.difficulty==difficulty for x in pool)>=(8 if upgraded else 4):break
        if not manual_key and (not pool or day>=SCHEDULE_CUTOVER):
            old=[q for q in base.values() if q.topic==topic and q.id in history
                 and (day-history[q.id]).days>=REVISION_COOLDOWN
                 and "revision--"+q.id+"--"+day.isoformat() not in used]
            old.sort(key=lambda q:(history[q.id],q.id))
            # Add cooldown candidates only as fallback on the denser schedule.
            # The pair score always prefers fresh questions; this prevents a
            # lone fresh but cross-clue-conflicting candidate exhausting a topic.
            pool.extend(replace(q,id="revision--"+q.id+"--"+day.isoformat(),revision_of=q.id) for q in old[:10 if upgraded else 4])
        if pool:groups[topic]=pool
    # A future narrated quiz must also avoid giving away the challenge in
    # its reviewed Hindi explanation. Historical silent slot replay is unchanged.
    voice_epoch=bool(force_quality or manual_key or day>=THREE_REELS_CUTOVER)
    if voice_epoch:from voice_hindi import reviewed_voice_pair
    # Two different topics teach different objectives and prevent the reveal
    # from directly supplying Q2's answer. Both are from one actual exam subject.
    pairs=[]
    for topic,items in groups.items():
        for other,others in groups.items():
            if other==topic or TOPICS[topic][0]!=TOPICS[other][0]:continue
            for a in items:
                for b in others:
                    if not quiz_pair_distinct(a,b):continue
                    if voice_epoch and not reviewed_voice_pair(a,b):continue
                    score=(int(bool(a.revision_of))+int(bool(b.revision_of)),int(topic in today_topics)+int(other in today_topics),int(b.difficulty!="Easy"),
                           int((a.difficulty=="Medium")!=medium_first),
                           consumed[topic]/TOPICS[topic][1]+consumed[other]/TOPICS[other][1])
                    pairs.append((score,a,b))
    if not pairs:raise RuntimeError("No distinct fresh or explicitly cooldown-eligible reviewed quiz pair.")
    least=min(x[0] for x in pairs)
    _,a,b=rng.choice([x for x in pairs if x[0]==least])
    return [a,b]

def choose(hour,day,used,prior_stems=(),history=None,*,force_quality=False):
    kind=slots_for(day)[hour]
    fmt=format_for(hour,day)
    if kind=="mcq_reel":return choose_quiz_pair(day,used,prior_stems,history,hour=hour,force_quality=force_quality)
    from collections import Counter
    from priority import TOPICS
    from renewable import candidates, KEY_TOPICS
    from carousel_lessons import safe_carousel_group
    from quality import KEYS, accepted, variant as quality_variant
    upgraded=bool(force_quality)
    base={k:q for k,q in quality_bank().items() if q.difficulty=="Easy"} if upgraded else indexed_bank()
    rng=random.Random(f"exams-v4-{day.isoformat()}-{hour}")
    used=set(used); prior=set(prior_stems); history=history or {}
    subject=subject_for(hour,day)
    count=2 if fmt=="concept_carousel" else {"carousel":3,"concept_reel":1,"mcq_reel":2}[kind]
    consumed=Counter()
    for qid in used:
        original=original_id(qid)
        if original in base: consumed[base[original].topic]+=1
        elif original.startswith("renew-"):
            topic=KEY_TOPICS.get(original.split("-")[1])
            if topic: consumed[topic]+=1
    groups={}
    # Keep original six-slide formula behavior for historical nominal slots.
    # Only ordinary MCQ carousel examples need an unrevealed third answer.
    def group(pool):
        if len(pool)<count:return None
        if upgraded:
            # Prefer distinct assessed rules, not only different numeric values.
            first=[];later=[];patterns=set()
            for q in pool:
                pattern=q.quality_pattern or q.id
                (later if pattern in patterns else first).append(q)
                patterns.add(pattern)
            pool=first+later
        if fmt not in ('carousel','mcq_carousel'):return pool[:count]
        historical_formula=lambda q: bool(q.calculation and int(sha256(q.id.encode()).hexdigest()[:8],16)%3==0)
        if fmt=='carousel' and historical_formula(pool[0]):return pool[:count]
        return safe_carousel_group(pool,(lambda q:not historical_formula(q)) if fmt=='carousel' else (lambda q:True))
    for topic,(section,weight,_) in TOPICS.items():
        if section!=subject: continue
        unused=[q for q in base.values() if q.topic==topic and q.id not in used and q.fingerprint not in prior]
        rng.shuffle(unused)
        # Formula/grammar examples replenish from checked rules, not a finite
        # list. Reserve their actual parameter identity and stem as usual.
        selected=group(unused)
        if selected is None:
            generated=([quality_variant(topic,rng) for _ in range(48)] if topic in KEYS else []) if upgraded else candidates(topic,day,hour)
            fresh=[q for q in generated if (not upgraded or accepted(q) and q.difficulty=="Easy") and q.id not in used and q.fingerprint not in prior and all(q.id!=x.id and q.fingerprint!=x.fingerprint for x in unused)]
            unused+=list({q.fingerprint:q for q in fresh}.values()) if upgraded else fresh
            selected=group(unused)
        if selected is not None:
            groups[topic]=selected;continue
        # Verified fact/definition recall deliberately revisits anchors only
        # after cooldown. A revision is never represented as a fresh fact.
        old=[q for q in base.values() if q.topic==topic and q.id in history
             and (day-history[q.id]).days>=REVISION_COOLDOWN
             and "revision--"+q.id+"--"+day.isoformat() not in used]
        old.sort(key=lambda q:(history[q.id],q.id))
        if len(unused)+len(old)>=count:
            revised=[replace(q,id="revision--"+q.id+"--"+day.isoformat(),revision_of=q.id) for q in old]
            selected=group(unused+revised)
            if selected is not None:groups[topic]=selected
    if not groups: raise RuntimeError("No new or cooldown-eligible reviewed topic questions.")
    # Randomize equally underserved important topics with their vetted
    # editorial weights. A slot/date remains deterministic across retries.
    today_topics=topics_used_on(day,history,include_reviewed=upgraded) if day>=SCHEDULE_CUTOVER else set()
    candidates_without_repeats=[t for t in groups if t not in today_topics]
    eligible_topics=candidates_without_repeats or list(groups)
    least=min(consumed[t]/TOPICS[t][1] for t in eligible_topics)
    candidates=[t for t in eligible_topics if consumed[t]/TOPICS[t][1]==least]
    topic=rng.choices(candidates,weights=[TOPICS[t][1] for t in candidates],k=1)[0]
    return groups[topic]
