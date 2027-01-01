"""Reviewed original topic teaching copy; not provider-generated translation.

Hindi is conversational study help for non-English subjects. Exact exam-style
questions receive bilingual wording only when a vetted template matches the
source stem. Never translate English-section questions or their options.
"""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha1
from pathlib import Path
import re

@dataclass(frozen=True)
class Lesson:
    intro:str
    method:str
    mistake:str
    hindi_title:str=""
    hindi:str=""
    hindi_short:str=""

LESSONS={
 "Percentage":Lesson("Percent means out of 100. A percentage tells you how large a part is compared with the whole. The whole is the base, so identify it before multiplying. A different base gives a different answer even with the same percent.",
 "Write the whole value. Multiply it by the given percent, then divide by 100. Keep the units of the whole value in the answer.",
 "Do not divide the percent by the whole value. When the base changes, calculate the next percent from the new value.",
 "प्रतिशत","प्रतिशत का मतलब हर 100 में कितना है। पहले पूरी रकम या संख्या पहचानें। उसे दिए गए प्रतिशत से गुणा करें और 100 से भाग दें। अगर रकम बदल गई है, तो अगला प्रतिशत नई रकम पर लगेगा।","पूरी संख्या × प्रतिशत ÷ 100।"),
 "Averages":Lesson("An average is the value each person or item would have if their total were shared equally. The average need not be one of the original values; it represents the group as a whole.",
 "Add every given value. Count how many values were added. Divide the sum by that count, and keep the original measurement unit.",
 "Divide by the number of values, not by their sum. Do not skip a value just because it is larger or smaller.",
 "औसत","औसत का मतलब है सभी संख्याओं का कुल बराबर बाँट देना। पहले हर संख्या जोड़ें। फिर गिनें कि कितनी संख्याएँ हैं और कुल को उसी गिनती से भाग दें।","सभी संख्याएँ जोड़ें, फिर उनकी गिनती से भाग दें।"),
 "Ratio and proportion":Lesson("A ratio tells you how a total is split into shares. Each part represents the same amount. The numbers in the ratio describe the number of parts, not necessarily the actual amounts.",
 "Add all the ratio parts. Divide the total by this sum to get one part. Multiply one part by the requested number of parts.",
 "Do not divide the total by just the requested ratio number. First find the value of one part using all the parts.",
 "अनुपात","अनुपात बताता है कि कुल रकम कितने हिस्सों में बाँटनी है। सभी हिस्सों की संख्या जोड़ें। कुल रकम को उससे भाग देकर एक हिस्से की कीमत निकालें, फिर जितने हिस्से चाहिए उनसे गुणा करें।","सभी हिस्से जोड़कर पहले एक हिस्से की कीमत निकालें।"),
 "Profit and loss":Lesson("Profit is the extra money you receive when the selling price is more than the buying price. Profit percent compares that extra money with the original buying price, rather than the selling price.",
 "Subtract cost price from selling price to find the profit. Divide that profit by the cost price. Multiply by 100 to express it as a percentage.",
 "Use cost price as the base. Dividing by selling price gives a different percentage.",
 "नफा और नुकसान","जब सामान खरीदने की कीमत से ज्यादा में बेचा जाए, तो अंतर नफा है। बेचने की कीमत में से खरीदने की कीमत घटाएँ। नफे को खरीदने की कीमत से भाग दें और 100 से गुणा करें।","नफा प्रतिशत में खरीदने की कीमत से भाग दें।"),
 "Time and work":Lesson("Work rate is the fraction of a job completed in one day. If workers work at the same speed on the same job together, their rates add. More equal-rate workers finish that job in less time.",
 "For equal-rate workers, divide the time one worker needs by the number of workers. This gives the time required by the group working together.",
 "This shortcut assumes equal speeds and the same job. Do not divide by worker count if their work rates differ.",
 "समय और काम","हर मजदूर एक दिन में काम का कुछ हिस्सा पूरा करता है। अगर सभी एक जैसी रफ्तार से उसी काम पर लगे हैं, तो एक मजदूर के दिनों को मजदूरों की गिनती से भाग दें।","एक जैसी रफ्तार हो तो दिन ÷ मजदूरों की संख्या।"),
 "Number series":Lesson("A number series follows a repeated relationship between its terms. Finding that relationship is more useful than guessing the next number. A constant difference is one common pattern.",
 "Compare consecutive terms. Check whether their differences are the same. If they are, add that difference to the final given term.",
 "Do not assume every series uses a constant difference. Check all given terms before applying the rule.",
 "संख्या श्रृंखला","पहले पास-पास की संख्याएँ देखें और उनका अंतर निकालें। अगर हर बार एक ही अंतर मिलता है, तो वही अंतर आखिरी संख्या में जोड़ें। हर श्रृंखला में एक जैसा अंतर होना जरूरी नहीं।","हर दो पास की संख्याओं का अंतर जाँचें।"),
 "Number analogy":Lesson("An analogy asks you to match the relationship between two numbers and apply that same relationship to another pair. Focus on what changed in the first pair, not on which option looks close.",
 "Find the multiplier or other relationship in the first pair. Repeat it on the second pair and check that the result matches the same rule.",
 "Do not change the operation when moving to the second pair. Check the relationship, not just a familiar-looking number.",
 "संख्या संबंध","पहली जोड़ी में देखें कि पहली संख्या से दूसरी कैसे बनी। उसी नियम को अगली संख्या पर लगाएँ। कोई विकल्प पास का लग रहा हो, तो भी नियम बदलकर जवाब न निकालें।","पहली जोड़ी का वही नियम दूसरी पर लगाएँ।"),
 "Coding and decoding":Lesson("A letter code changes letters by a stated or discoverable rule. In a uniform alphabet shift each letter moves the same number of places. The shift can wrap from Z back to A.",
 "Compare matching letters in the original and coded word. Count the shift, repeat it on each new letter, and check that the resulting word fits.",
 "Do not apply the shift to only one letter. When required, continue from A after Z.",
 "कोडिंग और डिकोडिंग","मूल शब्द और दिए गए कोड के हर अक्षर को मिलाएँ। पता करें कि अक्षर कितने स्थान आगे गया। फिर सभी अक्षरों पर वही तरीका लगाएँ और जरूरत होने पर Z के बाद A से शुरू करें।","हर अक्षर पर वही बदलाव लगाएँ।"),
 "Blood relations":Lesson("A blood-relation question links people through family roles. The direction matters: the relationship of one person to another is not always the reverse. A small family tree can make the question much easier.",
 "Start with the person named first. Follow each relation one at a time. Identify the person the question asks about and read the relation in the requested direction.",
 "Do not reverse the relation or assume extra family members that the question does not mention.",
 "रिश्ते पहचानना","जिस व्यक्ति से सवाल शुरू होता है, पहले उसे लिखें। फिर एक-एक रिश्ता जोड़ें और अंत में देखें कि किसका रिश्ता किससे पूछा गया है। छोटा परिवार का चित्र बना लें।","रिश्ते की दिशा उलटी न करें।"),
 "Indian polity":Lesson("Polity questions often ask which constitutional body, provision or principle is linked to a function. Learn the purpose behind the term, not only its name or number. Use the actual reviewed fact in each example.",
 "Read which body, power or provision is being asked about. Link its purpose to the matching option. Check the exact wording instead of guessing from a familiar name.",
 "Do not treat different constitutional bodies or provisions as interchangeable.",
 "भारतीय राजव्यवस्था","सवाल में देखें कि किस संस्था, अधिकार या नियम की बात हो रही है। नाम रटने के बजाय उसका काम समझें और उसी से जवाब मिलाएँ। मिलते-जुलते नाम वाली संस्थाओं को एक न समझें।","संस्था या नियम का असली काम याद रखें।"),
 "Indian history":Lesson("History questions connect people, events, places and time periods. Understanding this connection helps you distinguish events that have similar names and remember why a particular option belongs to the question.",
 "Identify the event or person in the stem. Place it in the correct period and connect it with its verified location or role before choosing.",
 "Avoid combining facts from different periods merely because the names sound familiar.",
 "भारतीय इतिहास","पहले घटना या व्यक्ति पहचानें। फिर सोचें कि यह किस समय की बात है और उससे कौन-सा स्थान या काम जुड़ा था। मिलते-जुलते नाम होने पर अलग-अलग समय की घटनाएँ न मिला दें।","घटना, व्यक्ति और समय का संबंध समझें।"),
 "Indian geography":Lesson("Geography questions connect physical features and locations. Picture where a river, mountain, coast or region lies. This helps you distinguish features of the same type without depending on isolated memorized names.",
 "Identify what kind of feature is asked about. Locate it by its known region or nearby feature. Verify that the chosen answer matches the exact location.",
 "Do not confuse a nearby feature or a similarly named place with the feature asked about.",
 "भारतीय भूगोल","सवाल में नदी, पहाड़, समुद्र या जगह किसकी बात है, पहले यह समझें। नक्शे में उसका इलाका और पास की जगह याद करें। सिर्फ नाम मिलता-जुलता होने पर जवाब न चुनें।","जगह और उसके आस-पास की पहचान याद रखें।"),
 "General science":Lesson("A science question becomes easier when you understand what a term does or measures. Connect the name to its actual function, process or unit instead of learning an isolated definition. This makes related choices easier to distinguish.",
 "Find the process, organ, material or quantity named in the stem. Read its checked function or unit, then select the option that matches that exact function.",
 "Do not choose an option merely because it belongs to the same broad subject. Match the specific function.",
 "सामान्य विज्ञान","विज्ञान के सवाल में नाम रटने के बजाय उसका काम समझें। देखें कि सवाल किसी अंग, प्रक्रिया, चीज या माप के बारे में है। वही विकल्प चुनें जिसका काम या माप सवाल से बिल्कुल मिलता है।","नाम के साथ उसका काम या माप भी याद रखें।"),
 "Vocabulary":Lesson("A synonym has a similar meaning, while an antonym has the opposite meaning. Read the word in its intended sense; a word can have more than one meaning depending on the sentence.",
 "First decide whether the task asks for a similar or opposite meaning. Recall the meaning, then compare each choice with it. Choose by meaning, not by spelling or sound.",
 "Do not answer with a synonym when an antonym is requested, or vice versa."),
 "Grammar and error spotting":Lesson("A grammar question may test agreement, tense, articles, word form or another sentence rule. Read the whole sentence before the blank. The surrounding words determine which form fits.",
 "Identify the subject and the relevant rule in the checked example. Read the sentence with each possible answer. Choose the one that fits both meaning and grammar.",
 "Do not select an option just because it sounds familiar. Read the completed sentence and verify the specific rule."),
 "One-word substitution":Lesson("A one-word substitution replaces a longer phrase with one English word. The correct word must express the full definition, including the person, action or quality being described. A related word is not automatically an exact match.",
 "Underline the key idea in the definition. Ask whether the word describes a person, action or quality. Compare its precise meaning with the phrase and reject words that describe something different.",
 "Do not choose a word that matches only one part of the phrase or resembles another option."),
}

