/* Third Degree. Everything a player does stays in this browser. */
const T=[
 {id:'history',n:'History',c:'#8a3b24',p:'M4 36V4h32v24H14V14h12v6'},
 {id:'football',n:'Football',c:'#17703f',p:'M20 3l15 9v17l-15 9-15-9V12zM20 3v-6M35 29l6 4M5 29l-6 4'},
 {id:'science',n:'Science',c:'#1c5cb0',p:'M20 13a7 7 0 100 14 7 7 0 000-14zM20 3a17 17 0 100 34 17 17 0 000-34'},
 {id:'games',n:'Games',c:'#5a3cc0',p:'M4 14h10V4h12v10h10v12H26v10H14V26H4z'},
 {id:'music',n:'Music',c:'#b8225f',p:'M0 10q10-14 20 0t20 0M0 30q10-14 20 0t20 0'},
 {id:'screen',n:'Film and TV',c:'#a2470b',p:'M4 4h13v13H4zM23 4h13v13H23zM4 23h13v13H4zM23 23h13v13H23z'},
 {id:'places',n:'Places',c:'#00696f',p:'M0 30Q12 6 40 14M0 40Q16 16 40 24M0 18Q8 0 40 4M10 40q14-12 30-6'},
 {id:'books',n:'Books',c:'#45506b',p:'M5 0v40M12 0v40M16 0v40M26 0v40M33 0v40M12 8h4M26 30h7'}];
