"""Exact-source, voice-only Hindi explanations for SSC.
No provider translation, screen language changes, or addition to published items.
Reviewed static translations are tied to the English stem, answer and rationale.
Generated families use the existing checked mathematical/reasoning parameters.
"""
from functools import lru_cache
from fractions import Fraction
from math import lcm
import re
import unicodedata
from math_steps import _fmt
from voice_hindi_static import STATIC_HI

def _require(condition):
    if not condition:raise ValueError("SSC Hindi narration source mismatch.")

def _numbers(q):
    return list(map(int,re.findall(r"\d+",q.stem)))

def _expected(q,value):
    _require(Fraction(q.correct.rstrip("%"))==Fraction(value))

def _number_script(q):
    nums=_numbers(q);p=q.quality_pattern
    _require(bool(q.calculation) and len(q.calculation)==4)
    if p=="percent-change":
        old,new=nums;delta=new-old;rate=Fraction(delta*100,old);_expected(q,rate)
        return f"पहले बढ़ी हुई फीस निकालें। {new} में से {old} रुपये घटाने पर {delta} रुपये मिले। प्रतिशत बढ़त पुरानी फीस पर निकलेगी। {delta} को 100 से गुणा करके {old} से भाग दें। जवाब {_fmt(rate)} प्रतिशत है।"
    if p=="reverse-discount":
        rate,paid=nums;base=Fraction(paid*100,100-rate);_expected(q,base)
        return f"{rate} प्रतिशत छूट का मतलब ग्राहक ने {100-rate} प्रतिशत कीमत चुकाई। यह रकम {paid} रुपये है। पूरी कीमत निकालने के लिए {paid} को 100 से गुणा करके {100-rate} से भाग दें। अंकित कीमत {_fmt(base)} रुपये है।"
    if p=="successive-percent":
        before,rise,drop=nums;raised=Fraction(before*(100+rise),100);ans=raised*(100-drop)/100;_expected(q,ans)
        return f"दोनों प्रतिशत अलग रकम पर लगेंगे। पहले {before} को {100+rise} से गुणा करके 100 से भाग दें। बढ़ी हुई कीमत {_fmt(raised)} रुपये हुई। फिर इसी नई कीमत पर {drop} प्रतिशत की छूट लगाएँ। {_fmt(raised)} को {100-drop} से गुणा करके 100 से भाग दें। अंतिम कीमत {_fmt(ans)} रुपये है।"
    if p=="added-score":
        n,old,new=nums;before=n*old;after=(n+1)*new;ans=after-before;_expected(q,ans)
        return f"औसत से कुल निकालें। पहले {n} अंकों का कुल {n} गुणा {old} यानी {before} था। नया कुल {n+1} गुणा {new} यानी {after} है। नया अंक दोनों कुल का अंतर है। {after} में से {before} घटाने पर {ans} मिलता है।"
    if p=="average-correction":
        n,old,wrong,right=nums;delta=right-wrong;per=Fraction(delta,n);ans=old+per;_expected(q,ans)
        return f"गलत और सही अंक का अंतर {right} में से {wrong} घटाकर {delta} है। कुल अंकों में इतनी बढ़त होगी। सभी {n} अंकों पर यह सुधार बाँटें। {delta} को {n} से भाग देने पर {_fmt(per)} मिला। इसे पुराने औसत {old} में जोड़ें। सही औसत {_fmt(ans)} है।"
    if p=="weighted-average":
        a,first,b,second=nums;x=a*first;y=b*second;total=x+y;ans=Fraction(total,a+b);_expected(q,ans)
        return f"दोनों समूह बराबर नहीं हैं, इसलिए सिर्फ {first} और {second} का औसत नहीं लेंगे। पहले समूह के कुल अंक {a} गुणा {first} यानी {x} हैं। दूसरे के {b} गुणा {second} यानी {y}। कुल {total} अंक को {a+b} छात्रों से भाग दें। औसत {_fmt(ans)} है।"
    if p=="ratio-difference":
        a,b,diff=nums;unit=Fraction(diff,b-a);ans=unit*(a+b);_expected(q,ans)
        return f"दोनों हिस्सों का अनुपात {a} और {b} है। उनका अंतर {b-a} हिस्से है, जिसकी कीमत {diff} रुपये है। एक हिस्सा {_fmt(unit)} रुपये हुआ। कुल {a+b} हिस्सों के लिए {_fmt(unit)} को {a+b} से गुणा करें। जवाब {_fmt(ans)} रुपये है।"
    if p=="known-ratio-share":
        a,b,first=nums;unit=Fraction(first,a);ans=unit*b;_expected(q,ans)
        return f"पहली रकम {a} हिस्सों के बराबर है। {first} रुपये को {a} से भाग दें, तो एक हिस्सा {_fmt(unit)} रुपये का है। दूसरी रकम में {b} हिस्से हैं। {_fmt(unit)} को {b} से गुणा करें। जवाब {_fmt(ans)} रुपये है।"
    if p=="reverse-profit":
        sale,rate=nums;cost=Fraction(sale*100,100+rate);_expected(q,cost)
        return f"बेचने की कीमत में खरीद की कीमत और {rate} प्रतिशत लाभ शामिल है। इसलिए {sale} रुपये असली लागत के {100+rate} प्रतिशत हैं। लागत के लिए {sale} को 100 से गुणा करके {100+rate} से भाग दें। खरीद की कीमत {_fmt(cost)} रुपये है।"
    if p=="markup-discount":
        cost,markup,discount=nums;marked=Fraction(cost*(100+markup),100);sale=marked*(100-discount)/100;gain=sale-cost;rate=gain*100/cost;_expected(q,rate)
        return f"पहले अंकित कीमत निकालें। {cost} को {100+markup} से गुणा करके 100 से भाग दें, तो {_fmt(marked)} रुपये। छूट इसी रकम पर लगेगी। {_fmt(marked)} को {100-discount} से गुणा करके 100 से भाग दें, तो बिक्री कीमत {_fmt(sale)} रुपये। इसमें से लागत {cost} घटाने पर {_fmt(gain)} रुपये लाभ। लाभ को 100 से गुणा करके लागत से भाग दें। लाभ {_fmt(rate)} प्रतिशत है।"
    if p=="remaining-worker":
        both,a=nums;rate=Fraction(1,both)-Fraction(1,a);ans=1/rate;_expected(q,ans)
        return f"साथ में दोनों एक घंटे में पूरे काम का 1/{both} हिस्सा करते हैं। A अकेले 1/{a} हिस्सा करता है। साथ वाली दर में से A की दर घटाएँ। 1/{both} में से 1/{a} घटाने पर B की दर {_fmt(rate)} है। उसका उल्टा लेने पर B अकेले {_fmt(ans)} घंटे लेगा।"
    if p=="unequal-rates":
        a,b=nums;total=lcm(a,b);ra=total//a;rb=total//b;ans=Fraction(total,ra+rb);_expected(q,ans)
        return f"कुल काम को {a} और {b} का LCM मान लें, यानी {total} इकाई। A रोज {ra} इकाई और B रोज {rb} इकाई काम करता है। साथ मिलकर रोज {ra+rb} इकाई। कुल {total} को {ra+rb} से भाग दें। दोनों मिलकर {_fmt(ans)} दिन लेंगे।"
    raise ValueError("Unsupported SSC Hindi calculation family.")