FONT_SHA="163f04bddc5a96fc523e4080466cac5c588f6594"
FONT_PATH=Path(__file__).resolve().parent/"fonts"/"NotoSansDevanagari.ttf"
@lru_cache(maxsize=1)
def verified_font():
    from PIL import features
    data=FONT_PATH.read_bytes()
    if sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()!=FONT_SHA or not features.check("raqm"):
        raise ValueError("Unverified Hindi font or missing shaping support.")
    return FONT_PATH
@lru_cache(maxsize=32)
def hindi_font(size,bold=False):
    from PIL import ImageFont
    font=ImageFont.truetype(str(verified_font()),size,layout_engine=ImageFont.Layout.RAQM)
    if bold:
        axes=font.get_variation_axes()
        font.set_variation_by_axes([700 if a["name"]==b"Weight" else a["default"] for a in axes])
    return font

def _legacy_hindi_fit(d,x,y,text,width,height,sizes,fill,bold=False):
    """Shape Hindi with RAQM and check actual ink bounds, not only line count."""
    if not text:return
    for size in sizes:
        font=hindi_font(size,bold)
        lines=[];line=""
        for word in text.split():
            next_line=(line+" "+word).strip()
            if line and d.textlength(next_line,font=font,language="hi")>width:
                lines.append(line);line=word
            else:line=next_line
        if line:lines.append(line)
        step=round(size*1.45)
        boxes=[d.textbbox((x,y+i*step),line,font=font,anchor="lt",language="hi") for i,line in enumerate(lines)]
        if any(a<x or b<y or c>x+width or e>y+height for a,b,c,e in boxes):continue
        for i,line in enumerate(lines):d.text((x,y+i*step),line,font=font,fill=fill,anchor="lt",language="hi")
        return
    raise ValueError("Hindi text exceeds readable carousel bounds.")

