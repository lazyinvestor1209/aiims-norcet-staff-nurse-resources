import subprocess,json,re,unicodedata,sys,difflib
R=sys.argv[2] if len(sys.argv)>2 else '.'
def git(*a,**k): return subprocess.run(['git','-C',R,*a],capture_output=True,check=True,**k).stdout
blobs={}
for l in git('rev-list','--all','--objects').decode().splitlines():
    p=l.split(' ',1)
    if len(p)==2 and p[1].lower().endswith(('.json','.md','.csv','.txt','.js','.html')): blobs.setdefault(p[0],p[1])
blobs.pop(subprocess.run(['git','hash-object',sys.argv[1]],capture_output=True,check=True).stdout.decode().strip(),None)
data=subprocess.run(['git','-C',R,'cat-file','--batch'],input='\n'.join(blobs).encode(),capture_output=True,check=True).stdout
norm=lambda s:' '.join(re.sub(r'[^\w\u0900-\u097f]+',' ',unicodedata.normalize('NFKC',s).lower()).split())
mask=lambda s:re.sub(r'\d+','#',s)
inv={};i=0
while i<len(data):
    j=data.index(b'\n',i);h,_,n=data[i:j].decode().split();n=int(n)
    for line in data[j+1:j+1+n].decode('utf8','ignore').split('\n'):
        # JSON string fields, else any prose line
        f=re.findall(r'"(?:text|question|stem|q)"\s*:\s*"((?:[^"\\]|\\.)*)"',line) or [line]
        for s in f:
            s=norm(s)
            if 20<len(s)<600: inv.setdefault(s,blobs[h])
    i=j+n+2
print('blobs',len(blobs),'distinct strings',len(inv))
masked={}
for s,p in inv.items(): masked.setdefault(mask(s),(s,p))
index={}
for s in inv:
    for w in set(s.split()): index.setdefault(w,[]).append(s)
for x in json.load(open(sys.argv[1])):
    for s in (norm(x['text']),norm(x['translations']['hi']['text'])):
        if s in inv: print('EXACT',x['id'][-3:],inv[s]);continue
        if mask(s) in masked: print('TEMPLATE',x['id'][-3:],masked[mask(s)]);continue
        cnt={}
        for w in sorted(set(s.split()),key=lambda w:len(index.get(w,[])))[:6]:
            for c in index.get(w,[]): cnt[c]=cnt.get(c,0)+1
        best=max(((difflib.SequenceMatcher(None,mask(s),mask(c)).ratio(),c) for c,k in cnt.items() if k>=3),default=(0,''))
        if best[0]>0.72: print('NEAR',x['id'][-3:],round(best[0],2),best[1][:140],'|',inv[best[1]])