def _reason_script(q):
    p=q.quality_pattern
    if p=="changing-differences":
        n=_numbers(q);_require(len(n)==5);gaps=[b-a for a,b in zip(n,n[1:])];step=gaps[1]-gaps[0]
        _require(gaps==[gaps[0]+i*step for i in range(4)]);nxt=gaps[-1]+step;ans=n[-1]+nxt;_expected(q,ans)
        return f"पास-पास की संख्याओं का अंतर देखें। अंतर हैं {', '.join(map(str,gaps))}। हर बार अंतर {step} से बढ़ता है। इसलिए अगला अंतर {nxt} होगा। इसे {n[-1]} में जोड़ें, जवाब {ans} है।"
    if p=="alternating-series":
        n=_numbers(q);_require(len(n)==6);add=n[1]-n[0];factor=Fraction(n[2],n[1]);_require(factor.denominator==1)
        _require(all(n[i+1]==(n[i]+add if i%2==0 else n[i]*factor) for i in range(5)));ans=n[-1]*factor;_expected(q,ans)
        return f"दो तरीके बारी-बारी से लग रहे हैं। पहले {n[0]} में {add} जोड़कर {n[1]} मिलता है। फिर {_fmt(factor)} से गुणा करके {n[2]} मिलता है। आगे भी यही क्रम है। आखिर में {add} जोड़ा गया, इसलिए अब {n[-1]} को {_fmt(factor)} से गुणा करें। जवाब {_fmt(ans)} है।"
    if p in ("number-product","square-plus"):
        a,x,b,y,c=_numbers(q)
        if p=="number-product":
            delta=Fraction(x,a)-a;_require(delta.denominator==1 and b*(b+delta)==y)
            ans=c*(c+delta);_expected(q,ans)
            return f"पहली जोड़ी में {x} को {a} से भाग दें, गुणक {_fmt(a+delta)} है। दूसरी में {y} को {b} से भाग देने पर {_fmt(b+delta)} मिलता है। दोनों बार मूल संख्या में {_fmt(delta)} जोड़कर उसी से गुणा किया गया। इसलिए {c} गुणा {_fmt(c+delta)} बराबर {_fmt(ans)}।"
        delta=x-a*a;_require(b*b+delta==y);ans=c*c+delta;_expected(q,ans)
        return f"पहली जोड़ी में {a} का वर्ग {a*a} है, इसमें {delta} जोड़ने पर {x}। दूसरी जोड़ी में {b} का वर्ग {b*b}, उसमें {delta} जोड़ने पर {y}। यही तरीका {c} पर लगाएँ। इसका वर्ग {c*c} है। {delta} जोड़कर {ans} मिलेगा।"
    if p in ("reverse-shift","alternating-shift"):
        m=re.search(r"If ([A-Z]+) is coded as ([A-Z]+),.*how is ([A-Z]+) coded\?",q.stem)
        _require(bool(m));src,coded,other=m.groups()
        if p=="reverse-shift":
            reverse=src[::-1];amount=(ord(coded[0])-ord(reverse[0]))%26
            def transform(w):return "".join(chr(65+(ord(c)-65+amount)%26) for c in w[::-1])
            _require(transform(src)==coded and transform(other)==q.correct)
            return f"पहले अक्षर उलटें। {src} उलटकर {reverse} बना, फिर हर अक्षर {amount} स्थान आगे बढ़ाकर {coded} मिला। {other} उलटकर {other[::-1]} होगा। इसके अक्षरों को भी {amount} स्थान आगे बढ़ाएँ। जवाब {q.correct} है।"
        amount=(ord(coded[0])-ord(src[0]))%26
        def transform(w):return "".join(chr(65+(ord(c)-65+amount*(1 if i%2==0 else -1))%26) for i,c in enumerate(w))
        _require(transform(src)==coded and transform(other)==q.correct)
        return f"पहले, तीसरे अक्षर को {amount} जगह आगे और दूसरे अक्षर को {amount} जगह पीछे किया गया है। जरूरत हो तो वर्णमाला में A या Z के बाद दूसरी तरफ से शुरू करें। यही बदलाव {other} के हर अक्षर पर लगाएँ। जवाब {q.correct} है।"
    if p=="head-noun-agreement":
        m=re.fullmatch(r"Which form of (\w+) completes 'The (\w+) of (\w+) ___ (.+)'\?",q.stem);_require(bool(m))
        verb,noun,plural,tail=m.groups();part=verb+("d" if verb.endswith("e") else "ed")
        _require(q.correct=="was "+part)
        return f"यहाँ मुख्य subject {noun} है, {plural} नहीं। यह singular है। {tail} से पता चलता है कि काम बीते समय में पूरा हुआ। इसलिए singular past passive form {q.correct} सही है।"
    if p=="past-perfect-context":
        m=re.fullmatch(r"Which form of (\w+) completes 'Before (.+?), (.+?) ___ (.+)'\?",q.stem);_require(bool(m))
        verb,later,actor,obj=m.groups();part=verb+("d" if verb.endswith("e") else "ed")
        _require(q.correct=="had "+part)
        return f"दो काम बीते समय में हुए। {actor} का काम पहले पूरा हुआ, फिर {later}। पहले पूरे हो चुके काम के लिए had के साथ past participle लगाते हैं। यहाँ सही रूप {q.correct} है।"
    raise ValueError("Unsupported SSC Hindi reasoning family.")