from quality import legacy_carousel_active

def hindi_fit(d,x,y,text,width,height,sizes,fill,bold=False):
    if legacy_carousel_active():return _legacy_hindi_fit(d,x,y,text,width,height,sizes,fill,bold)
    """Shape Hindi with RAQM and check actual ink bounds, not only line count."""
    if not text:return
    for size in sizes:
        font=hindi_font(size,bold)
        lines=[];line=""
        for word in text.split():
            next_line=(line+" "+word).strip()
            if line and d.textlength(next_line,font=font,language="hi")>width:
                lines.append(line);line=word
            else:line=next_line
        if line:lines.append(line)
        step=round(size*1.45)
        positions=[];boxes=[]
        for i,line in enumerate(lines):
            top=y+i*step
            left,ink_top,_,_=d.textbbox((x,top),line,font=font,anchor="lt",language="hi")
            # Some Devanagari glyphs have a negative left-side bearing.
            # Move the text origin inward; never cut off the actual ink.
            position=(x+max(0,x-left),top+max(0,top-ink_top))
            positions.append(position)
            boxes.append(d.textbbox(position,line,font=font,anchor="lt",language="hi"))
        if any(a<x or b<y or c>x+width or e>y+height for a,b,c,e in boxes):continue
        if any(boxes[i][3]>boxes[i+1][1] for i in range(len(boxes)-1)):continue
        for position,line in zip(positions,lines):d.text(position,line,font=font,fill=fill,anchor="lt",language="hi")
        return
    raise ValueError("Hindi text exceeds readable carousel bounds.")

