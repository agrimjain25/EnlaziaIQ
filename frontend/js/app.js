const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const LABEL={eligible:'Eligible',not:'Not eligible',unknown:'Need more info',not_applicable:'Not applicable'};
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const state={persona:null,lastRead:'',focusFact:'',story:'',name:'',nameTyped:false,facts:{},inferred:{},notes:{},scheme:'',tab:0,doc:null,docRun:0,buggy:false,suite:null,pathway:null,agentTrace:[],serverAudit:null,ask:[],askDone:false,editRev:0,navBusy:false};
/* Only the schemes written for the person's audience are shown (see relevant() in engine.js). */
const _rank=r=>({eligible:0,unknown:1,not:2})[r.outcome]??3;
const results=(facts=state.facts)=>SCHEMES.filter(s=>relevant(s,facts)).map(s=>evaluate(s,facts)).filter(r=>r.outcome!=='not_applicable').sort((a,b)=>_rank(a)-_rank(b)||(b.met/b.total||0)-(a.met/a.total||0));
const current=()=>evaluate(SCHEMES.find(s=>s.id===state.scheme)||results()[0]?.scheme||SCHEMES[0],state.facts);
const TR3={TRUE:'Met',FALSE:'Not met',UNKNOWN:'Need more info'};
const show=v=>v===null||v===undefined||v===''?'not given':v===true?'Yes':v===false?'No':v;
function toast(m){const t=$('#toast');t.textContent=tr(m);t.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>t.classList.remove('show'),2600)}
/* Where a fact came from: stated by the person, inferred from what they wrote (with the reason), or self-declared. */
const srcOf=k=>{const i=state.inferred[k];return i?(i.kind==='stated'?`stated: ${i.label}`:`inferred from ${i.label}`):'self-declared'};
const dayStr=n=>{const d=new Date();d.setDate(d.getDate()-n);return d.toISOString().slice(0,10)};
/* Sample certificates are built from the current profile, so they never contradict it or go out of date. */
function sampleDoc(key){
  const d=structuredClone(DOCS[key]), named=state.name.trim();
  if(known(state.facts.income))d.fields.income=state.facts.income;
  d.fields.name=key==='other_name'?(named?'Another Applicant':'Sample Applicant'):(named||'Sample Applicant');
  d.fields.issued=dayStr(key==='flawed'?450:60);
  if(key==='flawed'){d.conf.name=.95;d.conf.issued=.72}
  return d;
}
function loadPersona(key,withStory=false){
  const p=PERSONAS[key], d=parseStoryDetailed(p.story), text=withStory?p.story:'';
  Object.assign(state,{persona:key,story:text,lastRead:text,name:'',nameTyped:false,facts:d.facts,inferred:d.inferred,notes:d.notes,doc:null,docRun:state.docRun+1});
  state.scheme=(results().find(r=>r.outcome==='eligible')||results()[0]).scheme.id;
}
const STORY_HINT='Write about yourself or your problem. Eg: I am a 38 year old farmer in Maharashtra. Family income is 2.5 lakh. I have land in my name and a bank account.';
const badge=(cls,text)=>`<span class="badge ${cls}">${text}</span>`;
const schemeSelect=()=>`<label>${tr('Scheme/yojana')}<select id="pick">${SCHEMES.filter(s=>relevant(s,state.facts)&&evaluate(s,state.facts).outcome!=='not_applicable').map(s=>`<option value="${s.id}" ${s.id===state.scheme?'selected':''}>${s.name}</option>`).join('')}</select></label>`;
const head=(t,s)=>`<div><h3>${tr(t)}</h3><p class="sub">${tr(s)}</p></div>`;
function input(key,val){
  const f=FACTS[key];
  if(f.type==='number') return `<input id="f-${key}" data-fact="${key}" type="number" min="0" step="any" value="${esc(val)}" placeholder="Not given">`;
  const tag=state.inferred[key]?` (${esc(state.inferred[key].label)})`:'';
  const opts=(f.type==='bool'?[['true',tr('Yes')],['false',tr('No')]]:f.options.map(o=>[o,tr(o)])).map(([v,l])=>[v,String(val)===v?l+tag:l]);
  return `<select id="f-${key}" data-fact="${key}"><option value="">${tr('Not given')}</option>${opts.map(([v,l])=>`<option value="${v}" ${String(val)===v?'selected':''}>${l}</option>`).join('')}</select>`;
}
/* Ask only about facts the person's own schemes use, plus the basics. Anything already answered stays visible. */
function neededFacts(){
  const keep=new Set(['age','state','occupation','indian_citizen','income',...Object.keys(state.facts)]);
  const cur=SCHEMES.find(s=>s.id===state.scheme);
  if(cur)cur.rules.forEach(r=>{keep.add(r.fact);if(r.op==='any_of')r.value.branches.flat().forEach(c=>keep.add(c.fact));if(r.op==='conditional_lte')keep.add(r.value.fact);if(r.op==='conditional_required')keep.add(r.value.evidence_fact)});
  if(userAudiences(state.facts))SCHEMES.filter(s=>relevant(s,state.facts)).forEach(s=>s.rules.forEach(r=>{
    keep.add(r.fact);
    if(r.op==='any_of')r.value.branches.flat().forEach(c=>keep.add(c.fact));
    if(r.op==='conditional_lte')keep.add(r.value.fact);
    if(r.op==='conditional_required')keep.add(r.value.evidence_fact);
  }));
  return Object.entries(FACTS).filter(([k])=>keep.has(k));
}
const fieldsHtml=()=>(state.notes.income&&!known(state.facts.income)?`<p class="sub" style="grid-column:1/-1">${esc(tr(state.notes.income))}</p>`:'')+neededFacts().map(([k])=>`<label>${factLabel(k)}${input(k,state.facts[k])}</label>`).join('');
function setFact(key,raw){
  const t=FACTS[key].type;
  delete state.inferred[key]; if(key==='income')delete state.notes.income;
  if(raw===''||(t==='number'&&+raw<0)) delete state.facts[key];
  else state.facts[key]=t==='number'?+raw:t==='bool'?raw==='true':raw;
  state.serverAudit=null; state.editRev++;
  if(['state','occupation','age'].includes(key)&&!results().some(r=>r.scheme.id===state.scheme)) state.scheme=results()[0]?.scheme.id||'';
  drawGraphData();
}

