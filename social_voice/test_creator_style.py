import unittest
from social_voice.creator_style import CREATOR_STYLES,SCRIPT_BRIEF,CreatorStyleError,creator_text_review
from social_voice import narration
from social_voice.recurring_budget import prepare_script_review
import json
class CreatorStyleTests(unittest.TestCase):
 def test_exact_source_and_actual_prompt(self):
    text="Which organ pumps blood? Option A. Heart. देखो, सही जवाब Heart है। ये blood को पूरे शरीर में भेजता है।"
    report=creator_text_review(text,"en_hi")
    self.assertFalse(report["rewrite_performed"]);self.assertTrue(report["actual_listening_required"])
    self.assertIs(narration.STYLES,CREATOR_STYLES)
    for s in CREATOR_STYLES.values():
        for term in ("Indian female","curious energetic opening","no music","without adding words"):self.assertIn(term,s)
    self.assertIn("not bookish textbook Hindi",CREATOR_STYLES["hi"])
    self.assertIn("English question and options exactly",CREATOR_STYLES["en_hi"])
    self.assertIn("source-check",SCRIPT_BRIEF.lower())
 def test_formal_script_rejected_before_reservation(self):
    calls=[]
    client=narration.VoiceClient("synthetic-key",free_tier_confirmed=True,reserve_calls=lambda n:calls.append(n))
    with self.assertRaisesRegex(narration.VoiceError,"CREATOR_SCRIPT_BOOKISH"):
        client.generate_many((narration.SpeechPhase("तत्पश्चात हम इस विषय की चर्चा करें।",(),"hi"),))
    self.assertEqual(calls,[]);self.assertEqual(client.attempted,0)
 def test_no_stage_cues_or_technical_term_mutation(self):
    for cue in ("[pause]","[pause 0.5s]"," (whisper) ","(excited)","[  music  ]"):
        with self.assertRaisesRegex(CreatorStyleError,"STAGE_CUE"):
            creator_text_review("देखो "+cue+" यह SpO₂ है।","hi")
    for exact in ("Check pulse oximetry (SpO₂) before documentation.","Calculate (3 + 5) × 2.","Choose option (B)."):
        self.assertFalse(creator_text_review(exact,"en")["rewrite_performed"])
    self.assertFalse(creator_text_review("ये oxygen वाली haemoglobin कितनी light absorb करती है, उसे sensor पढ़ता है।","hi")["rewrite_performed"])
    self.assertFalse(creator_text_review("Identify the word तत्पश्चात in the quoted question.","en")["rewrite_performed"])
 def test_prospective_authoring_request_both_accounts(self):
    source=("Reviewed source fact",)
    stem="Which organ pumps blood?"
    choices=("Heart","Lung","Brain","Kidney")
    qualifiers=("Do not change the supplied qualifier.",)
    for account in ("nursing","exams"):
        request=prepare_script_review(account=account,mode="mcq",source_id="original-source",
            source_facts=source,english_question=stem,english_options=choices,clinical_qualifiers=qualifiers)
        prefix,payload=request.split("\n",1)
        self.assertIn(SCRIPT_BRIEF,prefix)
        self.assertIn("Return a draft only",prefix)
        data=json.loads(payload)
        self.assertEqual((data["account"],data["english_question"],data["english_options"],data["clinical_or_exam_qualifiers"]),
            (account,stem,list(choices),list(qualifiers)))
    with self.assertRaises(CreatorStyleError):
        prepare_script_review(account="exams",mode="carousel",source_id="original-source",source_facts=source)
    with self.assertRaises(CreatorStyleError):
        prepare_script_review(account="nursing",mode="mcq",source_id="original-source",source_facts=source)
if __name__=="__main__":unittest.main()