# Exact patterns only: translations preserve numeric values, word codes and
# the requested task. No automatic or guessed translation of other stems.
PATTERNS=(
 (r"What is (\d+)% of (\d+)\?",lambda m:f"{m[2]} का {m[1]}% कितना है?"),
 (r"A shop has (\d+) items\. What is (\d+)% of that total\?",lambda m:f"एक दुकान में {m[1]} सामान हैं। कुल का {m[2]}% कितना है?"),
 (r"What is the average of (\d+) and (\d+)\?",lambda m:f"{m[1]} और {m[2]} का औसत कितना है?"),
 (r"Two students score (\d+) and (\d+) points\. What is their average score\?",lambda m:f"दो छात्रों के अंक {m[1]} और {m[2]} हैं। उनके औसत अंक कितने हैं?"),
 (r"A total of (\d+) is divided in the ratio (\d+):(\d+)\. What is the first share\?",lambda m:f"कुल {m[1]} को {m[2]}:{m[3]} के अनुपात में बाँटा गया। पहला हिस्सा कितना है?"),
 (r"Two people share ₹(\d+) in the ratio (\d+):(\d+)\. How much does the first person receive\?",lambda m:f"दो लोग ₹{m[1]} को {m[2]}:{m[3]} के अनुपात में बाँटते हैं। पहले व्यक्ति को कितना मिलेगा?"),
 (r"An item costs ₹(\d+) and sells for ₹(\d+)\. What is the profit percentage\?",lambda m:f"एक सामान ₹{m[1]} में खरीदा और ₹{m[2]} में बेचा। नफा कितने प्रतिशत हुआ?"),
 (r"A trader buys an item for ₹(\d+) and sells it for ₹(\d+)\. What is the profit percentage\?",lambda m:f"एक दुकानदार ने सामान ₹{m[1]} में खरीदा और ₹{m[2]} में बेचा। नफा कितने प्रतिशत हुआ?"),
 (r"Two workers each take (\d+) days to finish a job alone\. How many days do they take together\?",lambda m:f"दो मजदूर उसी काम को अकेले-अकेले {m[1]} दिन में पूरा करते हैं। साथ काम करने पर कितने दिन लगेंगे?"),
 (r"(\d+) workers work at the same rate\. Each could finish a job alone in (\d+) days\. How many days together\?",lambda m:f"{m[1]} मजदूर एक जैसी रफ्तार से काम करते हैं। हर मजदूर अकेले {m[2]} दिन लेता है। साथ में कितने दिन लगेंगे?"),
 (r"Which number comes next in the series ([\d, ]+)\?",lambda m:f"इस श्रृंखला में अगली संख्या क्या होगी: {m[1]}?"),
 (r"Find the next number: ([\d, ]+)\.\.\.\?",lambda m:f"अगली संख्या बताइए: {m[1]}...?"),
 (r"If (\d+) is related to (\d+) by multiplication, then (\d+) is related to which number using the same rule\?",lambda m:f"अगर {m[1]} से गुणा करके {m[2]} बना, तो उसी नियम से {m[3]} से क्या बनेगा?"),
 (r"(\d+) relates to (\d+) by multiplication\. Using the same rule, what number relates to (\d+)\?",lambda m:f"{m[1]} से गुणा करके {m[2]} बना। इसी नियम से {m[3]} से क्या बनेगा?"),
 (r"If ([A-Z]+) is coded as ([A-Z]+) by shifting every letter the same distance, how is ([A-Z]+) coded\?",lambda m:f"हर अक्षर एक जैसे स्थान बदलकर {m[1]} का कोड {m[2]} बना। {m[3]} का कोड क्या होगा?"),
 (r"Every letter shifts forward by the same number of places\. If ([A-Z]+) becomes ([A-Z]+), what does ([A-Z]+) become\?",lambda m:f"हर अक्षर बराबर स्थान आगे बढ़ता है। अगर {m[1]} से {m[2]} बना, तो {m[3]} से क्या बनेगा?"),
)
# Explicit bilingual GK lines and option labels for independently checked
# source facts only. Preserve exact English choice text alongside the gloss.
SCIENCE={
 "Which gas do plants absorb for photosynthesis?":("पौधे खाना बनाने की प्रक्रिया में कौन-सी गैस लेते हैं?",{"Carbon dioxide":"कार्बन डाइऑक्साइड","Oxygen":"ऑक्सीजन","Nitrogen":"नाइट्रोजन","Helium":"हीलियम"}),
 "Which organ pumps blood around the body?":("शरीर में खून पंप करने वाला अंग कौन-सा है?",{"Heart":"दिल","Liver":"लीवर","Lungs":"फेफड़े","Kidneys":"गुर्दे"}),
 "Which part of a plant mainly absorbs water from soil?":("पौधे का कौन-सा हिस्सा मिट्टी से पानी लेता है?",{"Roots":"जड़ें","Flowers":"फूल","Fruits":"फल","Leaves":"पत्तियाँ"}),
 "Which process changes water vapour into liquid water?":("जलवाष्प किस प्रक्रिया से पानी बनती है?",{"Condensation":"संघनन","Evaporation":"वाष्पीकरण","Sublimation":"उर्ध्वपातन","Melting":"पिघलना"}),
 "Which metal has the chemical symbol Fe?":("Fe किस धातु का रासायनिक चिन्ह है?",{"Iron":"लोहा","Copper":"तांबा","Silver":"चाँदी","Gold":"सोना"}),
 "Which material is strongly attracted by an ordinary magnet?":("आम चुंबक किस चीज को जोर से खींचता है?",{"Iron":"लोहा","Wood":"लकड़ी","Glass":"काँच","Paper":"कागज"}),
 "What is the SI unit of electric current?":("बिजली की धारा की SI इकाई क्या है?",{"Ampere":"एम्पियर","Volt":"वोल्ट","Watt":"वाट","Ohm":"ओम"}),
 "What is the SI unit of force?":("बल की SI इकाई क्या है?",{"Newton":"न्यूटन","Joule":"जूल","Pascal":"पास्कल","Watt":"वाट"}),
 "Which process changes a liquid into a gas at its surface?":("तरल की सतह से गैस बनने की प्रक्रिया क्या कहलाती है?",{"Evaporation":"वाष्पीकरण","Freezing":"जमना","Condensation":"संघनन","Melting":"पिघलना"}),
 "Which blood cells mainly carry oxygen?":("मुख्य रूप से ऑक्सीजन कौन-सी खून की कोशिकाएँ ले जाती हैं?",{"Red blood cells":"लाल रक्त कोशिकाएँ","White blood cells":"सफेद रक्त कोशिकाएँ","Platelets":"प्लेटलेट्स","Nerve cells":"तंत्रिका कोशिकाएँ"}),
}
def translated_question(q):
    if q.subject=="English":return None
    if not legacy_carousel_active() and q.hindi_stem:return q.hindi_stem,q.hindi_options
    if q.stem in SCIENCE:
        stem,options=SCIENCE[q.stem]
        if set(q.options)==set(options):return stem,tuple(options[o] for o in q.options)
    if q.subject in ("Quantitative aptitude","Reasoning"):
        for pattern,translate in PATTERNS:
            m=re.fullmatch(pattern,q.stem)
            if m:return translate(m),()
    return None