@lru_cache(maxsize=8192)
def hindi_rationale(q):
    anchor=q.revision_of or q.id
    if anchor in STATIC_HI:
        stem,correct,explanation,hi,options=STATIC_HI[anchor]
        _require((q.stem,q.correct,q.explanation)==(stem,correct,explanation) and sorted(q.options)==sorted(options))
    elif q.calculation:
        hi=_number_script(q)
    elif q.quality_pattern:
        hi=_reason_script(q)
    else:
        raise ValueError("No reviewed SSC Hindi narration.")
    _require(bool(re.search(r"[\u0900-\u097f]",hi)) and 35<=len(hi)<=1800)
    return hi

# Additional Hindi names of correct choices for legacy sources whose exact
# selected English stem has no on-screen Hindi option translation.
ALIASES={
 "gk-004":("एम्पियर",),"gk-005":("न्यूटन",),"gk-014":("नाइट्रोजन",),
 "gk-015":("वाष्पीकरण",),"gk-018":("लाल रक्त कोशिकाएँ","लाल रक्त कोशिका"),
 "gk-026":("ऊर्जा",),"gk-028":("उत्तोलक",),"gk-031":("मैंटल","मेंटल"),
 "gk-034":("आइरिस",),"gk-035":("फूल",),
 "gk-polity-1":("भाग 3","भाग तीन"),"gk-polity-2":("भाग 4","भाग चार"),
 "gk-polity-3":("अनुच्छेद 14",),"gk-polity-4":("अनुच्छेद 21",),
 "gk-polity-5":("अनुच्छेद 51 A","अनुच्छेद 51ए"),"gk-polity-6":("सुप्रीम कोर्ट","उच्चतम न्यायालय"),
 "gk-polity-7":("राष्ट्रपति",),"gk-polity-8":("उपराष्ट्रपति",),
 "gk-polity-9":("अनुच्छेद 40",),"gk-polity-10":("पाँच साल","5 साल","पांच साल"),
 "gk-polity-11":("भाग 2","भाग दो"),"gk-polity-12":("अनुच्छेद 49",),
 "gk-polity-13":("अनुच्छेद 51",),"gk-polity-14":("अनुच्छेद 50",),
 "gk-polity-15":("राज्यसभा","राज्य सभा"),
 "gk-history-1":("मेरठ",),"gk-history-2":("रानी लक्ष्मीबाई",),
 "gk-history-3":("ईस्ट इंडिया कंपनी",),"gk-history-4":("नाना साहब",),
 "gk-history-5":("बहादुर शाह जफर","बहादुर शाह ज़फ़र"),"gk-history-6":("प्लासी की लड़ाई",),
 "gk-history-7":("वास्को डी गामा",),"gk-history-8":("नालंदा",),"gk-history-9":("चोल",),
 "gk-geography-1":("हिमालय",),"gk-geography-2":("अरब सागर",),
 "gk-geography-3":("बंगाल की खाड़ी",),"gk-geography-4":("नीलगिरि","नीलगिरी"),
 "gk-geography-5":("थार मरुस्थल","थार रेगिस्तान","थार"),
 "gk-geography-6":("ब्रह्मपुत्र",),"gk-geography-7":("खासी पहाड़ियाँ","खासी पहाड़ियां"),
 "gk-geography-8":("प्रायद्वीपीय पठार",),"gk-geography-10":("विंध्य श्रृंखला","विंध्य")
}

