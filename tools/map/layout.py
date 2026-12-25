"""Lay out the infographic view, where space shows the data and not distance: python3 tools/map/layout.py
Reads data-centre-map/{sites,countries}.json, writes data-centre-map/view-{count,power,size}.json. Run it after every change to sites.json.
Every country with a data centre becomes an island that keeps its own shape. Every data centre gets a square plot on it, near its real place.
count: all plots are the same. power: plot area follows its megawatts. size: plot area follows its ground area. Unknown figures get the smallest plot."""
import json,math,sys,os,time,zlib,numpy as np,cv2
D='data-centre-map/';J=json.load(open(D+'sites.json'));C=json.load(open(D+'countries.json'))['features'];S=J['s'];UNIT={'count':1,'power':2.5,'size':2500};GAP=4;SEA=14
CON={n:c for c,l in json.load(open('tools/map/continents.json')).items() for n in l}
def km(lo,la,lo0,la0): return ((lo-lo0+540)%360-180)*math.cos(math.radians(la0)),la0-la                          # flat, y down
def ringarea(r): r=np.asarray(r);return abs(np.dot(r[:-1,0],r[1:,1])-np.dot(r[1:,0],r[:-1,1]))/2
feat={f['properties']['n']:f for f in C};cc=[J['cc'][r[6]] for r in S]
for i,c in enumerate(cc):
    if c not in feat: cc[i]=min((j for j in range(len(S)) if cc[j] in feat),key=lambda j:(S[j][1]-S[i][1])**2+(S[j][2]-S[i][2])**2);cc[i]=cc[cc[i]]
# ---------- islands: a country, or a far-off part of one that has data centres of its own ----------
parts=[]
for n in sorted(set(cc)):
    P=[q[0] for q in feat[n]['geometry']['coordinates']];A=[ringarea(q)*math.cos(math.radians(np.mean([c[1] for c in q]))) for q in P];g=[]
    for k in np.argsort(A)[::-1]:                                             # join pieces that lie within a few degrees
        b=np.array(P[k]);near=None
        for h in g:
            if any(np.min(np.hypot(((b[:,None,0]-np.array(P[j])[None,::3,0]+540)%360-180)*math.cos(math.radians(b[0,1])),b[:,None,1]-np.array(P[j])[None,::3,1]))<4.2 for j in h[:6]): near=h;break
        near.append(k) if near else g.append([k])
    idx=[i for i in range(len(S)) if cc[i]==n]
    G=[dict(n=n,rings=[P[k] for k in h],a=[A[k] for k in h],s=[]) for h in g]
    for i in idx:
        d=[min(np.min(np.hypot(((np.array(r)[:,0]-S[i][2]+540)%360-180)*math.cos(math.radians(S[i][1])),np.array(r)[:,1]-S[i][1])) for r in q['rings']) if not any(cv2.pointPolygonTest(np.array(r,np.float32),(float(S[i][2]),float(S[i][1])),False)>=0 for r in q['rings']) else 0 for q in G]
        G[int(np.argmin(d))]['s'].append(i)
    for q in G:
        if q['s']:
            m=max(q['a']);q['rings']=[r for r,a in zip(q['rings'],q['a']) if a>.012*m];q['main']=q is G[0] or len(G)==1;parts.append(q)
    if not any(q['main'] for q in parts if q['n']==n): max((q for q in parts if q['n']==n),key=lambda q:len(q['s']))['main']=True
for q in parts:
    r=np.concatenate([np.array(x) for x in q['rings']]);lo0=q['rings'][0][0][0];q['la0']=la0=(r[:,1].min()+r[:,1].max())/2;q['lo0']=lo0
    q['xy']=[np.array([km(c[0],c[1],lo0,la0) for c in x]) for x in q['rings']];q['pt']=np.array([km(S[i][2],S[i][1],lo0,la0) for i in q['s']])
    a=np.concatenate(q['xy']);q['mn'],q['mx']=a.min(0),a.max(0);c=(q['mn']+q['mx'])/2;q['lon']=((lo0+c[0]/math.cos(math.radians(la0))+540)%360)-180;q['lat']=la0-c[1];q['con']=CON[q['n']]
