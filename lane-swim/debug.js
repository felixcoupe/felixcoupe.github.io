const o=document.getElementById('o'),seen={},log=s=>{o.textContent+='\n'+Math.round(performance.now())+' '+s};
document.getElementById('m').style.cssText='width:480px;height:480px';
addEventListener('error',e=>log('ERR '+e.message));addEventListener('securitypolicyviolation',e=>log('CSP '+e.violatedDirective+' '+e.blockedURI));
const g=document.createElement('canvas').getContext('webgl2');log('webgl2 '+!!g+' '+(g?g.getParameter(g.VERSION):''));
fetch('https://tiles.openfreemap.org/planet').then(r=>r.json()).then(j=>log('tilejson '+j.tiles[0]+' '+j.maxzoom)).catch(e=>log('fetch '+e));
maplibregl.setWorkerUrl('vendor/maplibre-5.24.2/maplibre-gl-csp-worker.js');
const m=new maplibregl.Map({container:'m',center:[-73.62,45.53],zoom:12.05,fadeDuration:0,style:{version:8,sources:{o:{type:'vector',url:'https://tiles.openfreemap.org/planet'}},layers:[{id:'p',type:'circle',source:'o','source-layer':'poi',filter:['==',['get','class'],'railway']}]}});
m.on('error',e=>log('MAP '+(e.error&&e.error.message)));m.on('style.load',()=>log('style'));m.on('load',()=>log('load'));m.on('sourcedata',e=>{if(e.tile)log('tile')});
const S=[];for(let x=-73.95;x<-73.42;x+=.1)for(let y=45.42;y<45.68;y+=.07)S.push([x,y]);let i=0;
m.on('idle',()=>{for(const f of m.querySourceFeatures('o',{sourceLayer:'poi',filter:['==',['get','class'],'railway']})){const p=f.properties,c=f.geometry.coordinates;if(p.subclass!=='tram_stop')seen[p.name+'|'+p.subclass]=[+c[1].toFixed(4),+c[0].toFixed(4)]}
 if(i<S.length)m.jumpTo({center:S[i++]});else{o.textContent='DONE '+Object.keys(seen).length+' '+Object.entries(seen).map(([k,v])=>k+'|'+v).join('; ')}});
