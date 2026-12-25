/* The city map: MapLibre GL drawing OpenFreeMap tiles in this site's own colours. app.js tells it which pools fit. */
const LaneMap=(()=>{
const BASE=document.currentScript.src.replace(/map\.js.*$/,''),LIB=BASE+'vendor/maplibre-5.24.2/',TILES='https://tiles.openfreemap.org/',calm=matchMedia('(prefers-reduced-motion:reduce)');
const C={land:'#0c1c27',park:'#10292b',water:'#134a63',shore:'#1c6482',road:'#1c3441',major:'#28495a',build:'#1d3a49',build2:'#2f5a6f',ink:'#dcebf1',soft:'#83a3b1',halo:'#0c1c27',metro:'#5f8395',pub:'#33e1c6',priv:'#ffa557',pick:'#ffffff',rim:'#0c1c27'};
let map=null,cb={},pools=[],sel='',picking=false,three=false,grow=0,mark=null,origin=null,shown=0,legT=0,metro=null,timer=0,fr=false;
const fc=f=>({type:'FeatureCollection',features:f});
const z=(...a)=>['interpolate',['exponential',1.5],['zoom'],...a];
function style(){const c=C,V={source:'o'},cls=(...a)=>['match',['get','class'],a,true,false],line=['==',['geometry-type'],'LineString'],nm=['coalesce',['get',fr?'name:fr':'name:en'],['get','name']],F=['Noto Sans Regular'],B=['Noto Sans Bold'],
 road=(id,sl,f,min,col,w)=>({id,type:'line',...V,'source-layer':sl,minzoom:min,filter:f,layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':col,'line-width':w}});
 const q=a=>['match',['get','q'],2,a[0],1,a[1],a[2]],cap={'line-cap':'round','line-join':'round'};
 const glow=(id,w,blur,o)=>({id,type:'line',source:'legs',layout:cap,paint:{'line-color':['match',['get','ac'],'pub',c.pub,c.priv],'line-width':w,'line-blur':blur,'line-opacity':q(o)}});
 const beam=(ac,col)=>({id:'leg-'+ac,type:'line',source:'legs',filter:['==',['get','ac'],ac],layout:cap,paint:{'line-gradient':['interpolate',['linear'],['line-progress'],0,'#ffffff',.35,col,1,col],'line-width':['match',['get','q'],2,3.4,2.2],'line-opacity':q([1,.9,.28])}});
 const kind=['match',['get','ac'],'pub',c.pub,c.priv],fit=['==',['get','st'],'fit'];
 return{version:8,glyphs:TILES+'fonts/{fontstack}/{range}.pbf',light:{anchor:'viewport',position:[1.3,210,35],intensity:.4},
 sources:{o:{type:'vector',url:TILES+'planet'},metro:{type:'geojson',data:metro||fc([])},pools:{type:'geojson',data:fc([]),promoteId:'id'},cols:{type:'geojson',data:fc([])},legs:{type:'geojson',data:fc([]),lineMetrics:true,tolerance:0},says:{type:'geojson',data:fc([]),buffer:512,tolerance:0}},
 layers:[{id:'land',type:'background',paint:{'background-color':c.land}},
 {id:'green',type:'fill',...V,'source-layer':'landcover',filter:cls('wood','grass'),paint:{'fill-color':c.park,'fill-opacity':.8}},
 {id:'park',type:'fill',...V,'source-layer':'landuse',filter:cls('cemetery','pitch'),paint:{'fill-color':c.park,'fill-opacity':.6}},
 {id:'water',type:'fill',...V,'source-layer':'water',filter:['!=',['get','brunnel'],'tunnel'],paint:{'fill-color':c.water}},
 {id:'shore',type:'line',...V,'source-layer':'water',filter:['!=',['get','brunnel'],'tunnel'],paint:{'line-color':c.shore,'line-width':1}},
 {id:'stream',type:'line',...V,'source-layer':'waterway',filter:['!=',['get','brunnel'],'tunnel'],paint:{'line-color':c.water,'line-width':z(10,1,16,8)}},
 road('r4','transportation',['all',line,cls('path','track','service')],14.5,c.road,z(14,.4,18,4)),
 road('r3','transportation',['all',line,cls('minor')],12.2,c.road,z(12,.3,14,1.6,18,14)),
 road('r2','transportation',['all',line,cls('tertiary','secondary')],10.5,c.road,z(10,.4,14,3,18,20)),
 road('r1','transportation',['all',line,cls('primary','trunk')],8,c.major,z(8,.5,12,1.6,18,24)),
 road('r0','transportation',['all',line,cls('motorway')],6,c.major,z(8,.9,12,2.6,18,28)),
 {id:'metro',type:'line',source:'metro',filter:line,layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':c.metro,'line-width':z(9,1,13,3,17,6),'line-opacity':.55}},
 {id:'stop',type:'circle',source:'metro',minzoom:11,filter:['==',['geometry-type'],'Point'],paint:{'circle-radius':z(11,1.6,15,5),'circle-color':c.land,'circle-stroke-color':c.metro,'circle-stroke-width':1.5}},
 {id:'house',type:'fill-extrusion',...V,'source-layer':'building',minzoom:13,filter:['!=',['get','hide_3d'],true],paint:{'fill-extrusion-color':['interpolate',['linear'],['coalesce',['get','render_height'],6],0,c.build,120,c.build2],'fill-extrusion-height':['interpolate',['linear'],['zoom'],13,0,14.2,['*',['coalesce',['get','render_height'],6],1]],'fill-extrusion-base':['interpolate',['linear'],['zoom'],13,0,14.2,['coalesce',['get','render_min_height'],0]],'fill-extrusion-opacity':.88}},
 glow('leg-wide',26,16,[.3,.16,.05]),glow('leg-mid',11,6,[.55,.36,.1]),beam('pub',c.pub),beam('priv',c.priv),
 {id:'road-name',type:'symbol',...V,'source-layer':'transportation_name',minzoom:13.5,layout:{'symbol-placement':'line','text-field':['coalesce',['get','name:fr'],['get','name']],'text-font':F,'text-size':11},paint:{'text-color':c.soft,'text-halo-color':c.halo,'text-halo-width':1.4}},
 {id:'stop-name',type:'symbol',source:'metro',minzoom:12.6,filter:['==',['geometry-type'],'Point'],layout:{'text-field':['get','name'],'text-font':F,'text-size':11,'text-anchor':'left','text-offset':[.8,0]},paint:{'text-color':c.soft,'text-halo-color':c.halo,'text-halo-width':1.4}},
 {id:'hood',type:'symbol',...V,'source-layer':'place',minzoom:10,maxzoom:14.5,filter:cls('suburb','neighbourhood','quarter'),layout:{'text-field':nm,'text-font':F,'text-size':z(10,10.5,14,13),'text-max-width':7,'text-padding':14},paint:{'text-color':c.soft,'text-halo-color':c.halo,'text-halo-width':1.4}},
 {id:'town',type:'symbol',...V,'source-layer':'place',maxzoom:13,filter:cls('city','town','village'),layout:{'text-field':nm,'text-font':B,'text-size':['match',['get','class'],'city',14,11.5],'text-padding':10,'symbol-sort-key':['coalesce',['get','rank'],9]},paint:{'text-color':c.ink,'text-halo-color':c.halo,'text-halo-width':1.6,'text-opacity':.8}},
 {id:'none',type:'circle',source:'pools',filter:['==',['get','st'],'none'],paint:{'circle-radius':z(9,2.6,14,5),'circle-color':kind,'circle-opacity':.38}},
 {id:'own',type:'circle',source:'pools',filter:['==',['get','st'],'own'],paint:{'circle-radius':z(9,4,14,8),'circle-color':c.land,'circle-stroke-color':kind,'circle-stroke-width':2.4}},
 {id:'pick',type:'circle',source:'pools',filter:['==',['get','id'],'-'],paint:{'circle-pitch-alignment':'map','circle-radius':z(9,13,14,22),'circle-color':c.pick,'circle-opacity':.18,'circle-stroke-color':c.pick,'circle-stroke-width':2}},
 {id:'fit',type:'circle',source:'pools',filter:fit,paint:{'circle-pitch-alignment':'map','circle-radius':z(9,6,14,11),'circle-color':kind,'circle-stroke-color':c.rim,'circle-stroke-width':2}},
 {id:'col',type:'fill-extrusion',source:'cols',paint:{'fill-extrusion-color':['match',['get','ac'],'pub',c.pub,c.priv],'fill-extrusion-height':['*',['get','h'],grow],'fill-extrusion-opacity':.93,'fill-extrusion-vertical-gradient':true}},
 {id:'when',type:'symbol',source:'pools',filter:fit,minzoom:10.4,layout:{'text-field':['step',['zoom'],['get','t'],12.6,['format',['get','name'],{},'\n',{},['get','t'],{}]],'text-font':B,'text-size':['step',['zoom'],11.5,12.6,12.5],'text-anchor':'top','text-offset':[0,.95],'text-max-width':9,'symbol-sort-key':['get','o'],'text-padding':3},paint:{'text-color':c.ink,'text-halo-color':c.halo,'text-halo-width':1.8}},
 {id:'say',type:'symbol',source:'says',layout:{'symbol-placement':'line-center','text-field':['get','say'],'text-font':B,'text-size':['match',['get','q'],2,14,12.5],'text-rotation-alignment':'map','text-pitch-alignment':'viewport','text-offset':['case',['get','near'],['literal',[0,-1.55]],['literal',[0,-.9]]],'text-padding':4,'symbol-sort-key':['get','o']},paint:{'text-color':['match',['get','ac'],'pub','#b9fff3','#ffe0bf'],'text-halo-color':c.halo,'text-halo-width':2.2,'text-opacity':q([1,1,.45])}}]}}
/* In 3D each pool that fits stands up as a column. Its height is the lane time that day, and it keeps its size on screen at every zoom. */
function columns(){if(!map||!map.getSource('cols'))return;const mpp=40075016*Math.cos(45.5*Math.PI/180)/(512*2**map.getZoom()),r=8.5*mpp,k=Math.PI/180;
 map.getSource('cols').setData(fc(grow?pools.filter(p=>p.st==='fit').map(p=>({type:'Feature',properties:{id:p.id,ac:p.ac,h:mpp*Math.min(150,18+p.hrs*11)},geometry:{type:'Polygon',coordinates:[[...Array(29)].map((_,i)=>[p.lon+Math.cos(i/14*Math.PI)*r/(111320*Math.cos(45.5*k)),p.lat+Math.sin(i/14*Math.PI)*r/111320])]}})):[]))}
/* A glowing line from the start point to every pool that fits. It grows out from the start when that changes. */
const legList=()=>origin?pools.filter(p=>p.say).map(p=>({p,q:!sel?1:p.id===sel?2:0})).sort((a,b)=>a.q-b.q):[];
function legs(grow){if(!map||!map.getSource('legs'))return;cancelAnimationFrame(legT);const L=legList(),put=e=>map.getSource('legs').setData(fc(L.map(({p,q})=>({type:'Feature',properties:{ac:p.ac,q},geometry:{type:'LineString',coordinates:[[origin.lon,origin.lat],[origin.lon+(p.lon-origin.lon)*e,origin.lat+(p.lat-origin.lat)*e]]}}))));
 if(!grow||calm.matches||!L.length){put(1);return says()}map.getSource('says').setData(fc([]));const t0=performance.now(),step=t=>{const x=Math.min(1,Math.max(.01,(t-t0)/800));put(1-(1-x)**3);if(x<1)legT=requestAnimationFrame(step);else says()};legT=requestAnimationFrame(step)}
/* Each label sits on the part of its line that is on screen, clear of the panels and of the labels already placed. */
function says(){if(!map||!map.getSource('says'))return;const L=legList();if(!L.length)return map.getSource('says').setData(fc([]));
 const box=map.getContainer().getBoundingClientRect(),W=box.width,H=box.height,b=map.getBounds(),off=[...box.width?map.getContainer().parentNode.querySelectorAll('.leg,#flat,#card:not([hidden]),.maplibregl-ctrl-group'):[]].map(e=>{const r=e.getBoundingClientRect();return[r.left-box.left-34,r.top-box.top-14,r.right-box.left+34,r.bottom-box.top+14]}),done=[],out=[],o0=map.project([origin.lon,origin.lat]),clear=(s,mx,my)=>s.x>mx&&s.x<W-mx&&s.y>my&&s.y<H-my&&!off.some(r=>s.x>r[0]&&s.x<r[2]&&s.y>r[1]&&s.y<r[3]);
 for(const{p,q}of L.sort((x,y)=>y.q-x.q||x.p.o-y.p.o)){const at=f=>[origin.lon+(p.lon-origin.lon)*f,origin.lat+(p.lat-origin.lat)*f],P=[],n1=map.project(at(.02)),nl=Math.hypot(n1.x-o0.x,n1.y-o0.y)||1,mx=16+56*Math.abs(n1.x-o0.x)/nl,my=16+56*Math.abs(n1.y-o0.y)/nl;
  for(let i=1;i<40;i++){const c=at(i/40);if(!b.contains(c))continue;const s=map.project(c);if(clear(s,mx,my)&&Math.hypot(s.x-o0.x,s.y-o0.y)>84)P.push([c,s])}
  /* a pool right beside the start: the label runs on past it, a little higher, so that neither marker is covered */
  let near=false;if(!P.length&&b.contains(at(0))){const e=map.project(at(1)),l=Math.hypot(e.x-o0.x,e.y-o0.y);if(l>4&&l<110){const c=at(84/l),s=map.project(c);if(clear(s,mx,my)){P.push([c,s]);near=true}}}
  if(!P.length)continue;const free=s=>done.reduce((m,d)=>Math.min(m,Math.hypot((s.x-d.x)*.6,(s.y-d.y)*1.6)),1e3),tries=[.6,.72,.48,.84,.36,.95,.24].map(f=>P[Math.round(f*(P.length-1))]);const g=tries.find(x=>free(x[1])>46)||tries.sort((x,y)=>free(y[1])-free(x[1]))[0];done.push(g[1]);
  const dx=p.lon-origin.lon,dy=p.lat-origin.lat,deg=Math.hypot(dx*.7,dy)||1e-6,h=150*360/(512*2**map.getZoom())*.7/deg/Math.max(.35,Math.cos(map.getPitch()*Math.PI/180));
  out.push({type:'Feature',properties:{say:p.say,near,ac:p.ac,q,o:q===2?-1:p.o},geometry:{type:'LineString',coordinates:[[g[0][0]-dx*h,g[0][1]-dy*h],[g[0][0]+dx*h,g[0][1]+dy*h]]}})}
 map.getSource('says').setData(fc(out))}
function feed(){if(!map||!map.getSource('pools'))return;map.getSource('pools').setData(fc(pools.map(({lat,lon,...p})=>({type:'Feature',properties:p,geometry:{type:'Point',coordinates:[lon,lat]}}))));map.setFilter('pick',['==',['get','id'],sel||'-']);columns();const n=legList().length;legs(n&&!shown);shown=n}
function rise(on){if(three===on)return;three=on;cb.three&&cb.three(on);cancelAnimationFrame(timer);const a=grow,b=on?1:0,t0=performance.now(),d=calm.matches?1:650;if(on&&!grow){grow=.001;columns()}
 const step=t=>{const x=Math.min(1,(t-t0)/d),e=1-(1-x)**3;grow=a+(b-a)*e;if(map.getLayer('col'))map.setPaintProperty('col','fill-extrusion-height',['*',['get','h'],grow]);if(x<1)timer=requestAnimationFrame(step);else{grow=b;columns()}};timer=requestAnimationFrame(step)}
const ms=n=>calm.matches?0:n;
return{
 start(el,o){cb=o;fr=o.fr;metro=o.metro;
  if(!window.maplibregl)throw Error('no map library');maplibregl.setWorkerUrl(LIB+'maplibre-gl-csp-worker.js');
  map=new maplibregl.Map({container:el,style:style(),bounds:[[-73.73,45.435],[-73.5,45.625]],fitBoundsOptions:{padding:14},maxBounds:[[-74.35,45.15],[-73.1,45.95]],minZoom:8.5,maxZoom:18,maxPitch:72,attributionControl:false,locale:o.locale,cooperativeGestures:false,canvasContextAttributes:{antialias:true}});
  map.addControl(new maplibregl.AttributionControl({compact:true}),'bottom-left');map.addControl(new maplibregl.NavigationControl({visualizePitch:true}),'bottom-right');
  map.getCanvas().setAttribute('aria-label',o.label);
  map.on('style.load',feed);let q=0;map.on('zoom',()=>{if(three&&!q){q=1;requestAnimationFrame(()=>{q=0;columns()})}});
  map.on('pitch',()=>{const p=map.getPitch();if(p>12)rise(true);else if(p<4)rise(false)});
  map.on('click',e=>{if(picking){cb.place(e.lngLat.lat,e.lngLat.lng);return}const b=[[e.point.x-13,e.point.y-13],[e.point.x+13,e.point.y+13]],f=map.queryRenderedFeatures(b,{layers:['col','fit','own','none']});
   const r={fit:0,own:1,none:2},best=f.map(x=>pools.find(p=>p.id===x.properties.id)).filter(Boolean).map(p=>{const s=map.project([p.lon,p.lat]);return[p,r[p.st],Math.hypot(s.x-e.point.x,s.y-e.point.y)]}).sort((x,y)=>x[1]-y[1]||x[2]-y[2])[0];cb.choose(best?best[0].id:'')});
  map.on('moveend',()=>says());
  map.on('mousemove',e=>{map.getCanvas().style.cursor=picking?'crosshair':map.queryRenderedFeatures(e.point,{layers:['col','fit','own','none'].filter(l=>map.getLayer(l))}).length?'pointer':''});
  map.once('load',()=>cb.ready&&cb.ready());map.on('error',()=>{})},
 show(list,id){pools=list;sel=id;feed()},
 pick(on){picking=on;if(map)map.getCanvas().style.cursor=on?'crosshair':''},
 from(p){if(!map)return;origin=p||null;shown=legList().length;legs(true);if(!p){mark&&mark.remove();mark=null;return}if(!mark){const d=document.createElement('div');d.className='me';mark=new maplibregl.Marker({element:d,draggable:true,anchor:'center'});mark.on('drag',()=>{const l=mark.getLngLat();origin={lat:l.lat,lon:l.lng};cancelAnimationFrame(legT);map.getSource('says').setData(fc([]));map.getSource('legs').setData(fc(legList().map(({p,q})=>({type:'Feature',properties:{ac:p.ac,q},geometry:{type:'LineString',coordinates:[[l.lng,l.lat],[p.lon,p.lat]]}}))))});mark.on('dragend',()=>{const l=mark.getLngLat();cb.place(l.lat,l.lng)})}
  mark.setLngLat([p.lon,p.lat]).addTo(map)},
 go(p){if(!map)return;if(!origin)return map.easeTo({center:[p.lon,p.lat],zoom:Math.max(map.getZoom(),13.2),offset:[0,-70],duration:ms(900)});
  /* with a start point, frame the whole line above the card */
  const H=map.getContainer().clientHeight,k=map.getContainer().parentNode.querySelector('#card'),bot=Math.min((k?k.offsetHeight:0)+34,H-210);
  map.fitBounds([[Math.min(origin.lon,p.lon),Math.min(origin.lat,p.lat)],[Math.max(origin.lon,p.lon),Math.max(origin.lat,p.lat)]],{padding:{top:110,bottom:Math.max(34,bot),left:46,right:66},maxZoom:14.2,bearing:map.getBearing(),pitch:map.getPitch(),duration:ms(900)})},
 fit(L){if(!map||!L.length)return;const b=new maplibregl.LngLatBounds();L.forEach(p=>b.extend([p.lon,p.lat]));map.fitBounds(b,{padding:{top:50,bottom:60,left:40,right:50},maxZoom:12.8,bearing:map.getBearing(),pitch:map.getPitch(),duration:ms(900)})},
 sees(L){if(!map)return true;const b=map.getBounds();return L.some(p=>b.contains([p.lon,p.lat]))},
 tilt(on){map&&map.easeTo({pitch:on?60:0,bearing:on?-28:0,zoom:map.getZoom()+(on?.35:-.35),duration:ms(1100)})}
}})();