def sides(mode):
    v=[1]*len(S) if mode=='count' else [r[8] if mode=='power' else r[10] if r[10]<3e6 else 0 for r in S]  # over 3 km² the outline is a whole site, not a building
    return [max(1,round(math.sqrt(x/UNIT[mode]))) if x else 1 for x in v],[1 if x else 0 for x in v]
def mask(q,sc,pad):
    w,h=[int(v) for v in np.ceil((q['mx']-q['mn'])*sc)+2*pad+1];m=np.zeros((h*4,w*4),np.uint8)
    cv2.fillPoly(m,[np.round(((x-q['mn'])*sc+pad)*4*16).astype(np.int32) for x in q['xy']],255,shift=4)
    m=cv2.GaussianBlur(m,(0,0),5.5);return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)>104                 # rounded, no hair-thin parts
def fill(q,sd,sc,force=False):
    """Largest first, each plot on the free spot nearest to its real place. None if the island is too small."""
    pad=2 if not force else 3+max(sd[i] for i in q['s']);M=mask(q,sc,pad);H,W=M.shape;free=M.astype(np.uint8);out_=1-free;out={};T=(q['pt']-q['mn'])*sc+pad
    g={}
    for k,i in enumerate(q['s']): g.setdefault((S[i][5],S[i][4]) if S[i][4] else k,[]).append(k)                 # one owner's plots in one city stay together
    T2=T.copy()
    for v in g.values():
        if len(v)>2:T2[v]=T[v]*.35+T[v].mean(0)*.65
    order=sorted(range(len(q['s'])),key=lambda k:(-sd[q['s'][k]],zlib.crc32(S[q['s'][k]][0].encode())))
    for k in order:
        n=sd[q['s'][k]];x,y=T2[k]-n/2;R=n+6
        while True:
            x0,x1,y0,y1=max(0,int(x-R)),min(W,int(x+R)+n+1),max(0,int(y-R)),min(H,int(y+R)+n+1)
            if x1-x0>=n and y1-y0>=n:
                I=cv2.integral(free[y0:y1,x0:x1]);ok=(I[n:,n:]-I[:-n,n:]-I[n:,:-n]+I[:-n,:-n])==n*n
                if ok.any():
                    Y,X=np.nonzero(ok);d=(X+x0-x)**2+(Y+y0-y)**2;b=d.argmin()
                    if d[b]<=R*R or (x0==0 and y0==0 and x1==W and y1==H):break
            if x0==0 and y0==0 and x1==W and y1==H:
                if not force:return None
                I=cv2.integral((free+out_).clip(0,1).astype(np.uint8));ok=(I[n:,n:]-I[:-n,n:]-I[n:,:-n]+I[:-n,:-n])==n*n;L=cv2.integral(free);on=L[n:,n:]-L[:-n,n:]-L[n:,:-n]+L[:-n,:-n]
                if not ok.any():return None
                Y,X=np.nonzero(ok);d=(X-x)**2+(Y-y)**2-on[Y,X]*3.;b=d.argmin();x0=y0=0;break
            R*=1.7
        X,Y=int(X[b])+x0,int(Y[b])+y0;free[Y:Y+n,X:X+n]=0;out_[Y:Y+n,X:X+n]=0;M[max(0,Y-1):Y+n+1,max(0,X-1):X+n+1]=True;out[q['s'][k]]=(X,Y)
    return M,out
def island(q,sd):
    need=sum(sd[i]**2 for i in q['s']);big=max(sd[i] for i in q['s']);a=mask(q,60/max(q['mx']-q['mn']),2).sum()/(60/max(q['mx']-q['mn']))**2
    sc=math.sqrt(max(need*1.3+6,14)/a)
    while True:
        r=fill(q,sd,sc,sc*sc*a>max(need,6)*1.75)                                    # a plot may stick out rather than make the whole island too big
        if r:return r
        sc*=1.05