/* The facts a scheme still waits for, in rule order. Used by "Add the missing details". */
function missingFacts(e){
  const out=[];
  e.trace.filter(t=>t.result==='UNKNOWN').forEach(t=>{
    const r=e.scheme.rules.find(x=>x.id===t.id); let m=[t.fact];
    if(r?.op==='any_of'){const a=anyOfMissing(r,state.facts);if(a.length)m=a}
    else if(r?.op==='conditional_lte'&&known(state.facts[r.fact])&&state.facts[r.fact]>r.value.threshold)m=[r.value.fact];
    else if(r?.op==='conditional_required'&&state.facts[r.fact]===true)m=[r.value.evidence_fact];
    m.forEach(k=>{if(FACTS[k]&&!known(state.facts[k])&&!out.includes(k))out.push(k)});
  });
  return out;
}
const askHtml=()=>{
  const list=state.ask.filter(k=>FACTS[k]&&!known(state.facts[k]));
  if(list.length)return `<div class="card askbox need-info" id="askcard"><h3>${tr('Add the missing details')}</h3><p class="sub">${esc(current().scheme.name)} · ${tr('Choose an answer for each question below.')}</p>${list.map(k=>`<label>${factQuestion(k)}${input(k,'').replace('data-fact','data-ask')}</label>`).join('')}<div class="row"><button class="btn small" id="saveask"><span>${tr('Save answers')}</span></button><button class="btn ghost small" data-go="2"><span>${tr('Back to this result')}</span></button></div></div>`;
  if(state.askDone)return `<div class="card askbox askdone" id="askcard"><h3>${tr('Saved. Your results are updated.')}</h3><div class="row"><button class="btn small" data-go="2"><span>${tr('Back to this result')}</span><b>→</b></button></div></div>`;
  return '';
};

