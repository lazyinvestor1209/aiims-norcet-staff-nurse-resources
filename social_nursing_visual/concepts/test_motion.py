"""Offline theory-motion pilot tests, including actual silent motion media fixtures."""
import copy
import io
import json
import math
import re
import shutil
import subprocess
import threading
import unittest
from pathlib import Path
from PIL import ImageChops,ImageFont
from motion import ROOT,validate,contract,timeline,state_at,motion_markers,render_svg
from motion_raster import RasterMotion

class MotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=json.loads((ROOT/"concepts.json").read_text(encoding="utf-8"))
        cls.scenes=json.loads((ROOT/"scenes.json").read_text(encoding="utf-8"))
        cls.html=(ROOT/"preview.html").read_text(encoding="utf-8")
    def test_exact_three_held_reviewed_source_and_diagram_pins(self):
        self.assertEqual(validate(self.manifest,self.scenes),3)
        for record in self.manifest["records"]:
            c=contract(record)
            self.assertEqual((c["voice"],c["language"],c["speech_requests"],c["speed"],c["extra_posts"]),
                             ("Kore","hi",1,1.0,0))
            self.assertEqual(c["lesson_id"],record["canonical_lesson_id"])
        changed=copy.deepcopy(self.manifest);changed["records"][0]["steps"][2]["hi"]="AV node में delay नहीं होता।"
        with self.assertRaises(ValueError):validate(changed,self.scenes)
        changed_scenes=dict(self.scenes);changed_scenes["heart"]+=" "
        with self.assertRaises(ValueError):validate(self.manifest,changed_scenes)
    def test_measured_durations_and_exact_frame_boundaries(self):
        for r in self.manifest["records"]:
            c=timeline(r,53)
            self.assertEqual(c["total_frames"],1650);self.assertEqual(c["hold_frames"],60)
            self.assertEqual(sum(c["stage_frames"]),1590)
            offset=0
            for i,n in enumerate(c["stage_frames"]):
                self.assertEqual(state_at(c,offset),(i,0.0))
                self.assertEqual(state_at(c,offset+n-1),(i,1.0));offset+=n
            self.assertEqual(state_at(c,1649),(4,1.0))
            self.assertEqual(timeline(r,48)["total_frames"],1500)
            self.assertEqual(timeline(r,55)["total_frames"],1710)
            for seconds in (0,47,55.1,60,float("nan")):
                with self.assertRaises(ValueError):timeline(r,seconds)
    def test_all_motion_paths_move_or_pulse_within_view(self):
        for r in self.manifest["records"]:
            for step in r["steps"]:
                a,ra=motion_markers(step,0);b,rb=motion_markers(step,.5)
                self.assertTrue(a!=b or ra!=rb)
                for p in a+b:self.assertTrue(0<=p[0]<=800 and 0<=p[1]<=660)
    def test_exact_preview_frames_and_no_automatic_network_or_voice(self):
        match=re.search(r'<script id="motion-data" type="application/json">(.*?)</script>',self.html,re.S)
        payload=json.loads(match.group(1))
        self.assertEqual(payload["manifest"],self.manifest);self.assertEqual(payload["scenes"],self.scenes)
        self.assertIn("connect-src 'none'",self.html);self.assertIn("requestAnimationFrame",self.html)
        for r in self.manifest["records"]:
            p=payload["plans"][r["id"]]
            self.assertEqual(p["clock"],timeline(r,53))
            self.assertEqual(p["base_frames"],[render_svg(r,self.scenes,i,0) for i in range(5)])
    def test_text_fits_approved_portrait_regions(self):
        fontpath=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        if not fontpath.exists():self.skipTest("Preview font not installed")
        for r in self.manifest["records"]:
            for step in r["steps"]:
                for label,size,maxwidth in [(step["heading"],42,908),(step["cue"],28,858),
                    *((line,35,908) for line in step["caption"])]:
                    with self.subTest(label=label):
                        font=ImageFont.truetype(str(fontpath),size)
                        self.assertLessEqual(font.getlength(label),maxwidth)
    @unittest.skipUnless(shutil.which("inkscape"),"Offline vector rasterizer unavailable")
    def test_motion_raster_all_fifteen_stages_actually_change_pixels(self):
        for r in self.manifest["records"]:
            clock=timeline(r,53);renderer=RasterMotion(r,self.scenes,540)
            start=0
            for i,n in enumerate(clock["stage_frames"]):
                a=renderer.frame(clock,start);b=renderer.frame(clock,start+n//2)
                self.assertEqual(a.size,(540,960))
                self.assertIsNotNone(ImageChops.difference(a,b).getbbox(),f'{r["id"]} stage {i+1}')
                start+=n

    @unittest.skipUnless(shutil.which("inkscape") and shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "Offline media tools unavailable")
    def test_actual_silent_55_second_motion_media_for_all_three(self):
        for record in self.manifest["records"]:
            clock=timeline(record,53);renderer=RasterMotion(record,self.scenes,270)
            args=["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","270x480",
                  "-r","30","-i","pipe:0","-an","-c:v","libx264","-preset","ultrafast","-crf","29",
                  "-pix_fmt","yuv420p","-threads","2","-movflags","frag_keyframe+empty_moov","-f","mp4","pipe:1"]
            proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
            chunks=[]
            def collect():
                for chunk in iter(lambda:proc.stdout.read(65536),b""):chunks.append(chunk)
            reader=threading.Thread(target=collect);reader.start()
            try:
                for i in range(clock["total_frames"]):
                    proc.stdin.write(renderer.frame(clock,i).tobytes())
                proc.stdin.close()
                self.assertEqual(proc.wait(timeout=60),0)
            finally:
                if proc.poll() is None:proc.kill();proc.wait()
                reader.join(timeout=15)
                if proc.stdout:proc.stdout.close()
            data=b"".join(chunks)
            result=subprocess.run(["ffprobe","-v","error","-count_frames","-show_streams","-of","json","pipe:0"],
                       input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True,timeout=45)
            streams=json.loads(result.stdout)["streams"]
            self.assertEqual(len(streams),1)
            video=streams[0]
            self.assertEqual(video["codec_type"],"video")
            self.assertEqual(int(video["nb_read_frames"]),1650)
            self.assertEqual((video["width"],video["height"]),(270,480))
            self.assertEqual(video["avg_frame_rate"],"30/1")
if __name__=="__main__":unittest.main()
