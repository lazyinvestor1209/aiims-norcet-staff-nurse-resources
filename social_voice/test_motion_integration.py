"""Offline encoded-frame integration tests. No real voice or publishing calls."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from social_visuals.concept_3d import LESSONS, MotionCard, MotionError
from social_voice import narration as voice
from social_voice.motion_admissions import MotionAdmission, apply_reviewed_motion
from social_voice.test_narration import make_wav

RESOLUTION = (270, 480)


class FakeClient:
    def __init__(self, seconds=50):
        self.attempted = 0
        self.seconds = seconds

    def generate_many(self, phases):
        self.attempted += len(phases)
        return [make_wav(self.seconds) for _ in phases]


def fixture(lesson):
    spec = LESSONS[lesson]
    transcript = " ".join(s.explanation for s in spec.scenes)
    counts = tuple(len(s.explanation.split()) for s in spec.scenes)
    admission = MotionAdmission(spec.account, "offline-test-" + lesson, lesson, spec.source,
                                sha256(transcript.encode()).hexdigest(), counts)
    phase = voice.SpeechPhase(transcript, (Image.new("RGB", RESOLUTION, "#102030"),), "en")
    return admission, phase


class MotionIntegrationTests(unittest.TestCase):
    def test_no_admission_does_not_change_topic_or_visuals(self):
        a, phase = fixture("moon-phases")
        self.assertIs(apply_reviewed_motion(phase, account=a.account, source_id=a.source_id, source=a.source), phase)

    def test_wrong_source_or_transcript_fails_closed(self):
        a, phase = fixture("moon-phases")
        with patch("social_voice.motion_admissions.PRODUCTION_ADMISSIONS", {(a.account, a.source_id): a}):
            with self.assertRaisesRegex(MotionError, "IDENTITY_MISMATCH"):
                apply_reviewed_motion(phase, account=a.account, source_id=a.source_id, source="https://example.invalid/")
            with self.assertRaisesRegex(MotionError, "PIN_MISMATCH"):
                apply_reviewed_motion(replace(phase, transcript=phase.transcript+" extra"), account=a.account, source_id=a.source_id, source=a.source)

    def test_unadmitted_or_reordered_motion_never_calls_provider(self):
        a, phase = fixture("moon-phases")
        client = FakeClient()
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)/"out.mp4"
            with patch("social_voice.motion_admissions.PRODUCTION_ADMISSIONS", {(a.account, a.source_id): a}):
                admitted = apply_reviewed_motion(phase, account=a.account, source_id=a.source_id, source=a.source)
                with self.assertRaisesRegex(voice.VoiceError, "MOTION_ADMISSION_INVALID"):
                    voice.assemble_reel((replace(admitted, visual_frames=admitted.visual_frames[::-1]),), out, client, resolution=RESOLUTION)
            with self.assertRaisesRegex(voice.VoiceError, "MOTION_ADMISSION_INVALID"):
                voice.assemble_reel((admitted,), out, client, resolution=RESOLUTION)
            self.assertEqual(client.attempted, 0)
            self.assertFalse(out.exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "local ffmpeg required")
    def test_both_pilots_roundtrip_with_motion_and_original_effect(self):
        for lesson in LESSONS:
            with self.subTest(lesson=lesson):
                a, phase = fixture(lesson)
                client = FakeClient()
                with tempfile.TemporaryDirectory() as td, patch("social_voice.motion_admissions.PRODUCTION_ADMISSIONS", {(a.account, a.source_id): a}):
                    admitted = apply_reviewed_motion(phase, account=a.account, source_id=a.source_id, source=a.source)
                    out, cover = Path(td)/"out.mp4", Path(td)/"cover.jpg"
                    result = voice.assemble_reel((admitted, voice.HoldPhase(phase.visual_frames, 2, "pop")), out, client, cover_path=cover, resolution=RESOLUTION)
                    self.assertEqual(client.attempted, 1)
                    self.assertTrue(50 <= result.seconds <= 60)
                    self.assertEqual(result.motion_receipt.transcript_sha256, a.transcript_sha256)
                    self.assertEqual(result.motion_receipt.lesson, lesson)
                    self.assertEqual(len(result.motion_receipt.frame_counts), 5)
                    self.assertEqual(sum(result.motion_receipt.frame_counts)+60, round(result.seconds*30))
                    self.assertEqual(result.final_effect, "pop")
                    self.assertEqual(result.video_sha256, sha256(out.read_bytes()).hexdigest())
                    self.assertEqual(result.cover_sha256, sha256(cover.read_bytes()).hexdigest())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "local ffmpeg required")
    def test_short_speech_is_held_not_padded(self):
        a, phase = fixture("heart-flow")
        with tempfile.TemporaryDirectory() as td, patch("social_voice.motion_admissions.PRODUCTION_ADMISSIONS", {(a.account, a.source_id): a}):
            admitted = apply_reviewed_motion(phase, account=a.account, source_id=a.source_id, source=a.source)
            out = Path(td)/"out.mp4"
            with self.assertRaisesRegex(voice.VoiceError, "MOTION_CONCEPT_DURATION"):
                voice.assemble_reel((admitted,), out, FakeClient(10), resolution=RESOLUTION)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
