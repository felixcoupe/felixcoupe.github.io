"""Rebuilds pools.json for the Montreal lane swim finder.
usage: python3 refresh.py OLD_pools.json OUT_pools.json TODAY(YYYY-MM-DD, Montreal) PAGES.json [PAGES.json ...] [--edits edits.json]
PAGES.json: saved results of a page fetch: {"results":[{"url","full_content","acquired_at"}]}.
edits.json: {"<pool id>":{"closed":[dates to add],"open":[dates to take off closed],"note":[en,fr],"shut":[en,fr]|null,"s":[rows],"thru":date,"copy":date,"price":n,"cost":[en,fr]}}, applied last.
A row of "s": [from,to,weekdays "1".."7",start,end,kind,lanes,who]. kind: lane = lane swimming, open = open swim with lanes, ask = adult swim, lanes not mentioned.
lanes: "3", "5+", "2-5" or "" when the page gives no number. who: "16+", "A" adults, "W" women only, "M" men only, "" everyone.
Pools with "own":1 are not on montreal.ca. Their pages differ, so read them by hand and give their rows in edits.json. "see" pools are links only.
ac: pub or priv. price: one adult visit for a Montreal resident, 0 free, null when the page doesn't say. cost: [en,fr] shown in place of the price. "off": single swims cancelled, as "date start-end".
Prints what changed and the notices to read. It never guesses: a pool that it cannot read keeps its old times and date."""
import json,re,sys
from datetime import date,timedelta
MO={m:i+1 for i,m in enumerate('janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split())}
DY={d:i+1 for i,d in enumerate('Lundi Mardi Mercredi Jeudi Vendredi Samedi Dimanche'.split())}
iso=date.fromisoformat
def plus(d,n):return(iso(d)+timedelta(n)).isoformat()
def parse(c):
    sec=sub='';per=None;aud='';num='';o=[]
    for l in c.split('\n'):
        l=l.strip()
        if l.startswith('## '):sec=l[3:];sub=num='';per=None
        k=re.match(r'\*\*\s*(\d+)[\s*]*corridors',l)
        if k:num=k[1]
        m=re.match(r'du (\d+)\w*(?: ([a-zéû]+))?(?: (\d{4}))? au (\d+)\w* ([a-zéû]+) (\d{4})$',l)
        if m and m[5] in MO:
            y2=int(m[6]);m2=MO[m[5]];m1=MO.get(m[2],m2);y1=int(m[3]) if m[3] else(y2-1 if m1>m2 else y2)
            a=f'{y1}-{m1:02d}-{int(m[1]):02d}';b=f'{y2}-{m2:02d}-{int(m[4]):02d}'
            if a[5:]==b[5:] and y2==y1+1:b=a   # a one-day table with a slip in the year
            per=(a,b);continue
        if l.startswith('### '):
            aud=l[4:]
            if not aud.startswith('Pour'):sub=aud
        if l.startswith('|') and per:
            d=l.split('|')[1].strip()
            if d in DY:
                for a,b,x,y,k in re.findall(r'(\d+) h (\d\d) à (\d+) h (\d\d)( - Annulé)?',l):
                    if (a,b)!=(x,y):o.append(dict(sec=sec,sub=sub,p=per,aud=aud,d=DY[d],a=f'{int(a):02d}:{b}',b=f'{int(x):02d}:{y}',off=bool(k),num=num))
    return o
def who(a):
    m=re.search(r'(\d+) ans et plus',a);return m[1]+'+' if m else 'A' if 'adultes' in a else ''
def rule(i,r):
    """(kind, lanes) for one swim, from what each pool's own page says about its lanes, or None to leave it out"""
    a,d,s,p=r['aud'],r['d'],r['a'],r['p'];ln='couloir' in a or r['sec']=='Nage en longueur';ad='adultes' in a;al='toutes et tous' in a;sr='aînées' in a
    if i=='bain-morgan':return('open','2') if ad else('open','1+') if al else None
    if i=='complexe-aquatique-de-rosemont':return('lane','5+') if ln else('open','5+') if ad or(al and s=='19:00' and d<4) else None
    if i=='piscine-annie-pelletier':
        if d==7 and s=='09:00' and al:return None
        if p[0]>='2027' and(ad or al):return('open','')   # the page gives lane counts for 2026 only
        if ad:return('open','6') if(d,s) in((1,'07:00'),(2,'20:30'),(4,'20:30'),(5,'07:00'),(5,'20:30')) else('open','3')
        return('open','3') if al else None
    if i=='piscine-du-complexe-sportif-claude-robillard':
        if not al:return None
        return('open','3+') if d>5 else('open','2-4' if d==2 else '3+') if s>='20' else('open','2-4' if s>='14' else '4+')
    if i=='piscine-interieure-roger-rousseau':
        if ln:return('lane','0-3')
        return('open','0-3') if 'Pataugeoire' not in r['sub'] and(ad or al or sr) else None
    if i in('piscine-levesque','piscine-schubert'):
        if ln:return('lane','3')
        return('open','1') if ad or(al and i=='piscine-schubert' and d!=6) else None
    if i=='piscine-pere-marquette':return('lane','5+') if ln else('ask','') if ad else None
    if i=='piscine-pierre-lorange':
        if ad:return('open','6' if s=='20:30' or(d==7 and s=='16:00') else '3')
        return('open','2') if al and d!=7 and not(d==6 and s=='09:00') else None
    if i=='piscine-edouard-montpetit':return('open','5') if ad else('open','1+') if al else None
    if i=='piscine-saint-roch':return('open','3') if ad else('open','1' if d>5 else '2') if al else None
    if i=='piscine-sophie-barat':
        if ln:return('lane','')
        return('open','3') if sr or(al and p[0]>='2027' and d in(4,5) and s=='19:30') else None
    if i=='piscine-quintal':return('open','2') if ad else('open','') if al else None
    if i=='piscine-du-centre-jean-claude-malepart':return('open','4') if ad else('open','3') if al else None
    if i=='piscine-de-lacademie-beurling':return('lane','4') if ln else('open','2') if sr else None
    if i=='ymca-cartierville':return('lane','2-5') if ln else None
    return('lane',r['num']) if ln else('ask','') if ad else None
def rows(i,L,today):
    ex=[]
    for r in L:
        v=rule(i,r)
        if v and r['p'][1]>=today:ex.append((*r['p'],r['d'],r['a'],r['b'],*v,who(r['aud'])))
    ses={}
    for e in dict.fromkeys(ex):   # an open swim wholly inside a lane swim adds nothing
        if e[5]!='lane' and any(z[5]=='lane' and z[:3]==e[:3] and z[3]<=e[3] and z[4]>=e[4] for z in ex):continue
        ses.setdefault((e[0],e[1],*e[3:]),set()).add(str(e[2]))
    return[[k[0],k[1],''.join(sorted(d)),*k[2:]] for k,d in sorted(ses.items())]
def main():
    av=sys.argv[1:];ed={}
    if '--edits' in av:k=av.index('--edits');ed=json.load(open(av[k+1]));av=av[:k]
    old,out,today,*files=av;P=json.load(open(old));N0=len(P);new={}
    for f in files:
        for r in json.load(open(f))['results']:
            i=r['url'].rstrip('/').split('/')[-1]
            if i not in new or r['acquired_at']>new[i]['acquired_at']:new[i]=r
    for p in P:
        i=p['id'];was=json.dumps(p.get('s'));r=new.get(i);say=[]
        p['closed']=[x for x in p.get('closed',[]) if x>=today]
        if p.get('own'):say.append('NOT A CITY PAGE: read it yourself and use --edits'+(f' (times end {p["thru"]})' if p.get('s') else ''))
        elif not r:say.append('NOT FETCHED')
        elif p.get('see'):pass
        else:
            c=r['full_content'];got=r['acquired_at'][:10]
            if got<p['copy']:say.append(f'fetched copy ({got}) is older than ours ({p["copy"]}), kept ours')
            else:
                L=[x for x in parse(c) if x['p'][1]>=today]
                if L or not p.get('s'):
                    if not p.get('shut') or L:
                        p['s']=rows(i,L,today);p['thru']=max([x['p'][1] for x in L],default='')
                    off=set()
                    for x in L:
                        if x['off']:
                            for n in range(7):
                                q=plus(got,n)
                                if iso(q).isoweekday()==x['d'] and x['p'][0]<=q<=x['p'][1]:off.add(q+' '+x['a']+'-'+x['b'])
                    p['off']=sorted(off)
                else:
                    say.append('no current timetable on the page')
                p['copy']=got
            if got<plus(today,-3):say.append(f'STALE COPY {got}: read the page with WebFetch')
            top=c.split('\n## ')[0];nt=re.findall(r'\*\*[^*\n]{6,160}\*\*\s*\n+[^\n]{0,400}',top)+re.findall(r'\n[^\n|]*(?:fermé|Fermé|fermeture|annul)[^\n|]*',c)[:8]
            ex=re.search(r'Jours fériés et exceptions.*?(?=\n## )',c,re.S)
            if ex:nt.append(re.sub(r'\s*\n\s*',' / ',ex[0])[:500])
            if nt:say.append('NOTICES: '+' || '.join(dict.fromkeys(re.sub(r'\s+',' ',re.sub(r'\]\([^)]*\)',']',x)).strip()[:420] for x in nt)))
        for k,v in ed.get(i,{}).items():
            if k=='closed':p['closed']=sorted(set(p['closed'])|set(v))
            elif k=='open':p['closed']=[x for x in p['closed'] if x not in v]
            elif v is None:p.pop(k,None)
            else:p[k]=v
        if p.get('s'):p['s']=[x for x in p['s'] if x[1]>=today]
        if not p.get('off'):p.pop('off',None)
        if not p['closed'] and 's' not in p:p.pop('closed')
        if json.dumps(p.get('s'))!=was:say.insert(0,f'TIMES CHANGED ({len(p.get("s") or [])} rows, posted to {p.get("thru")})')
        print(i,'|',p.get('closed',''),'|',' ; '.join(say) or 'same')
    bad=[(p['id'],x) for p in P for x in p.get('s') or [] if len(x)!=8 or x[3]>=x[4] or x[0]>x[1] or not re.fullmatch('[1-7]+',x[2]) or x[5] not in('lane','open','ask')]
    assert len(P)==N0>=41 and not bad,bad
    def n(d):return sum(1 for p in P if d not in p.get('closed',[]) and any(x[0]<=d<=x[1] and str(iso(d).isoweekday()) in x[2] for x in p.get('s') or []))
    print('POOLS WITH A SWIM, NEXT 14 DAYS:',{plus(today,k):n(plus(today,k)) for k in range(14)})
    open(out,'w').write('[\n'+',\n'.join(json.dumps(p,ensure_ascii=False,separators=(',',':')) for p in P)+'\n]\n')
if __name__=='__main__':main()
