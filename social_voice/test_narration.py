"""Offline narration contract and real ffmpeg timing tests; no external API calls."""
import array
import base64
import hashlib
import io
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import urllib.error
import wave

from PIL import Image
from social_voice import narration as voice


def make_wav(seconds=2.2, *, silent=False, rate=24_000):
    pcm = array.array("h", (
        0 if silent else round(1800 * math.sin(i * 2 * math.pi * 220/rate))
        for i in range(round(seconds*rate))
    ))
    dest = io.BytesIO()
    with wave.open(dest, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm.tobytes())
    return dest.getvalue()


def response(audio=None):
    if audio is None:
        audio = make_wav()
    return json.dumps({
        "status": "completed",
        "steps": [{"type": "model_output", "content": [
            {"type": "audio", "data": base64.b64encode(audio).decode("ascii")}
        ]}],
    }).encode()


class FakeOpener:
    def __init__(self, items, events):
        self.items = list(items)
        self.events = events
        self.requests = []
    def open(self, req, timeout):
        self.requests.append(req)
        self.events.append("request")
        assert timeout == 100
        item = self.items.pop(0)
        if isinstance(item, Exception):
            raise item
        return io.BytesIO(item)


class VoiceTests(unittest.TestCase):
    def client(self, items, *, allow=True, limit=3):
        events = []
        opener = FakeOpener(items, events)
        def reserve(n):
            events.append(("reserve", n))
            return allow
        client = voice.VoiceClient(
            "test-only-value", free_tier_confirmed=True, reserve_calls=reserve,
            call_limit=limit, opener=opener
        )
        return client, opener, events

    def test_exact_same_stock_voice_and_budget(self):
        client, opener, events = self.client([response(), response(), response()])
        texts = ("Read this question with four options.",
                 "यह सही जवाब है और इसका कारण है।",
                 "Choose the option for question two.")
        phases = tuple(voice.SpeechPhase(t, (), lang) for t, lang in zip(texts, ("en", "hi", "en")))
        wav = client.generate_many(phases)
        self.assertEqual(len(wav), 3)
        self.assertEqual(events, [("reserve", 3), "request", "request", "request"])
        self.assertEqual(client.attempted, 3)
        for text, lang, req in zip(texts, ("en", "hi", "en"), opener.requests):
            self.assertEqual(req.full_url, voice.ENDPOINT)
            self.assertEqual(req.get_method(), "POST")
            self.assertEqual(req.get_header("X-goog-api-key"), "test-only-value")
            body = json.loads(req.data)
            self.assertEqual(body["model"], voice.MODEL)
            self.assertEqual(body["generation_config"]["speech_config"], [{"voice": "Kore"}])
            view = body["input"][0]["content"][0]
            self.assertEqual(view["text"], text)
            self.assertEqual(view["annotations"][0]["style"], voice.STYLES[lang])
            self.assertIn("Indian female", view["annotations"][0]["style"])
        self.assertNotIn("test-only-value", json.dumps(json.loads(opener.requests[0].data)))
        with self.assertRaisesRegex(voice.VoiceError, "BUDGET_LIMIT"):
            client.generate_many(phases[:1])
        self.assertIsNone(voice.NoRedirect().redirect_request(None, None, 302, "moved", {}, "https://other.test"))

    def test_mixed_english_hindi_concept_is_one_exact_stock_voice_call(self):
        client, opener, events = self.client([response(make_wav(5))])
        text="Which sea lies west of the Western Ghats? Option A. Arabian Sea. सही जवाब अरब सागर है।"
        phase=voice.SpeechPhase(text, (), "en_hi")
        self.assertEqual(len(client.generate_many((phase,))),1)
        self.assertEqual(events,[("reserve",1),"request"])
        body=json.loads(opener.requests[0].data)
        self.assertEqual(body["generation_config"]["speech_config"],[{"voice":"Kore"}])
        view=body["input"][0]["content"][0]
        self.assertEqual(view["text"],text)
        self.assertEqual(view["annotations"][0]["style"],voice.STYLES["en_hi"])
        self.assertIn("Indian English",voice.STYLES["en_hi"])
        self.assertIn("Hindi",voice.STYLES["en_hi"])

    def test_no_calls_without_free_approval_or_budget(self):
        with self.assertRaisesRegex(voice.VoiceError, "FREE_TIER_CONFIRMATION"):
            voice.VoiceClient("test-only-value")
        client, opener, events = self.client([response()], allow=False)
        phase = voice.SpeechPhase("Read the question to students.", ())
        with self.assertRaisesRegex(voice.VoiceError, "RESERVATION_DENIED"):
            client.generate_many((phase,))
        self.assertEqual(opener.requests, [])
        self.assertEqual(events, [("reserve", 1)])
        client, opener, events = self.client([response()], limit=1)
        with self.assertRaisesRegex(voice.VoiceError, "BUDGET_LIMIT"):
            client.generate_many((phase, phase))
        self.assertEqual(events, [])
        with self.assertRaisesRegex(voice.VoiceError, "TRANSCRIPT_INVALID"):
            client.generate_many((voice.SpeechPhase("Not supported by exam.", (), "jp"),))
        self.assertEqual(events, [])
        with self.assertRaisesRegex(voice.VoiceError, "TRANSCRIPT_INVALID"):
            client.generate_many((voice.SpeechPhase("Read aloud <long pause> hidden markup.", ()),))
        self.assertEqual(events, [])

    def test_no_retry_or_raw_error_on_failure(self):
        error = urllib.error.HTTPError("https://example.test/token",
                                       429, "untrusted details", {}, io.BytesIO(b"secret"))
        client, opener, events = self.client([error, response()])
        p = voice.SpeechPhase("Read the question to students.", ())
        with self.assertRaisesRegex(voice.VoiceError, "^VOICE_QUOTA_EXHAUSTED$"):
            client.generate_many((p,p))
        self.assertEqual(events, [("reserve", 2), "request"])
        self.assertEqual(len(opener.requests), 1)
        self.assertEqual(client.attempted, 1)
        with self.assertRaisesRegex(voice.VoiceError, "BUDGET_LIMIT"):
            client.generate_many((p,))
        other, _, trace = self.client([RuntimeError("private response body token")])
        with self.assertRaisesRegex(voice.VoiceError, "^VOICE_CONNECTION_FAILED$"):
            other.generate_many((p,))
        self.assertEqual(trace, [("reserve", 1), "request"])

    def test_validate_provider_audio(self):
        for bad in (b"not JSON", response(b"not a wav"), response(make_wav(silent=True)),
                    response(make_wav()[:-90]), response(make_wav(seconds=0.2)),
                    json.dumps({"status":"failed","error":{"private":"do not expose"}}).encode()):
            with self.subTest(bad=bad[:20]):
                client, _, events = self.client([bad])
                with self.assertRaisesRegex(voice.VoiceError, "^VOICE_RESPONSE_INVALID$"):
                    client.generate_many((voice.SpeechPhase("Read the question to students.", ()),))
                self.assertEqual(events, [("reserve", 1), "request"])
        client, _, _ = self.client([response(make_wav(seconds=1))])
        with self.assertRaisesRegex(voice.VoiceError, "^VOICE_RESPONSE_INVALID$"):
            client.generate_many((voice.SpeechPhase("A long transcript with many words is definitely being omitted here.", ()),))

    def test_original_tick_windows(self):
        pcm = array.array("h")
        pcm.frombytes(voice._countdown_pcm())
        self.assertEqual(len(pcm), 15 * voice.RATE)
        for n in range(15):
            early = pcm[round((n+.03)*voice.RATE):round((n+.105)*voice.RATE)]
            quiet = pcm[round((n+.2)*voice.RATE):round((n+.5)*voice.RATE)]
            extra = pcm[round((n+.53)*voice.RATE):round((n+.6)*voice.RATE)]
            self.assertGreater(max(map(abs, early)), 100)
            self.assertFalse(any(quiet))
            self.assertEqual(any(extra), n >= 12)

    def test_preflight_bad_frame_or_shape_blocks_provider(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"reel.mp4"
            client, _, events = self.client([response()])
            s = voice.SpeechPhase("Here are the four options.", (Image.new("RGB",(180,320)),))
            countdown = voice.CountdownPhase((Image.new("RGB",(180,320)),)*14)
            with self.assertRaisesRegex(voice.VoiceError, "ORDER_INVALID"):
                voice.assemble_reel((s,countdown,s),p,client,resolution=(180,320))
            with self.assertRaisesRegex(voice.VoiceError, "COUNTDOWN_INVALID"):
                voice.assemble_reel((s,countdown,s),p,client,resolution=(180,320),allow_single_question_preview=True)
            s = voice.SpeechPhase("Here are the four options.", (Image.new("RGB",(20,20)),))
            with self.assertRaisesRegex(voice.VoiceError, "FRAME_INVALID"):
                voice.assemble_reel((s,), p, client, resolution=(180,320))
            s = voice.SpeechPhase("Here are the four options.", (Image.new("RGB",(180,320)),),visual_cues=("tick",))
            with self.assertRaisesRegex(voice.VoiceError, "VISUAL_CUES_INVALID"):
                voice.assemble_reel((s,), p, client, resolution=(180,320))
            self.assertFalse(p.exists())
            self.assertEqual(events, [])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg and ffprobe required")
    def test_real_assembly_with_timers_after_speech(self):
        res = (180,320)
        card=lambda colour: Image.new("RGB",res,colour)
        s1=voice.SpeechPhase("Here are the four options.", (card("red"),), speed=1)
        timer=voice.CountdownPhase(tuple(card("blue") for _ in range(15)))
        s2=voice.SpeechPhase("This is the correct explanation.", (card("green"),card("purple")), speed=1)
        s3=voice.SpeechPhase("Choose the next answer yourself.", (card("yellow"),), speed=1)
        client, opener, events = self.client([response(),response(),response()])
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"reel.mp4"
            cover=Path(td)/"cover.jpg"
            result=voice.assemble_reel((s1,timer,s2,s3,timer),p,client,cover_path=cover,resolution=res)
            self.assertEqual((result.model,result.voice,result.speech_requests),(voice.MODEL,"Kore",3))
            self.assertEqual(result.phase_seconds[1],15)
            self.assertEqual(result.phase_seconds[-1],15)
            self.assertGreaterEqual(result.phase_seconds[0],2)
            self.assertGreaterEqual(result.phase_seconds[2],4)
            self.assertEqual(result.video_sha256, hashlib.sha256(p.read_bytes()).hexdigest())
            self.assertEqual(result.cover_sha256, hashlib.sha256(cover.read_bytes()).hexdigest())
            self.assertEqual(len(result.speech_receipts),3)
            self.assertEqual(events,[("reserve",3),"request","request","request"])
            qdur,_,adur,q2dur,_=result.phase_seconds
            # Check actual decoded card colour AFTER the appropriate boundary,
            # with tolerance for YUV conversion.
            def pixel(t):
                raw=subprocess.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(p),
                                             "-frames:v","1","-vf","scale=1:1","-f","rawvideo",
                                             "-pix_fmt","rgb24","-"],timeout=20)
                return tuple(raw[:3])
            self.assertGreater(pixel(.4)[0],200)
            self.assertGreater(pixel(qdur+.4)[2],200)
            self.assertGreater(pixel(qdur+15+.4)[1],90)
            self.assertGreater(pixel(qdur+15+adur+.4)[0],200)
            self.assertGreater(pixel(qdur+15+adur+q2dur+.4)[2],200)
            decoded=array.array("h")
            decoded.frombytes(subprocess.check_output([
                "ffmpeg","-v","error","-i",str(p),"-f","s16le",
                "-ac","1","-ar",str(voice.RATE),"-"
            ],timeout=30))
            def rms(start,end):
                part=decoded[round(start*voice.RATE):round(end*voice.RATE)]
                return math.sqrt(sum(n*n for n in part)/len(part))
            # Tick, then quiet within each countdown; off exactly outside.
            self.assertGreater(rms(qdur+.04,qdur+.095),100)
            self.assertLess(rms(qdur+.2,qdur+.45),25)
            second_start=qdur+15+adur+q2dur
            self.assertGreater(rms(second_start+.04,second_start+.095),100)
            self.assertLess(rms(second_start+.2,second_start+.45),25)
            self.assertTrue(p.is_file())
            self.assertTrue(cover.is_file())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg and ffprobe required")
    def test_sound_events_use_actual_frame_and_pcm_not_speech_weights(self):
        res=(180,320)
        frame=Image.new("RGB",res)
        phase=voice.SpeechPhase("Here are the four options.", (frame,frame), speed=1,
                                visual_cues=("pop","impact"))
        hold=voice.HoldPhase((frame,),seconds=2,visual_cue="whoosh")
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/"reel.mp4"
            client,_,events=self.client([response(make_wav(1.2))])
            result=voice.assemble_reel((phase,hold),out,client,resolution=res)
            self.assertEqual(result.phase_seconds,(4,2))
            self.assertEqual(result.speech_requests,1)
            self.assertEqual(events,[("reserve",1),"request"])
            self.assertEqual([(r.kind,r.sample,r.status) for r in result.sound_events],[
                ("pop",0,"speech-or-noise"),("impact",2*voice.RATE,"mixed"),
                ("whoosh",4*voice.RATE,"mixed")])
            decoded=array.array("h")
            decoded.frombytes(subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-f","s16le",
                "-ac","1","-ar",str(voice.RATE),"-"],timeout=30))
            self.assertLess(max(map(abs,decoded)),32000)
            for start in (2,4):
                self.assertGreater(max(map(abs,decoded[round((start+.015)*voice.RATE):round((start+.15)*voice.RATE)])),100)
                self.assertLess(max(map(abs,decoded[round((start+.5)*voice.RATE):round((start+.9)*voice.RATE)])),25)

    def test_partial_provider_output_never_creates_reel(self):
        res=(180,320)
        frame=Image.new("RGB",res)
        s1=voice.SpeechPhase("Here are the four options.", (frame,))
        s2=voice.SpeechPhase("This is the correct explanation.", (frame,))
        countdown=voice.CountdownPhase((frame,)*15)
        client, opener, events=self.client([response(),b"malformed"])
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/"reel.mp4"
            cover=Path(td)/"cover.jpg"
            with self.assertRaisesRegex(voice.VoiceError, "RESPONSE_INVALID"):
                voice.assemble_reel((s1,countdown,s2),out,client,cover_path=cover,
                                    resolution=res,allow_single_question_preview=True)
            self.assertFalse(out.exists())
            self.assertFalse(cover.exists())
            self.assertEqual(events,[("reserve",2),"request","request"])


if __name__ == "__main__":
    unittest.main()