const LV=['Easy','Medium','Hard'],KEY='third-degree',$=i=>document.getElementById(i),esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),th=id=>T.find(t=>t.id===id);
const pat=t=>`url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='40' height='40'><path d='${t.p}' fill='none' stroke='#fff' stroke-width='2.5'/></svg>`)}")`;
const pad=n=>String(n).padStart(2,'0'),today=()=>{const d=new Date();return`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`},D=s=>new Date(s+'T12:00:00'),nice=(s,o={weekday:'long',day:'numeric',month:'long'})=>D(s).toLocaleDateString('en-GB',o),back=s=>{const d=D(s);d.setDate(d.getDate()-1);return`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`};
const pts=n=>n+(n===1?' point':' points');
let S={v:1,themes:[],days:{}},DAYS=null,CACHE={},pick=null,note='',giving=false,shown=today();
try{const s=JSON.parse(localStorage.getItem(KEY));if(s&&s.v===1)S={...S,...s}}catch(e){}
S.themes=(S.themes||[]).filter(th);
let canSave=true;const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S));canSave=true}catch(e){canSave=false}};
async function get(f){const r=await fetch(f);if(!r.ok)throw new Error(f+' '+r.status);return r.json()}
async function day(d){if(!CACHE[d]){const b=atob(await get(d+'.json'));CACHE[d]=JSON.parse(new TextDecoder().decode(Uint8Array.from(b,c=>c.charCodeAt(0))))}return CACHE[d]}
/* scores */
const rounds=(d,t)=>S.days[d]?.[t]?.r||[],round=(d,t,n)=>rounds(d,t)[n]||{o:[],w:[],s:''},left=(r,p)=>Math.max(0,10-r.o.reduce((a,i)=>a+p.clues[i][0],0)-r.w.length),score=(d,t)=>rounds(d,t).reduce((a,r)=>a+(r?.s==='won'?r.p:0),0),over=(d,t)=>[0,1,2].every(n=>round(d,t,n).s),nextN=(d,t)=>{const n=[0,1,2].findIndex(n=>!round(d,t,n).s);return n<0?2:n};
function put(d,t,n,r){const x=(S.days[d]??={})[t]??={r:[]};x.r[n]=r;for(let i=0;i<n;i++)x.r[i]??={o:[],w:[],s:''};if(over(d,t)&&d===today())x.on=true;save()}
function streak(){const did=d=>Object.values(S.days[d]||{}).some(x=>x.on);let d=today(),n=0;if(!did(d))d=back(d);while(did(d)){n++;d=back(d)}return n}
/* which page */
const route=()=>{const[a,b,c]=location.hash.replace(/^#\/?/,'').split('/');const ok=d=>/^\d{4}-\d\d-\d\d$/.test(d||'')&&DAYS.includes(d)&&d<=today();const last=[...DAYS].filter(d=>d<=today()).pop();return th(a)?{v:'play',t:a,d:ok(b)?b:last,n:/^[123]$/.test(c)?c-1:c==='result'?3:null}:a==='days'?{v:'days'}:a==='themes'?{v:'pick'}:{v:'home',d:a==='day'&&ok(b)?b:last}};
const go=h=>{if(location.hash===h)draw();else location.hash=h},link=(t,d,x)=>`#/${t}/${d}${x?'/'+x:''}`;
const TICK='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.500l3.500 3.500L13 4.500" fill="none" stroke="currentColor" stroke-width="2.500"/></svg>';
function bar(play){$('top').innerHTML=`<div class="w"><a class="brand" href="#/">Third Degree</a>${play?`<a class="q" href="${play===today()?'#/':'#/day/'+play}">All themes</a>`:'<a class="q" href="#/days">Past days</a>'}<button class="q" data-act="help">How to play</button></div>`}
function dress(t){const b=document.body;b.className=t?'play':'';b.style.setProperty('--c',t?t.c:'');b.style.setProperty('--p',t?pat(t):'');document.querySelectorAll('meta[name=theme-color]').forEach((m,i)=>m.content=t?t.c:i?'#16181d':'#ffffff')}
async function draw(focus){giving=false;const M=$('main');shown=today();
 try{DAYS??=(await get('days.json')).days;if(!DAYS.some(d=>d<=today()))throw new Error('no day yet');
  const r=route();if(r.v==='home'&&!S.themes.length)r.v='pick';
  if(r.v==='play'){const P=(await day(r.d))[r.t];const n=r.n??(over(r.d,r.t)?3:nextN(r.d,r.t));bar(r.d);dress(th(r.t));document.title=th(r.t).n+' | Third Degree';if(n===3&&over(r.d,r.t))result(M,r,P);else play(M,r,P,Math.min(n,nextN(r.d,r.t)))}
  else{bar();dress();document.title='Third Degree, a daily guessing game';r.v==='pick'?picker(M):r.v==='days'?past(M):home(M,r.d)}
 }catch(e){console.error(e);bar();dress();DAYS=DAYS?.length?DAYS:null;M.innerHTML='<div class="w lead"><h1>The puzzles didn’t load</h1><p>Check your connection, then try again.</p><div><button class="btn" data-act="again">Try again</button></div></div>'}
 if(focus){scrollTo(0,0);M.focus({preventScroll:true})}}
function dots(d,t){return`<span class="dots" aria-hidden="true">${[0,1,2].map(n=>{const r=round(d,t,n);return`<i class="${r.s}">${r.s==='won'?r.p:r.s==='lost'?'×':''}</i>`}).join('')}</span>`}
function home(M,d){const late=d!==today()&&!/^#\/day\//.test(location.hash),L=T.filter(t=>S.themes.includes(t.id)),done=L.filter(t=>over(d,t.id)).length,tot=L.reduce((a,t)=>a+score(d,t.id),0),s=streak(),isT=d===today();
 M.innerHTML=`<div class="w"><div class="lead"><h1>${nice(d)}</h1><p class="soft">${late?'Today’s puzzles aren’t out yet, so here are the latest ones.':done===L.length?`All done, with ${tot} points out of ${L.length*30}.${isT?' New puzzles come at midnight.':''}`:'Three answers in each theme, from easy to hard.'}</p></div>
 <ul class="tiles">${L.map(t=>{const st=over(d,t.id)?score(d,t.id)+' of 30':rounds(d,t.id).length?'Carry on':'Play';return`<li><a class="tile pat" style="--c:${t.c};--p:${esc(pat(t))}" href="${link(t.id,d)}"><b>${t.n}</b><span>${dots(d,t.id)}${st}</span></a></li>`}).join('')}</ul>
 <div class="bar"><p>${s>1?`<b>${s} days in a row</b>`:s===1?'<span class="soft">Come back tomorrow to start a streak.</span>':''}${canSave?'':' This browser isn’t saving your scores.'}</p>${done===L.length&&tot?'<button class="btn" data-act="shareday">Share the day</button>':''}<a class="btn line" href="#/themes">Change themes</a></div></div>`}
function picker(M){pick??=new Set(S.themes);const first=!S.themes.length;
 M.innerHTML=`<div class="w"><div class="lead"><h1>${first?'Who, what or where is it?':'Your themes'}</h1><p>${first?'Three answers a day in each theme, from easy to hard. Turn over clue cards, but spend as few points as you can. Which themes do you want?':'Choose the ones you want to see each day.'}</p></div>
 <ul class="tiles">${T.map(t=>`<li><button class="tile pat" style="--c:${t.c};--p:${esc(pat(t))}" data-pick="${t.id}" aria-pressed="${pick.has(t.id)}"><b>${t.n}</b><span><span class="tick">${TICK}</span></span></button></li>`).join('')}</ul>
 <div class="stick"><button class="btn" data-act="start" ${pick.size?'':'disabled'}>${pickText(first)}</button></div></div>`}
const pickText=first=>!pick.size?'Pick at least one theme':first?`Play ${pick.size===1?'1 theme':pick.size+' themes'}`:'Save themes';
function past(M){const L=DAYS.filter(d=>d<=today()).reverse();M.innerHTML=`<div class="w"><div class="lead"><h1>Past days</h1><p class="soft">Play any day you missed. Only puzzles played on the day count towards your streak.</p></div><ul class="days">${L.map(d=>{const t=Object.keys(S.days[d]||{}).filter(k=>over(d,k)),p=t.reduce((a,k)=>a+score(d,k),0);return`<li><a href="#/day/${d}">${d===today()?'Today':nice(d)}<span>${t.length?`${p} of ${t.length*30}`:'Not played'}</span></a></li>`}).join('')}</ul></div>`}
const sub=(r,n)=>`<div class="sub"><h1>${th(r.t).n}${r.d===today()?'':`<small>${nice(r.d,{day:'numeric',month:'long'})}</small>`}</h1><div class="steps" role="group" aria-label="Difficulty">${LV.map((l,i)=>{const x=round(r.d,r.t,i);return`<button data-n="${i}" ${i===n?'aria-current="step"':''} ${i>nextN(r.d,r.t)?'disabled':''}>${l}${x.s?`<span aria-label="${x.s==='won'?pts(x.p):'missed'}">${x.s==='won'?x.p:'×'}</span>`:''}</button>`}).join('')}</div></div>`;
let C=null;
function play(M,r,P,n){const p=P[n],x=round(r.d,r.t,n),l=left(x,p);C={r,P,p,n};
 const cards=p.clues.map(([c,a,t],i)=>{const up=x.o.includes(i),late=x.s&&!up;return`<button class="card ${up||late?'up':''} ${late?'late':''}" data-i="${i}" ${up||late?'aria-disabled="true"':c>=l?'disabled':''}>${face(c,a,t,up||late)}</button>`}).join('');
 M.innerHTML=`<div class="w">${sub(r,n)}<div class="board"><div class="left"><div><p class="kind">${esc(p.kind)}</p><p class="free">${esc(p.free)}</p></div>${x.s?ended(r,p,x,n):`<div class="meter" id="meter">${meter(l)}</div><form class="ask" id="ask"><label class="sr" for="g">Your guess</label><input id="g" placeholder="Your guess" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="go" maxlength="80"><button class="btn">Guess</button></form><div><p class="say" id="say" role="status">${esc(note)}</p><p class="tried" id="tried">${tried(x)}</p></div>`}</div><div><div class="cards" aria-label="Clue cards" role="group">${cards}</div>${x.s?'':'<button class="give" data-act="give">Give up on this one</button>'}</div></div></div>`;note=''}
const face=(c,a,t,up)=>`<span class="in"><span class="bk pat" ${up?'aria-hidden="true"':''}><b>${esc(a)}</b><em>${'<i></i>'.repeat(c)}<u>${pts(c)}</u></em></span><span class="ft" ${up?'':'aria-hidden="true"'}>${up?`<small>${esc(a)}</small><b>${esc(t)}</b>`:''}</span></span>`;
const meter=l=>`<div aria-hidden="true">${[...Array(10).keys()].map(i=>`<i class="${i<l?'':'off'}"></i>`).join('')}</div><span>${pts(l)} left</span>`,tried=x=>x.w.length?'Tried: '+x.w.map(w=>`<s>${esc(w)}</s>`).join(''):'';
function ended(r,p,x,n){const last=n===2;return`<div class="done"><p>${x.s==='won'?`Solved with ${pts(x.p)}`:'Not this time. It was'}</p><h2>${esc(p.answer)}</h2><p>${esc(p.fact)}</p><div class="row"><button class="btn" data-act="${last?'result':'next'}">${last?'See your result':'Go to '+LV[n+1].toLowerCase()}</button><a href="${esc(/^https:\/\//.test(p.source)?p.source:'#')}" target="_blank" rel="noopener">Read more</a></div></div>`}
function result(M,r,P){const s=score(r.d,r.t),nx=T.find(t=>S.themes.includes(t.id)&&!over(r.d,t.id));
 M.innerHTML=`<div class="w">${sub(r,-1)}<div class="sum"><p class="big">${s} of 30</p><ol>${P.map((p,i)=>{const x=round(r.d,r.t,i);return`<li><button data-n="${i}">${esc(p.answer)}<span>${x.s==='won'?pts(x.p):'Missed'}</span></button></li>`}).join('')}</ol><div class="row"><button class="btn" data-act="share">Share your score</button>${nx?`<a class="btn line" href="${link(nx.id,r.d)}">Play ${nx.n}</a>`:`<a class="btn line" href="${r.d===today()?'#/':'#/day/'+r.d}">See all themes</a>`}</div><p class="say" id="say" role="status"></p></div></div>`}
/* playing */
const tell=(t,shake)=>{const s=$('say');if(!s)return;s.textContent=t;s.classList.remove('shake');if(shake){void s.offsetWidth;s.classList.add('shake')}};
function flip(el){const i=+el.dataset.i,{r,p,n}=C,x=round(r.d,r.t,n),[c,a,t]=p.clues[i];if(x.s||x.o.includes(i)||c>=left(x,p))return;
 const y={...x,o:[...x.o,i]};put(r.d,r.t,n,y);const f=el.querySelector('.ft');f.innerHTML=`<small>${esc(a)}</small><b>${esc(t)}</b>`;f.removeAttribute('aria-hidden');el.querySelector('.bk').setAttribute('aria-hidden','true');el.setAttribute('aria-disabled','true');void el.offsetWidth;el.classList.add('up');$('live').textContent=a+': '+t;tell('');spend(y)}
function spend(x){const l=left(x,C.p);$('meter').innerHTML=meter(l);document.querySelectorAll('.card:not(.up)').forEach(e=>e.disabled=C.p.clues[e.dataset.i][0]>=l);if(l===1)tell('Last point. Your next guess decides it.')}
function guess(v){const{r,p,n}=C,x=round(r.d,r.t,n),j=judge(v,p),g=$('g');if(x.s||j==='empty')return g.focus();
 if(j==='right'){put(r.d,r.t,n,{...x,s:'won',p:left(x,p)});return finish(`Yes, ${p.answer}.`)}
 if(j==='close')return tell('Close: part of that is right. No points lost.',true);
 if(x.w.some(w=>norm(w)===norm(v)))return tell('You’ve tried that one already.',true);
 const y={...x,w:[...x.w,v.trim().slice(0,80)]};if(!left(y,p)){put(r.d,r.t,n,{...y,s:'lost'});return finish(`Out of points. It was ${p.answer}.`)}
 put(r.d,r.t,n,y);g.value='';tell('No, that’s not it. 1 point lost.',true);$('tried').innerHTML=tried(y);spend(y)}
function finish(t){$('live').textContent=t;const h=link(C.r.t,C.r.d,C.n+1);history.replaceState(null,'',h);draw(true)}
async function share(text,b){try{if(navigator.share&&matchMedia('(pointer:coarse)').matches){await navigator.share({text});return}await navigator.clipboard.writeText(text);b.textContent='Copied'}catch(e){if(e.name!=='AbortError'){tell('Your browser didn’t allow sharing.');b.textContent='Couldn’t copy'}}}
const line=x=>'🟩'.repeat(x.s==='won'?x.p:0)+'⬛'.repeat(10-(x.s==='won'?x.p:0)),site=()=>location.origin+'/';
document.addEventListener('click',e=>{const c=e.target.closest('.card');if(c)return flip(c);
 const k=e.target.closest('[data-pick]');if(k){const id=k.dataset.pick;pick.has(id)?pick.delete(id):pick.add(id);k.setAttribute('aria-pressed',pick.has(id));const b=document.querySelector('[data-act=start]');b.disabled=!pick.size;b.textContent=pickText(!S.themes.length);return}
 const s=e.target.closest('[data-n]');if(s)return go(link(C?.r.t&&route().t===C.r.t?C.r.t:route().t,route().d,+s.dataset.n+1));
 const b=e.target.closest('[data-act]');if(!b)return;const r=DAYS?route():null;({
  help(){$('help').showModal()},close(){$('help').close()},again(){draw()},start(){S.themes=T.map(t=>t.id).filter(t=>pick.has(t));pick=null;save();go('#/')},
  next(){go(link(r.t,r.d,C.n+2))},result(){go(link(r.t,r.d,'result'))},
  give(){if(!giving){giving=true;b.textContent='Tap again to see the answer. You’ll score 0';return}put(r.d,r.t,C.n,{...round(r.d,r.t,C.n),s:'lost'});finish(`It was ${C.p.answer}.`)},
  share(){share(`Third Degree, ${th(r.t).n}, ${nice(r.d,{day:'numeric',month:'long'})}\n${score(r.d,r.t)} of 30\n${[0,1,2].map(n=>line(round(r.d,r.t,n))).join('\n')}\n${site()}`,b)},
  shareday(){const L=T.filter(t=>S.themes.includes(t.id));share(`Third Degree, ${nice(r.d,{day:'numeric',month:'long'})}\n${L.map(t=>`${t.n}: ${score(r.d,t.id)} of 30`).join('\n')}\n${site()}`,b)}
 })[b.dataset.act]?.()});
document.addEventListener('submit',e=>{if(e.target.id==='ask'){e.preventDefault();guess($('g').value)}});
$('help').addEventListener('click',e=>{if(e.target===$('help'))$('help').close()});
addEventListener('hashchange',()=>{if(!/themes/.test(location.hash))pick=null;draw(true)});
/* a tab left open overnight moves on to the new day, unless a puzzle is open */
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&shown!==today()){DAYS=null;if(!document.body.classList.contains('play'))draw()}});
draw();