def settle(items,gap,pull=(1.,1.)):
    """Boards start spread out in their real arrangement and are drawn together until they nearly touch."""
    w=np.array([m.sum() for m,_ in items],float);P=np.array([p for _,p in items],float);c=(P*w[:,None]).sum(0)/w.sum()
    lam=1.
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*gap+1,2*gap+1));fat=[cv2.dilate(np.pad(m.astype(np.uint8),gap),k) for m,_ in items];B=6000;occ=None
    def clash(A,a,Bm,b,g):                                                    # a fat, b thin; top-left corners
        x0,y0=max(a[0]-g,b[0]),max(a[1]-g,b[1]);x1,y1=min(a[0]-g+A.shape[1],b[0]+Bm.shape[1]),min(a[1]-g+A.shape[0],b[1]+Bm.shape[0])
        return x1>x0 and y1>y0 and bool((A[y0-a[1]+g:y1-a[1]+g,x0-a[0]+g:x1-a[0]+g]&Bm[y0-b[1]:y1-b[1],x0-b[0]:x1-b[0]]).any())
    th=[m.astype(np.uint8) for m,_ in items];N=len(items);hs=np.array([[m.shape[1]/2,m.shape[0]/2] for m,_ in items])
    pos=lambda L:[tuple(np.round((p-c)*L-h).astype(int)) for p,h in zip(P,hs)]
    hit=lambda Q,i,q:any(j!=i and clash(fat[i],q,th[j],Q[j],gap) for j in range(N))
    while any(hit(Q:=pos(lam),i,Q[i]) for i in range(N)):lam*=1.25
    Q=pos(lam)
    for it in range(1500):                                                    # everything is drawn to the middle, sliding round what is in the way
        cen=np.array([np.array(q)+h for q,h in zip(Q,hs)]);ctr=(cen*w[:,None]).sum(0)/w.sum();moved=0
        for i in sorted(range(N),key=lambda i:np.hypot(*(cen[i]-ctr))):
            v=(ctr-cen[i])*np.array(pull);d=np.hypot(*v)
            if d<1.5:continue
            base=np.hypot(*((np.array(Q[i])+hs[i]-ctr)*pull))
            for s in sorted({max(1,int(d*.1)),3,1},reverse=True):
                u=v/d;done=False
                for an in (0,.5,-.5,1.,-1.,1.4,-1.4):
                    x,y=u[0]*math.cos(an)-u[1]*math.sin(an),u[0]*math.sin(an)+u[1]*math.cos(an);n=(Q[i][0]+int(round(x*s*1.2)),Q[i][1]+int(round(y*s*1.2)))
                    if n!=Q[i] and np.hypot(*((np.array(n)+hs[i]-ctr)*pull))<base-.3 and not hit(Q,i,n):Q[i]=n;moved+=1;done=True;break
                if done:break
        if not moved:break
    return Q
