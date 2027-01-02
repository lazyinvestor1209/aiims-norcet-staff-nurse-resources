"""Offline source-only regression for explicit PTS concat and real speech tail QA."""
import json,math,shutil,subprocess,tempfile,unittest
from pathlib import Path
from .compose_hosted_pressure import concat_filter,final_profile,FPS,WIDTH,HEIGHT
def fixture(frames=1200,audio=50.0,container=50.0):
    return {"streams":[{"codec_type":"video","codec_name":"h264","width":WIDTH,"height":HEIGHT,"r_frame_rate":"24/1","nb_frames":str(frames),"duration":str(frames/FPS)},{"codec_type":"audio","codec_name":"aac","sample_rate":"48000","channels":1,"duration":str(audio)}],"format":{"duration":str(container)}}
class Tests(unittest.TestCase):
    def test_exact_profile(self):
        self.assertEqual(final_profile(fixture(),1200,47.748,True)["video_tail_frames_short"],0)
    def test_historical_three_frame_tail_keeps_measured_speech(self):
        p=final_profile(fixture(1197),1200,47.748,True)
        self.assertEqual(p["video_tail_frames_short"],3)
        self.assertAlmostEqual(p["video_seconds"],49.875)
        self.assertTrue(p["tail_tolerance_applied"])
    def test_four_frame_gap_cannot_pass_even_with_audio(self):
        with self.assertRaises(ValueError):final_profile(fixture(1196),1200,47.748,True)
    def test_tail_does_not_allow_truncated_audio_or_speech(self):
        for p,t,decode in [(fixture(1197,audio=49.85),47.748,True),(fixture(1197),49.99,True),(fixture(1197),47.748,False)]:
            with self.subTest(p=p,t=t,decode=decode):
                with self.assertRaises(ValueError):final_profile(p,1200,t,decode)
        p=fixture();p["streams"].pop()
        with self.assertRaises(ValueError):final_profile(p,1200,47.748,True)
    def test_concat_filter_normalizes_each_input_and_exact_tail(self):
        s=concat_filter(1200)
        self.assertEqual(s.count("settb=AVTB"),5)
        self.assertIn("concat=n=5:v=1:a=0",s)
        self.assertIn("trim=end_frame=1200",s)
        self.assertIn("setpts=N/(24*TB)",s)
        self.assertNotIn("shortest",s)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"local FFmpeg fixture optional")
    def test_real_pts_concat_with_fractional_clip_durations(self):
        # Tiny synthetic geometric fixture, no asset/provider/media publication.
        # Deliberately use unequal frame counts and fractional MP4 durations.
        frames=[25,21,24,23,27]
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);files=[]
            for i,n in enumerate(frames):
                v=d/f"shot{i}.mp4";files.append(v)
                subprocess.run(["ffmpeg","-hide_banner","-v","error","-f","lavfi","-i",f"color=c=0x{30+i*15:02x}4050:s=32x56:r=24","-frames:v",str(n),"-c:v","libx264","-pix_fmt","yuv420p",str(v)],check=True,timeout=15)
            out=d/"fixture.mp4";cmd=["ffmpeg","-hide_banner","-v","error","-filter_complex_threads","1"]
            for v in files:cmd+=["-i",str(v)]
            cmd+=["-f","lavfi","-i","anullsrc=r=48000:cl=mono","-filter_complex",concat_filter(sum(frames),caption_file=None),"-map","[outv]","-map","5:a:0","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-t","5",str(out)]
            subprocess.run(cmd,check=True,timeout=30)
            p=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(out)],timeout=15))
            v=next(x for x in p["streams"] if x["codec_type"]=="video");a=next(x for x in p["streams"] if x["codec_type"]=="audio")
            self.assertEqual(int(v["nb_frames"]),sum(frames))
            self.assertAlmostEqual(float(a["duration"]),5,delta=.045)
            subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(out),"-f","null","-"],check=True,timeout=15)
if __name__=="__main__":unittest.main()
