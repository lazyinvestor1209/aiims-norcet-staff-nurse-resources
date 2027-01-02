"""PR-only actual independent visual component render. Never a final silent Reel.

No narration, source discovery, service credentials, network post, publish route,
or guessed final VO timing. Only original native geometry, real component frames
and bounded runner-local verification. Exact 15s quiz countdowns are retained,
with question/solution/CTA modules independently reusable after measured speech.
"""
from fractions import Fraction
import argparse, hashlib, io, json, os, re, subprocess, sys, time, zipfile
from pathlib import Path
from PIL import Image,ImageDraw,features
import numpy as np
from gl_hero import Renderer, OUT
import legacy_look as r
from approved_template import F
FPS=30

ROOT=Path(__file__).resolve().parents[2]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def verify_questions():
    # Exact arithmetic, no forced approximate answer. Q2 remains unmarked.
    price=Fraction(100)*(1+Fraction(20,100))*(1-Fraction(20,100))
    decrease=100-price
    work=1/(Fraction(1,12)+Fraction(1,18))
    assert (price,decrease,work)==(96,4,Fraction(36,5))
    assert r.Q1.options[1]=='4% decrease' and r.Q2.options[1]=='7.2 days'
    assert len(set(r.Q1.options))==len(set(r.Q2.options))==4
    assert r.Q1.stem.endswith('?') and r.Q2.stem.endswith('?')
    assert '12 and 18' in r.Q2.stem and 'twenty percent' in r.SCRIPT[0] and 'twelve and eighteen' in r.SCRIPT[2]
    assert 'सही जवाब B है' in r.SCRIPT[1] and '7.2' not in ' '.join(r.SCRIPT)
    assert all('7.2 days' not in x for x in [r.Q1.stem,*r.Q1.options,r.SCRIPT[0],r.SCRIPT[1],r.SCRIPT[3]])
    # Exact normalized stem test against checked-in legacy and reviewed social banks.
    # This is not a claim of full semantic uniqueness across unrelated repositories.
    sys.path.insert(0,str(ROOT/'social_exams'))
    from bank import bank,quality_bank
    norm=lambda s: re.sub(r'\W+',' ',s.casefold()).strip()
    source={norm(x.stem) for x in [*bank(),*quality_bank().values()]}
    assert norm(r.Q1.stem)!=norm(r.Q2.stem) and norm(r.Q1.stem) not in source and norm(r.Q2.stem) not in source
    r.assert_pair()
    return {'source':'original SSC-style practice, no PYQ claim','topics':['Percentage','Time and work'],
            'first_answer':'B / 4% decrease','second_answer_publicly_revealed':False,
            'first_steps':['100 x 1.20 = 120','120 x 0.80 = 96','100 - 96 = 4'],'exact_social_bank_stems_checked':len(source)}
def native_assets(dest):
    OUT.mkdir(exist_ok=True);renderer=Renderer();st=time.monotonic();manifest=[]
    for which in (1,):
        hashes=[]
        for j in range(96):
            im=renderer.frame(which,j/24)
            assert im.mode=='RGBA' and im.size==(672,420)
            a=np.asarray(im)
            assert int(np.max(a[:,:,3]))==255 and int(np.min(a[:,:,3]))==0
            # Scene is actually visible, not a blank GPU framebuffer.
            assert np.count_nonzero(a[:,:,3])>12000
            p=OUT/f'{which}-{j:03}.png';im.save(p);hashes.append(sha(p))
        assert len(set(hashes))>60, 'native loop duplicates or no animation'
        manifest.append({'kind':which,'frames':96,'fps':24,'unique_pngs':len(set(hashes))})
    z=dest/'native-hero-frames.zip'
    with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_STORED) as archive:
        for p in sorted(OUT.glob('*.png')):
            if re.fullmatch(r'1-[0-9]{3}\.png',p.name):archive.write(p,p.name)
    with zipfile.ZipFile(z) as check:
        assert check.testzip() is None and len(check.namelist())==96
    return {'backend':renderer.ctx.info.get('GL_RENDERER','unknown'),'elapsed_seconds':round(time.monotonic()-st,3),
            'loops':manifest,'zip_sha256':sha(z),'zip_bytes':z.stat().st_size}
def encode_component(path,seconds,frame,min_changes):
    n=seconds*FPS;assert isinstance(n,int)
    start=time.monotonic()
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),
        '-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','3','-pix_fmt','yuv420p',
        '-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
    try:
        for i in range(n):
            im=frame(i/FPS)
            assert im.mode=='RGB' and im.size==(1080,1920)
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('component encode failed')
    except BaseException:
        proc.kill();proc.wait();raise
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(path)]))
    streams=probe['streams'];assert len(streams)==1
    v=streams[0];assert v['codec_name']=='h264' and v['codec_type']=='video' and v['width']==1080 and v['height']==1920
    assert v['r_frame_rate']==f'{FPS}/1' and int(v['nb_read_frames'])==n
    assert abs(float(probe['format']['duration'])-seconds)<.045
    # Decode every frame; framemd5 also detects a frozen visual route.
    md5=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v:0','-f','framemd5','-'],text=True)
    decoded=[x.split(',')[-1].strip() for x in md5.splitlines() if x and not x.startswith('#')]
    assert len(decoded)==n and len(set(decoded))>=min_changes, 'frozen component'
    return {'name':path.name,'duration_seconds':seconds,'frames':n,'fps':FPS,'width':1080,'height':1920,
            'unique_decoded_frames':len(set(decoded)),'audio_streams':0,'codec':'h264','sha256':sha(path),
            'bytes':path.stat().st_size,'elapsed_seconds':round(time.monotonic()-start,3)}
