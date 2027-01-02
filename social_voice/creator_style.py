"""Owner-approved social-only creator speech policy.

This linter catches specific bookish stock phrases/stage cues. It cannot prove
naturalness, pronunciation, source accuracy, exact timing or actual voice.
English exam questions remain exact; never rewrite a source from this module.
"""
import re
import unicodedata

CREATOR_STYLES={
 "en":(
  "Natural Indian female short-video creator, curious energetic opening in the first 1–2 seconds where this phase opens the Reel, "
  "speaking directly to one learner in conversational Indian English, not a lecture or announcer. Vary pitch naturally, "
  "clear emphasis on the question and key term, brief gentle pauses between options, warm friendly energy, "
  "pronounce numbers and technical terms clearly, no forced slang, no shouting, no sing-song, no music, "
  "read only the exact transcript without adding words."
 ),
 "hi":(
  "Natural Indian female short-video creator, curious energetic opening if this phase opens the Reel and warm clear payoff. "
  "Explain like talking with one friend in everyday spoken Hindi/Hinglish, not bookish textbook Hindi or a lecture. "
  "Use familiar English terms exactly as written, natural short breath groups, varied pitch and energy, a quieter thoughtful beat "
  "then a lively meaningful reveal, gentle pause at an important contrast, no forced interjections or exaggerated slang, "
  "no shouting, no sing-song, no music, read only the exact transcript without adding words."
 ),
 "en_hi":(
  "Natural Indian female short-video creator, curious energetic opening if this phase opens the Reel and warm clear payoff. "
  "Read English question and options exactly in conversational Indian English, then explain in everyday spoken Hindi/Hinglish "
  "with familiar English medical or exam terms exactly as written. Speak directly to one learner, not bookish textbook Hindi or a lecture. "
  "Vary pitch and cadence naturally, brief quiet thinking beat, lively actual reveal, no invented words or forced slang, "
  "no shouting, no sing-song, no music, read only the exact transcript without adding words."
 ),
}
SCRIPT_BRIEF=(
 "Write an original source-exact JustMockAI spoken script for one learner. Start with a practical question or surprising authentic "
 "contrast in the first two seconds, no greetings or general definition opening. Keep English exam question/options and necessary "
 "terms exactly as reviewed. Explain the rest in natural everyday Hindi/Hinglish, short conversational breath groups (often 6–12 words), "
 "plain verbs, vary pace/pitch by meaning, and use a small interjection only if natural. Replace stiff textbook transition phrases with "
 "ordinary speech; retain all clinical qualifiers, source facts, and exact answer or unanswered Q2. Show the actual mechanism, not "
 "generic filler. Give one friendly relevant varied CTA, never fabricated urgency or repeated forced engagement. Never mimic a real creator "
 "or add stage directions to spoken text. Source-check the final transcript, compare actual ASR against it, listen for pronunciation, "
 "natural cadence and tone, and verify synchronized decoded visuals and full 15-second quiz timer. Hold on any quality or rights failure."
)
# Phrases are editorial cliches or formal connective language, not a blacklist
# of necessary medical/technical Hindi terms. Never use on English exam stems.
_BOOKISH=(
 "तत्पश्चात","उपर्युक्त","विदित हो","अवगत कराना","इस परिप्रेक्ष्य में",
 "इस संदर्भ में यह उल्लेखनीय है","वर्तमान परिदृश्य में","इस प्रकार हम निष्कर्ष",
 "प्रिय विद्यार्थियों","आज के व्याख्यान में","आइए इस विषय का विस्तृत अध्ययन",
)
_STAGE=re.compile(r"\[(?:pause|whisper|excited|laugh|music|sfx|dramatic pause|ठहराव|हँसी|संगीत)\]",re.IGNORECASE)
class CreatorStyleError(ValueError):pass

def creator_text_review(text,language):
    if not isinstance(text,str) or language not in CREATOR_STYLES:
        raise CreatorStyleError("CREATOR_SCRIPT_INVALID")
    normalized=unicodedata.normalize("NFC",text)
    if _STAGE.search(normalized):
        raise CreatorStyleError("CREATOR_SCRIPT_STAGE_CUE")
    if language!="en":
        for phrase in _BOOKISH:
            if phrase in normalized:
                raise CreatorStyleError("CREATOR_SCRIPT_BOOKISH")
    # Advisory only. A technical term or longer correct clause may be needed;
    # a separate actual listening/ASR review decides. No automatic rewriting.
    hindi_clauses=[p.strip() for p in re.split(r"[।!?;\n]",normalized) if re.search(r"[\u0900-\u097f]",p)]
    return {"hindi_clauses":len(hindi_clauses),"long_hindi_clauses":sum(len(p.split())>20 for p in hindi_clauses),
        "actual_listening_required":True,"source_review_required":True,"rewrite_performed":False}
