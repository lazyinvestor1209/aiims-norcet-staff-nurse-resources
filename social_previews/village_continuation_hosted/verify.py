"""Verify independently rendered hosted chunks, assemble exact visual stream.
No voice, provider, upload API, publish, frozen private media or assets."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parent
def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(1<<20):h.update(b)
    return h.hexdigest()
def probe(p,frames):
    obj=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,codec_type,width,height,r_frame_rate,nb_read_frames,duration:format=duration','-of','json',str(p)]))
    streams=obj.get('streams',[]);require(len(streams)==1,'unexpected extra stream')
    s=streams[0];require((s['codec_type'],s['codec_name'],s['width'],s['height'],s['r_frame_rate'],int(s['nb_read_frames']))==('video','h264',1280,720,'24/1',frames),'visual stream contract mismatch')
    require(abs(float(obj['format']['duration'])-frames/24)<.05,'duration mismatch')
    return obj
def decode(path):
    subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(path),'-map','0:v:0','-f','null','-'],check=True)
def run(root,out):
    root,out=root.resolve(),out.resolve();out.mkdir()
    entries=[]
    for folder in root.iterdir():
        require(folder.is_dir() and not folder.is_symlink(),'unexpected artifact directory')
        r=folder/'receipt.json';v=folder/'chunk.mp4'
        require(r.is_file() and v.is_file() and not r.is_symlink() and not v.is_symlink(),'missing chunk payload')
        receipt=json.loads(r.read_text());entries.append((folder,receipt))
    entries.sort(key=lambda r:r[1]['start'])
    require(len(entries)==4,'must have four committed chunks')
    refs=[];shots=[];scenes=None;checkpoints=[]
    for idx,(folder,r) in enumerate(entries):
        a,b=idx*360,(idx+1)*360
        require((r['start'],r['end'],r['actualFrames'])==(a,b,360),'wrong range')
        require(type(r['uniqueRenderedJpegs']) is int and 2<=r['uniqueRenderedJpegs']<=360,'render frame uniqueness absent')
        require(r['sourceSHA256']==sha(P/'scene.mjs') and r['rendererSHA256']==sha(P/'render.mjs'),'render source drift')
        require(all(r[k] is False for k in ('voice','music','externalClip','publication')),'unexpected production side effect claim')
        spec=r['scene'];require((spec['width'],spec['height'],spec['fps'],spec['duration'],spec['threeRevision'],spec['shadows'])==(1280,720,24,60,'170',True),'wrong native contract')
        if scenes is None:scenes=spec['sceneShots']
        require(spec['sceneShots']==scenes,'different scene timelines')
        v=folder/'chunk.mp4';require(v.stat().st_size==r['outputBytes'] and sha(v)==r['outputSHA256'],'chunk bytes changed')
        probe(v,360)
        copy=out/('part-%02d.mp4'%idx);shutil.copyfile(v,copy);refs.append(copy.name)
        checkpoints.append({'start':a,'end':b,'sha256':sha(copy),'bytes':copy.stat().st_size,'uniqueJpegCount':r['uniqueRenderedJpegs'],'elapsedSec':r['elapsedSec'],'runtime':r['runtime'],'webglRenderer':r['scene']['renderer']})
        for row in r['firsts']:
            i,n=row['frame'],row['file']
            require(type(i) is int and a<=i<b and n==f'shot-{i:04d}.jpg','invalid exact thumbnail reference')
            pic=folder/n;require(pic.is_file() and not pic.is_symlink() and sha(pic)==row['sha256'],'missing thumbnail or byte drift')
            shots.append((i,pic,row['name']))
    listing=out/'concat.txt';listing.write_text(''.join("file '"+x+"'\n" for x in refs))
    final=out/'village-continuation-60s-VISUAL-ONLY.mp4'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','concat','-safe','1','-i',str(listing),'-map','0:v:0','-c','copy','-movflags','+faststart',str(final)],check=True)
    actual=probe(final,1440);decode(final)
    # A contact proof sampled from the actual first rendered frame in each authored shot.
    thumbs=out/'thumbs';thumbs.mkdir()
    for i,pic,name in sorted(shots):shutil.copyfile(pic,thumbs/f'{i:04d}.jpg')
    contact=out/'contact.jpg'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-pattern_type','glob','-i',str(thumbs/'*.jpg'),'-vf','scale=320:180,tile=4x4:padding=2:margin=2','-frames:v','1','-q:v','2',str(contact)],check=True)
    require(contact.stat().st_size>5000,'missing contact sheet')
    black=subprocess.run(['ffmpeg','-hide_banner','-i',str(final),'-an','-vf','blackdetect=d=1:pix_th=0.02:pic_th=0.98','-f','null','-'],capture_output=True,text=True,check=True).stderr
    require('black_start:' not in black,'near-black video segment >1s')
    receipt={'status':'native visual-only checkpoint; not a voiced or approved release','resolution':[1280,720],'actualFrames':1440,'fps':24,'duration':60,
             'sha256':sha(final),'bytes':final.stat().st_size,'contactSHA256':sha(contact),'sceneSourceSHA256':sha(P/'scene.mjs'),
             'rendererSourceSHA256':sha(P/'render.mjs'),'chunks':checkpoints,'nativeSceneShots':scenes,'thumbnailShotFrames':[[i,n] for i,p,n in sorted(shots)],
             'fullDecode':True,'blackSegmentCheck':True,'codecProbe':actual,'voice':False,'music':False,'published':False,
             'limitations':'Original new fictional stylized procedural geometry, visually inspired by private earlier approved baseline; not exact original model or photorealistic. Actual private voice and measured captions/foley require separate assembly and playback review.'}
    (out/'visual-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'frames':receipt['actualFrames'],'seconds':receipt['duration'],'sha':receipt['sha256'],'bytes':receipt['bytes']}))
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