const VIEWS=[
['About you',()=>head('Tell us about yourself','Write it naturally, or pick an example. Then correct anything we read wrongly.')+
 `<div class="chips">${Object.entries(PERSONAS).map(([k,p])=>`<button class="chip" data-persona="${k}" aria-pressed="${k===state.persona}">${p.label}</button>`).join('')}</div>
 <div><textarea id="story" aria-label="Your story" placeholder="${esc(tr(STORY_HINT))}">${esc(state.story)}</textarea></div>
 <div class="row"><button class="btn" id="read" data-magnet><span>Read my story</span><b>✦</b></button><button class="btn ghost" data-go="1"><span>See my benefits</span><b>→</b></button></div>
 <label>${tr('Your name (optional)')}<input id="name" value="${esc(state.name)}" placeholder="${tr('Not given')}"><small class="sub">${tr('Only used to compare with a document. Leave it blank if you prefer.')}</small></label>
 ${Object.keys(state.facts).length?`<p class="sub check-note">${tr('Please check that the details filled in automatically are correct. This check is optional.')}</p>`:''}
 <div class="fields">${fieldsHtml()}</div>`],

['My benefits',()=>{
 const r=results(), order={eligible:0,unknown:1,not:2}, q=nextQuestion(SCHEMES,state.facts);
 return head(`${r.filter(x=>x.outcome==='eligible').length} eligible, ${r.filter(x=>x.outcome==='unknown').length} need more info`,'Preliminary results based on what you told us. Open a card to see the proof and source.')+
 (userAudiences(state.facts)?`<p class="sub">${tr('Showing only the schemes/yojanas written for you')}: ${r.length}</p>`:`<p class="sub">${tr('Tell us what you do (farmer, student, entrepreneur, retired) to see only the schemes/yojanas written for you.')}</p>`)+
 (askHtml()||(q?`<div class="card q qhl" id="qcard"><span class="qtag">${tr('Answer this next')}</span><label>${tr('Best next question')} · ${q.helps} ${tr('schemes/yojanas')}<p>${factQuestion(q.fact)}</p>${input(q.fact,'').replace('data-fact','data-answer')}</label><button class="btn small" id="answer"><span>${tr('Answer')}</span></button></div>`:''))+
 `<div class="cards">${r.sort((a,b)=>order[a.outcome]-order[b.outcome]).map(x=>`<button class="card ${x.outcome}" data-open="${x.scheme.id}"><span class="ring" style="--p:${100*x.met/x.total}">${x.met}/${x.total}</span><span class="cat">${x.scheme.cat}</span><h3>${x.scheme.name}</h3><p>${x.scheme.value}</p>${badge(x.outcome,LABEL[x.outcome])}</button>`).join('')}</div>`}],

['Why this result',()=>{const e=current();
 const j=e.scheme.jurisdiction||{}, place=j.region|| (j.country==='IN'?'India':j.country)||'unspecified';
 return head('Why this result',`Rule version ${e.scheme.ver} · preliminary result`)+schemeSelect()+
 `<div class="card"><p>${e.scheme.note}</p><p>Applies in ${esc(place)}. Transcribed from the official source on ${e.scheme.retrieved}. ${e.scheme.review==='pending'?'Awaiting human review: treat as preliminary.':'Reviewed by the team.'}</p><a class="src-btn" href="${e.scheme.source}" target="_blank" rel="noopener"><span>${tr('Open the official source')}</span><b>↗</b></a></div>
 ${e.trace.some(t=>t.result==='UNKNOWN')?`<div class="card need-info"><h3>${tr('We need a little more information')}</h3><p>${tr('Some conditions cannot be checked yet because a detail is missing.')}</p><button class="btn small" data-all="1" data-fill="${e.trace.find(t=>t.result==='UNKNOWN').fact}"><span>${tr('Add the missing details')}</span><b>→</b></button></div>`:''}
 <div>${badge(e.outcome,LABEL[e.outcome])} <span class="sub">${e.met} of ${e.total} conditions met</span></div>
 <div class="list">${e.trace.map(t=>{const c={TRUE:'eligible',FALSE:'not',UNKNOWN:'unknown'}[t.result];return `<div class="item ${c}">${badge(c,TR3[t.result])}<div>${t.text}<small>${t.id} · ${t.clause} · your fact: ${esc(show(t.used))} (${esc(srcOf(t.fact))})</small>${t.result==='UNKNOWN'?`<button class="btn ghost small" data-fill="${t.fact}"><span>${tr('Add this detail')}</span><b>→</b></button>`:''}</div></div>`}).join('')}</div>
 <div class="row">${API.on?'<button class="btn ghost small" id="explain"><span>Explain in plain words</span></button><button class="btn ghost small" id="report"><span>Report a wrong result</span></button>':''}</div><div id="explained" class="sub"></div>`}],

['Check my papers',()=>{
 let body='';
 if(state.doc==='scan') body='<div class="scan">Reading sample fields…</div>';
 else if(state.doc){
  const d=state.doc, checks=auditDoc(d.fields,state.facts,state.name,new Date()), bad=checks.filter(c=>!c.ok).length;
  const low=Object.values(d.conf).some(c=>c<.8)&&!d.confirmed;
  const cls=low?'unknown':bad?'not':'eligible';
  body=`<div class="fields">${Object.entries(d.fields).map(([k,v])=>`<label class="${d.conf[k]<.8&&!d.confirmed?'low':''}">${k} · ${Math.round(d.conf[k]*100)}% confidence${typeof v==='boolean'?`<select data-doc="${k}"><option value="true" ${v?'selected':''}>Found</option><option value="false" ${v?'':'selected'}>Not found</option></select>`:`<input data-doc="${k}" value="${esc(v)}">`}</label>`).join('')}</div>
  ${!d.confirmed?`<div><button class="btn small" id="confirm"><span>Confirm these fields</span></button> <span class="sub">${low?'Check the amber field first.':'Review every extracted value before confirming.'}</span></div>`:''}
  <div class="gate ${cls}"><strong>${low?'Confirm fields first':bad?`Needs attention: ${bad} issue${bad>1?'s':''}`:'Ready on checked requirements'}</strong></div>
  <div class="list">${checks.map(c=>`<div class="item ${c.na?'unknown':c.ok?'eligible':'not'}">${badge(c.na?'unknown':c.ok?'eligible':'not',c.na?'Not checked':c.ok?'Passed':'Issue')}<div>${c.label}<small>${esc(c.detail)}${c.ok&&!c.na?'':' · '+c.fix}</small></div></div>`).join('')}</div>`;
  body+=`${API.on&&d.confirmed?'<button class="btn ghost small" id="server-readiness"><span>Check this scheme/yojana’s required documents</span></button>':''}`;
  if(state.serverAudit?.scheme===state.scheme)body+=`<div class="card"><h3>Scheme/yojana-specific document check</h3><p>${tr(state.serverAudit.readiness)}</p><div class="list">${state.serverAudit.checks.map(c=>`<div class="item ${c.status==='TRUE'?'eligible':c.status==='FALSE'?'not':'unknown'}"><div>${c.label}<small>${esc(c.detail)}</small></div></div>`).join('')}</div>${state.serverAudit.deep?`<h3>Confirmed document field audit</h3><div class="list">${state.serverAudit.deep.checks.map(c=>`<div class="item ${c.status==='TRUE'?'eligible':c.status==='FALSE'?'not':'unknown'}"><div>${c.label}<small>${esc(c.detail)} · ${esc(c.fix||'')}</small></div></div>`).join('')}</div>`:''}<small>${esc(state.serverAudit.disclaimer||state.serverAudit.deep?.disclaimer||'')}</small></div>`;
 }
 return head('Check my papers','General readiness checks, not scheme-specific rules. Visible fields only; documents are not authenticated.')+
 `<div class="drop">${API.ai?'<label><input type="checkbox" id="consent" style="width:auto"> I agree to send this image to Google\'s Gemini API. Use a synthetic document.</label><input type="file" id="upload" accept="image/jpeg,image/png" aria-label="Upload an income certificate" style="margin-block:12px">':''}Or pick a sample (simulated reading)${state.name.trim()?'':`<p class="sub">${tr('Tip: add your name on the first tab to test the name check.')}</p>`}<div class="row">${Object.entries(DOCS).map(([k,d])=>`<button class="btn ghost small" data-sample="${k}"><span>${d.title}</span></button>`).join('')}</div></div>${body}`}],

['What\'s missing',()=>{const e=current(), p=state.pathway?.scheme===e.scheme.id?state.pathway.items:pathway(e);
 const text={provide:['unknown','Tell us','Add this fact so it can be checked.'],act:['unknown','Can act','If you genuinely complete this step, run the check again.'],fixed:['not','Not met','This reflects your circumstances. Correct it only if it was entered wrongly.']};
 const act=p.filter(x=>x.kind==='act');
 const hypo=state.pathway?.scheme===e.scheme.id?state.pathway.hypothetical:(act.length?evaluate(e.scheme,{...state.facts,...Object.fromEntries(act.map(a=>[a.fact,a.value]))}):null);
 return head('What\'s missing','What stands between you and this scheme/yojana.')+schemeSelect()+
 (p.length?`<div class="list">${p.map(x=>`<div class="item ${text[x.kind][0]}">${badge(text[x.kind][0],text[x.kind][1])}<div>${x.text}<small>${text[x.kind][2]} · ${x.question||x.clause} · ${x.clause}</small>${x.kind==='provide'?`<button class="btn ghost small" data-fill="${x.fact}"><span>${tr('Add this detail')}</span><b>→</b></button>`:''}</div></div>`).join('')}</div>`:'<div class="gate eligible"><strong>All conditions met. Check your documents next.</strong></div>')+
 (hypo?`<div class="card"><h3>Hypothetical, not your current result</h3><p>Assumed requirements: ${esc((hypo.changed_facts||act.map(a=>a.fact)).map(k=>FACTS[k]?.label||k).join(', ')||'none')}.</p>${badge(hypo.outcome,LABEL[hypo.outcome])}</div>`:'')+
 `<p class="sub">Never change or misstate your circumstances to qualify.</p>`}],

['Rejected? Find out why',()=>head('Rejected? Find out why','Paste the remark from your application status.')+
 `<div><textarea id="remark" aria-label="Rejection remark">Application returned: income certificate expired and office seal not visible.</textarea></div><div><button class="btn" id="decode" data-magnet><span>Decode remark</span><b>→</b></button></div><div id="decoded"></div>`]
];