# Source-specific Hindi explanations, bound to the exact reviewed science
# question and correct choice. The original English answer stays visible.
SCIENCE_EXPLANATIONS={
 "Which gas do plants absorb for photosynthesis?":("Carbon dioxide","पौधे कार्बन डाइऑक्साइड, पानी और धूप से खाना बनाते हैं। इस दौरान ऑक्सीजन निकलती है।"),
 "Which organ pumps blood around the body?":("Heart","दिल सिकुड़कर खून को नसों में धकेलता है। खून शरीर तक ऑक्सीजन और पोषण पहुँचाता है।"),
 "Which part of a plant mainly absorbs water from soil?":("Roots","जड़ें मिट्टी से पानी और उसमें घुले खनिज लेती हैं। जड़ों के छोटे रोएँ पानी लेने का इलाका बढ़ाते हैं।"),
 "What is the SI unit of electric current?":("Ampere","एक एम्पियर बताता है कि बिजली का आवेश कितनी तेजी से बह रहा है।"),
 "What is the SI unit of force?":("Newton","न्यूटन बल की इकाई है। एक न्यूटन से एक किलो की वस्तु की गति हर सेकंड एक मीटर प्रति सेकंड बढ़ती है।"),
 "Which process changes a liquid into a gas at its surface?":("Evaporation","तरल की सतह से कण बाहर निकलकर गैस बनते हैं। इसी को वाष्पीकरण कहते हैं।"),
 "Which process changes water vapour into liquid water?":("Condensation","जलवाष्प ठंडी होकर पानी की बूंदें बनाती है। इसी को संघनन कहते हैं।"),
 "Which blood cells mainly carry oxygen?":("Red blood cells","लाल रक्त कोशिकाओं में हीमोग्लोबिन होता है, जो फेफड़ों से ऑक्सीजन लेकर शरीर तक पहुँचाता है।"),
 "Which metal has the chemical symbol Fe?":("Iron","Fe लोहे का रासायनिक चिन्ह है। तांबे का Cu, चाँदी का Ag और सोने का Au है।"),
 "Which material is strongly attracted by an ordinary magnet?":("Iron","लोहे के चुंबकीय हिस्से चुंबक के खिंचाव की दिशा में आसानी से आ जाते हैं, इसलिए लोहा खिंचता है।"),
}

