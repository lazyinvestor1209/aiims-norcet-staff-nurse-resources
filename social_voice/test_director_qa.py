import hashlib
import unittest
from dataclasses import replace
from social_voice.director_qa import *
from social_voice.recurring_budget import prepare_script_review

class DirectorTests(unittest.TestCase):
    def setUp(self):
        self.geo=tuple(Shot(role,"deliberate slow camera","source-correct route reveal",tech,"primary source evidence",True,True)
            for role,tech in (("india_map",("source_map",)),("regional_zoom",("native_terrain",)),("cross_section",("cutaway",))))
        self.text="Look at this. देखो ये कैसे होता है।"
        self.proof=ActualTimeline(7,hashlib.sha256(self.text.encode()).hexdigest(),"a"*64,"b"*64,"c"*64,"actual_asr_verified",True,True,True,True,True,True,True)
        self.sub=(Subtitle(.2,1.3,"Look at this.","Look","white"),Subtitle(1.4,3.6,"देखो ये कैसे होता है।","देखो","mint"))
        self.cues=(SoundCue(4,.15,"pop","answer reveal","d"*64,"original-owned"),)
    def test_actual_author_prompt_both_accounts(self):
        for a in ("exams","nursing"):
            s=prepare_script_review(account=a,mode="concept",source_id="source",source_facts=("source fact",))
            self.assertIn(DIRECTOR_BRIEF,s)
            self.assertIn("native audio/visual review",s)
    def test_geography_order_and_rights(self):
        self.assertFalse(director_plan("exams","india_geography",self.geo,first_map_accurate=True,regional_data_verified=True)["publish_authorized"])
        for s in (self.geo[::-1],(replace(self.geo[0],rights_verified=False),*self.geo[1:]),
                  (*self.geo[:2],replace(self.geo[2],techniques=("physical_interaction",)))):
            with self.assertRaises(ValueError):director_plan("exams","india_geography",s,first_map_accurate=True,regional_data_verified=True)
        with self.assertRaises(ValueError):director_plan("exams","india_geography",self.geo,first_map_accurate=False,regional_data_verified=True)
    def test_no_paragraph_and_future_channels(self):
        with self.assertRaises(ValueError):director_plan("space_research","science",(replace(self.geo[0],on_screen_paragraph=True),self.geo[1]))
        self.assertTrue(director_plan("space_research","science",self.geo)["research_only_channel"])
    def check(self,**kw):
        return review_actual_timeline(**dict({"proof":self.proof,"transcript":self.text,"subtitles":self.sub,"cues":self.cues,
            "speech_windows":((.2,3.6),)},**kw))
    def test_actual_alignment_and_exact_text(self):
        self.assertFalse(self.check()["publish_authorized"])
        for p in (replace(self.proof,timing_method="draft_estimate"),replace(self.proof,actual_listened=False),
                  replace(self.proof,short_footer_only=False),replace(self.proof,actual_mix_reviewed=False)):
            with self.assertRaises(ValueError):self.check(proof=p)
        for sub in ((self.sub[0],replace(self.sub[1],text="ये कैसे होता है।")),
                    (self.sub[0],replace(self.sub[1],end=5)),(replace(self.sub[0],emphasis="unspoken"),self.sub[1])):
            with self.assertRaises(ValueError):self.check(subtitles=sub)
    def test_cue_rights_duck_warning_and_quiz(self):
        for cue in (replace(self.cues[0],rights="unknown"),replace(self.cues[0],at=2),replace(self.cues[0],kind="music")):
            with self.assertRaises(ValueError):self.check(cues=(cue,))
        with self.assertRaises(ValueError):self.check(cues=())
        with self.assertRaises(ValueError):self.check(warning_windows=((3.9,4.5),))
        with self.assertRaises(ValueError):self.check(quiz=True,countdown_15s_verified=True)
        with self.assertRaises(ValueError):self.check(proof=replace(self.proof,duration=20),quiz=True,countdown_15s_verified=True,countdown_windows=((4,19),),cues=(replace(self.cues[0],kind="timer_start"),))
        self.assertTrue(self.check(proof=replace(self.proof,duration=20),quiz=True,countdown_15s_verified=True,single_question_preview=True,countdown_windows=((4,19),),cues=(replace(self.cues[0],kind="timer_start"),))["accepted_receipt"])
        self.assertTrue(self.check(proof=replace(self.proof,duration=40),quiz=True,countdown_15s_verified=True,countdown_windows=((4,19),(22,37)),cues=(replace(self.cues[0],kind="timer_start"),replace(self.cues[0],kind="timer_start",at=22)))["accepted_receipt"])
if __name__=="__main__":unittest.main()