function reliabilityHtml(){
 const s=state.suite||runSuite(SCHEMES,state.buggy,CASES); state.suite=s; const failed=s.filter(c=>!c.pass).length;
 return head('Deployment gate',API.on?'Run the backend regression gate and inject a controlled rule defect to prove it blocks a release.':'Local demonstration of the regression gate; start the backend to run the server gate.')+
 `<div class="row"><button class="btn" id="inject" data-magnet><span>${state.buggy?'Remove defect':'Inject defect'}</span><b>⚡</b></button></div>
 <div class="gate ${failed?'not':'eligible'}"><strong>${failed?'Release blocked':'Release allowed'}</strong><span class="sub">${s.length-failed} of ${s.length} verified cases pass</span></div>
 <div class="list">${s.map(c=>`<div class="item ${c.pass?'eligible':'not'}">${badge(c.pass?'eligible':'not',c.pass?'Pass':'Fail')}<div>${c.note}<small>${c.id} · expected ${LABEL[c.expect]} · got ${LABEL[c.got]}</small></div></div>`).join('')}</div>`}
function renderReliab(){const el=$('#reliab');if(el){el.innerHTML=reliabilityHtml();localizeDOM(el)}}

function render(animate=true){
  const p=$('#panel');
  $$('.tab').forEach((t,i)=>t.setAttribute('aria-selected',i===state.tab));
  p.classList.remove('in'); p.innerHTML=VIEWS[state.tab][1]()+handoffCard();localizeDOM(p);renderReliab();
  if(animate){void p.offsetWidth;p.classList.add('in')}
}
function applyAsk(){
  const els=$$('[data-ask]').filter(el=>el.value!==''); if(!els.length)return toast('Choose an answer first.');
  els.forEach(el=>setFact(el.dataset.ask,el.value));
  state.ask=state.ask.filter(k=>!known(state.facts[k]));
  if(!state.ask.length){state.askDone=true;toast('Saved. Your results are updated.')}
  render(false);
  const c=$('#askcard');if(c){c.scrollIntoView({block:'center',behavior:calm?'auto':'smooth'});$('[data-ask]',c)?.focus({preventScroll:true})}
}
 const go=i=>{if(i!==1){state.ask=[];state.askDone=false}state.tab=i;render();if(i===1&&!state.ask.length){const q=$('#qcard');if(q){q.classList.add('pulse');if(!calm)setTimeout(()=>q.scrollIntoView({block:'center',behavior:'smooth'}),120)}}
 if(i===1){const c=$('#askcard');if(c&&state.ask.length){c.scrollIntoView({block:'center',behavior:calm?'auto':'smooth'});$('[data-ask]',c)?.focus({preventScroll:true});c.classList.add('pulse')}}if(i===0&&state.focusFact){const k=state.focusFact;state.focusFact='';const el=document.getElementById('f-'+k);if(el){el.scrollIntoView({block:'center',behavior:calm?'auto':'smooth'});el.focus({preventScroll:true});el.closest('label')?.classList.add('flash')}}if(i===4&&API.on)call('pathway',{scheme:state.scheme,facts:state.facts}).then(x=>{state.pathway=x;if(state.tab===4)render(false)}).catch(()=>{})};
/* Tab labels must fit their box, so the longest title has a short form (the page heading keeps the full wording). */
const TAB_LABEL={'Rejected? Find out why':'Why rejected?'};
function refreshTabs(){$('#tabs').innerHTML=VIEWS.map((v,i)=>`<button class="tab" role="tab" data-go="${i}"><small>${String(i+1).padStart(2,'0')}</small>${tr(TAB_LABEL[v[0]]||v[0])}</button>`).join('');}
refreshTabs();
$('#heroChips').innerHTML=Object.entries(PERSONAS).map(([k,p])=>`<button class="chip" data-p="${k}" aria-pressed="false">${p.label}</button>`).join('');

/* Reading is instant: the offline parser fills the form straight away. When the server has an AI key, one short extraction call
   runs in the background and only ADDS facts the parser missed (never overwrites, never after the person edited or changed the story). */
