maplibregl.setWorkerUrl('vendor/maplibre-5.24.2/maplibre-gl-csp-worker.js');
const o=document.getElementById('o'),seen={};
const m=new maplibregl.Map({container:'m',center:[-73.67,45.53],zoom:12.6,fadeDuration:0,style:{version:8,sources:{o:{type:'vector',url:'https://tiles.openfreemap.org/planet'}},layers:[{id:'p',type:'circle',source:'o','source-layer':'poi',filter:['==',['get','class'],'railway']}]}});
m.on('error',e=>{o.textContent+=' ERR '+(e.error&&e.error.message)});
const spots=[[-73.67,45.53],[-73.85,45.47],[-73.5,45.46],[-73.85,45.53]];let i=0;
m.on('idle',()=>{for(const f of m.querySourceFeatures('o',{sourceLayer:'poi',filter:['==',['get','class'],'railway']})){const p=f.properties,c=f.geometry.coordinates;if(p.subclass!=='tram_stop')seen[p.name+'|'+p.subclass]=[+c[1].toFixed(4),+c[0].toFixed(4)]}
 if(++i<spots.length)m.jumpTo({center:spots[i]});else{o.textContent='DONE '+Object.keys(seen).length+' '+Object.entries(seen).map(([k,v])=>k+'|'+v).join('; ')}});
