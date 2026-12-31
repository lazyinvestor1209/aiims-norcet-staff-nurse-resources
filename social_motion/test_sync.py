import array
import math
import unittest
from social_motion.sync import RATE, DURATIONS, VisualEvent, mix_visual_events, thinking_pcm, _bytes, _pcm

class SyncTests(unittest.TestCase):
    def test_all_effects_at_exact_visual_starts(self):
        events=tuple(VisualEvent(kind,(i+1)*RATE) for i,kind in enumerate(DURATIONS))
        dry=_bytes(array.array("h",[0])*(7*RATE))
        mixed,receipt=mix_visual_events(dry,events)
        samples=_pcm(mixed)
        self.assertEqual(len(dry),len(mixed))
        self.assertEqual([r.status for r in receipt],["mixed"]*len(events))
        self.assertEqual(mixed,mix_visual_events(dry,events)[0])
        for e in events:
            stop=e.sample+round(DURATIONS[e.kind]*RATE)
            self.assertFalse(any(samples[e.sample-100:e.sample]))
            self.assertTrue(any(samples[e.sample:stop]))
            self.assertFalse(any(samples[stop:stop+100]))
            self.assertLess(max(map(abs,samples[e.sample:stop])),4200)

    def test_speech_and_noisy_guard_preserved_bit_exact(self):
        source=array.array("h",[0])*(5*RATE)
        for i in range(RATE,2*RATE):
            source[i]=round(1800*math.sin(i*2*math.pi*220/RATE))
        source[3*RATE-10]=80
        input=_bytes(source)
        events=(VisualEvent("impact",RATE),VisualEvent("tap",2*RATE),VisualEvent("pop",3*RATE),
                VisualEvent("whoosh",4*RATE))
        mixed,receipts=mix_visual_events(input,events)
        self.assertEqual([r.status for r in receipts],["speech-or-noise"]*3+["mixed"])
        self.assertEqual(mixed[:8*RATE],input[:8*RATE])
        self.assertEqual(len(input),len(mixed))

    def test_timer_boundaries_overlap_and_unsafe_end(self):
        data=_bytes(array.array("h",[0])*(8*RATE))
        events=(VisualEvent("tap",RATE),VisualEvent("pop",RATE+round(.12*RATE)),VisualEvent("impact",3*RATE),
                VisualEvent("emphasis",6*RATE),VisualEvent("whoosh",round(7.9*RATE)))
        _,receipts=mix_visual_events(data,events,((2*RATE,4*RATE),(5*RATE,7*RATE)))
        self.assertEqual([r.status for r in receipts],["mixed","near-effect","countdown","countdown","out-of-bounds"])
        with self.assertRaises(ValueError):
            mix_visual_events(data,(VisualEvent("tick",0),))
        with self.assertRaises(ValueError):
            mix_visual_events(data,(VisualEvent("pop",RATE),VisualEvent("tap",RATE)))
        with self.assertRaises(ValueError):
            mix_visual_events(data,(),((2*RATE,4*RATE),(3*RATE,7*RATE)))

    def test_original_countdown_soft_and_only_actual_tick_intervals(self):
        pcm=_pcm(thinking_pcm(15))
        self.assertEqual(len(pcm),15*RATE)
        for i in range(15):
            j=i*RATE
            self.assertTrue(any(pcm[j+1440:j+3600]))
            self.assertFalse(any(pcm[j+3600:j+24000]))
            self.assertEqual(any(pcm[j+25440:j+27600]),i>=12)
            self.assertFalse(any(pcm[j+27600:j+48000]))
        self.assertLess(max(map(abs,pcm)),1250)

if __name__=="__main__":
    unittest.main()
