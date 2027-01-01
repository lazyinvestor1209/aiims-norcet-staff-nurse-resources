import tempfile
import unittest
from pathlib import Path
import wave
from array import array
from cinematic_mix import Cue, RATE, PEAK, n, synth, mix, metrics, validate, duck_gain, write_wav, read_voice

class CinematicMixTests(unittest.TestCase):
    def test_reproducible_original_nonmusical_families(self):
        for kind,d in (("wind",.4),("insect",.3),("footstep",.22),("cloth",.2),("metal_clink",.3),("bell",.4),("door_creak",.4),("clap",.2),("pop",.2),("whoosh",.2),("impact",.2),("tick",.05)):
            c=Cue(kind,0,d,-18,0,17,"synthetic test")
            first=synth(c);self.assertEqual(first,synth(c))
            self.assertEqual(len(first),n(d));self.assertEqual(first[0],0);self.assertEqual(first[-1],0)
            self.assertGreater(max(map(abs,first)),.1)
    def test_stereo_scene_and_pcm(self):
        cues=(Cue("wind",0,1,-20,-.6,1,"left bed"),Cue("footstep",.3,.25,-12,.7,2,"right step"))
        data,gain=mix(1,cues)
        self.assertEqual(len(data),2*RATE);self.assertTrue(metrics(data)["stereo_different"])
        self.assertLessEqual(max(map(abs,data)),PEAK+1e-6)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"x.wav";write_wav(path,data)
            with wave.open(str(path),"rb") as f:
                self.assertEqual((2,RATE,2,RATE),(f.getnchannels(),f.getframerate(),f.getsampwidth(),f.getnframes()))
            with self.assertRaises(ValueError):write_wav(path,data)
    def test_narration_first_and_unchanged_foreground(self):
        voice=array("f",[.14,.14])*(RATE)
        effect=Cue("wind",0,1,-14,-.3,13,"bed")
        plain,_=mix(1,(effect,))
        mixed,_=mix(1,(effect,),((.2,.8),),voice_pcm=voice)
        protected=range(n(.35)*2,n(.65)*2)
        self.assertLess(sum(abs(mixed[i]-voice[i]) for i in protected),.3*sum(abs(plain[i]) for i in protected))
        only,_=mix(1,(),((0,1),),voice_pcm=voice)
        self.assertEqual(only,voice)
        self.assertLess(duck_gain(.5,((.2,.8),)),.25)
        self.assertEqual(duck_gain(0,((.2,.8),)),1)
    def test_protected_quiz_clock(self):
        with self.assertRaises(ValueError):validate(20,(Cue("pop",1,.2,-17,0,1,"accent"),),((1,2),))
        with self.assertRaises(ValueError):validate(20,(Cue("wind",0,20,-20,0,1,"bed"),),(),(2,17))
        with self.assertRaises(ValueError):validate(20,(Cue("tick",.5,.05,-20,0,1,"outside"),),(),(2,17))
        ticks=tuple(Cue("tick",2+i,.05,-20,0,1+i,"timer") for i in range(15))
        validate(20,ticks+(Cue("pop",18,.2,-20,0,2,"reveal"),),(),(2,17))
        with self.assertRaisesRegex(ValueError,"one exact tick"):
            validate(20,ticks[:-1],(),(2,17))
        with self.assertRaises(ValueError):validate(20,(),(),(2,16))
    def test_fail_closed_no_voice_or_ceiling(self):
        with self.assertRaises(ValueError):mix(1,(),((0,1),))
        with self.assertRaises(ValueError):mix(1,(),((0,1),),voice_pcm=array("f",[.95,.95])*RATE)
        with self.assertRaises(ValueError):validate(1,(Cue("clap",.95,.2,-20,0,1,"overflow"),))
        with self.assertRaises(ValueError):validate(1,(Cue("unknown",0,.2,-20,0,1,"unknown"),))
if __name__=="__main__":unittest.main()
