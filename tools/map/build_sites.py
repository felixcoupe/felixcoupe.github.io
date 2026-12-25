"""Rebuild the data centre map's site list from its open sources.
Usage: python3 tools/map/build_sites.py SRC OUT TODAY [--check]
SRC holds the freshly fetched sources (README.md says where from). A CSV may also be a web_fetch result saved as JSON.
Writes sites.json, links.json and buildings.json to OUT and prints what changed. --check prints without writing."""
import json,math,re,csv,io,sys,os,collections,unicodedata,hashlib
SRC,OUT,TODAY=sys.argv[1].rstrip('/')+'/',sys.argv[2].rstrip('/')+'/',sys.argv[3];HERE=os.path.dirname(os.path.abspath(__file__))+'/'
def text(n):
    t=open(SRC+n,encoding='utf-8').read()
    if t.lstrip().startswith('{"extract_id"') or '"full_content"' in t[:100000] and t.lstrip().startswith('{'): t=json.loads(t)['results'][0]['full_content']
    return t
rows=lambda n:list(csv.DictReader(io.StringIO(text(n))))
NE=json.load(open(HERE+'natural-earth.json'));EX=json.load(open(HERE+'osm-extra.json'));ED=json.load(open(HERE+'edits.json'))
C=[(n,min(p[0] for p in q[0]),min(p[1] for p in q[0]),max(p[0] for p in q[0]),max(p[1] for p in q[0]),q) for n,q in NE['countries']]
def inr(x,y,r):
    c=False;j=len(r)-1
    for i in range(len(r)):
        (xi,yi),(xj,yj)=r[i][:2],r[j][:2]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:c=not c
        j=i
    return c
def country(la,lo):
    for n,a,b,c,d,q in C:
        if a<=lo<=c and b<=la<=d and inr(lo,la,q[0]) and not any(inr(lo,la,h) for h in q[1:]): return n
    best=(9,None)
    for n,a,b,c,d,q in C:
        if a-1<lo<c+1 and b-1<la<d+1:
            for x,y in q[0]:
                e=math.hypot((x-lo)*math.cos(la*.01745),y-la)
                if e<best[0]:best=(e,n)
    return best[1]
