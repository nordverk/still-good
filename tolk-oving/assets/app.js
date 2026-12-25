const CFG=window.APP_CFG;
const $=s=>document.querySelector(s);
let EPS=[],domain='all',group='all',query='',filter='all';
let cur=null,tl=[],audio=new Audio(),waitFactor=1,autoSkip=false,sentenceMode=false,subMode=2,pausedForWait=0,waitTimer=null,sentencePausedAt=-1;
const store={get(k,d){try{return JSON.parse(localStorage.getItem(CFG.key+k))??d}catch(e){return d}},set(k,v){localStorage.setItem(CFG.key+k,JSON.stringify(v))}};
let practiced=new Set(store.get('practiced',[]));
waitFactor=store.get('wait',1);autoSkip=store.get('autoskip',false);sentenceMode=store.get('sentence',false);subMode=store.get('sub',2);
const fmt=s=>{s=Math.max(0,Math.round(s));return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

async function init(){
  const r=await fetch(CFG.catalog);EPS=(await r.json()).episodes;
  renderTabs();render();
  const last=store.get('last',null);
  if(last&&EPS.find(e=>e.id===last))$('#continue').style.display='';
  $('#continue').onclick=()=>openEp(EPS.find(e=>e.id===last),true);
  $('#search').oninput=e=>{query=e.target.value.trim().toLowerCase();render()};
  $('#clear').onclick=()=>{$('#search').value='';query='';render()};
  document.addEventListener('keydown',e=>{if(e.key==='Escape')$('#clear').click()});
  $('#filter').onchange=e=>{filter=e.target.value;render()};
  bindPlayer();
}
function domains(){return [...new Map(EPS.map(e=>[e.domain,e.domain_zh])).entries()]}
function renderTabs(){
  $('#tabs').innerHTML=`<button data-d="all" class="${domain==='all'?'on':''}">全部 ${practiced.size}/${EPS.length}</button>`+
   domains().map(([d,z])=>{const n=EPS.filter(e=>e.domain===d);return `<button data-d="${d}" class="${domain===d?'on':''}">${z} ${n.filter(e=>practiced.has(e.id)).length}/${n.length}</button>`}).join('');
  document.querySelectorAll('#tabs button').forEach(b=>b.onclick=()=>{domain=b.dataset.d;group='all';renderTabs();render()});
  const gs=[...new Set(EPS.filter(e=>domain==='all'||e.domain===domain).map(e=>e.group))];
  $('#chips').innerHTML=`<button class="chip ${group==='all'?'on':''}" data-g="all">全部类别</button>`+gs.map(g=>`<button class="chip ${group===g?'on':''}" data-g="${esc(g)}">${esc(g)}</button>`).join('');
  document.querySelectorAll('#chips .chip').forEach(b=>b.onclick=()=>{group=b.dataset.g;renderTabs();render()});
}
function visible(){return EPS.filter(e=>(domain==='all'||e.domain===domain)&&(group==='all'||e.group===group)
  &&(filter==='all'||(filter==='done')===practiced.has(e.id))
  &&(!query||(e.title+' '+e.group+' '+e.domain_zh+' '+(e.title_sv||'')+' '+e.tags.join(' ')).toLowerCase().includes(query)))}
function render(){
  const list=visible();
  $('#count').textContent=`共 ${list.length} 集 · 已练 ${practiced.size}/${EPS.length}`;
  $('#list').innerHTML=list.map(e=>`<div class="ep"><input type="checkbox" data-id="${e.id}" ${practiced.has(e.id)?'checked':''} title="练完打勾">
    <div class="t" data-open="${e.id}"><div class="title">${esc(e.title)} ${e.mode==='dictation'?'<span class="badge">听写 · 等待更长（约4倍，写完点下一句）</span>':''}</div>
    <div class="meta">${esc(e.domain_zh)} · ${esc(e.group)} · ${fmt(e.duration)}${e.title_sv?' · '+esc(e.title_sv):''}</div>
    <div>${e.tags.slice(0,6).map(t=>`<span class="tag">${esc(t)}</span>`).join('')}</div></div></div>`).join('')||'<p>没有符合的集，换个关键词试试。</p>';
  document.querySelectorAll('[data-open]').forEach(el=>el.onclick=()=>openEp(EPS.find(e=>e.id===el.dataset.open)));
  document.querySelectorAll('input[type=checkbox][data-id]').forEach(c=>c.onchange=()=>{c.checked?practiced.add(c.dataset.id):practiced.delete(c.dataset.id);store.set('practiced',[...practiced]);renderTabs();render()});
}
function origEnd(t){
  const ratio=cur&&cur.mode?({shadowing:1.1,dictation:1.4,dialogue:1.7,retelling:2.4}[cur.mode]||0.95):0.95;
  return t.start+Math.max(0.5,(t.answer_start-t.start-0.6)/(1+ratio));
}
async function openEp(ep,resume){
  cur=ep;store.set('last',ep.id);
  $('#player').style.display='block';$('#ptitle').textContent=ep.title;
  $('#sub').innerHTML='加载字幕…';
  if(ep.mode==='dictation'){sentenceMode=true;waitFactor=Math.max(waitFactor,4);syncToggles()}
  try{const d=await(await fetch(ep.data)).json();tl=d.timeline||[]}catch(e){tl=[]}
  audio.src=ep.audio;audio.playbackRate=parseFloat($('#speed').value);
  const pos=resume?store.get('pos:'+ep.id,0):0;
  audio.onloadedmetadata=()=>{if(pos>3&&pos<audio.duration-5)audio.currentTime=pos};
  audio.play().catch(()=>{});
  $('#done').textContent=practiced.has(ep.id)?'已练 ✓':'练完打勾';
}
function turnAt(t){return tl.findIndex(x=>t>=x.start&&t<x.end)}
function bindPlayer(){
  const play=$('#play');
  play.onclick=()=>audio.paused?audio.play():audio.pause();
  audio.onplay=()=>play.textContent='⏸ 暂停';audio.onpause=()=>play.textContent='▶ 播放';
  $('#back').onclick=()=>audio.currentTime=Math.max(0,audio.currentTime-10);
  $('#fwd').onclick=()=>audio.currentTime+=10;
  $('#speed').onchange=e=>{if(!inWait())audio.playbackRate=parseFloat(e.target.value)};
  $('#seek').oninput=e=>{audio.currentTime=e.target.value/1000*(audio.duration||0)};
  $('#prev').onclick=()=>{const i=turnAt(audio.currentTime);const j=audio.currentTime-(tl[i]?.start||0)>2?i:i-1;if(tl[j]){audio.currentTime=tl[j].start;audio.play()}};
  $('#next').onclick=nextSentence;
  $('#skip').onclick=skipWait;
  $('#nextep').onclick=()=>{const i=EPS.indexOf(cur);if(EPS[i+1])openEp(EPS[i+1])};
  $('#done').onclick=()=>{practiced.add(cur.id);store.set('practiced',[...practiced]);$('#done').textContent='已练 ✓';renderTabs();render()};
  $('#subbtn').onclick=()=>{subMode=(subMode+1)%3;store.set('sub',subMode);syncToggles()};
  $('#autoskip').onclick=()=>{autoSkip=!autoSkip;if(autoSkip)sentenceMode=false;store.set('autoskip',autoSkip);store.set('sentence',sentenceMode);syncToggles()};
  $('#sentence').onclick=()=>{sentenceMode=!sentenceMode;if(sentenceMode)autoSkip=false;store.set('sentence',sentenceMode);store.set('autoskip',autoSkip);syncToggles()};
  $('#wminus').onclick=()=>setWait(waitFactor/1.2);$('#wplus').onclick=()=>setWait(waitFactor*1.2);
  syncToggles();
  audio.ontimeupdate=tick;
  audio.onended=()=>{if(cur){practiced.add(cur.id);store.set('practiced',[...practiced]);renderTabs();render()}};
}
function setWait(f){waitFactor=Math.min(4,Math.max(0.4,Math.round(f*100)/100));store.set('wait',waitFactor);syncToggles()}
function syncToggles(){
  $('#autoskip').className=autoSkip?'on':'';$('#sentence').className=sentenceMode?'on':'';
  $('#subbtn').textContent='字幕：'+['关',CFG.sub1,CFG.sub2][subMode];
  $('#waitlabel').textContent='等待 ×'+waitFactor.toFixed(1);
}
function inWait(){const i=turnAt(audio.currentTime);return i>=0&&audio.currentTime>=origEnd(tl[i])&&audio.currentTime<tl[i].answer_start}
function skipWait(){const i=turnAt(audio.currentTime);if(i>=0&&audio.currentTime<tl[i].answer_start){clearTimeout(waitTimer);pausedForWait=0;audio.currentTime=tl[i].answer_start;audio.playbackRate=parseFloat($('#speed').value);audio.play()}}
function nextSentence(){
  if(sentencePausedAt>=0){const j=sentencePausedAt+1;sentencePausedAt=-1;if(tl[j]){audio.currentTime=tl[j].start;audio.play()}return}
  const i=turnAt(audio.currentTime);if(tl[i+1]){audio.currentTime=tl[i+1].start;audio.play()}
}
function tick(){
  if(!cur)return;
  const t=audio.currentTime,d=audio.duration||cur.duration||1;
  $('#seek').value=Math.round(t/d*1000);$('#time').textContent=fmt(t)+' / '+fmt(d);
  if(Math.floor(t)%5===0)store.set('pos:'+cur.id,t);
  const i=turnAt(t),sub=$('#sub');
  if(i<0){sub.innerHTML=subMode?'':'（字幕关）';return}
  const x=tl[i],oe=origEnd(x),waitDur=x.answer_start-oe;
  // wait speed / extension
  if(t>=oe&&t<x.answer_start){
    if(autoSkip){skipWait();return}
    if(waitFactor<1)audio.playbackRate=parseFloat($('#speed').value)/waitFactor;
    if(waitFactor>1&&!pausedForWait&&t>x.answer_start-0.35){
      pausedForWait=(waitFactor-1)*waitDur;audio.pause();
      const endAt=Date.now()+pausedForWait*1000;
      const iv=setInterval(()=>{const left=(endAt-Date.now())/1000;
        if(left<=0){clearInterval(iv);pausedForWait=0;audio.play()}
        else sub.innerHTML=subtitle(x,'wait',left)},200);
      waitTimer=iv;return;
    }
  }else if(audio.playbackRate!==parseFloat($('#speed').value)&&!audio.paused)audio.playbackRate=parseFloat($('#speed').value);
  if(sentenceMode&&i>0&&t>=tl[i-1].end&&sentencePausedAt!==i-1&&t<tl[i].start+0.4&&audio.currentTime>tl[i-1].end){
    // pause between turns handled below via end check
  }
  if(sentenceMode&&t>=x.end-0.15&&sentencePausedAt!==i&&tl[i+1]){
    sentencePausedAt=i;audio.pause();sub.innerHTML=subtitle(x,'answer')+'<div class="wait">逐句模式：点「下一句」继续</div>';return;
  }
  if(t<oe)sub.innerHTML=subtitle(x,'orig');
  else if(t<x.answer_start){
    const left=waitFactor<1?(x.answer_start-t)*waitFactor:(x.answer_start-t)+(waitFactor-1)*waitDur;
    sub.innerHTML=subtitle(x,'wait',left);
  }else sub.innerHTML=subtitle(x,'answer');
  $('#skip').style.display=(t>=oe&&t<x.answer_start)?'':'none';
}
function subtitle(x,phase,left){
  if(!subMode)return '（字幕关）';
  const hideOrig=cur.mode==='retelling'||cur.mode==='dictation';
  const orig=(hideOrig&&phase!=='answer')?'🎧 先听，不要看原文':esc(x.orig_text);
  let h=`<div>${orig}</div>`;
  if(phase==='wait')h+=`<div class="wait">${CFG.waitText} · 还剩 ${Math.ceil(left)} 秒</div>`;
  if(phase==='answer'){
    if(subMode===2&&x.zh&&cur.mode)h+=`<div class="ans">${esc(x.answer_text)}<br>${esc(x.zh)}</div>`;
    else if(subMode===2)h+=`<div class="ans">参考译文：${esc(x.answer_text)}</div>`;
    else h+=`<div class="ans">${esc(x.answer_text)}</div>`;
  }
  return h;
}
init();
