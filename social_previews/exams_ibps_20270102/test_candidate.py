import datetime as dt
import unittest
from dataclasses import replace
from social_previews.exams_ibps_20270102 import candidate as c
from PIL import ImageChops
from unittest.mock import Mock
from urllib.error import HTTPError,URLError
import ssl

def fixture(extra=""):
    rows=[]
    for date,title,host,path in c.ROWS:
        query="?appid=90b1ad7b90550254cc0f88aecc883b22" if host=="ibpsreg.ibps.in" else ""
        rows.append(f'<a href="https://{host}{path}{query}"><div>{date}</div><div>{title}</div></a>')
    return ("<html>"+" ".join(rows)+extra+"</html>").encode()
class CandidateTests(unittest.TestCase):
    def test_exact_manifest_and_current_source(self):
        m=c.manifest();self.assertEqual(m["source_id"],c.SOURCE_ID)
        now=dt.datetime(2027,1,2,4,tzinfo=dt.timezone.utc)
        r=c.current_eligible(now,(),correction_review_passed=True,fetch=lambda _:fixture())
        self.assertEqual(r["normalized_content_sha256"],c.FACTS_SHA);self.assertEqual(r["rows_verified"],2)
        self.assertEqual(r["published_date_ist"],"2026-12-31")
        self.assertNotIn("login.php",str(r))
    def test_fail_closed_date_duplicate_and_correction(self):
        now=dt.datetime(2027,1,2,4,tzinfo=dt.timezone.utc)
        for kwargs in (dict(now=now+dt.timedelta(days=1),previous_identities=(),correction_review_passed=True),
            dict(now=now,previous_identities=(c.IDENTITY,),correction_review_passed=True),
            dict(now=now,previous_identities=(),correction_review_passed=False)):
            with self.assertRaises(c.CandidateError):c.current_eligible(**kwargs,fetch=lambda _:fixture())
        with self.assertRaises(c.CandidateError):c.verify_listing(fixture('<a href="https://www.ibps.in/new">02 Jan 2027 Correction Office Assistants</a>'))
        with self.assertRaises(c.CandidateError):c.verify_listing(fixture('<a href="https://www.ibps.in/new">31 Dec 2026 Corrigendum Office Assistants</a>'))
        with self.assertRaises(c.CandidateError):c.verify_listing(fixture().replace(b"Reserve List for",b"Final Joining for"))
        with self.assertRaises(c.CandidateError):c.verify_listing(fixture().replace(b"ibpsreg.ibps.in",b"ibpsreg.ibps.in.evil.example"))
        with self.assertRaises(c.CandidateError):c.verify_listing(fixture().replace(b"ibpsreg.ibps.in",b"ibpsreg.ibps.in:443"))
        with self.assertRaises(c.CandidateError):c.verify_listing(fixture().replace(b"?appid=",b"?unexpected="))
        with self.assertRaises(c.CandidateError):c.verify_listing(fixture('<a href="https://www.ibps.in/new">Office Assistants corrigendum</a>'))
    def test_safe_source_retries_and_permanent_failures(self):
        def error(status,headers=None):return HTTPError(c.URL,status,"hidden",headers,None)
        for exc,reason,calls in [(error(403),"IBPS_SOURCE_HTTP_403",1),(error(503),"IBPS_SOURCE_HTTP_503",3),
          (error(429,{"Retry-After":"90"}),"IBPS_SOURCE_HTTP_429",1),
          (URLError(ssl.SSLCertVerificationError("hidden")),"IBPS_SOURCE_TLS_UNVERIFIED",1),
          (URLError(TimeoutError()),"IBPS_SOURCE_TIMEOUT",3)]:
            opener=Mock();opener.open.side_effect=exc;pause=Mock()
            with self.assertRaisesRegex(c.CandidateError,reason):c.fetch_listing(c.URL,opener=opener,pause=pause)
            self.assertEqual(opener.open.call_count,calls);self.assertEqual(pause.call_count,calls-1)
        opener=Mock();response=Mock();response.status=200;response.geturl.return_value=c.URL
        response.headers={"Content-Type":"text/html"};response.read.return_value=fixture()
        from unittest.mock import MagicMock
        success=MagicMock();success.__enter__.return_value=response
        opener.open.side_effect=[error(503),success];pause=Mock()
        self.assertEqual(c.fetch_listing(c.URL,opener=opener,pause=pause),fixture())
        pause.assert_called_once_with(1)
    def test_actual_native_frames(self):
        m,frame,r=c.frame_source(720)
        for i in range(5):
            a=frame(i,.1);b=frame(i,.8)
            self.assertEqual(a.size,(720,1280));self.assertIsNotNone(ImageChops.difference(a,b).getbbox())
        self.assertEqual(frame(0,.1).tobytes(),frame(0,.1).tobytes())
        with self.assertRaises(ValueError):frame(5,.1)
if __name__=="__main__":unittest.main()
