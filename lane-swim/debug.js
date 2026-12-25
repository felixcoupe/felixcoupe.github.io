const o=document.getElementById('o'),seen={};
function rd(b,s,e,f){while(s<e){let[k,p]=vi(b,s);s=p;const t=k&7,n=k>>>3;if(t===0){const[v,q]=vi(b,s);f(n,v,0,0);s=q}else if(t===2){const[l,q]=vi(b,s);f(n,0,q,q+l);s=q+l}else if(t===5)s+=4;else s+=8}}
function vi(b,p){let r=0,m=1,x;do{x=b[p++];r+=(x&127)*m;m*=128}while(x&128);return[r,p]}
const T=(b,s,e)=>new TextDecoder().decode(b.subarray(s,e)),pk=(b,s,e)=>{const a=[];while(s<e){const[v,q]=vi(b,s);a.push(v);s=q}return a},zz=n=>n%2?-(n+1)/2:n/2;
async function tile(z,x,y,u){const r=await fetch(u.replace('{z}',z).replace('{x}',x).replace('{y}',y));if(!r.ok)return;const b=new Uint8Array(await r.arrayBuffer());
 rd(b,0,b.length,(n,v,s,e)=>{if(n!==3)return;let name='',K=[],V=[],F=[],ex=4096;rd(b,s,e,(n,v,s,e)=>{if(n===1)name=T(b,s,e);if(n===2)F.push([s,e]);if(n===3)K.push(T(b,s,e));if(n===4){let q='';rd(b,s,e,(n,v,s,e)=>{q=n===1?T(b,s,e):v});V.push(q)}if(n===5)ex=v});
  if(name!=='poi')return;for(const[s,e]of F){let g=[],t=[];rd(b,s,e,(n,v,s,e)=>{if(n===2)t=pk(b,s,e);if(n===4)g=pk(b,s,e)});const p={};for(let i=0;i<t.length;i+=2)p[K[t[i]]]=V[t[i+1]];if(p.class!=='railway')continue;
   const X=(x+zz(g[1])/ex)/2**z,Y=(y+zz(g[2])/ex)/2**z;seen[p.name+'|'+p.subclass]=[(Math.atan(Math.sinh(Math.PI*(1-2*Y)))*180/Math.PI).toFixed(4),(X*360-180).toFixed(4)].join(',')}})}
(async()=>{const u=(await(await fetch('https://tiles.openfreemap.org/planet')).json()).tiles[0],z=+(location.hash.slice(1)||12),n=2**z,tx=l=>Math.floor((l+180)/360*n),ty=l=>Math.floor((1-Math.asinh(Math.tan(l*Math.PI/180))/Math.PI)/2*n),J=[];
for(let x=tx(-73.99);x<=tx(-73.42);x++)for(let y=ty(45.71);y<=ty(45.39);y++)J.push([x,y]);
while(J.length)await Promise.all(J.splice(0,8).map(([x,y])=>tile(z,x,y,u).catch(e=>{o.textContent+=e})));
o.textContent='DONE '+Object.keys(seen).length+' '+Object.entries(seen).map(([k,v])=>k+'|'+v).join('; ')})();