function applyRead(det){
  state.name=det.name?det.name:(state.nameTyped?state.name:'');if(det.name)state.nameTyped=false;
  Object.assign(state,{facts:{...det.facts},inferred:{...det.inferred},notes:det.notes,persona:null,doc:null,lastRead:state.story,serverAudit:null,editRev:0});
  state.docRun++; state.scheme=(results().find(r=>r.outcome==='eligible')||results()[0])?.scheme.id||'';
}
function enhanceRead(text){
  if(!API.on||!API.ai)return;
  const mine=state.editRev, timeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('slow')),9000));
  Promise.race([call('agent/loop',{text,facts:{},language:uiLanguage,read_only:true}),timeout]).then(r=>{
    if(!r?.facts||state.lastRead!==text||state.editRev!==mine)return;
    const added=Object.keys(r.facts).filter(k=>FACTS[k]&&!known(state.facts[k]));
    const clash=Object.keys(r.facts).filter(k=>FACTS[k]&&known(state.facts[k])&&known(r.facts[k])&&state.facts[k]!==r.facts[k]);
    clash.forEach(k=>{delete state.facts[k];delete state.inferred[k]});
    if(!added.length&&!clash.length)return;
    added.forEach(k=>{state.facts[k]=r.facts[k];if(r.inferred?.[k])state.inferred[k]=r.inferred[k]});
    state.agentTrace=r.trace||state.agentTrace;
    if(!results().some(x=>x.scheme.id===state.scheme))state.scheme=results()[0]?.scheme.id||'';
    if(state.tab===0&&!state.navBusy)render(false);
    toast(clash.length?`Please confirm: ${clash.map(k=>FACTS[k].label).join(', ')}. Two readings disagreed.`:`AI found ${added.length} more detail${added.length>1?'s':''}. Please check them.`);
  }).catch(()=>{});
}
async function readStory(btn,quiet){
  state.story=$('#story')?$('#story').value:state.story;
  if(!state.story.trim()){toast('Write a few lines about yourself first.');return false}
  const det=parseStoryDetailed(state.story); applyRead(det);
  if(!quiet){render(); toast(`${Object.keys(state.facts).length} details read. Please check them.`)}
  enhanceRead(state.story);
  return true;
}
/* True when the tool can move on: the story was already read, or there is nothing typed but facts were entered by hand.
   If the story is new or changed, it is read first and the filled details are shown on this page before moving on. */
async function ensureStoryRead(){
  const text=($('#story')?.value??state.story); state.story=text;
  if(text.trim()&&text!==state.lastRead){
    await readStory(null,false);
    const f=$('.fields'); if(f)f.scrollIntoView({block:'center',behavior:calm?'auto':'smooth'});
    await new Promise(r=>setTimeout(r,calm?0:1500));
    return true;
  }
  if(!text.trim()&&!Object.keys(state.facts).length){toast('Write a few lines about yourself first.');return false}
  return true;
}
document.addEventListener('click',async ev=>{
  const b=ev.target.closest('button'); if(!b) return; const d=b.dataset;
  if(d.go!==undefined){
    /* "See my benefits" reads the story first if it has changed, so people who skip "Read my story" still get results. */
    if(state.tab===0&&+d.go===1){
      if(state.navBusy)return; state.navBusy=true;
      try{if(!(await ensureStoryRead()))return}finally{state.navBusy=false}
      if(state.tab!==0)return;
    }
    go(+d.go);
  }
  else if(d.p){openMap(d.p)}
  else if(d.fill){
    const miss=missingFacts(current());
    state.ask=d.all||!miss.includes(d.fill)?miss:[d.fill]; state.askDone=false;
    if(!state.ask.length&&FACTS[d.fill])state.ask=[d.fill];
    go(1);
  }
  else if(b.id==='saveask'){applyAsk()}
  else if(d.persona){loadPersona(d.persona);render(false)}
  else if(d.open){state.scheme=d.open;go(2)}
  else if(d.sample){
    const run=++state.docRun; state.doc='scan';state.serverAudit=null; render(false);
    setTimeout(()=>{if(run!==state.docRun)return;state.doc=sampleDoc(d.sample);if(state.tab===3)render()},calm?0:1300);
  }
  else if(b.id==='explain'){
    $('#explained').textContent='Writing and verifying…';
    call('explain',{facts:state.facts,scheme:state.scheme,language:uiLanguage}).then(r=>{const el=$('#explained');if(el)el.textContent=`${r.text} (${r.source}${r.reason?': '+r.reason:''})`}).catch(e=>toast(e.message));
  }
  else if(b.id==='report'){
    call('reports',{facts:state.facts,scheme:state.scheme,note:'User says this result is wrong'}).then(r=>toast(`Report ${r.id} saved for human review`)).catch(e=>toast(e.message));
  }
  else if(b.id==='read'){await readStory(b)}
  else if(b.id==='answer'){const i=$('[data-answer]');if(i.value===''||+i.value<0)return toast('Enter an answer first.');setFact(i.dataset.answer,i.value);render()}
  else if(b.id==='verify'){const v=verifyClaim($('#claim').value,current()),c={supported:'eligible',blocked:'not',unclear:'unknown'}[v.verdict];$('#verdict').innerHTML=`${badge(c,v.verdict)}<p>${v.why}</p>`}
  else if(b.id==='confirm'){state.doc.confirmed=true;render(false)}
  else if(b.id==='server-readiness'){
    const d=state.doc;
    try{
      state.serverAudit=await call('documents/audit',{scheme:state.scheme,facts:state.facts,document_facts:d.fields,confirmed:Object.keys(d.fields)});
      if(['csss','lek_ladki'].includes(state.scheme))state.serverAudit.deep=await call('documents/deep-audit',{scheme:state.scheme,document:'income',fields:d.fields,facts:state.facts,applicant_name:state.name,confirmed:true});
      render(false)
    }catch(e){toast(e.message)}
  }
  else if(b.id==='decode'){
    const r=decode($('#remark').value,REMARKS);
    const all=REMARKS.filter(x=>decode($('#remark').value,[x]));
    $('#decoded').innerHTML=r?`<div class="list">${all.map(x=>`<div class="card"><h3>${x.issue}</h3><p>Likely cause: ${x.cause}</p><p>${x.next.map((n,i)=>`${i+1}. ${n}`).join('<br>')}</p></div>`).join('')}</div><p class="sub">The demo rules do not establish whether an appeal is allowed. Ask the issuing department.</p>`:'<div class="gate unknown"><strong>No known match. Contact the department with your application number.</strong></div>';
  }
  else if(b.id==='inject'){
    state.buggy=!state.buggy;
    if(API.on){try{const r=await call(`regression${state.buggy?'?mutate=lte':''}`);state.suite=r.results}catch(e){state.buggy=!state.buggy;toast(e.message)}}
    else state.suite=null;
    render()
  }
});
document.addEventListener('change',async ev=>{
  const t=ev.target;
  if(t.id==='upload'){
    const file=t.files[0]; if(!file)return;
    if(!$('#consent').checked){t.value='';return toast('Tick the consent box first.')}
    const form=new FormData();form.append('consent','yes');form.append('file',file);
    const run=++state.docRun;state.doc='scan';render(false);
    try{const d=await call('documents/extract',form);if(run!==state.docRun)return;state.doc=d}
    catch(e){if(run!==state.docRun)return;state.doc=null;toast(e.message)}
    if(state.tab===3)render();
  }
  else if(t.dataset.ask!==undefined){if(t.tagName==='SELECT')applyAsk()}
  else if(t.dataset.fact){setFact(t.dataset.fact,t.value);if(['occupation','age'].includes(t.dataset.fact)){const box=$('.fields');if(box)box.innerHTML=fieldsHtml()}}
  else if(t.dataset.doc){const k=t.dataset.doc,old=state.doc.fields[k];state.doc.fields[k]=typeof old==='boolean'?t.value==='true':t.value;state.doc.conf[k]=1;state.serverAudit=null;render(false)}
  else if(t.id==='pick'){state.scheme=t.value;state.serverAudit=null;render(false)}
});
document.addEventListener('keydown',ev=>{if(ev.key==='Enter'&&ev.target.dataset?.ask!==undefined){ev.preventDefault();applyAsk()}});
document.addEventListener('input',ev=>{if(ev.target.id==='name'){state.name=ev.target.value;state.nameTyped=!!ev.target.value.trim()}if(ev.target.id==='story')state.story=ev.target.value});

