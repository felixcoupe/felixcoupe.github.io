/* Is this guess right, close or wrong? Spelling slips count as right; a missing part counts as close. */
const PLAIN=new Set('the and for with from into over battle war treaty peace lake river mount mountain city king queen great game world stone wall league stadium limit theorem novel song band film story comet hole years hundred last first black blue third wild island islands sea saint united club theory law effect empire league super legend street house lord emperor book play album opera day night'.split(' ')),SKIP=new Set(['the','a','an','of','and','fc']);
function norm(s){return String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/&/g,' and ').replace(/ø/g,'o').replace(/ß/g,'ss').replace(/æ/g,'ae').replace(/ł/g,'l').replace(/['’.]/g,'').replace(/[^a-z0-9]+/g,' ').trim()}
function lev(a,b){if(Math.abs(a.length-b.length)>2)return 9;let p=[...Array(b.length+1).keys()],pp=null;for(let i=1;i<=a.length;i++){const r=[i];for(let j=1;j<=b.length;j++){r[j]=Math.min(p[j]+1,r[j-1]+1,p[j-1]+(a[i-1]!==b[j-1]));if(pp&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])r[j]=Math.min(r[j],pp[j-2]+1)}pp=p;p=r}return p[b.length]}
const like=(a,b)=>a===b||(!/\d/.test(a+b)&&Math.min(a.length,b.length)>=4&&Math.max(a.length,b.length)>=5&&lev(a,b)<=(b.length<9?1:2));
const words=s=>norm(s).split(' ').filter(w=>w&&!SKIP.has(w));
function judge(guess,p){const g=words(guess);if(!g.length)return'empty';const all=[p.answer,...(p.ok||[])];
 for(const t of all){const w=words(t),a=g.join(''),b=w.join('');if(b.length>=9&&!/\d/.test(a+b)&&![...g,...w].some(x=>/^[ivx]+$/.test(x))&&lev(a,b)<2)return'right';if(g.join('')===w.join('')||(g.length===w.length&&g.every((x,i)=>like(x,w[i]))))return'right'}
 const key=new Set(all.flatMap(words).filter(w=>w.length>3&&!PLAIN.has(w)&&!/^\d+$/.test(w)));
 return g.some(x=>x.length>3&&[...key].some(k=>like(x,k)))?'close':'wrong'}
if(typeof module!=='undefined')module.exports={judge,norm};
