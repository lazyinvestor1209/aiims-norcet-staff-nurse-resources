"""Offline exact numeric-token repair and quota unit tests; no network."""
import copy
import unittest
from ai import (CHECKS,Diagnostic,PRIMARY,LITE,LITE_REVIEW,NUMERIC_REPAIR,
                draft_once,numeric_tokens,prepare)
from bank import Question

Q=Question("fixture-percent","Quantitative Aptitude","What is 12.5% of 80?",("10","12","16","8"),"A",
           "12.5% of 80 is 10 because percent means per hundred.",
           "Check the calculation with 100 as the denominator.",topic="Percentages")
GOOD={"index":1,"stem":"Calculate 12.5% of 80?","explanation":"To find 12.5% of 80, multiply by the percentage. The result is 10."}
BAD={"index":1,"stem":Q.stem,"explanation":"12.5% of 80 equals ten because percent means per hundred."}
REVIEW={"index":1,"answer":"A",**{k:True for k in CHECKS}}

class Fake:
    def __init__(self,replies):self.replies=list(replies);self.calls=[]
    def call(self,model,instructions,records,schema):
        self.calls.append((model,instructions,copy.deepcopy(records)))
        reply=self.replies.pop(0)
        if isinstance(reply,Exception):raise reply
        return reply

class NumericRepairTests(unittest.TestCase):
    def test_exact_digit_tokens_are_field_local(self):
        self.assertEqual(numeric_tokens(Q.stem),{"12.5","80"})
        self.assertEqual(numeric_tokens(Q.explanation),{"12.5","80","10"})
        self.assertEqual(numeric_tokens("No digits here."),set())
        fake=Fake([[GOOD],[REVIEW]])
        generated,writer,reviewer=draft_once(fake,[Q],PRIMARY,LITE)
        self.assertEqual((writer,reviewer),(PRIMARY,LITE))
        self.assertEqual(generated[0].explanation,GOOD["explanation"])
        self.assertNotEqual(generated[0].explanation,Q.explanation)
        self.assertEqual(generated[0].options,Q.options)
        self.assertEqual(generated[0].answer,Q.answer)
        record=fake.calls[0][2][0]
        self.assertEqual(record["required_stem_numeric_tokens"],["12.5","80"])
        self.assertEqual(record["required_explanation_numeric_tokens"],["10","12.5","80"])
        self.assertNotIn("100",record["required_explanation_numeric_tokens"])

    def test_added_removed_changed_or_moved_tokens_rejected_before_review(self):
        for row in (BAD,
                    {**GOOD,"explanation":"12.5% of 80 is 10 and the denominator is 100."},
                    {**GOOD,"stem":"Calculate 12% of 80?"},
                    {**GOOD,"stem":"Calculate 12.5% of 80 to get 10?"},
                    {**GOOD,"explanation":"12.5% of 80 is 10.0, by multiplying the proportion."}):
            fake=Fake([[row]])
            with self.subTest(row=row),self.assertRaises(Diagnostic) as caught:
                draft_once(fake,[Q],PRIMARY,LITE)
            self.assertEqual(caught.exception.code,"NUMERIC_MISMATCH")
            self.assertEqual(len(fake.calls),1)

    def test_observed_server_then_numeric_mismatch_repair_independent_review(self):
        fake=Fake([Diagnostic("HTTP_SERVER"),[BAD],[GOOD],[REVIEW]])
        generated,images,mode,writer,reviewer=prepare([Q],"dummy",True,lambda qs:["rendered"],client_factory=lambda key:fake)
        self.assertEqual((images,mode,writer,reviewer),(["rendered"],"gemini",LITE,LITE_REVIEW))
        self.assertEqual(generated[0].explanation,GOOD["explanation"])
        self.assertEqual([c[0] for c in fake.calls],[PRIMARY,LITE,LITE,LITE_REVIEW])
        self.assertIn(NUMERIC_REPAIR,fake.calls[2][1])
        self.assertNotIn(NUMERIC_REPAIR,fake.calls[0][1])
        self.assertNotIn(NUMERIC_REPAIR,fake.calls[1][1])
        self.assertNotIn("draft_stem",fake.calls[2][2][0])
        self.assertEqual(fake.calls[3][2][0]["draft_explanation"],GOOD["explanation"])

    def test_repair_failure_exact_bank_and_no_unbounded_calls(self):
        fake=Fake([Diagnostic("HTTP_SERVER"),[BAD],[BAD]])
        generated,_,mode,_,_=prepare([Q],"dummy",True,lambda qs:[],client_factory=lambda key:fake)
        self.assertEqual((generated,mode),([Q],"reviewed_bank"))
        self.assertEqual(len(fake.calls),3)
        fake=Fake([Diagnostic("HTTP_SERVER"),[BAD],[GOOD],[{**REVIEW,"no_new_facts":False}]])
        generated,_,mode,_,_=prepare([Q],"dummy",True,lambda qs:[],client_factory=lambda key:fake)
        self.assertEqual((generated,mode),([Q],"reviewed_bank"))
        self.assertEqual(len(fake.calls),4)

    def test_no_numeric_repair_after_non_numeric_failure_or_review(self):
        fake=Fake([Diagnostic("HTTP_SERVER"),Diagnostic("HTTP_QUOTA")])
        _,_,mode,_,_=prepare([Q],"dummy",True,lambda qs:[],client_factory=lambda key:fake)
        self.assertEqual((mode,len(fake.calls)),("reviewed_bank",2))
        fake=Fake([Diagnostic("HTTP_SERVER"),[GOOD],[{**REVIEW,"same_task":False}]])
        _,_,mode,_,_=prepare([Q],"dummy",True,lambda qs:[],client_factory=lambda key:fake)
        self.assertEqual((mode,len(fake.calls)),("reviewed_bank",3))
        self.assertFalse(any(NUMERIC_REPAIR in c[1] for c in fake.calls))

if __name__=="__main__":unittest.main()
