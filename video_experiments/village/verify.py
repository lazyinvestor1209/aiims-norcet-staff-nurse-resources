import hashlib,json,pathlib,subprocess,os,decimal
from collections import Counter
root=pathlib.Path(os.environ['FRAME_DIR'])
names=sorted(p.name for p in root.glob('sharp_*.png'))
assert names==[f'sharp_{n:03d}.png' for n in range(120)],names
from PIL import Image
hashes=[]
for name in names:
    p=root/name
    with Image.open(p) as image:
        assert image.size==(1280,720) and image.mode=='RGB',name
        image.verify()
    hashes.append(hashlib.sha256(p.read_bytes()).hexdigest())
assert len(set(hashes))==120, 'duplicate frames'
if os.environ.get('VERIFY_ONLY')=='1':
    print('All 120 genuine distinct PNGs verified');raise SystemExit()
movie=root.parent/'village-sharp-native-5s.mp4'
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(movie)]))
v,a=[next(s for s in meta['streams'] if s['codec_type']==typ) for typ in ('video','audio')]
assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_read_frames'])==('h264',1280,720,'24/1','120'),v
assert a['codec_name']=='aac' and a['sample_rate']=='48000',a
assert abs(float(meta['format']['duration'])-5)<0.05
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-f','null','-'],check=True)
metrics=[]
for part in sorted(root.parent.glob('runner-*.txt')):
    metrics.append({'file':part.name,'raw':part.read_text()})
assert len(metrics)==3
receipt={'source':'GitHub Actions standard Linux CPU, PR-only','run_id':os.environ['GITHUB_RUN_ID'],'head_sha':os.environ['HEAD_SHA'],'render_engine':('Blender 4.5.3 Cycles CPU, OIDN, 24 samples, 3 bounces' if os.environ['RENDER_BACKEND']=='official-oidn' else 'Ubuntu packaged Blender Cycles CPU, 24 samples, 3 bounces, FFmpeg nlmeans/unsharp at native resolution; no OIDN'),'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'bytes':movie.stat().st_size,'native_resolution':[1280,720],'fps':24,'real_frames':120,'unique_frame_hashes':len(set(hashes)),'duration_seconds':meta['format']['duration'],'video_codec':v['codec_name'],'audio_codec':a['codec_name'],'speech':False,'sound':'Original procedural foley only, no music','full_decode':'pass','parts':metrics,'frame_sha256':dict(zip(names,hashes))}
(root.parent/'receipt.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps({k:v for k,v in receipt.items() if k not in ('parts','frame_sha256')},indent=2))
