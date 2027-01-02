import io,hashlib,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from urllib import error
import numpy as np
from PIL import Image
from social_previews.exams_rain_shadow_20270102 import terrain_context as t, modular_scene_stage as s

class Response:
    status=200
    def __init__(self,data):self.data=data
    def __enter__(self):return self
    def __exit__(self,*a):pass
    def read(self,n):return self.data[:n]
class Opener:
    def __init__(self,items):self.items=list(items);self.calls=0
    def open(self,*a,**kw):
        self.calls+=1
        x=self.items.pop(0)
        if isinstance(x,Exception):raise x
        return Response(x)
def fixture_png():
    b=io.BytesIO();Image.new("RGB",(256,256),(128,0,0)).save(b,format="PNG");return b.getvalue()
class Tests(unittest.TestCase):
    def test_manifest_and_native_input_exact(self):
        m=s.manifest();self.assertEqual(len(m["sections"]),4);self.assertEqual(m["transcript_sha256"],s.TRANSCRIPT_SHA)
    def test_transient_retry_bounded_and_bytes_pin(self):
        data=fixture_png();pins={k:(hashlib.sha256(data).hexdigest(),len(data)) for k in t.PINNED}
        key=next(iter(pins));transient=error.HTTPError(t.URL,503,"fixture",{},None)
        with patch.object(t,"PINNED",pins):
            op=Opener([transient,data]);self.assertEqual(t.tile_bytes(key,opener=op,sleep=lambda x:None),data);self.assertEqual(op.calls,2)
            op=Opener([b"drift"])
            with self.assertRaisesRegex(t.TerrainError,"TILE_BYTES_DRIFT"):t.tile_bytes(key,opener=op,sleep=lambda x:None)
            self.assertEqual(op.calls,1)
            op=Opener([transient,transient,transient])
            with self.assertRaisesRegex(t.TerrainError,"TILE_HTTP_503"):t.tile_bytes(key,opener=op,sleep=lambda x:None)
            self.assertEqual(op.calls,3)
    def test_synthetic_geometry_frame_and_real_native_encoder(self):
        tiles={k:fixture_png() for k in t.PINNED};pins={k:(hashlib.sha256(v).hexdigest(),len(v)) for k,v in tiles.items()}
        with patch.object(t,"PINNED",pins):
            frame,receipt=t.build_renderer(tiles)
            self.assertEqual(receipt["tiles"][0]["sha256"],next(iter(pins.values()))[0])
            self.assertEqual(frame(0).size,(720,1280))
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/"test.mp4";s.encode(p,3,frame)
                q=s.ffprobe(p,3);self.assertFalse(q["audio"]);self.assertEqual(q["frame_count"],3);self.assertTrue(q["decoded_full"])
                self.assertEqual(s.decoded_frame(p,2).size,(720,1280))
    def test_missing_and_unexpected_scene_set(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"wrong").mkdir()
            with self.assertRaisesRegex(s.RenderError,"CLIP_SET_DRIFT"):s.aggregate(p,p/"out","a"*40)
if __name__=="__main__":unittest.main()
