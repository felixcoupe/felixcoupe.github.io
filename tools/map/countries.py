"""Draw data for the stylised globe: python3 tools/map/countries.py <ne_50m_admin_0_countries.geojson>
Natural Earth, public domain. Writes data-centre-map/countries.json: outlines rounded to a small grid, with label points."""
import json,sys
F=json.load(open(sys.argv[1]))['features'];CN={'Russian Federation':'Russia','Republic of Korea':'South Korea'};O=[];g=.06
for i,f in enumerate(F):
    p=f['properties'];G=f['geometry'];P=[]
    for q in ([G['coordinates']] if G['type']=='Polygon' else G['coordinates']):
        R=[]
        for r in q:
            o=[]
            for c in r:
                e=[round(round(c[0]/g)*g,2),round(round(c[1]/g)*g,2)]
                if not o or o[-1]!=e:o.append(e)
            if len(o)>3:R.append(o)
            elif r is q[0]:break
        if R:P.append(R)
    ar=lambda r:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]+r[:1])))/2
    P.sort(key=lambda q:-ar(q[0]));P=P[:1]+[q for q in P[1:] if ar(q[0])>.035]  # leave out specks
    if P:O.append({'type':'Feature','id':i+1,'properties':{'n':CN.get(p['NAME_LONG'],p['NAME_LONG']),'s':CN.get(p['NAME'],p['NAME']) if len(p['NAME_LONG'])>16 else CN.get(p['NAME_LONG'],p['NAME_LONG']),'x':round(p['LABEL_X'],1),'y':round(p['LABEL_Y'],1)},'geometry':{'type':'MultiPolygon','coordinates':P}})
json.dump({'type':'FeatureCollection','features':O},open('data-centre-map/countries.json','w'),ensure_ascii=False,separators=(',',':'));print(len(O))
