"""Refresh the emissions dashboard's data. Run from the repository root.

python3 tools/emissions/build.py companies            companies and rules: copies C and R from story.html into world.json
python3 tools/emissions/build.py quebec registre.json  Quebec sites, from the register's GeoJSON
python3 tools/emissions/build.py world total.json per-person.json YEARS   country tables, from the EDGAR report page

The files are saved web_fetch results (JSON with full_content) of:
  https://www.donneesquebec.ca/recherche/dataset/fff64fdd-2b42-4b65-af59-16f89e3507b6/resource/0b51c18f-fde5-4ef9-9ca6-943b49ca6e16/download/registreges.json
  https://edgar.jrc.ec.europa.eu/report_2026?vis=ghgtot  and  ?vis=ghgpop  (one report a year: check for a newer one)
Each command prints what changed and refuses a result that looks incomplete."""
import json,re,sys,subprocess,math
O='global-emissions/';cmd=sys.argv[1]
def full(p):
    t=open(p,encoding='utf-8').read();j=json.loads(t)
    return j['results'][0]['full_content'] if 'results' in j else t
def put(n,d): json.dump(d,open(O+n,'w'),ensure_ascii=False,separators=(',',':'))
if cmd=='companies':
    t=open(O+'story.html').read();c=re.search(r'const C=\[.*?\]\.map\(.*?\}\)\);',t,re.S).group(0);r=re.search(r'const R=\[.*?\]\]\]\];',t,re.S).group(0)
    j=json.loads(subprocess.run(['node','-e',c+r+';console.log(JSON.stringify({co:C,ru:R}))'],capture_output=True,text=True,check=True).stdout);w=json.load(open(O+'world.json'));old={x['n']:x['s'] for x in w['co']}
    for x in j['co']:
        if old.get(x['n'])!=x['s']: print(x['n'],old.get(x['n']),'->',x['s'])
    if len(j['co'])<15 or len(j['ru'])<6: sys.exit('Too few companies or rules: not written')
    w['co'],w['ru']=j['co'],j['ru'];put('world.json',w);print('Companies',len(j['co']),'rules',len(j['ru']))
elif cmd=='quebec':
    S={'324':'Oil refining','331':'Metals','327':'Cement, lime and minerals','325':'Chemicals','322':'Pulp and paper','321':'Wood products','562':'Waste','221':'Power and gas','486':'Power and gas','212':'Mining','311':'Food and drink','312':'Food and drink'}
    def al(lo,la,l0=-70.,f0=52.,p1=46.,p2=58.):
        a,b,f,f1=[math.radians(v) for v in(p1,p2,la,f0)];n=(math.sin(a)+math.sin(b))/2;C=math.cos(a)**2+2*n*math.sin(a);r=lambda q:math.sqrt(C-2*n*math.sin(q))/n;th=n*math.radians(lo-l0);return round(300+r(f)*math.sin(th)*2050,2),round(330-(r(f1)-r(f)*math.cos(th))*2050,2)
    F=json.loads(full(sys.argv[2]))['features'];q=json.load(open(O+'quebec.json'));y0=q['y0'];last=max(f['properties']['Annee'] for f in F);n=last-y0+1;D={}
    def cap(t): return (t.title() if t.isupper() and len(t)>5 else t) if t else ''
    for f in sorted(F,key=lambda f:f['properties']['Annee']):
        p=f['properties']
        if p['Annee']<y0: continue
        d=D.setdefault(p['NUM_SAGO'],dict(v=[None]*n,xy=None));xy=al(*f['geometry']['coordinates'][:2]) if f['geometry'] else None
        d.update(n=p['Etablissement'],o=p['Entreprise'],m=(p['Mun'] or '').replace('--','–'),r=(p['Region'] or '').replace('--','–'),s=S.get((p['SCIAN'] or '')[:3],'Other'),xy=xy or d['xy']);i=p['Annee']-y0;d['v'][i]=(d['v'][i] or 0)+int(round(p['Em_exc_bio'] or 0))
    L=[[cap(d['n']),cap(d['o']),d['m'],d['r'],d['s'],*(d['xy'] or (None,None)),d['v']] for d in D.values() if any(d['v'])]
    L+=[s[:7]+[s[7]+[None]*(n-len(s[7]))] for s in q['s'] if s[5] is None]  # networks that are only in the yearly workbook
    L.sort(key=lambda s:-(s[7][-1] or 0));tot=lambda l:[sum(s[7][i] or 0 for s in l) for i in range(len(l[0][7]))];a,b=tot(q['s']),tot(L)
    print('Sites',len(q['s']),'->',len(L));[print(y0+i,a[i] if i<len(a) else None,'->',v) for i,v in enumerate(b) if i>=len(a) or a[i]!=v]
    if len(L)<len(q['s'])*.95 or any(abs(b[i]-a[i])>.05*a[i] for i in range(len(a))): sys.exit('Changed by more than 5%: not written. Check why first')
    if n>14: print('A NEW YEAR: dash.js uses index 13 as the latest year and 7 as 2019. Change those before you publish')
    q['s']=L;put('quebec.json',q)
elif cmd=='world':
    ISO=json.load(open('tools/emissions/iso.json'));N={'Côte d`Ivoire':'Côte d’Ivoire','Israel and Palestine, State of':'Israel and Palestine','Myanmar/Burma':'Myanmar'}
    def tab(p):
        o={}
        for l in full(p).split('\n'):
            r=[c.strip().replace('\\','') for c in l.strip().strip('|').split('|')]
            try: o[r[0]]=[float(x) for x in r[1:]]
            except ValueError: pass
        return {k:v for k,v in o.items() if k and len(v)>5}
    A,B=tab(sys.argv[2]),tab(sys.argv[3]);Y=[int(y) for y in sys.argv[4].split(',')];w=json.load(open(O+'world.json'));k=len(Y);print('Rows',len(A),len(B),'years',Y)
    if len(A)<200 or len(Y)!=7: sys.exit('Expected over 200 rows and 7 years. Check the table headings and adjust this script: not written')
    pc=lambda n:[B[n][i] for i in(0,1,2,4,5,6,7)] if len(B.get(n,[]))==8 else B.get(n)
    C=[[N.get(n,n),ISO.get(N.get(n,n),[]),v[:7],pc(n)] for n,v in A.items() if n not in('EU27','GLOBAL TOTAL')];C.sort(key=lambda c:-c[2][6]);s=sum(c[2][6] for c in C);T=A['GLOBAL TOTAL'][:7]
    print('World',w['world'][2],'->',T,'sum of countries',round(s))
    if abs(s-T[6])>.01*T[6]: sys.exit('The countries do not add up to the total: not written')
    w.update(years=Y,world=['World',[],T,pc('GLOBAL TOTAL')],eu=['European Union',[],A['EU27'][:7],pc('EU27')],c=C);put('world.json',w);print('Countries without a map code:',[c[0] for c in C if not c[1]])
