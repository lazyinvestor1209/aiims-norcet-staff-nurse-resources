import datetime as dt,unittest, socket,ssl
from urllib import error
from hashlib import sha256
from . import candidate as c
from .network import bounded_get,SourceUnavailable
UTC=dt.timezone.utc
class Tests(unittest.TestCase):
 def test_source_and_ledger(self):
  now=dt.datetime(2027,1,2,4,tzinfo=UTC)
  fixture=lambda u:("<main>"+" ".join(c.ANCHORS[u])+"</main>").encode()
  x=c.current_eligible(now,[],correction_review_passed=True,fresh_research_failure="CRPF_LISTING_TIMEOUT",fetch=fixture)
  self.assertEqual(x["fresh_news_status"],"unavailable_not_no_news");self.assertIsNone(x["published_at"]);self.assertIsNone(x["event_at"])
  for blocked in ("CRPF_LISTING_CHANGED_REVIEW_REQUIRED","CRPF_SOURCE_CHANGED_REVIEW_REQUIRED","CRPF_LEDGER_UNAVAILABLE","CRPF_LISTING_REDIRECT_HELD",None):
   with self.assertRaisesRegex(c.CandidateError,"GLOVE_NEWS_RESEARCH"):c.current_eligible(now,[],correction_review_passed=True,fresh_research_failure=blocked,fetch=fixture)
  for id in (c.IDENTITY,c.SOURCE_ID):
   with self.assertRaisesRegex(c.CandidateError,"ALREADY_POSTED"):c.current_eligible(now,[id],correction_review_passed=True,fresh_research_failure="CRPF_LISTING_TIMEOUT",fetch=fixture)
  with self.assertRaisesRegex(c.CandidateError,"CHANGED_REVIEW"):c.current_eligible(now,[],correction_review_passed=True,fresh_research_failure="CRPF_LISTING_TIMEOUT",fetch=lambda u:b"<html>changed</html>")
 def test_network_bounds(self):
  for exc,expected,count in [(error.HTTPError(c.WHO,403,"",{},None),"HTTP_403",1),(error.HTTPError(c.WHO,429,"",{"Retry-After":"3"},None),"HTTP_429",2),(error.HTTPError(c.WHO,429,"",{},None),"RETRY_AFTER_HELD",1),(error.HTTPError(c.WHO,503,"",{"Retry-After":"60"},None),"RETRY_AFTER_HELD",1),(error.HTTPError(c.WHO,503,"",{},None),"HTTP_503",2),(error.URLError(socket.gaierror(socket.EAI_AGAIN,""),),"DNS_TEMPORARY",2),(TimeoutError(),"TIMEOUT",2),(error.URLError(ssl.SSLError()),"TLS_OR_PROTOCOL_INVALID",1)]:
   calls=[]
   def get(*a,**k):calls.append(1);raise exc
   with self.assertRaisesRegex(SourceUnavailable,expected):bounded_get(c.WHO,{c.WHO},"text/html",1024,opener=get,sleep=lambda x:None)
   self.assertEqual(len(calls),count)
 def test_native_motion(self):
  m,f,r=c.frame_source(360)
  for i in range(5):
   a,b=f(i,.2),f(i,.8)
   self.assertEqual(a.size,(360,640));self.assertNotEqual(sha256(a.tobytes()).digest(),sha256(b.tobytes()).digest())
  self.assertTrue(r.get_render)
if __name__=="__main__":unittest.main()