P=collections.defaultdict(list)
for p in NE['places']: P[(int(p[0]//2),int(p[1]//2))].append(p)
def km(a,b,c,d): return 6371*2*math.asin(math.sqrt(math.sin((c-a)*.00872665)**2+math.cos(a*.0174533)*math.cos(c*.0174533)*math.sin((d-b)*.00872665)**2))
def city(la,lo):
    b=(1e9,None)
    for i in range(int(la//2)-1,int(la//2)+2):
        for j in range(int(lo//2)-2,int(lo//2)+3):
            for p in P.get((i,j),[]):
                d=km(la,lo,p[0],p[1]);s=(d+4)/max(1,math.log10(p[3])-2.4)**1.25
                if s<b[0]:b=(s,p,d)
    return b[1:] if b[1] else (None,None)
OPS=[(r'amazon|^aws|\baws\b','Amazon Web Services'),(r'microsoft|\bmsft\b|^azure','Microsoft'),(r'^google|google (llc|cloud|data)','Google'),(r'^meta\b|facebook','Meta'),(r'equinix','Equinix'),(r'digital realty|interxion|teraco','Digital Realty'),(r'^oracle','Oracle'),(r'^apple','Apple'),(r'\bntt\b','NTT'),(r'cyrusone','CyrusOne'),(r'vantage','Vantage'),(r'\bqts\b|quality tech','QTS'),(r'ovh','OVHcloud'),(r'hetzner','Hetzner'),(r'iron mountain','Iron Mountain'),(r'cologix','Cologix'),(r'coresite','CoreSite'),(r'stack infra','STACK Infrastructure'),(r'aligned','Aligned'),(r'edgeconnex','EdgeConneX'),(r'global switch','Global Switch'),(r'colt','Colt'),(r'telehouse|kddi','Telehouse'),(r'nextdc','NextDC'),(r'airtrunk','AirTrunk'),(r'^gds|万国数据','GDS'),(r'alibaba|阿里','Alibaba'),(r'tencent|腾讯','Tencent'),(r'huawei|华为','Huawei'),(r'china mobile|中国移动','China Mobile'),(r'china telecom|中国电信','China Telecom'),(r'china unicom|中国联通','China Unicom'),(r'flexential','Flexential'),(r'databank','DataBank'),(r'cyxtera|centersquare','Centersquare'),(r'lumen|centurylink|level ?3','Lumen'),(r'verizon','Verizon'),(r'at&t','AT&T'),(r'tierpoint','TierPoint'),(r'switch\b(?!.*global)','Switch'),(r'sabey','Sabey'),(r'telstra','Telstra'),(r'orange','Orange'),(r'data4','Data4'),(r'atnorth','atNorth'),(r'bulk','Bulk'),(r'green mountain','Green Mountain'),(r'princeton digital','Princeton Digital'),(r'st telemedia|stt ?gdc','STT GDC'),(r'keppel','Keppel'),(r'ibm','IBM'),(r'xai|spacexai','SpaceXAI'),(r'coreweave','CoreWeave'),(r'\beir\b','Eir')]
def op(o,n):
    for t in (o,n):
        for r,v in OPS:
            if t and re.search(r,t.lower()):return v
    return o.strip()
NO=re.compile(r'akshaya|e-?seva|community (information|centre)|cyber ?(cafe|café|zone)|internet ?(cafe|café|és)|print|photocopy|csc\b|jan seva|computer (shop|training|cent)|mobile shop|xerox|कंप्यूटर|warnet|seva kendra|common service',re.I)
j=json.load(open(SRC+'osm.json'));out=[]
for sid,la,lo,n,o,mw in j['features']:
    if NO.search(n+' '+o) or (sid[0]=='n' and not o and not n): continue
    out.append(dict(id=sid,la=la,lo=lo,n=n.strip(),o=op(o,n),mw=mw,ai='',src='osm'))
ep={r['Name']:r for r in rows('epoch.csv')};own={'SpaceXAI':'SpaceXAI','Amazon':'Amazon Web Services'};known=[]
for l in open(HERE+'epoch-coords.txt').read().strip().split('\n'):
    n,mw,ow,us,at,cc,la,lo=l.split('|');la=float(la);lo=float(lo);known.append(n)
    live=[r for k,r in ep.items() if k==n or k.lower().endswith(' '+n.lower()) or n.lower()==k.lower()];mw=float(live[0]['Current power (MW)'] or 0) if len(live)==1 else float(mw or 0)
    t=own.get(ow,ow)
    if not mw: out.append(dict(id='e'+n,la=la,lo=lo,n=n,o=t,mw=None,ai=us,src='epoch',b=1,at=at));continue
    c=[s for s in out if s['src']=='osm' and km(la,lo,s['la'],s['lo'])<14 and (t and s['o']==t or n.split()[0].lower() in s['n'].lower() or any(w in s['n'].lower() for w in n.lower().split() if len(w)>5))]
    if c:
        s=min(c,key=lambda s:(0 if n.lower() in s['n'].lower() else 1,km(la,lo,s['la'],s['lo'])));s.update(n=n,mw=mw,ai=us or 'x',at=at)
        if t:s['o']=t
    else: out.append(dict(id='e'+n,la=la,lo=lo,n=n,o=t,mw=mw,ai=us or 'x',src='epoch',at=at))
nz=lambda t:re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFD',(t or '').lower()).encode('ascii','ignore').decode())
STOP=set('data centre center centers centres datacenter datacentre the of and campus site building phase project proposed new inc llc ltd park dc de amazon web services microsoft google meta equinix digital realty for in at'.split())
tok=lambda t:{w for w in nz(t).split() if len(w)>2 and w not in STOP}
for s in out: s['st']=1 if s.get('b') else 0;s['yr']=0;s['ex']=0;s['an']=0;s['u']='';s['ap']=0
idx=collections.defaultdict(list)
def put(s): idx[(round(s['la']*20),round(s['lo']*20))].append(s)
for s in out: put(s)
def near(la,lo,r=1):
    a,b=round(la*20),round(lo*20)
    for i in range(a-r,a+r+1):
        for j in range(b-r,b+r+1): yield from idx[(i,j)]
yr=lambda t:(lambda v:v if v>=1985 else 0)(int(str(t)[:4]) if re.match(r'^(19|20)\d\d',str(t or '')) else 0)
stat=collections.Counter()
def clean(o):
    o=re.sub(r'\s*\(.*?\)','',o or '');o=re.split(r'\s*[;/|]\s*| and its | via | through ',o)[0].strip(' ,');return '' if re.match(r'^(null|unknown|undisclosed|not disclosed|unnamed|tbd|n/?a|none|confidential)',o,re.I) else o[:60]
hash_=lambda t:int(hashlib.md5(t.encode()).hexdigest()[:12],16)
def feed(name,own,la,lo,st,mw,y,ex,an,url,src,approx=0,add=1):
    o=op(clean(own),name) if own else op('',name) if any(re.search(r,name.lower()) for r,_ in OPS) else ''
    if NO.search(name): return
    same=lambda s:s['o'] and o and (nz(s['o'])[:9]==nz(o)[:9])
    best=None
    for s in near(la,lo):
        d=km(la,lo,s['la'],s['lo'])*1000;t=tok(name)&tok(s['n'])
        if (s['st']==0)!=(st==0) and not (t and d<1500 and s['src']!='osm'): continue
        lim=260 if same(s) or not s['o'] or not o else 90
        if same(s) and t: lim=1500
        elif len(t)>=2: lim=1200
        if s.get('src2')==src and nz(s['n'])!=nz(name): lim=min(lim,25)
        if d<lim and (best is None or d<best[0]): best=(d,s)
    if best:
        s=best[1];stat[src,'match']+=1
        if y and not s['yr']: s['yr']=y
        if ex and not s['ex']: s['ex']=ex
        if an and not s['an']: s['an']=an
        if not s['n'] and name: s['n']=name
        if not s['o'] and o: s['o']=o
        if not s['mw'] and mw and st==0: s['mw']=mw
        if not s['u']: s['u']=url
        if s['st'] and st and s['src']!='osm': s['st']=min(s['st'],st)
        s['src2']=src;return
    if not add: stat[src,'skipped']+=1;return
    s=dict(id=src+format(abs(hash_(name+str(la)))%16**7,'x'),la=la,lo=lo,n=name,o=o,mw=mw,ai='',src=src,src2=src,st=st,yr=y,ex=ex,an=an,u=url,ap=approx);out.append(s);put(s);stat[src,'new',st]+=1
flo=lambda v:float(v) if v else None
for s in out:
    t=EX['tags'].get(s['id'][1:]) if s['src']=='osm' else None
    if t:
        if t.get('y',9999)<=int(TODAY[:4]): s['yr']=t['y']
        elif t.get('y'): s['ex']=t['y']
        s['st']=t.get('st',s['st'])
tl=collections.defaultdict(list)
for x in rows('epoch-timelines.csv'): tl[x['Data center'].lower()].append((x['Date'],float(x['Power (MW)'] or 0)))
ek={k:min([d for d,p in v if p>0],default='') for k,v in tl.items()}
for s in out:
    if s.get('at'):
        c=[k for k in ek if s['n'].lower() in k or k in s['n'].lower() or tok(s['n']) and tok(s['n'])<=tok(k)]
        if c and ek[c[0]]:
            y=int(ek[c[0]][:4])
            if s['st']==0 and y<=int(TODAY[:4]): s['yr']=y
            elif s['st']: s['ex']=y
ST={'running':0,'under construction':1,'approved':2,'permitted':2,'announced':3,'in permitting':3}
for x in rows('europe.csv'):
    if x['status'] in ST and x['lat']: feed(x['name'],x['company'],float(x['lat']),float(x['lon']),ST[x['status']],flo(x['mw']) if x['mw_covers_several_sites']!='True' else None,yr(x['running_since']),yr(x['expected_opening_year']),yr(x['first_dated']) if ST[x['status']] and not x['note'] else 0,x['sources'].split(' ')[0].split(';')[0],'eu')
dec=lambda t:len(t.split('.')[1]) if '.' in t else 0
for x in rows('us.csv'):
    if x['status'] in ST and x['lat']:
        st=ST[x['status']];big=flo(x['mw']) or 0
        if st==0 and any(s.get('at') and s['st']==0 and km(s['la'],s['lo'],float(x['lat']),float(x['lon']))<18 and tok(s['n'])&tok(x['name']) for s in out if s['ai']): continue
        sm=yr(x['running_since']);feed(x['name'],x['company'],float(x['lat']),float(x['lon']),st,big if big and 'epoch.ai' not in x['sources'] and not (st==0 and big>400) else None,sm,yr(x['expected_opening_year']),yr(x['first_dated']) if st and not x['note'] else 0,x['sources'].split(' ')[0].split(';')[0],'us',1 if st and min(dec(x['lat']),dec(x['lon']))<5 else 0)
SA={'operational':0,'partially_operational':0,'completed':0,'commissioning':1,'announced':3,'proposed':3,'permitted':2}
EU=set('GB IE FR DE ES IT NL BE LU CH AT PT DK SE NO FI IS PL CZ SK HU RO BG GR HR SI RS EE LV LT MT CY UA AL BA MK ME MD'.split())
for x in rows('atlas.csv'):
    q=x['last_observed_physical_status']
    if q=='cancelled' or x['country_iso_a2'] in EU|{'US'}: continue
    st=SA.get(q,1);r=json.loads(x['role_claims_json'] or '[]');own=next((c['party'] for k in('operator','owner','developer') for c in r if c['role']==k),x['operator'] or x['owner']);n=re.split(r'\s+[—–]\s+| - existing',x['name'])[0]
    mw=None
    for d in json.loads(x['project_details_json'] or '[]'):
        for t in d.get('record',{}).get('metrics',[]):
            if t.get('metric')=='power_capacity' and t.get('unit')=='MW' and t.get('applies_to') in('campus','project') and (st or str(t.get('basis','')).startswith('operat')): mw=max(mw or 0,t['value'])
    feed(n,own,float(x['latitude']),float(x['longitude']),st,mw,0,0,0,x['status_source_url'],'at',1 if x['geometry_use_scope'] in('locality_context','admin1_context','admin2_context','approximate_site_locator') else 0)
gone={s['id'] for s in out if s.get('b') and any(t is not s and t['st'] and t['src'] in('us','eu') and km(s['la'],s['lo'],t['la'],t['lo'])<60 and tok(s['n'])&tok(t['n']) for t in out)}
out=[s for s in out if s['id'] not in gone]
# hand edits, each with a source: {"set":{"<id>":{"st":0,"yr":2027,"u":"https://..."}},"add":[{...}]}. "drop":true removes a site.
F0={'n','o','mw','st','yr','ex','an','u','la','lo','ap','drop'};left=dict(ED['set'])
for s in out:
    e=left.pop(s['id'],None)
    if e: s.update({k:v for k,v in e.items() if k in F0})
out=[s for s in out if not s.get('drop')]
for e in ED['add']: out.append(dict(dict(mw=None,ai='',src='add',st=3,yr=0,ex=0,an=0,u='',ap=0),**e))
if left: print('EDITS WITH NO MATCHING SITE:',list(left))
T={'op':[''],'ct':[''],'cc':['']};R=[];B=[];CN={'Russian Federation':'Russia','Republic of Korea':'South Korea'}
def ix(k,v):
    v=re.sub(r'\s+',' ',v or '');t=T[k]
    if v not in t: t.append(v)
    return t.index(v)
for i,s in enumerate(out):
    s['cc']=country(s['la'],s['lo']);c,d=city(s['la'],s['lo']);n=re.sub(r'\s+',' ',s['n']);n='' if n==s['o'] else n;o=EX['outlines'].get(s['id'])
    if o: B.append([i,o[0],o[1]])
    R.append([s['id'],round(s['la'],5),round(s['lo'],5),n[:110],ix('op',s['o']),ix('ct',c[2] if c else ''),ix('cc',CN.get(s['cc'],s['cc'])),round(d) if d else 0,round(s['mw'],1) if s['mw'] else 0,(1 if s['ai'] else 0)|(4 if s['src']=='epoch' or s.get('at') else 0)|(8 if s['ap'] else 0)|(16 if s['src']=='osm' else 0),o[2] if o else 0,s['ai'] if s['ai'] not in('x','') else '',s['st'],s['yr'],s['ex'] if s['st'] else 0,s['an'] if s['st'] else 0])
new={'date':TODAY,**T,'s':R};old=json.load(open(OUT+'sites.json'));nm=lambda D,r:(r[3] or D['op'][r[4]] or r[0])+' | '+D['op'][r[4]]+' | '+D['cc'][r[6]];ST_=['running','being built','approved','proposed']
a={r[0]:r for r in old['s']};b={r[0]:r for r in R};cnt=lambda D:collections.Counter(ST_[r[12]] for r in D['s'])
print('SITES',len(a),'->',len(b),dict(cnt(old)),'->',dict(cnt(new)))
add=[k for k in b if k not in a];rem=[k for k in a if k not in b];ch=[k for k in b if k in a and a[k][12]!=b[k][12]]
print('NEW',len(add));[print('  +',k,nm(new,b[k]),ST_[b[k][12]]) for k in add[:60]]
print('GONE',len(rem));[print('  -',k,nm(old,a[k]),ST_[a[k][12]]) for k in rem[:60]]
print('STATUS CHANGED',len(ch));[print('  *',k,nm(new,b[k]),ST_[a[k][12]],'->',ST_[b[k][12]]) for k in ch[:80]]
miss=[k for k in ep if not any(tok(k)&tok(n) or n.lower() in k.lower() or k.lower() in n.lower() for n in known)];print('EPOCH SITES WITHOUT COORDINATES (add a line to epoch-coords.txt):',miss)
ie=sum(1 for r in R if T['cc'][r[6]]=='Ireland');bad=[]
if len(b)<len(a)*.93: bad.append('more than 7% of sites vanished')
if ie<100: bad.append('Ireland fell to %d'%ie)
if sum(1 for r in R if r[13])<1200: bad.append('opening years fell')
if bad: print('NOT WRITTEN:',bad);sys.exit(1)
if '--check' in sys.argv: sys.exit()
json.dump(new,open(OUT+'sites.json','w'),ensure_ascii=False,separators=(',',':'));json.dump(B,open(OUT+'buildings.json','w'),separators=(',',':'));json.dump({s['id']:s['u'] for s in out if str(s['u']).startswith('http')},open(OUT+'links.json','w'),separators=(',',':'));print('WRITTEN')
