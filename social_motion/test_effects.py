import math
import unittest
from social_motion.effects import RATE, Cue, render_effects, pcm16, accent_progress

def samples(track, a, b):
    return track[round(a*RATE):round(b*RATE)]

class TestEffects(unittest.TestCase):
    def test_seeded_repeatability_and_peaks(self):
        for kind in ("clap", "pop", "impact", "whoosh", "tap", "emphasis"):
            cues = [Cue(kind, .1, .3)]
            a = render_effects(.5, cues)
            b = render_effects(.5, cues)
            self.assertEqual(a.tobytes(), b.tobytes())
            self.assertLess(max(map(abs,a)), .13)
            self.assertGreater(max(map(abs,a)), .01)
            self.assertEqual(len(pcm16(a)), RATE//2)
            self.assertFalse(any(samples(a, 0, .1)))
            self.assertFalse(any(samples(a, .4, .5)))

    def test_timer_boundaries_and_speech_silence(self):
        track = render_effects(5, [Cue("pop", .2, .25), Cue("whoosh", 3.6, .3)],
                               voice=[(.6,1.4),(4.1,4.9)], countdown=(1.5,3.5))
        self.assertFalse(any(samples(track, .6,1.4)))
        self.assertFalse(any(samples(track, 4.1,4.9)))
        self.assertTrue(any(samples(track,1.5,1.545)))
        self.assertTrue(any(samples(track,2.5,2.545)))
        self.assertFalse(any(samples(track, 2.545,3.5)))
        self.assertFalse(any(samples(track, 3.5,3.6)))
        self.assertLess(max(map(abs,track)), .1)

    def test_reject_invalid_and_overlapping_cues(self):
        for cues, voice, countdown in [
            ([Cue("pop", 0,.01)],[],None),
            ([Cue("unknown", .1,.3)],[],None),
            ([Cue("tick", .1,.3)],[],None),
            ([Cue("pop", .1,.3)],[(.39,.6)],None),
            ([Cue("pop", .1,.3)],[],(.2,.5)),
            ([Cue("pop", .1,.3),Cue("clap",.2,.3)],[],None),
            ([],[(.5,1)],(.9,2)),
            ([Cue("pop", 1.9,.3)],[],None)
        ]:
            with self.assertRaises(ValueError):
                render_effects(2, cues, voice, countdown)
        with self.assertRaises(ValueError):
            pcm16([1.2])

    def test_smooth_motion(self):
        p = [accent_progress(i/100,.2,.4) for i in range(100)]
        self.assertEqual(p[0],0)
        self.assertEqual(p[-1],1)
        self.assertTrue(all(a<=b for a,b in zip(p,p[1:])))
        self.assertLess(max(b-a for a,b in zip(p,p[1:])), .04)

if __name__ == "__main__":
    unittest.main()
