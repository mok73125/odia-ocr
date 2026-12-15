import re,glob,unicodedata,collections,numpy as np,sys
n=lambda s:unicodedata.normalize('NFC',s)
P='.'
d=np.load('notes/fontkey/blobs.npz'); meta,cid=d['meta'],d['cid']
src=open('tools/fontkey_check.py',encoding='utf-8').read(); ns={'P':P,'np':np}; exec(src[src.index('bounds_cache = {}'):src.index('flags = 0')],ns); bounds=ns['bounds']
lm={}
for r in open('notes/linemap.tsv').read().splitlines()[1:]:
    pg,la,cr,s=r.split('\t'); lm[(pg,la)]=int(cr.split('-L')[1])
texts={}
for f in glob.glob('witness/Ar/p*.txt'):
    pg=f[-6:-4]
    for l in open(f,encoding='utf-8'):
        m=re.match(r'(L\d+) (.*)',l)
        if m and (pg,m.group(1)) in lm and '{??' not in m.group(2):
            texts[(pg,m.group(1))]=re.sub(r'\{\?([^|}]*)[^}]*\}',r'\1',n(m.group(2)))
for r in open('gold/final.tsv',encoding='utf-8'):
    c=r.split('\t')
    if (c[0],c[1]) in lm: texts[(c[0],c[1])]=n(c[2])
keys=sorted(texts)
CC=[]
for k in keys:
    pg=int(k[0]); ya,yb=bounds(pg)[lm[k]-1]
    CC.append(collections.Counter(int(cid[i]) for i,m in enumerate(meta) if m[0]==pg and ya<=m[2]+m[4]/2<=yb))
cands=set()
for t in texts.values():
    for i in range(len(t)):
        for L in (1,2,3,4): cands.add(t[i:i+L])
cands={c for c in cands if re.fullmatch(r'[଀-୿]+',c)}
T={c:np.array([texts[k].count(c) for k in keys],float) for c in cands}
T={c:v for c,v in T.items() if v.sum()>=3 and v.std()>0}
U=list(T); M=np.array([T[u] for u in U]); Mz=(M-M.mean(1,keepdims=True))/M.std(1,keepdims=True)
rules=[]
for r in open('notes/fontkey/rules.tsv',encoding='utf-8'):
    if r.startswith('#') or not r.strip(): continue
    cl,rd,*_=r.rstrip('\n').split('\t'); rules.append(([int(x.strip().lstrip('C')) for x in cl.split(',')],n(rd).split('|')))
right=tot=top3=0; out=[]
for cl,rd in rules:
    for c in cl:
        x=np.array([cc[c] for cc in CC],float)
        if x.sum()<3 or x.std()==0: continue
        xz=(x-x.mean())/x.std(); r=Mz@xz/len(x); o=np.argsort(-r)[:3]
        near=[i for i in np.argsort(-r)[:15] if r[i]>=r[o[0]]-0.05]; best=U[min(near,key=lambda i:(len(U[i]),-r[i]))]; tot+=1; top3+=any(U[i] in rd for i in near); ok=best in rd; right+=ok
        out.append(f'C{c}: auto {best} (r={r[o[0]]:.2f}; next {U[o[1]]} {r[o[1]]:.2f})  verified {"|".join(rd)}  {"OK" if ok else "X"}')
print(f'lines used {len(keys)}; automatic label = verified reading for {right}/{tot} clusters; verified reading among near-ties for {top3}/{tot}')
print('\n'.join(out))
