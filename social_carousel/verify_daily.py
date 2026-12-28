"""Offline readiness of retained historical practice/diagram/PYQ formats, never scheduled."""
from pathlib import Path
from datetime import datetime,timedelta
from collections import Counter
from zoneinfo import ZoneInfo
from publisher import fresh_state, prepare_legacy_slot as prepare_slot, LEGACY_SLOTS as SLOTS, difficulty_plan, remember_questions, render
from verified_pyq import load_verified, full_posts
from image_questions import load_images, render_image_question
from question_bank import load_bank
from fact_bank import compile_facts, REL
import approved_template as theme

root=Path(__file__).resolve().parents[1]
# Every dynamically compiled reserve question must fit both its answer pair
# and (if Easy) the unanswered bonus card before it can reach the scheduler.
facts=compile_facts(root/REL)
for question in facts:
    assert len(render(question,1))==2
    if question.difficulty=="Easy":
        theme.question(5,3,question.label,question.stem,question.options,
                       question.subject,challenge=True,difficulty=question.difficulty)
print(f"Fact reserve: {len(facts)}; {dict(Counter(q.difficulty for q in facts))}; all templates passed.")
bank=load_bank(root)
ledger=fresh_state()
today=datetime.now(ZoneInfo("Asia/Kolkata")).date()
counts=Counter(); concepts=set(); diagrams=set(); pyq_posts=0
verified=load_verified(root)
assert full_posts(verified)>=10
image_pool=load_images(root)
assert len(image_pool)==20
for item in image_pool:
    assert render_image_question(item).size==(1080,1350)
for offset in range(10):
    day=today+timedelta(days=offset)
    for h in SLOTS:
        try:
            questions,images,cap,metadata,evidence=prepare_slot(bank,ledger,h,day,root=root)
        except RuntimeError as exc:
            if h==22 and pyq_posts>=10 and str(exc)=="Insufficient unused verified official-paper/key PYQs.":
                print(f"{day} 22:00 IST: Verified PYQ pool exhausted; no generic substitute, replenish.")
                continue
            raise
        ledger["slots"][f"{day.isoformat()}-{h:02d}"]={"status":"reserved",**metadata}
        assert len(images)==theme.SLIDE_COUNT==6
        if h==14:
            assert not questions and metadata["content_mode"]=="concept"
            assert metadata["concept_id"] not in concepts
            assert metadata["questions"]==metadata["stems"]==[]
            assert not difficulty_plan(day,h)
            assert evidence["source"] in cap
            concepts.add(metadata["concept_id"])
            print(f"{day} {h:02d}:00 IST: concept {metadata['concept_id']}; five visual cards and promotion.")
        else:
            assert len(questions)==3
            assert Counter(q.difficulty for q in questions)==Counter(difficulty_plan(day,h))
            assert questions[-1].difficulty=="Easy"
            if h==11:
                assert metadata["content_mode"]=="image" and metadata["image_asset_blob"] not in diagrams
                diagrams.add(metadata["image_asset_blob"])
            elif h==22:
                assert metadata["content_mode"]=="verified_pyq"
                assert all(e["official_paper"] in cap and e["official_final_key"] in cap for e in evidence)
                if pyq_posts==0: assert all(e["national"] for e in evidence)
                pyq_posts+=1
            else: assert metadata["content_mode"]=="practice"
            counts.update(q.difficulty for q in questions)
            remember_questions(ledger,questions,bank)
            print(f"{day} {h:02d}:00 IST: {', '.join(q.difficulty for q in questions)}; six rendered slides, unanswered Q3 followed by promotion.")
posts=30+pyq_posts
assert counts=={"Easy":posts*2,"Medium":posts},counts
assert len(set(ledger["used_ids"]))==posts*3
assert len(set(ledger["used_stems"]))==posts*3+2
assert len(concepts)==len(diagrams)==10
assert pyq_posts==10
print(f"Retained-format offline readiness passed: {dict(counts)}; 10 concept lessons, 10 original diagram posts rendered; initial image inventory {len(image_pool)}; {pyq_posts} complete verified PYQ posts rendered; initial pool capacity {full_posts(verified)}.")
# Exercise each additional social-only diagram as a complete six-card post.
# Continue the exact same simulated state so neither image assets nor ordinary
# questions from the first ten days can be reused to make the check pass.
extra_counts=Counter()
for offset in range(10,20):
    day=today+timedelta(days=offset)
    questions,images,cap,metadata,evidence=prepare_slot(bank,ledger,11,day,root=root)
    assert metadata["content_mode"]=="image"
    assert metadata["image_id"].startswith("social-image-")
    assert metadata["image_asset_blob"] not in diagrams
    assert len(images)==6 and all(x.size==(1080,1350) for x in images)
    assert Counter(q.difficulty for q in questions)=={"Easy":2,"Medium":1}
    assert questions[-1].difficulty=="Easy"
    diagrams.add(metadata["image_asset_blob"])
    ledger["slots"][f"{day.isoformat()}-11"]={"status":"reserved",**metadata}
    remember_questions(ledger,questions,bank)
    extra_counts.update(q.difficulty for q in questions)
assert len(diagrams)==20
assert extra_counts=={"Easy":20,"Medium":10}
assert len(set(ledger["used_ids"]))==(posts+10)*3
assert len(set(ledger["used_stems"]))==(posts+10)*3+2
print(f"Extended readiness: all 20 distinct original diagram carousels, including 10 new full six-card posts; {dict(extra_counts)} additional questions.")
print(f"Eligible bank: {len(bank)}; classified totals: {dict(Counter(q.difficulty for q in bank))}")
