"""Nursing learner-facing copy from already reviewed facts only.

No generation of clinical advice, new claims or substitute answer keys.
Keep the exact reviewed explanation and cue; never expose an unanswered
challenge's source ID, letter, or rationale in public copy.
"""
from question_bank import normalized_stem

MAX_CAPTION=2200

def answered_question(q,number,*,include_stem=False,include_sources=False,contrast=True,tip=True):
    answer=q.options["ABCD".index(q.letter)]
    lines=[f"Question {number}: {q.stem}" if include_stem else f"Question {number}",
           f"1. Correct answer: {q.letter}. {answer}",
           f"2. Why this is right: {q.explanation}"]
    if tip:
        lines.append(f"3. Remember: {q.tip}")
    if contrast:
        others="; ".join(f"{letter}. {option}" for letter,option in zip("ABCD",q.options) if letter!=q.letter)
        lines.append(f"Other choices ({others}) do not satisfy the specific clue in this question. Compare them with the reason above.")
    if include_sources:
        lines.append("Reviewed source(s): "+" ".join(q.evidence))
    return "\n".join(lines)

def does_not_disclose(text,unanswered):
    answer=normalized_stem(unanswered.options["ABCD".index(unanswered.letter)])
    return bool(answer) and (" "+answer+" ") not in (" "+normalized_stem(text)+" ")

def with_teaching_points(lead,lesson,tail):
    """No content cutting: preserve complete source-bound teaching explanations."""
    points="\n".join(f"{i+1}. {card[0]}: {card[2]}" for i,card in enumerate(lesson["cards"]))
    detailed="\n".join(f"{i+1}. {card[0]}: {card[2]} Remember: {card[3]}" for i,card in enumerate(lesson["cards"]))
    for body in (detailed,points):
        caption=lead+"\n\n"+body+"\n\n"+tail
        if len(caption)<=MAX_CAPTION:return caption
    raise RuntimeError("Full reviewed teaching copy exceeds caption limit.")
