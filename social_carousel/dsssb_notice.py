"""One fixed, source-reviewed DSSSB 07/2026 Nursing Officer information carousel.
No AI drafting, account access, credentials, copied notice images or scheduled slots.
"""
import argparse
import json
from pathlib import Path
from PIL import ImageDraw
import approved_template as t
import nursing_brand as nursing

NOTICE = "https://dsssb.delhi.gov.in/dsssb/vacancy-noticeadvertisement-no-072026"
PDF = "https://dsssb.delhi.gov.in/sites/default/files/DSSSB/circulars-orders/final_advertisement_07-2026.pdf"
APPLY = "https://dsssbonline.nic.in"
HANDLE = "@justmockai.nursing"
CAPTION = """DSSSB Nursing Officer recruitment 2027 | 1,355 tentative posts

Advertisement 07/2026, issued 30 Dec 2026; post code 70/26, Delhi Health & Family Welfare.
UR 551 | OBC 365 | SC 203 | ST 101 | EWS 135.
Age: 18–30 years; official relaxation rules apply. Pay Level 7: ₹44,900–₹1,42,400.

Applications: 7 Jan 2027, 12 noon to 5 Feb 2027, 11:59 pm (IST).
Eligibility: recognized BSc Nursing/Post Basic BSc Nursing OR recognized GNM with one year of experience after qualification in a hospital with at least 50 beds. Both routes require nurse or nurse-midwife registration and Delhi Nursing Council registration at appointment. See official exceptions and category rules.

One-tier technical exam: 200 MCQs, 200 marks, 2 hours. Section A: 20 questions each in general awareness, reasoning, arithmetic, Hindi and English. Section B: 100 nursing-related MCQs. 0.25 mark deducted for wrong answers. Exam date will be announced by DSSSB.

Apply only at https://dsssbonline.nic.in
Read the official advertisement (pp. 1, 3, 20–21, 24–25, 30):
https://dsssb.delhi.gov.in/dsssb/vacancy-noticeadvertisement-no-072026

Save this post to check the dates later and share with a nursing friend. For free nursing practice, questions and mock tests, visit www.justmockai.com. Independent educational information, not affiliated with DSSSB; always verify the latest official notice and corrections.

#DSSSB #NursingOfficer #NursingJobs #GNM #BScNursing #JustMockAINursing"""
# Original short poster statements; official source pins above allow later
# correction without treating this as an application or government account.
SLIDES = (
    ("NEW RECRUITMENT", "DSSSB Nursing Officer", "1,355", "tentative posts",
     (("Post code", "70/26 | Advt. 07/2026"),
      ("Department", "Health & Family Welfare, Delhi"),
      ("Applications open", "7 January 2027, noon IST")),
     "Notice issued 30 Dec 2026 | Swipe for details"),
    ("VACANCIES & PAY", "Category-wise vacancies", "", "",
     (("UR / OBC", "551 / 365"),
      ("SC / ST / EWS", "203 / 101 / 135"),
      ("Pay Level 7", "₹44,900 – ₹1,42,400")),
     "Total: 1,355 tentative posts. Check official revisions."),
    ("CAN YOU APPLY?", "Eligibility in simple words", "", "",
     (("Route A", "Recognized BSc Nursing or Post Basic BSc Nursing."),
      ("Route B", "Recognized GNM + 1 year after qualification in a hospital with at least 50 beds."),
      ("Both routes", "RN or RN & RM registration; Delhi Nursing Council registration at appointment.")),
     "See official exceptions and category rules, pages 20–21."),
    ("IMPORTANT DATES", "Save the application window", "", "",
     (("Opening", "7 Jan 2027 | 12 noon IST"),
      ("Closing", "5 Feb 2027 | 11:59 pm IST"),
      ("Age limit", "18–30 years; official relaxation rules apply.")),
     "Apply only at dsssbonline.nic.in | Exam date to be announced"),
    ("EXAM PATTERN", "200 MCQs in 2 hours", "", "",
     (("Section A • 100 marks", "20 each: awareness, reasoning, arithmetic, Hindi and English."),
      ("Section B • 100 marks", "100 nursing-related MCQs."),
      ("Marking", "200 marks total; −0.25 for each wrong answer.")),
     "One-tier technical exam | Refer to official pp. 24–25, 30."),
    ("GET READY", "Start your revision today", "", "",
     (("Free nursing practice", "Practise questions and mock tests on JustMockAI."),
      ("www.justmockai.com", "No official affiliation; no application handling."),
      ("Official notice", "dsssb.delhi.gov.in → Advertisement 07/2026")),
     "Save this post for the dates | Share with a nursing friend"),
)