/* cursor light and magnetic buttons */
const light=$('#cursorLight');let lightRaf=0;
document.addEventListener('pointermove',ev=>{
  if(light&&ev.pointerType!=='touch'){light.classList.add('on');if(!lightRaf)lightRaf=requestAnimationFrame(()=>{lightRaf=0;light.style.setProperty('--cx',ev.clientX+'px');light.style.setProperty('--cy',ev.clientY+'px')})}
  const el=ev.target.closest?.('.btn'); if(!el)return; const r=el.getBoundingClientRect();
  el.style.setProperty('--x',ev.clientX-r.left+'px'); el.style.setProperty('--y',ev.clientY-r.top+'px');
  if(!calm&&el.hasAttribute('data-magnet')) el.style.transform=`translate(${(ev.clientX-r.left-r.width/2)*.12}px,${(ev.clientY-r.top-r.height/2)*.25}px)`;
});
document.documentElement.addEventListener('mouseleave',()=>light?.classList.remove('on'));
document.addEventListener('pointerout',ev=>{const el=ev.target.closest?.('[data-magnet]');if(el&&!el.contains(ev.relatedTarget))el.style.transform=''});

/* hero link graph */
const cv=$('#graph'), ctx=cv.getContext('2d'); let nodes=[],hover=null;
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const COL={};
function readColors(){Object.assign(COL,{eligible:css('--mint'),unknown:css('--amber'),not:css('--coral'),ink:css('--ink'),fill:css('--surface'),line:css('--line'),core:css('--g2')})}
readColors();
let mapKey=null,mapFacts=null;
function drawGraphData(){nodes=mapFacts?results(mapFacts):[];if(calm)paint(0)}
const modal=$('#orbitModal');
function openMap(key){
  mapKey=key;mapFacts=parseStoryDetailed(PERSONAS[key].story).facts;hover=null;
  $$('#heroChips .chip').forEach(c=>c.setAttribute('aria-pressed',c.dataset.p===key));
  modal.hidden=false;document.body.classList.add('modal-open');drawGraphData();
  $('#orbitClose').focus({preventScroll:true});
}
function closeMap(){
  modal.hidden=true;document.body.classList.remove('modal-open');mapKey=null;mapFacts=null;nodes=[];
  $$('#heroChips .chip').forEach(c=>c.setAttribute('aria-pressed','false'));
}
$('#orbitClose').addEventListener('click',closeMap);
modal.addEventListener('click',e=>{if(e.target===modal)closeMap()});
addEventListener('keydown',e=>{if(e.key==='Escape'&&!modal.hidden)closeMap()});
/* Scheme names wrap to at most two short lines so they stay readable around the ring. */
function wrapName(t,max=18){const out=[];let line='';for(const w of String(t).split(/\s+/)){if((line+' '+w).trim().length>max&&line){out.push(line);line=w}else line=(line+' '+w).trim()}if(line)out.push(line);if(out.length>2){out.length=2;out[1]=out[1].replace(/.{0,2}$/,'')+'…'}return out}
function paint(t){
  const w=cv.clientWidth,h=cv.clientHeight,dpr=devicePixelRatio||1;if(!w||!h)return;
  if(cv.width!==Math.round(w*dpr)){cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr)}
  ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
  const cx=w/2,cy=h/2-6,rx=Math.max(w/2-84,60),ry=h/2-66;
  ctx.strokeStyle=COL.line;[1,.62].forEach(k=>{ctx.beginPath();ctx.ellipse(cx,cy,rx*k,ry*k,0,0,7);ctx.stroke()});
  nodes.forEach((n,i)=>{
    const a=-Math.PI/2+i*2*Math.PI/nodes.length+Math.sin(t/2600+i)*.07;
    const x=cx+Math.cos(a)*rx,y=cy+Math.sin(a)*ry,c=COL[n.outcome];n.x=x;n.y=y;
    const mx=(cx+x)/2+Math.sin(a)*34,my=(cy+y)/2-Math.cos(a)*34;
    ctx.beginPath();ctx.moveTo(cx,cy);ctx.quadraticCurveTo(mx,my,x,y);
    ctx.strokeStyle=c;ctx.globalAlpha=n.outcome==='not'?.25:.8;ctx.lineWidth=n.outcome==='eligible'?2:1;ctx.setLineDash(n.outcome==='eligible'?[]:[4,6]);ctx.stroke();ctx.setLineDash([]);ctx.globalAlpha=1;
    if(n.outcome==='eligible'){const k=(t/1800+i*.23)%1,q=1-k;ctx.beginPath();ctx.arc(q*q*cx+2*q*k*mx+k*k*x,q*q*cy+2*q*k*my+k*k*y,3.5,0,7);ctx.fillStyle=c;ctx.shadowColor=c;ctx.shadowBlur=14;ctx.fill();ctx.shadowBlur=0}
    ctx.beginPath();ctx.arc(x,y,hover===n?16:12,0,7);ctx.fillStyle=COL.fill;ctx.fill();ctx.lineWidth=2;ctx.strokeStyle=c;ctx.shadowColor=c;ctx.shadowBlur=n.outcome==='not'?0:18;ctx.stroke();ctx.shadowBlur=0;
    ctx.textAlign='center';ctx.fillStyle=COL.ink;ctx.font='500 11px Sora,sans-serif';const L=wrapName(n.scheme.name);L.forEach((ln,j)=>ctx.fillText(ln,x,y+28+j*13));
    ctx.fillStyle=c;ctx.font='10px "JetBrains Mono",monospace';ctx.fillText(`${n.met}/${n.total} met`,x,y+30+L.length*13);
  });
  ctx.fillStyle=COL.core;ctx.globalAlpha=.14;ctx.beginPath();ctx.arc(cx,cy,48,0,7);ctx.fill();ctx.globalAlpha=1;
  ctx.beginPath();ctx.arc(cx,cy,34,0,7);ctx.fill();
  ctx.fillStyle=css('--on');ctx.font='600 13px Sora,sans-serif';ctx.textAlign='center';ctx.fillText(tr('You'),cx,cy+4);
}
const hit=ev=>{const r=cv.getBoundingClientRect(),x=ev.clientX-r.left,y=ev.clientY-r.top;return nodes.find(n=>Math.hypot(n.x-x,n.y-y)<26)||null};
cv.addEventListener('pointermove',ev=>{hover=hit(ev);cv.style.cursor=hover?'pointer':'';cv.title=hover?hover.scheme.name:'';if(calm)paint(0)});
cv.addEventListener('click',ev=>{const n=hit(ev);if(n){const k=mapKey;closeMap();loadPersona(k);state.scheme=n.scheme.id;location.hash='#/find-my-benefits';go(2)}});
addEventListener('resize',()=>{if(calm)paint(0)});

