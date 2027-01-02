"""Offline request-shape tests only; no HTTP, key, provider or speech claim."""
import unittest
from unittest.mock import patch
from .expressive_kore import build_review_payload, digest, ExpressivePlanError, MODEL, VOICE, PAUSE

class Tests(unittest.TestCase):
    def test_single_exact_kore_body_separate_style(self):
        text = "Gloves पहन लिए? अब सोचो, हाथ साफ करना जरूरी है।"
        mark = text.index("?") + 1
        with patch("urllib.request.urlopen", side_effect=AssertionError("no network")) as network:
            plan = build_review_payload(text, expected_transcript_sha256=digest(text),
                                        language="en_hi", mode="concept", pause_offsets=(mark,))
            network.assert_not_called()
        body = plan.payload()
        self.assertEqual(body["model"], MODEL)
        self.assertEqual(body["generation_config"], {"speech_config":[{"voice": VOICE}]})
        content = body["input"][0]["content"]
        self.assertEqual(len(content), 1)
        self.assertEqual(content[0]["text"].replace(PAUSE, ""),text)
        self.assertEqual(plan.canonical_transcript,text)
        self.assertEqual(plan.transcript_sha256,digest(text))
        self.assertEqual(plan.request_sha256,digest(plan.request_json))
        self.assertEqual(content[0]["annotations"][0]["type"], "speech_metadata")
        self.assertIn("curious", content[0]["annotations"][0]["style"].lower())
        self.assertIn("friend-to-friend Hindi/Hinglish", content[0]["annotations"][0]["style"])
        self.assertIn("aha-like", content[0]["annotations"][0]["style"])
        self.assertIn("never bookish Hindi", content[0]["annotations"][0]["style"])
        self.assertNotIn("speech_metadata", content[0]["text"])
        self.assertEqual(plan.provider_calls,0)
        self.assertFalse(plan.live_admitted)
        body["model"]="not-authorized"
        self.assertEqual(plan.payload()["model"],MODEL)

    def test_question_exact_no_reveal_or_extra_tags(self):
        text="Which answer is correct? A. One B. Two C. Three D. Four"
        plan=build_review_payload(text,expected_transcript_sha256=digest(text),language="en",mode="quiz_question")
        self.assertEqual(plan.provider_text,text)
        with self.assertRaises(ExpressivePlanError):
            build_review_payload(text,expected_transcript_sha256=digest(text),language="en",mode="quiz_question",pause_offsets=(24,))

    def test_reject_unreviewed_words_and_arbitrary_cues(self):
        text="A short verified educational lesson."
        for kwargs in (
            {"expected_transcript_sha256":"f"*64},
            {"pause_offsets":(1,)},
            {"pause_offsets":(True,)},
            {"pause_offsets":(2,3)},
            {"language":"other"},
            {"mode":"unknown"},
        ):
            scope=dict(expected_transcript_sha256=digest(text),language="en",mode="concept")
            scope.update(kwargs)
            with self.assertRaises(ExpressivePlanError):
                build_review_payload(text,**scope)
        for bad in ("Wait <laugh> this is wrong.", "This is [pause] wrong now.",
                    "Wait [short pause] then continue.", "A thought [sigh] and more.",
                    "Wait (long pause) then continue.", "Narrator: Here is the exact answer.",
                    "This is a sentence.\nVoice-over: Here is more."):
            with self.assertRaises(ExpressivePlanError):
                build_review_payload(bad,expected_transcript_sha256=digest(bad),language="en",mode="concept")
    def test_ordinary_parentheses_and_mcq_labels_preserved(self):
        text="Which finding (acute onset) suggests apnoea (pause in breathing)? A: Normal B: Abnormal C: Unsure D: None"
        plan=build_review_payload(text,expected_transcript_sha256=digest(text),language="en",mode="quiz_question")
        self.assertEqual(plan.provider_text,text)
        self.assertEqual(plan.canonical_transcript,text)
if __name__=="__main__":
    unittest.main()