def build(mode):
    t=time.time();sd,known=sides(mode);I=[(q,)+island(q,sd) for q in parts];print(mode,'islands',round(time.time()-t));cons=sorted({q['con'] for q in parts});boards=[]
    proj=lambda q:(((q['lon']+30+180)%360-180)*.8,-q['lat'])
    for c in cons:
        L=[x for x in I if x[0]['con']==c];K=max(1.,max(max(m.shape) for _,m,_ in L)/14);Q=settle([(m,np.array(proj(q))*K) for q,m,_ in L],GAP if mode!='count' else 2)
        x0,y0=min(a[0] for a in Q),min(a[1] for a in Q);W=max(a[0]+m.shape[1] for a,(_,m,_) in zip(Q,L))-x0;H=max(a[1]+m.shape[0] for a,(_,m,_) in zip(Q,L))-y0;M=np.zeros((H,W),bool)
        for a,(_,m,_) in zip(Q,L):M[a[1]-y0:a[1]-y0+m.shape[0],a[0]-x0:a[0]-x0+m.shape[1]]|=m
        w=np.array([m.sum() for _,m,_ in L],float);boards.append((M,np.array([proj(q) for q,_,_ in L]).T@w/w.sum(),[(q,o,m,a[0]-x0,a[1]-y0) for a,(q,m,o) in zip(Q,L)]))
    K=max(max(b[0].shape) for b in boards)/40;Q=settle([(b[0],b[1]*K*np.array([1,.9])) for b in boards],SEA if mode!='count' else 6,(1.,1.25));x0,y0=min(a[0] for a in Q)-4,min(a[1] for a in Q)-4
    TH=0;pos=[None]*len(S);F=[];sea=SEA if mode!='count' else 7;nm={c:i for i,c in enumerate(cons)};best=None
    for e in range(26):                                                       # try row widths, keep the one that fills a phone best
        lim=max(boards[nm[c]][0].shape[1] for c in('North America','Europe'))*(1+e*.05);rows=[[]]
        for c in ('North America','Europe','South America','Africa','Middle East','Asia','Oceania'):
            i=nm[c];b=boards[i][0].shape
            if rows[-1] and sum(boards[j][0].shape[1]+sea for j in rows[-1])+b[1]>lim*1.02:rows.append([])
            rows[-1].append(i)
        y=sea;at=[None]*len(boards)
        for R in rows:
            wd=sum(boards[j][0].shape[1] for j in R);g=sea if len(R)<2 else max(sea,min(sea*3,(lim-wd)/len(R)));x=(lim-wd-g*(len(R)-1))/2+4;hh=max(boards[j][0].shape[0] for j in R)
            for j in R:at[j]=(round(x),round(y+(hh-boards[j][0].shape[0])/2));x+=boards[j][0].shape[1]+g
            y+=hh+sea
        f=min(1/(lim+8),1.42/y)
        if best is None or f>best[0]*1.01:best=(f,lim,y,at)
    _,lim,y,tall=best
    TH=y;which=[0]*len(S)
    for e,(a,b) in enumerate(zip(Q,boards)):
        for q,o,m,dx,dy in b[2]:
            X,Y=int(a[0]-x0+dx),int(a[1]-y0+dy)
            for i,(x,y) in o.items():pos[i]=(x+X,y+Y,sd[i],known[i]);which[i]=e
            z=6;u=cv2.resize(m.astype(np.uint8)*255,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST);p=z*2;u=np.pad(u,p);u=cv2.dilate(u,np.ones((5,5),np.uint8));u=cv2.GaussianBlur(u,(0,0),3.4)
            cs,_=cv2.findContours((u>96).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);R=[]
            for c in cs:
                c=cv2.approxPolyDP(c,.9,True)[:,0]
                if len(c)>3:R.append([[round((x-p+.5)/z+X,1),round((y-p+.5)/z+Y,1)] for x,y in c.tolist()])
            ys,xs=np.nonzero(m);R.sort(key=lambda r:-ringarea(np.array(r+r[:1])));a0=np.array(R[0]);F.append(dict(n=q['n'],c=e,m=1 if q['main'] else 0,r=R,x=round(float(a0[:,0].min()+a0[:,0].max())/2,1),t=float(a0[:,1].min()),b=float(a0[:,1].max())))
    w=max(max(c[0] for r in f['r'] for c in r) for f in F);h=max(max(c[1] for r in f['r'] for c in r) for f in F);assert all(pos)
    occ=np.zeros((int(h)+90,int(w)+90),np.uint8)
    for x,y,n,_ in pos:assert not occ[y:y+n,x:x+n].any();occ[y:y+n,x:x+n]=1
    T_=[[tall[e][0]-(int(Q[e][0])-x0),tall[e][1]-(int(Q[e][1])-y0)] for e in range(len(boards))];T_=[[int(v) for v in q] for q in T_]
    json.dump(dict(id=zlib.crc32(json.dumps([[r[0],r[1],r[2],r[8],r[10]] for r in S]).encode()),w=round(w+4),h=round(h+4),tw=int(lim+8),th=int(TH),tall=T_,c=which,n=len(S),p=[v for q in pos for v in q[:2]],s=[q[2]*(1 if q[3] else -1) for q in pos],f=F),open(D+f'view-{mode}.json','w'),ensure_ascii=False,separators=(',',':'))
    print(mode,round(w),'x',round(h),'plots',len(pos),'plot area',int(occ.sum()),'seconds',round(time.time()-t),os.path.getsize(D+f'view-{mode}.json')//1024,'KB')
for m in [a for a in sys.argv[1:] if a in UNIT] or UNIT:build(m)
