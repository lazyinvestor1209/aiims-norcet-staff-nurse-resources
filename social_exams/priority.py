"""Evidence-aware editorial topic selection. Source URLs identify topic evidence,
not a claim that the independently authored question appeared verbatim."""
from dataclasses import replace

SYLLABUS="https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf"
PAST_TREND="https://www.uttarmala.com/exams/ssc-cgl/analysis/"
PAST_GK="https://www.careerpower.in/blog/ssc-cgl-exam-analysis-9th-september-2024-shift-1"
PAST_MATH="https://www.practicemock.com/pricing/marketing/files/pdf/ssc-cgl-pyq-2024-tier---1-%2825-09-2024%29-shift-2.pdf"
PAST_REASON="https://www.practicemock.com/pricing/marketing/files/pdf/ssc-cgl-pyq-2024-tier---1-%2813-09-2024%29-shift-1.pdf"
PAST_EN="https://cdn.testbook.com/1771253443352-SSC%20CGL%202024%20Tier-I%20Official%20Paper%20%28Held%20On%2013%20Sept%202024%20Shift%202%29%20English.pdf/1771253445.pdf"
CONSTITUTION="https://www.legislative.gov.in/static/uploads/2025/08/b9a933fb88c0a5afba254256bc55a3f0.pdf"
GEOGRAPHY="https://www.india.gov.in/explore-india/facts-of-india/physical-background/physical-features"
HISTORY="https://www.indianembassyrome.gov.in/page/know-your-india/"

# Editorial weights within topics, not SSC weightage, historical item counts or predictions.
TOPICS={
    "Indian polity":("General awareness",3,(PAST_GK,PAST_TREND,CONSTITUTION)),
    "Indian history":("General awareness",3,(PAST_GK,PAST_TREND,HISTORY)),
    "Indian geography":("General awareness",3,(PAST_GK,PAST_TREND,GEOGRAPHY)),
    "General science":("General awareness",2,(PAST_GK,PAST_TREND)),
    "Percentage":("Quantitative aptitude",3,(PAST_MATH,)),
    "Profit and loss":("Quantitative aptitude",3,(PAST_MATH,)),
    "Ratio and proportion":("Quantitative aptitude",3,(PAST_MATH,PAST_TREND)),
    "Time and work":("Quantitative aptitude",2,(PAST_TREND,)),
    "Averages":("Quantitative aptitude",2,("https://www.nextgenpsc.com/ssc/cgl/previous-year-papers/cgl-2024-09-25-s1",)),
    "Number series":("Reasoning",3,(PAST_REASON,PAST_TREND)),
    "Number analogy":("Reasoning",3,(PAST_REASON,PAST_TREND)),
    "Coding and decoding":("Reasoning",2,(PAST_REASON,PAST_TREND)),
    "Blood relations":("Reasoning",2,(PAST_TREND,)),
    "Vocabulary":("English",3,(PAST_EN,PAST_TREND)),
    "Grammar and error spotting":("English",3,(PAST_EN,PAST_TREND)),
    "One-word substitution":("English",2,(PAST_EN,PAST_TREND)),
}
# Existing original source IDs stay stable. Exclude weak, unrelated or less useful
# general-trivia cards from the scheduled pool rather than silently relabel them.
SCIENCE_IDS={1,3,4,5,12,13,14,15,16,17,18,21,22,23,26,27,28,30,31,33,34,35,36}
VOCAB_IDS={1,2,10,11,12,22,23,25,30}
GRAMMAR_IDS={4,5,6,7,8,9,14,15,16,17,18,19,20,24,27,28}

def topic_for(q):
    if q.topic: return q.topic
    for prefix,topic in {
        "math-percent-":"Percentage","math-average-":"Averages",
        "reason-series-":"Number series","en-agreement-":"Grammar and error spotting",
        "gk-polity-":"Indian polity","gk-history-":"Indian history","gk-geography-":"Indian geography",
        "math-ratio-":"Ratio and proportion","math-profit-":"Profit and loss","math-work-":"Time and work",
        "reason-analogy-":"Number analogy","reason-code-":"Coding and decoding","reason-blood-":"Blood relations",
        "en-vocab-":"Vocabulary","en-grammar-":"Grammar and error spotting","en-oneword-":"One-word substitution"
    }.items():
        if q.id.startswith(prefix): return topic
    if q.id.startswith("gk-") and q.id[3:].isdigit() and int(q.id[3:]) in SCIENCE_IDS:
        return "General science"
    if q.id.startswith("en-") and q.id[3:].isdigit():
        n=int(q.id[3:])
        if n==21: return "One-word substitution"
        if n in VOCAB_IDS: return "Vocabulary"
        if n in GRAMMAR_IDS: return "Grammar and error spotting"
    return ""

def classify(q):
    topic=topic_for(q)
    if topic and TOPICS[topic][0]!=q.subject:
        raise ValueError("Topic subject mismatch.")
    return replace(q,topic=topic)

def eligible(q):
    return bool(q.topic and q.topic in TOPICS and TOPICS[q.topic][2])
