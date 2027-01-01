import {JOBS, PICS, VIEWS} from './combined-data.js';
const $=id=>document.getElementById(id);
const glyph={
 home:'M3 10 12 3l9 7v11H3zM7 21V11h10v10M7 15h10M7 18h10',
 box:'M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10M7 5l9 5',
 engine:'M5 8h4l2-3h6v3h2v4h3v5h-4v2H9l-4-4zM2 9v6M2 12h3M9 2h8',
 stack:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
 tool:'M20 9a6 6 0 0 1-7.6 6L6 21a2.2 2.2 0 1 1-3-3l6.3-6.4A6.3 6.3 0 0 1 16 3l-4 4 4 4 4-4Z',
 star:'m12 2 3.1 6.4 7 1-5.1 5 1.2 7-6.2-3.3-6.2 3.3 1.2-7-5.1-5 7-1z',
 pin:'M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 1 1 16 0ZM15 10a3 3 0 1 0-6 0 3 3 0 1 0 6 0Z',
 search:'M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0ZM16 16l5.5 5.5',
 book:'M12 6C9 4 5 4 2 5v14c3-1 7-1 10 1 3-2 7-2 10-1V5c-3-1-7-1-10 1v14',
 left:'m15 5-7 7 7 7',right:'m9 5 7 7-7 7',down:'m5 9 7 7 7-7',
 download:'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',
 ready:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M8 12l3 3 5-6'
};
const symbol=id=>`<svg viewBox="0 0 24 24" class="sym" aria-hidden="true"><path d="${glyph[id]}"/></svg>`;
const job=id=>JOBS.find(j=>j.id===id);
const img=j=>PICS['Mini '+j.id]||PICS['Mini '+j.picture]||PICS[j.id]||PICS[j.picture];
function key(s){return String(s||'').toLowerCase().replaceAll('₂','2').replace(/[^a-z0-9]+/g,' ').trim()}
function store(name){try{return JSON.parse(localStorage.getItem(name))||{}}catch{return {}}}
const media={'Assembled':'Assembled','Exterior hidden':'Open','Transparent body':'Exploded',Underbody:'Underbody',Exploded:'Exploded','Engine bay':'Engine bay','ABS & side mount':'ABS corner','Powertrain with trim':'Engine bay','Engine cutaway':'Engine cutaway','16-valve cutaway':'Valves','Timing & balancers':'Timing',Starter:'ENG.START','5AT cutaway':'Automatic','Front CV axles':'Driveshafts',Exhaust:'EXH.REAR','O₂ sensors':'Sensors',Chassis:'Suspension','Brake hardware':'Front brake','All four brakes':'Front brake','Fuel system':'Fuel',Cabin:'Cabin','Behind the dash':'Heater','Stock radio':'Console'};
const routename=h=>!h?'jobs':/^(tour|vehicle|bay)(\/|$)/.test(h)?h:'job/'+h;
const areas={engine:'Engine cutaway',ignition:'Engine bay',cooling:'Engine bay',steering:'Chassis',transmission:'5AT cutaway',fuel:'Fuel system',brakes:'All four brakes',hvac:'Behind the dash',interior:'Cabin',suspension:'Chassis',exhaust:'Exhaust',electrical:'Engine bay',body:'Assembled'};
export function connectHub({getIndex,getState,go,groupURL,esc,manuals,saved,search,icon}){
 document.querySelectorAll('[data-symbol]').forEach(n=>n.outerHTML=symbol(n.dataset.symbol));
 const frame=document.createElement('iframe');
 frame.title='Accord service jobs, bay map and 3D model';
 frame.allow='fullscreen';
 let ready=false,within='',loaded=false,notes=store('accord-lx-workshop.3'),waiting='',expanded=false;
 const present=()=>JOBS.filter(j=>{const n=notes[j.id];return n&&(n.star||n.note?.trim()||n.ticks?.some(Boolean))});
 const count=()=>{$('plan-count').textContent=present().length+saved().length;};
 function launch(id,k=0){
  const link=job(id)?.oem[k];if(!link)return;
  const idx=getIndex();
  if(!idx){waiting=id;go('#assembly/'+link.group+'?view=diagram&via='+id+'&link='+k);return;}
  const g=idx.groupMap.get(link.group);
  if(!g)return;
  const row=link.number?g.parts.find(p=>p.number===link.number):g.parts.find(p=>link.ref&&p.ref===link.ref);
  go(groupURL(link.group,row?.number,'diagram')+'&via='+id);
 }
 function kind(){
  const bits=location.hash.slice(1).split('?')[0].split('/'),x=bits[0];
  return !x||x==='car'?'car':x==='tour'||x==='vehicle'||x==='job'&&bits[2]?'vehicle':x==='bay'?'bay':x==='jobs'||x==='job'?'jobs':'parts';
 }
 function openWorkshop(hash){
  within=hash;
  if(!loaded){
   loaded=true;
   frame.src='./workshop/';
   $('workArea').append(frame);
  }else if(ready)frame.contentWindow.routeFromHub(hash);
 }
 const bridge=window.accord={
  ready(){ready=true;$('preparing').hidden=true;frame.contentWindow.routeFromHub(within)},
  open(h){go('#'+routename(h))},
  entries:id=>job(id)?.oem||[],
  pin(id){within='bay/'+id;history.replaceState(null,'','#'+within)},
  search,
  diagram:launch,
  changed(data){notes=data;count();refresh()}
 };
 function route(){
  const tab=kind(),isWork=tab!=='car'&&tab!=='parts';
  $('garageHome').hidden=tab!=='car';
  $('workArea').hidden=!isWork;
  $('catFoot').hidden=$('catalogRoot').hidden=tab!=='parts';
  document.querySelectorAll('#major a').forEach(a=>a.dataset.to===tab?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  document.body.dataset.screen=tab;
  document.documentElement.classList.toggle('frameOpen',isWork);
  const full=location.hash.slice(1).split('?')[0];
  const name={car:'Garage',parts:'Parts catalog',jobs:'Service jobs',bay:'Engine bay',vehicle:'3D car'}[tab];
  document.title=(job(full.split('/')[1])?.title||name)+' · Accord Hub';
  if(isWork){
   const target=full==='jobs'?'':full.replace(/^job\//,'');
   if(!loaded||target!==within||!target||target==='vehicle')openWorkshop(target);
   else if(ready)frame.contentWindow.dispatchEvent(new Event('resize'));
  }
  if(tab==='car')refresh();
  if(tab==='parts'&&waiting&&getIndex()){
   const q=new URLSearchParams(location.hash.split('?')[1]);
   const id=waiting;waiting='';
   if(q.get('via')===id){launch(id,Number(q.get('link'))||0);return true}
  }
  return tab!=='parts';
 }
 function related(g){
  if(!g)return [];
  const ref=getState().part?.ref;
  const all=JOBS.filter(j=>j.oem.some(l=>l.group===g.id));
  const rank=j=>j.oem.some(l=>l.group===g.id&&l.ref===ref)?1:0;
  return all.sort((a,b)=>rank(b)-rank(a));
 }
 function connect(){
  const s=getState(),g=s.group;
  let choices=related(g);
  if(!g&&s.system)choices=JOBS.filter(j=>j.oem.some(l=>getIndex()?.groupMap.get(l.group)?.systemId===s.system));
  let id=new URLSearchParams(location.hash.split('?')[1]).get('via');
  const j=choices.find(d=>d.id===id)||choices[0];
  const row=$('related'),area=areas[s.system];
  row.hidden=false;
  row.innerHTML=(j?`<a class="contextJob" href="#job/${j.id}"><img src="${img(j)}" alt=""><span><small>Related service job</small>${esc(j.title)}</span></a><a class="relAct" href="#job/${j.id}/locate">${symbol('box')}Locate in 3D</a><a class="relAct" href="#job/${j.id}">Job & manual →</a>`:`<a class="relAct" href="#${area?'tour/'+encodeURIComponent(area):'vehicle'}">${symbol('box')}${area?esc(area):'Full car'} in 3D</a><a class="relAct" href="#jobs">Service jobs →</a>`)+(choices.length>1?`<select id="otherJobs" aria-label="Open another related job"><option value="">${choices.length} related jobs</option>${choices.map(q=>`<option value="${q.id}">${esc(q.title)}</option>`).join('')}</select>`:'');
  if($('otherJobs'))$('otherJobs').onchange=e=>{if(e.target.value)go('#job/'+e.target.value)};
  if(g)document.title=g.name+' · Accord Hub';
 }
 function references(g){
  const list=related(g).flatMap(j=>j.refs);
  return [...new Map(list.map(l=>[l.url,l])).values()].slice(0,6);
 }
 function hit(j,detail){
  return `<a class="search-result jobHit" href="#job/${j.id}"><img src="${img(j)}" alt=""><span>${esc(j.title)}<small>${esc(detail||j.category)} · Service job</small></span>${symbol('right')}</a>`;
 }
 function results(q){
  const terms=key(q).split(' ').filter(Boolean);
  const match=s=>{const text=key(s);return terms.every(t=>text.includes(t))};
  const jobs=terms.length?JOBS.filter(j=>match([j.title,j.aliases,j.category,j.id,notes[j.id]?.note,j.oem.map(l=>l.label).join(' ')].join(' '))):['ENG.BRAKE.MOD','EXH.S2','CV.L','ENG.START'].map(job);
  const views=terms.length?VIEWS.filter(([v])=>match(v)):[];
  const link=(h,t)=>`<a class="search-result" href="${h}">${symbol('box')}<span>${esc(t)}</span>${symbol('right')}</a>`;
  const extra=terms.length?manuals().filter(l=>l.path&&match(l.path)&&/^https:\/\/charm\.li\//.test(l.url)).slice(0,15):[];
  const el=$('search-results');
  if(jobs.length||views.length||extra.length)el.querySelector('.empty-state')?.remove();
  const top=(jobs.length?'<p class="search-group">SERVICE JOBS</p>'+jobs.slice(0,10).map(j=>hit(j)).join(''):'')+(views.length?'<p class="search-group">3D VIEWS</p>'+views.map(([v])=>link('#tour/'+encodeURIComponent(v),v)).join(''):'');
  el.insertAdjacentHTML('afterbegin',top);
  if(extra.length)el.insertAdjacentHTML('beforeend','<p class="search-group">CHARM INDEX · VERIFY EQUIPMENT</p>'+extra.map(l=>`<a class="search-result" target="_blank" rel="noopener noreferrer" href="${esc(l.url)}"><span>${esc(l.name)}<small>${esc(l.path.split('/').slice(-4,-1).join(' › '))}</small></span>↗</a>`).join(''));
 }
 function savedJobs(){
  const list=present(),el=$('plan-items');
  if(!list.length&&!saved().length){el.innerHTML='<p class="empty-state">Star a job or save a catalog part to keep it here.</p>';return;}
  if(list.length&&!saved().length)el.replaceChildren();
  el.insertAdjacentHTML('afterbegin',(list.length?'<p class="search-group">JOBS & NOTES</p>'+list.map(j=>hit(j,[notes[j.id].star?'★ Saved':'',notes[j.id].note?'Notes':'',notes[j.id].ticks?.filter(Boolean).length+'/3 checks'].filter(Boolean).join(' · '))).join(''):'')+(saved().length?'<p class="search-group">CATALOG PARTS</p>':''));
 }
 function refresh(){
  count();
  const section=$('working'),list=present();
  section.hidden=!list.length&&!saved().length;
  section.innerHTML='<div class="hline"><h2>Your work</h2><button id="showSaved">Open saved '+symbol('right')+'</button></div><div class="savedRow">'+list.slice(0,4).map(j=>`<a href="#job/${j.id}">${symbol('star')}${esc(j.title)}</a>`).join('')+saved().filter(p=>p.group).slice(0,3).map(p=>`<a href="${esc(groupURL(p.group,p.number,'diagram'))}">${esc(p.title)}</a>`).join('')+'</div>';
  $('showSaved').onclick=()=>$('open-plan').click();
 }
 function drawViews(){
  const curated=['Engine bay','Exploded','Underbody','Cabin','5AT cutaway','Timing & balancers'];
  $('viewRail').innerHTML=(expanded?VIEWS.map(v=>v[0]):curated).map(name=>{
   const image=media[name];
   return `<a class="visTile" href="#tour/${encodeURIComponent(name)}"><img src="${PICS[image]||PICS.Assembled}" alt=""><span>${esc(name)}${symbol('right')}</span></a>`;
  }).join('');
  $('viewRail').classList.toggle('unfold',expanded);
  $('allViews').setAttribute('aria-expanded',String(expanded));
  $('allViews').querySelector('span').textContent=expanded?'Show fewer':'All '+VIEWS.length+' views';
 }
 $('allViews').onclick=()=>{expanded=!expanded;drawViews()};
 drawViews();
 const slides=[['Assembled','Front'],['Rear quarter','Rear'],['Open','Open']];
 let angle=0;
 function rotate(k){angle=(angle+k+slides.length)%slides.length;const [asset,name]=slides[angle];$('angleImage').src=PICS[asset];$('angleImage').alt='Accord LX render · '+name;$('angleName').textContent=name}
 $('nextAngle').onclick=()=>rotate(1);
 $('prevAngle').onclick=()=>rotate(-1);
 $('homeManual').onclick=()=>$('resources-button').click();
 $('jobLinks').innerHTML=['ENG.BRAKE.MOD','ENG.START','CV.L','EXH.S2','ENG.OIL','ENG.BAY.ATF'].map(id=>{
  const j=job(id);return `<a class="taskLink" href="#job/${id}"><img alt="" src="${img(j)}"><span>${esc(j.title)}</span>${symbol('right')}</a>`;
 }).join('');
 $('partLinks').innerHTML=[['engine','Engine & intake','engine'],['transmission','Transmission & axles','gear'],['electrical','Electrical & lighting','electric'],['brakes','Brakes & ABS','brakes'],['exhaust','Exhaust & emissions','exhaust'],['suspension','Suspension & wheels','suspension']].map(([s,t,i])=>`<a href="#system/${s}">${icon(i)}${t}${symbol('right')}</a>`).join('');
 window.addEventListener('storage',()=>{notes=store('accord-lx-workshop.3');refresh()});
 window.addEventListener('hashchange',()=>{window.scrollTo(0,0)});
 $('major').addEventListener('click',e=>{
  const a=e.target.closest('a');
  if(a&&location.hash===a.hash){e.preventDefault();go(a.hash)}
 });
 document.addEventListener('click',e=>{const a=e.target.closest('dialog a[href^="#"]');if(a){e.preventDefault();go(a.hash)}});
 offline();
 return {route,results,connect,references,refresh,savedJobs,kind};
}
function offline(){
 const state=$('offline-state');
 const describe=(text,ok=false)=>{state.innerHTML=symbol(ok?'ready':'download')+'<span>'+text+'</span>'};
 if(!navigator.serviceWorker){describe('Online mode');return}
 let live=false;
 const available=()=>{live=true;describe('Garage available offline',true)};
 const failed=()=>{if(!live){describe('Offline download incomplete');const retry=document.createElement('button');retry.textContent='Retry';retry.onclick=()=>location.reload();state.append(retry)}};
 navigator.serviceWorker.addEventListener('message',e=>{
  const d=e.data;if(d?.type!=='accord-cache')return;
  if(d.state==='ready')available();
  else if(d.state==='error')failed();
  else if(!live&&d.total)describe('Saving offline · '+Math.floor(100*d.done/d.total)+'%');
 });
 describe('Saving for offline use…');
 navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).then(()=>navigator.serviceWorker.ready).then(available).catch(failed);
}
