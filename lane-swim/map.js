/* The city map: MapLibre GL drawing OpenFreeMap tiles in this site's own colours. app.js tells it which pools fit. */
const LaneMap=(()=>{
const BASE=document.currentScript.src.replace(/map\.js.*$/,''),LIB=BASE+'vendor/maplibre-5.24.2/',TILES='https://tiles.openfreemap.org/',dark=matchMedia('(prefers-color-scheme:dark)'),calm=matchMedia('(prefers-reduced-motion:reduce)');
const COL=()=>dark.matches?{land:'#0c1c27',park:'#10272a',water:'#134a63',shore:'#1c6482',road:'#1c3441',major:'#28495a',build:'#1d3a49',build2:'#2b5265',ink:'#dcebf1',soft:'#83a3b1',halo:'#0c1c27',metro:'#5f8395',pub:'#33e1c6',priv:'#ffa557',pick:'#ffffff',rim:'#0c1c27'}
:{land:'#f2f5f6',park:'#dfeae1',water:'#9fd3e6',shore:'#86c3da',road:'#ffffff',major:'#ffffff',build:'#dde5e9',build2:'#cfdae0',ink:'#14313f',soft:'#5c7682',halo:'#f7fafb',metro:'#8ba4b0',pub:'#00877b',priv:'#cf4f12',pick:'#0b2430',rim:'#ffffff'};
let map=null,cb={},pools=[],sel='',picking=false,three=false,grow=0,mark=null,metro=null,timer=0,fr=false;
const fc=f=>({type:'FeatureCollection',features:f});
const z=(...a)=>['interpolate',['exponential',1.5],['zoom'],...a];
function style(){const c=COL(),V={source:'o'},cls=(...a)=>['match',['get','class'],a,true,false],line=['==',['geometry-type'],'LineString'],nm=['coalesce',['get',fr?'name:fr':'name:en'],['get','name']],F=['Noto Sans Regular'],B=['Noto Sans Bold'],
 road=(id,sl,f,min,col,w)=>({id,type:'line',...V,'source-layer':sl,minzoom:min,filter:f,layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':col,'line-width':w}});
 const kind=['match',['get','ac'],'pub',c.pub,c.priv],fit=['==',['get','st'],'fit'];
 return{version:8,glyphs:TILES+'fonts/{fontstack}/{range}.pbf',light:{anchor:'viewport',position:[1.3,210,35],intensity:dark.matches?.45:.3},
 sources:{o:{type:'vector',url:TILES+'planet'},metro:{type:'geojson',data:metro||fc([])},pools:{type:'geojson',data:fc([]),promoteId:'id'},cols:{type:'geojson',data:fc([])}},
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
 {id:'road-name',type:'symbol',...V,'source-layer':'transportation_name',minzoom:13.5,layout:{'symbol-placement':'line','text-field':['coalesce',['get','name:fr'],['get','name']],'text-font':F,'text-size':11},paint:{'text-color':c.soft,'text-halo-color':c.halo,'text-halo-width':1.4}},
 {id:'stop-name',type:'symbol',source:'metro',minzoom:12.6,filter:['==',['geometry-type'],'Point'],layout:{'text-field':['get','name'],'text-font':F,'text-size':11,'text-anchor':'left','text-offset':[.8,0]},paint:{'text-color':c.soft,'text-halo-color':c.halo,'text-halo-width':1.4}},
 {id:'hood',type:'symbol',...V,'source-layer':'place',minzoom:10,maxzoom:14.5,filter:cls('suburb','neighbourhood','quarter'),layout:{'text-field':nm,'text-font':F,'text-size':z(10,10.5,14,13),'text-max-width':7,'text-padding':14},paint:{'text-color':c.soft,'text-halo-color':c.halo,'text-halo-width':1.4}},
 {id:'town',type:'symbol',...V,'source-layer':'place',maxzoom:13,filter:cls('city','town','village'),layout:{'text-field':nm,'text-font':B,'text-size':['match',['get','class'],'city',14,11.5],'text-padding':10,'symbol-sort-key':['coalesce',['get','rank'],9]},paint:{'text-color':c.ink,'text-halo-color':c.halo,'text-halo-width':1.6,'text-opacity':.8}},
 {id:'none',type:'circle',source:'pools',filter:['==',['get','st'],'none'],paint:{'circle-pitch-alignment':'map','circle-radius':z(9,2.6,14,5),'circle-color':kind,'circle-opacity':.38}},
 {id:'own',type:'circle',source:'pools',filter:['==',['get','st'],'own'],paint:{'circle-pitch-alignment':'map','circle-radius':z(9,4,14,8),'circle-color':c.land,'circle-stroke-color':kind,'circle-stroke-width':2.4}},
 {id:'pick',type:'circle',source:'pools',filter:['==',['get','id'],'-'],paint:{'circle-pitch-alignment':'map','circle-radius':z(9,13,14,22),'circle-color':c.pick,'circle-opacity':.18,'circle-stroke-color':c.pick,'circle-stroke-width':2}},
 {id:'fit',type:'circle',source:'pools',filter:fit,paint:{'circle-pitch-alignment':'map','circle-radius':z(9,6,14,11),'circle-color':kind,'circle-stroke-color':c.rim,'circle-stroke-width':2}},
 {id:'col',type:'fill-extrusion',source:'cols',paint:{'fill-extrusion-color':['match',['get','ac'],'pub',c.pub,c.priv],'fill-extrusion-height':['*',['get','h'],grow],'fill-extrusion-opacity':.93,'fill-extrusion-vertical-gradient':true}},
 {id:'when',type:'symbol',source:'pools',filter:fit,minzoom:10.4,layout:{'text-field':['step',['zoom'],['get','t'],12.6,['format',['get','name'],{},'\n',{},['get','t'],{}]],'text-font':B,'text-size':['step',['zoom'],11.5,12.6,12.5],'text-anchor':'top','text-offset':[0,.95],'text-max-width':9,'symbol-sort-key':['get','o'],'text-padding':3},paint:{'text-color':c.ink,'text-halo-color':c.halo,'text-halo-width':1.8}}]}}
/* In 3D each pool that fits stands up as a column. Its height is the lane time that day, and it keeps its size on screen at every zoom. */
function columns(){if(!map||!map.getSource('cols'))return;const mpp=40075016*Math.cos(45.5*Math.PI/180)/(512*2**map.getZoom()),r=8.5*mpp,k=Math.PI/180;
 map.getSource('cols').setData(fc(grow?pools.filter(p=>p.st==='fit').map(p=>({type:'Feature',properties:{id:p.id,ac:p.ac,h:mpp*Math.min(150,18+p.hrs*11)},geometry:{type:'Polygon',coordinates:[[...Array(29)].map((_,i)=>[p.lon+Math.cos(i/14*Math.PI)*r/(111320*Math.cos(45.5*k)),p.lat+Math.sin(i/14*Math.PI)*r/111320])]}})):[]))}
function feed(){if(!map||!map.getSource('pools'))return;map.getSource('pools').setData(fc(pools.map(({lat,lon,...p})=>({type:'Feature',properties:p,geometry:{type:'Point',coordinates:[lon,lat]}}))));map.setFilter('pick',['==',['get','id'],sel||'-']);columns()}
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
  map.on('mousemove',e=>{map.getCanvas().style.cursor=picking?'crosshair':map.queryRenderedFeatures(e.point,{layers:['col','fit','own','none'].filter(l=>map.getLayer(l))}).length?'pointer':''});
  map.once('load',()=>cb.ready&&cb.ready());map.on('error',e=>{cb.fail&&cb.fail(e)});
  dark.addEventListener('change',()=>map.setStyle(style(),{diff:false}))},
 show(list,id){pools=list;sel=id;feed()},
 pick(on){picking=on;if(map)map.getCanvas().style.cursor=on?'crosshair':''},
 from(p,moved){if(!map)return;if(!p){mark&&mark.remove();mark=null;return}if(!mark){const d=document.createElement('div');d.className='me';mark=new maplibregl.Marker({element:d,draggable:true,anchor:'center'});mark.on('dragend',()=>{const l=mark.getLngLat();cb.place(l.lat,l.lng)})}
  mark.setLngLat([p.lon,p.lat]).addTo(map);if(moved)map.easeTo({center:[p.lon,p.lat],zoom:Math.max(map.getZoom(),11.9),duration:ms(900)})},
 go(p){map&&map.easeTo({center:[p.lon,p.lat],zoom:Math.max(map.getZoom(),13.2),offset:[0,-70],duration:ms(900)})},
 fit(L){if(!map||!L.length)return;const b=new maplibregl.LngLatBounds();L.forEach(p=>b.extend([p.lon,p.lat]));map.fitBounds(b,{padding:{top:50,bottom:60,left:40,right:50},maxZoom:12.8,duration:ms(900)})},
 sees(L){if(!map)return true;const b=map.getBounds();return L.some(p=>b.contains([p.lon,p.lat]))},
 tilt(on){map&&map.easeTo({pitch:on?60:0,bearing:on?-28:0,zoom:map.getZoom()+(on?.35:-.35),duration:ms(1100)})}
}})();