def fit(d, text, x, y, max_width, max_height, sizes, *, color=t.NAVY, bold=False):
    for size in sizes:
        lines=t.wrap(d,text,size,max_width,bold)
        if lines and all(t.tw(d,line,size,bold)<=max_width for line in lines):
            height=round(len(lines)*size*1.23)
            if height<=max_height:
                end=t.para(d,x,y,text,size,max_width,color,bold,1.23)
                if end<=y+max_height: return end
    raise ValueError("Notice text does not fit fixed safe region: "+text)


def render_slide(page, fields):
    label,title,hero,sub,rows,foot=fields
    im=t.bg(); d=ImageDraw.Draw(im)
    d.rectangle((0,0,t.W,9),fill=t.BRAND)
    t.nursing_paste_logo(im,64,46,65)
    t.nursing_wordmark(d,147,45,44,max_x=650)
    t.tx(d,(149,101),"N U R S I N G",17,t.MUTED,True)
    t.tx(d,(1016,54),"RECRUITMENT UPDATE",23,t.BRAND,True,"rt")
    t.tx(d,(1016,94),"Independent information",19,t.MUTED,False,"rt")
    d.line((64,150,1016,150),fill=t.BORDER,width=2)
    t.rr(d,(64,181,1016,238),20,t.DEEP)
    fit(d,label,86,195,907,37,(27,25),color=t.WHITE,bold=True)
    fit(d,title,64,264,952,132,(61,56,51,46),bold=True)
    if hero:
        t.rr(d,(64,405,1016,582),25,t.DEEP)
        t.tx(d,(90,421),hero,98,t.WHITE,True)
        t.tx(d,(94,525),sub,31,"#D1EDFF",True)
        top=602; row_h=144
    else:
        top=415; row_h=202
    for heading,body in rows:
        t.rr(d,(64,top,1016,top+row_h-13),20,t.WHITE,t.BORDER,2)
        fit(d,heading,90,top+18,900,42,(32,29,26),color=t.BRAND,bold=True)
        fit(d,body,90,top+64,900,row_h-82,(38,35,32,29,27),bold=True)
        top+=row_h
    if top>1040: raise ValueError("Notice content overlaps the footer.")
    t.rr(d,(64,1055,1016,1197),20,t.SKY2)
    fit(d,foot,88,1077,904,102,(31,28,25),color=t.DEEP,bold=True)
    d.line((64,1218,1016,1218),fill=t.BORDER,width=2)
    t.icon(d,64,1252,"instagram",33,t.BRAND,3)
    t.tx(d,(110,1252),HANDLE,29,t.BRAND,True)
    t.tx(d,(1016,1259),f"{page}/6",22,t.BRAND,False,"rt")
    return im


def prepare_notice():
    if len(CAPTION)>2200 or len(SLIDES)!=t.SLIDE_COUNT:
        raise ValueError("Notice carousel bounds exceeded.")
    images=[render_slide(i,slide) for i,slide in enumerate(SLIDES,1)]
    metadata={"content_mode":"official_recruitment_notice","notice_id":"DSSSB-07-2026-70-26",
              "source_url":NOTICE,"source_pdf":PDF,"source_pages":[1,3,20,21,24,25,30],
              "notice_date":"2026-12-30","nominal_slot":False}
    evidence={"notice":NOTICE,"pdf":PDF,"application":APPLY,"pages":metadata["source_pages"],"slides":SLIDES}
    return [],images,CAPTION,metadata,evidence


if __name__=="__main__":
    # Artifact preview, never an account or ledger write.
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    from publisher import write_media
    _,images,caption,_,evidence=prepare_notice()
    write_media(images,args.output)
    (args.output/"caption.txt").write_text(caption,encoding="utf-8")
    (args.output/"evidence.json").write_text(json.dumps(evidence,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Rendered exact six-slide DSSSB recruitment preview; no publication.")