def hindi_answer(q):
    if not legacy_carousel_active() and q.hindi_explanation:return q.hindi_explanation
    lesson=LESSONS[q.topic]
    if not lesson.hindi:return ""
    exact=SCIENCE_EXPLANATIONS.get(q.stem)
    if exact and q.correct==exact[0]:return exact[1]
    if not translated_question(q) or not q.calculation:return lesson.hindi_short
    numbers=re.findall(r"\d+",q.stem)
    if q.topic=="Percentage" and len(numbers)==2:
        # Initial bank says percent first; renewable source says whole first.
        total,pct=numbers if q.stem.startswith("A shop") else numbers[::-1]
        return f"{total} × {pct} ÷ 100 करें। जवाब {q.correct} है।"
    if q.topic=="Averages" and len(numbers)==2:
        return f"{numbers[0]} और {numbers[1]} जोड़ें, फिर 2 से भाग दें। जवाब {q.correct} है।"
    if q.topic=="Ratio and proportion" and len(numbers)==3:
        return f"{numbers[1]} और {numbers[2]} जोड़ें। {numbers[0]} को कुल हिस्सों से भाग देकर पहला हिस्सा निकालें।"
    if q.topic=="Profit and loss" and len(numbers)==2:
        return f"{numbers[1]} में से {numbers[0]} घटाकर नफा निकालें। खरीद की कीमत से भाग देकर 100 से गुणा करें।"
    if q.topic=="Time and work" and len(numbers) in (1,2):
        workers,days=("2",numbers[0]) if len(numbers)==1 else numbers
        return f"{days} दिनों को {workers} से भाग दें। दोनों साथ काम करने पर जवाब {q.correct} दिन है।" if workers=="2" else f"{days} दिनों को {workers} से भाग दें। साथ काम करने पर जवाब {q.correct} दिन है।"
    return lesson.hindi_short

