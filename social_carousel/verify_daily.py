"""Validate 10 consecutive days of unique, correctly mixed posts, without publishing."""
from pathlib import Path
from datetime import datetime,timedelta
from collections import Counter
from zoneinfo import ZoneInfo
from publisher import fresh_state, prepare_slot, SLOTS, difficulty_plan, remember_questions, render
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
counts=Counter(); concepts=set()
for offset in range(10):
    day=today+timedelta(days=offset)
    for h in SLOTS:
        questions,images,cap,metadata,evidence=prepare_slot(bank,ledger,h,day)
        assert len(images)==theme.SLIDE_COUNT==6
        if h==14:
            assert not questions and metadata["content_mode"]=="concept"
            assert metadata["concept_id"] not in concepts
            assert metadata["questions"]==metadata["stems"]==[]
            assert not difficulty_plan(day,h)
            assert evidence["source"] in cap
            concepts.add(metadata["concept_id"])
            ledger["slots"][f"{day.isoformat()}-{h:02d}"]={"status":"reserved",**metadata}
            print(f"{day} {h:02d}:00 IST: concept {metadata['concept_id']}; five visual cards and promotion.")
        else:
            assert metadata["content_mode"]=="practice" and len(questions)==3
            assert tuple(q.difficulty for q in questions)==difficulty_plan(day,h)==("Easy","Medium","Easy")
            counts.update(q.difficulty for q in questions)
            remember_questions(ledger,questions,bank)
            print(f"{day} {h:02d}:00 IST: {', '.join(q.difficulty for q in questions)}; six rendered slides, unanswered Q3 followed by promotion.")
assert counts=={"Easy":80,"Medium":40},counts
assert len(set(ledger["used_ids"]))==120
assert len(set(ledger["used_stems"]))==122  # 120 new + 2 historical seed stems
assert len(concepts)==10
print(f"Ten-day readiness check passed: {dict(counts)}; 120 unique practice questions and 10 unique reviewed concept lessons.")
print(f"Eligible bank: {len(bank)}; classified totals: {dict(Counter(q.difficulty for q in bank))}")