/* guided demo */
let tourRun=0;
$('#tour').addEventListener('click',async()=>{
  const run=++tourRun, wait=ms=>new Promise(r=>setTimeout(r,ms));
  loadPersona('farmer',true);state.buggy=false;state.suite=null;location.hash='#/find-my-benefits';go(0);
  const stop=()=>tourRun++; ['wheel','touchstart','keydown'].forEach(e=>addEventListener(e,stop,{once:true}));
  $('#panel').addEventListener('pointerdown',stop,{once:true});
  for(const [i,msg] of [[1,'Benefits matched from the story'],[2,'Every answer has a clause'],[3,'Pick a certificate to audit'],[-1,'Verified failures guard each release']]){
    await wait(4000); if(run!==tourRun)return; if(i<0){location.hash='#/technology';toast(msg);continue} go(i);toast(msg);
    if(i===3){state.doc=sampleDoc('flawed');render()}
  }
});

/* how-it-works explorer */
const STEPS=[
 ['Tell us','You tell us about yourself','A few simple lines about you.','We turn your words into facts, like age 38, family income ₹2,50,000, land in your name. You can correct any of them.','The tool only reads. You confirm.','"I am a 38 year old farmer in Maharashtra.\nIncome is 2.5 lakh. Land is in my name."\n\n→ age: 38\n→ work: Farmer\n→ income: 250000\n→ land in your name: yes'],
 ['Match','We check each condition','Your facts and the rules of the scheme/yojana.','Each condition is marked Met, Not met or Need more info. One Not met means not eligible. If nothing is Not met but something needs info, we ask you.','Fixed rules decide, never the AI.','Age 18 to 40              Met\nHas a bank account        Met\nNot an income-tax payer   Met\n\nResult: ELIGIBLE'],
 ['Prove','Every answer shows why','The conditions we checked.','For each one we show your fact, the official rule and its version. AI explanations are checked against this record.','An answer without proof is blocked.','Condition      Not an income-tax payer\nYour fact      income tax: No (told by you)\nOfficial rule  Guidelines §4.1(b)(v)\nResult         Met'],
 ['Prepare','We check your papers separately','A certificate and the facts you confirmed.','We check the date, who issued it, signature, stamp, name and income. If we are unsure about a field, you confirm it.','Being eligible and being ready are two different answers.','Eligible: YES\nPapers:   NEEDS ATTENTION\n\n✗ certificate too old\n✗ office stamp not found\n✗ name differs'],
 ['Improve','Mistakes become tests','A problem someone reports, reviewed by a person.','A confirmed mistake is saved as a test. If a future change brings it back, the release is stopped.','A report alone is never treated as proof.','TEST RG-001: income exactly on the limit\nexpected: eligible\ngot:      not eligible\n\nRELEASE BLOCKED']
];
function showStep(i){
  const [,title,input,what,rule,sample]=STEPS[i];
  $$('.step').forEach((b,n)=>b.setAttribute('aria-selected',n===i));
  $('#detail').innerHTML=`<div><h3>${title}</h3><dl><dt>Goes in</dt><dd>${input}</dd><dt>What happens</dt><dd>${what}</dd><dt>Safeguard</dt><dd>${rule}</dd></dl></div><pre>${esc(sample)}</pre>`;
  localizeDOM($('#detail'));
}
$('#steps').innerHTML=STEPS.map((s,i)=>`<button class="step" role="tab" data-step="${i}"><small>Step ${i+1}</small>${s[0]}</button>`).join('');
function showLogic(v){
  const rule={fact:'income',op:'lte',value:450000};
  const e=evaluate({rules:[rule]},v===''?{}:{income:+v});
  const note={eligible:'TRUE. This condition is met.',not:'FALSE. This condition is not met.',unknown:'UNKNOWN. We ask for income instead of guessing.'};
  $$('#logic .chip').forEach(b=>b.setAttribute('aria-pressed',b.dataset.income===v));
  $('#logicOut').innerHTML=badge(e.outcome,note[e.outcome]);
}
document.addEventListener('click',ev=>{
  const d=ev.target.closest('button')?.dataset; if(!d)return;
  if(d.step!==undefined)showStep(+d.step);
  if(d.income!==undefined)showLogic(d.income);
});
const THEME_BG={dark:'#030303',light:'#FBFAF7'};
function applyTheme(t,save=true){
  document.documentElement.dataset.theme=t;
  if(save){try{localStorage.setItem('enlazia-theme',t)}catch{}}
  const b=$('#theme');b.textContent=tr(t==='dark'?'Light':'Dark');b.setAttribute('aria-pressed',t==='dark');
  readColors();if(calm)paint(0);
}
let irisBusy=false;
function switchTheme(){
  if(irisBusy)return;
  const to=document.documentElement.dataset.theme==='dark'?'light':'dark';
  if(calm){applyTheme(to);return}
  irisBusy=true;
  const o=document.createElement('div');o.className='iris';document.body.append(o);
  const R=Math.hypot(innerWidth,innerHeight)/2+24,col=THEME_BG[to],ring=to==='dark'?'rgba(255,214,120,.6)':'rgba(184,137,44,.55)',t0=performance.now(),D=1000;
  (function step(now){
    const k=Math.min((now-t0)/D,1),r=R*Math.pow(1-k,3);
    o.style.background=`radial-gradient(circle at 50% 50%,transparent ${r}px,${ring} ${r}px ${r+2}px,${col} ${r+2}px)`;
    if(k<1){requestAnimationFrame(step);return}
    applyTheme(to);o.style.transition='opacity .45s';o.style.opacity=0;
    setTimeout(()=>{o.remove();irisBusy=false},480);
  })(t0);
}
$('#theme').addEventListener('click',switchTheme);
applyTheme(document.documentElement.dataset.theme,false);

