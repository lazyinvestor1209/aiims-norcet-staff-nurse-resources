"""Review-only, one-stock-voice expressive payload. Never performs HTTP.
Keep the reviewed spoken transcript distinct from optional provider vocal tags.
No credentials, provider client, scheduler, publication or activation in this module.
"""
from dataclasses import dataclass
import hashlib
import json
import re

MODEL = "gemini-3.8-flash-lite-tts"
VOICE = "Kore"
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
PROFILE = "creator-kore-expressive-v1"
PAUSE = " <short pause>"
COMMON = (
    "Speak like an excited, knowledgeable Indian exam-prep creator addressing one learner. "
    "Use lively natural pitch movement and conversational rhythm, not a formal lesson, announcer or flat reading. "
    "Keep the same recognizable stock voice throughout. "
    "Start promptly, stress the important contrast, vary pace naturally, finish with a warm human tone. "
    "Never add spoken words, labels, greetings, laughter, shouting, singing, background music or invented facts. "
)
LANGUAGE = {
    "en": "Natural conversational Indian English; articulate names, numbers and terms clearly.",
    "hi": "Everyday friend-to-friend spoken Hindi/Hinglish as written, short conversational breath groups; pronounce English technical words clearly. Vary cadence like a real conversation, never a lecture or bookish reading.",
    "en_hi": "Read English examination text exactly in conversational Indian English; explain in everyday friend-to-friend Hindi/Hinglish as written, with clear technical terms and natural short breath groups. Use conversational cadence, never bookish Hindi or a classroom lecture.",
}
MODES = {
    "concept": "Curious bright opening straight to the learner, quiet thoughtful beat at the key question, genuine aha-like energy on the reveal, warm clear explanation, relaxed friendly finish.",
    "verified_news": "Energetic but factual opening, measured clear dates and qualifications, friendly conclusion; no exaggerated urgency.",
    "quiz_question": "Playful curious challenge, slightly faster hook then clear evenly spaced options; do not hint at the answer.",
    "quiz_answer": "A brief quiet thinking beat, genuine aha-like energy on the confident reveal, warm patient explanation and friendly encouragement.",
}
# Match explicit stage directions only, not clinical parentheticals/options.
_CUE = (r"(?:(?:(?:short|long|dramatic|brief)\s+)?pause(?:\s+\d+(?:\.\d+)?\s*(?:s|sec|seconds))?"
        r"|sigh(?:s|ing)?|laugh(?:s|ing)?|chuckle(?:s|ing)?|gasp(?:s|ing)?|breath|heavy breath"
        r"|cough(?:s|ing)?|whisper(?:s|ing)?|excited|music|sfx|(?:speaking\s+)?(?:slowly|rapidly)|speaker)")
_STAGE = re.compile(r"(?:\[\s*"+_CUE+r"\s*\]|\(\s*"+_CUE+r"\s*\))", re.I)
_SPEAKER_PREFIX = re.compile(r"^\s*(?:narrator|speaker(?:\s+\d+)?|voice[ -]?over)\s*:", re.I | re.M)

class ExpressivePlanError(ValueError):
    pass

def require(ok, reason):
    if not ok:
        raise ExpressivePlanError(reason)

def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

@dataclass(frozen=True)
class ExpressivePayload:
    canonical_transcript: str
    transcript_sha256: str
    provider_text: str
    request_json: str
    request_sha256: str
    pause_offsets: tuple[int, ...]
    profile: str = PROFILE
    provider_calls: int = 0
    live_admitted: bool = False

    def payload(self):
        # Every call returns a fresh object; the pinned JSON remains immutable.
        return json.loads(self.request_json)

def build_review_payload(transcript, *, expected_transcript_sha256, language, mode,
                         pause_offsets=()):
    """Create one request body, never send it.

    Offsets are positions in the exact approved original string, immediately
    after a sentence-ending punctuation and before whitespace. One optional
    short pause permits a thinking/reveal beat without changing spoken words.
    Keep official MCQ question/options entirely untagged. Caller must review
    voice, source and ASR before any actual admission.
    """
    require(type(transcript) is str and 4 <= len(transcript.split()) <= 300
            and 0 < len(transcript) <= 2500 and transcript == transcript.strip()
            and "<" not in transcript and ">" not in transcript
            and not _STAGE.search(transcript) and not _SPEAKER_PREFIX.search(transcript)
            and not any(ord(c) < 32 and c not in "\n\t" for c in transcript),
            "EXPRESSIVE_TRANSCRIPT_INVALID")
    require(isinstance(expected_transcript_sha256, str)
            and re.fullmatch("[a-f0-9]{64}", expected_transcript_sha256)
            and digest(transcript) == expected_transcript_sha256,
            "EXPRESSIVE_TRANSCRIPT_PIN_MISMATCH")
    require(language in LANGUAGE and mode in MODES, "EXPRESSIVE_SCOPE_INVALID")
    require(type(pause_offsets) is tuple and len(pause_offsets) <= 1
            and (mode != "quiz_question" or not pause_offsets)
            and all(type(i) is int and 0 < i < len(transcript)
                    and transcript[i-1] in ".?!।" and transcript[i].isspace()
                    for i in pause_offsets), "EXPRESSIVE_PAUSE_SCOPE_INVALID")
    text = transcript
    for offset in reversed(pause_offsets):
        text = text[:offset] + PAUSE + text[offset:]
    require(text.replace(PAUSE, "") == transcript, "EXPRESSIVE_WORDS_CHANGED")
    payload = {
        "model": MODEL,
        "input": [{"type": "user_input", "content": [{
            "type": "text", "text": text,
            "annotations": [{"type": "speech_metadata",
                             "style": COMMON + LANGUAGE[language] + " " + MODES[mode]}],
        }]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": VOICE}]},
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return ExpressivePayload(transcript, expected_transcript_sha256, text, raw,
                             digest(raw), pause_offsets)