def _fold(text):
    # Preserve Devanagari vowel marks (Python's \w alone treats them as
    # separators), while collapsing punctuation for exact phrase checks.
    clean="".join(c if c.isalnum() or unicodedata.category(c).startswith("M") else " " for c in text.casefold())
    return " "+" ".join(clean.split())+" "

@lru_cache(maxsize=8192)
def _challenge_phrases(q):
    anchor=q.revision_of or q.id
    alternatives=[q.correct,*ALIASES.get(anchor,())]
    if q.hindi_options:alternatives.append(q.hindi_options["ABCD".index(q.answer)])
    if "/" in q.correct:alternatives.append(q.correct.replace("/"," बटा "))
    if "%" in q.correct:alternatives.append(q.correct.replace("%"," प्रतिशत"))
    return tuple(phrase for a in alternatives if (phrase:=_fold(a)).strip())

def challenge_safe(text,q):
    folded=_fold(text)
    return all(phrase not in folded for phrase in _challenge_phrases(q))

@lru_cache(maxsize=8192)
def _folded_rationale(q):
    return _fold(hindi_rationale(q))

def reviewed_voice_pair(first,challenge):
    # No extra Gemini call; reject a pair before any reservation if the new
    # Hindi rationale would reveal the second question's actual answer. Cache
    # source and alias tokens per question, not per possible pair.
    try:
        folded=_folded_rationale(first)
        return all(phrase not in folded for phrase in _challenge_phrases(challenge)) and bool(hindi_rationale(challenge))
    except (ValueError,TypeError,ArithmeticError):return False