@lru_cache(maxsize=1)
def _oneword_definitions():
    from bank import indexed_bank
    return {q.correct:q.explanation for q in indexed_bank().values() if q.topic=="One-word substitution"}

def answer_detail(q):
    """Only add distractor meaning from a separately reviewed source record."""
    from quality import render_accepted
    if render_accepted(q) or len(q.explanation)>=130:return q.explanation
    if q.topic=="One-word substitution":
        definitions=_oneword_definitions()
        for option in q.options:
            if option!=q.correct and option in definitions:
                contrast=definitions[option]
                if len(q.explanation)+len(contrast)<=280:
                    return q.explanation+" "+contrast+" That is a different meaning."
    return q.explanation+" "+LESSONS[q.topic].method

def _words(text):
    return " "+re.sub(r"\W+"," ",text.casefold()).strip()+" "

@lru_cache(maxsize=4096)
def _visible_answer_text(q):
    lesson=LESSONS[q.topic];translation=translated_question(q)
    translated=() if not translation else (translation[0],*translation[1])
    # All earlier source materials, options, answer rationale and optional
    # visual teaching text (both languages) must not disclose the bonus.
    return _words(" ".join((q.topic,q.stem,*q.options,q.correct,q.explanation,q.tip,*q.calculation,*translated,
                           answer_detail(q),lesson.method,lesson.mistake,lesson.hindi_short,hindi_answer(q))))

def bonus_safe(first,bonus):
    if first.id==bonus.id or first.fingerprint==bonus.fingerprint:return False
    sensitive=[bonus.correct];translation=translated_question(bonus)
    if translation and translation[1]:sensitive.append(translation[1]["ABCD".index(bonus.answer)])
    text=_visible_answer_text(first)
    return all(_words(answer).strip() and _words(answer) not in text for answer in sensitive)

def carousel_bonus_safe(questions):
    if len(questions)!=3:return False
    a,b,c=questions
    return len({q.id for q in questions})==3 and len({q.fingerprint for q in questions})==3 and bonus_safe(a,c) and bonus_safe(b,c)

def safe_carousel_group(pool,first_allowed=lambda q:True):
    if len(pool)<3:return None
    if first_allowed(pool[0]) and carousel_bonus_safe(pool[:3]):return pool[:3]
    for bonus in [*pool[2:],*pool[:2]]:
        previous=[]
        for q in pool:
            if bonus_safe(q,bonus) and (previous or first_allowed(q)) and all(q.id!=x.id and q.fingerprint!=x.fingerprint for x in previous):
                previous.append(q)
            if len(previous)==2:return [*previous,bonus]
    return None

def source_reference(q):
    if not legacy_carousel_active() and q.evidence:return "Topic reference: "+q.evidence
    # SSC syllabus is the source for the assessed topic, not a claim that
    # these authored question stems are official past papers.
    from priority import SYLLABUS,CONSTITUTION,HISTORY,GEOGRAPHY
    known={"Indian polity":("Constitution of India (Legislative Department)",CONSTITUTION),
           "Indian history":("Know Your India (Embassy of India)",HISTORY),
           "Indian geography":("India.gov.in physical features",GEOGRAPHY)}
    title,url=known.get(q.topic,("SSC CGL official syllabus and examination notice",SYLLABUS))
    return "Topic reference: "+title+" — "+url