/* pages: the home page scrolls; every other page opens on its own */
const PAGES=['home','how-it-works','find-my-benefits','is-it-safe','technology'];
let curPage=null;
function route(){
  let h=decodeURIComponent(location.hash.replace(/^#\/?/,''));if(!PAGES.includes(h))h='home';
  /* Leaving a page resets its position (typed answers are kept), so coming back starts at step 1. */
  if(curPage&&curPage!==h){
    if(curPage==='find-my-benefits'){state.tab=0;state.focusFact='';state.ask=[];state.askDone=false;render(false)}
    if(curPage==='how-it-works')showStep(0);
  }
  if(!modal.hidden)closeMap();
  curPage=h;
  $$('.page').forEach(p=>p.hidden=p.dataset.page!==h);
  $$('.nav nav a').forEach(a=>a.getAttribute('href')==='#/'+(h==='home'?'':h)?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  scrollTo({top:0,behavior:'instant'});
  if(h==='technology')renderReliab();
}
addEventListener('hashchange',route);
document.addEventListener('click',e=>{const b=e.target.closest('[data-route]');if(b)location.hash='#/'+b.dataset.route});
route();
showStep(0);showLogic('250000');

render(false);setLanguage(uiLanguage);
if(calm) paint(0); else (function loop(t){paint(t||0);requestAnimationFrame(loop)})();

/* Hand-off to Prepare My Application: the same tab keeps the case in sessionStorage. */
const CASE_KEY='enlazia-case';
function handoffCard(){
  if(!state.tab||!Object.keys(state.facts).length)return '';
  return `<div class="card need-info" style="margin-top:18px;border-width:2px"><h3>Next step: Prepare My Application</h3><p>Your details carry over. There you get a combined papers checklist, a certificate mismatch check and draft letters.</p><div class="row"><a class="btn" href="/apply"><span>Prepare my application →</span></a></div></div>`;
}
function saveCase(){
  if(!Object.keys(state.facts).length)return;
  const income=Number(state.doc?.fields?.income);
  try{sessionStorage.setItem(CASE_KEY,JSON.stringify({facts:state.facts,inferred:state.inferred,story:state.story,name:state.name,
    document:state.doc?.confirmed&&income?{income}:{},seen:Object.fromEntries(results().map(r=>[r.scheme.id,r.outcome]))}))}catch(e){}
}
addEventListener('pagehide',saveCase);
addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
try{const k=JSON.parse(sessionStorage.getItem(CASE_KEY));if(k?.facts){Object.assign(state,{facts:k.facts,inferred:k.inferred||{},story:k.story||'',lastRead:k.story||'',name:k.name||''});
  state.scheme=(results().find(r=>r.outcome==='eligible')||results()[0])?.scheme.id||'';render(false)}}catch(e){}