def decoded_frame(p,at):
    b=subprocess.check_output(['ffmpeg','-v','error','-ss',str(at),'-i',str(p),'-frames:v','1','-f','image2pipe','-vcodec','png','-'])
    with Image.open(io.BytesIO(b)) as im:return im.convert('RGB').resize((270,480),Image.Resampling.LANCZOS)
def contact(dest,components):
    thumbs=[]
    for name,seconds,samples in components:
        for t in samples:thumbs.append((name,t,decoded_frame(dest/(name+'.mp4'),t)))
    cols=5;h=522;sheet=Image.new('RGB',(cols*270,((len(thumbs)+cols-1)//cols)*h),'#17253B');d=ImageDraw.Draw(sheet)
    for i,(name,t,im) in enumerate(thumbs):
        x=i%cols*270;y=i//cols*h;sheet.paste(im,(x,y))
        d.text((x+6,y+487),f'{name} · {t:g}s',fill='white',font=F(15))
    sheet.save(dest/'INTERNAL-contact.jpg',quality=94)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);args=ap.parse_args()
    dest=args.out.resolve();dest.mkdir(parents=True,exist_ok=False)
    assert features.check_feature('raqm'), 'complex-script shaping missing'
    started=time.monotonic();questions=verify_questions();native=native_assets(dest)
    # Use separate components, not a movie or fabricated narration timeline.
    # Only actual timer duration is semantically fixed; final voice durations
    # determine final composition, which rerenders the same native assets.
    stage=[]
    # Reuse exact previously approved frames without modifying them. Their
    # intended dwell is measured from real speech, so reading/answer/promo
    # are single static PNGs with no invented length. Actual 15s timer is fixed.
    for which in (1,2):
        r.question(which).save(dest/f'q{which}-read-approved.png')
        frames=[r.question(which,n) for n in range(15,0,-1)]
        stage.append((f'q{which}-countdown',15,lambda t,f=frames:f[min(14,int(t))],[0,7,14.75],15))
    r.answer().save(dest/'answer-approved.png')
    r.cta().save(dest/'cta-approved.png')
    # Native 3D calculation illustration, separately held and not substituted
    # for exact approved card. Four independent source modules are not a final
    # speech timeline. Read exact pre-rendered native assets.
    from functools import lru_cache
    @lru_cache(maxsize=96)
    def hero(i):
        with Image.open(OUT/f'1-{i:03}.png') as im:return im.convert('RGBA')
    for i,name in enumerate(['base','rise','fall','answer']):
        stage.append((f'optional-solution-{name}',2,lambda t,k=i:r.math_module(k*2+t,hero(int((k*2+t)*24)%96)),[.5,1.75],12))
    receipts=[]
    # Render always bounded; no credentials, no unbounded scripts.
    for name,secs,fn,at,minimum in stage:
        row=encode_component(dest/(name+'.mp4'),secs,fn,minimum);receipts.append(row);print(json.dumps(row),flush=True)
    contact(dest,[(name,secs,at)for name,secs,fn,at,minimum in stage])
    # Fact/layout and complex text sample, not guessed speech caption timing.
    # Compose exact original approved static card contact as well (no fake duration).
    sheet=Image.new('RGB',(1080,480),'#17253B')
    for i,n in enumerate(['q1-read-approved','answer-approved','q2-read-approved','cta-approved']):
        with Image.open(dest/(n+'.png')) as im:sheet.paste(im.resize((270,480),Image.Resampling.LANCZOS),(i*270,0))
    sheet.save(dest/'INTERNAL-approved-look-contact.jpg',quality=94)
    assert 30==sum(q['duration_seconds'] for q in receipts if q['name'].endswith('countdown.mp4'))
    total=sum(f.stat().st_size for f in dest.iterdir())
    assert total<80_000_000,'bounded artifact exceeded 80 MB'
    summary={'schema':1,'scope':'source-only modular visual components, not finished Reel',
        'user_facing_final':False,'voice_generated':False,'audio_present':False,'publish_allowed':False,
        'provider_calls':0,'meta_calls':0,'question_validation':questions,'native':native,
        'components':receipts,'artifact_bytes':total,'elapsed_seconds':round(time.monotonic()-started,3),
        'commit':os.environ.get('GITHUB_SHA','local'),'run_id':os.environ.get('GITHUB_RUN_ID','local'),
        'contact_sha256':sha(dest/'INTERNAL-contact.jpg'),'approved_look_contact_sha256':sha(dest/'INTERNAL-approved-look-contact.jpg'),'approved_static_frames':[{ 'name':p.name,'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(dest.glob('*-approved.png'))],'unchanged_renderer':'social_exams.reels + social_exams.voice_reels'}
    (dest/'receipt.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    (dest/'sha256.txt').write_text(''.join(f'{sha(p)}  {p.name}\n'for p in sorted(dest.iterdir())if p.is_file() and p.name!='sha256.txt'))
    print('INTERNAL visual-only component receipt:',json.dumps(summary),flush=True)
if __name__=='__main__':main()
