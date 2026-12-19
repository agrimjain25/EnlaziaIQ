/* Deterministic three-valued rules engine. Pure functions, no DOM, no AI. */
const T='TRUE', F='FALSE', U='UNKNOWN';
const known = v => v!==undefined && v!==null && v!=='' && !Number.isNaN(v);
const OPS = {
  eq:(a,b)=>a===b, gte:(a,b)=>a>=b, lte:(a,b)=>a<=b,
  between:(a,[lo,hi])=>a>=lo&&a<=hi, in:(a,list)=>list.includes(a)
};
/* Audience relevance: a person sees only the schemes written for their audience. Unknown occupation hides nothing. */
const AUDIENCE_OF={Farmer:'farmer',Student:'student',Entrepreneur:'founder',Retired:'senior',Salaried:'general',Unemployed:'general'};
function userAudiences(facts){
  const occ=(facts||{}).occupation;
  if(!Object.prototype.hasOwnProperty.call(AUDIENCE_OF,occ))return null;
  const a=new Set([AUDIENCE_OF[occ]]);
  if(typeof facts.age==='number'&&facts.age>=60)a.add('senior');
  return a;
}
function relevant(scheme,facts){
  const a=userAudiences(facts), wanted=scheme.audience;
  return a===null||!wanted||!wanted.length||wanted.some(x=>a.has(x));
}
/* any_of rule: three-valued OR over AND-ed branches. */
function branchResult(conds,facts,ops){
  const rs=conds.map(c=>{const v=facts[c.fact];return !known(v)?U:ops[c.op](v,c.value)?T:F});
  return rs.includes(F)?F:rs.includes(U)?U:T;
}
function anyOf(rule,facts,ops){
  const bs=rule.value.branches.map(b=>branchResult(b,facts,ops));
  const result=bs.includes(T)?T:bs.includes(U)?U:F;
  const names=[...new Set(rule.value.branches.flat().map(c=>c.fact))];
  const used=names.filter(k=>known(facts[k])).map(k=>`${k}=${facts[k]}`).join(', ');
  return {result,used:used||null};
}
function anyOfMissing(rule,facts,ops=OPS){
  const out=[];
  rule.value.branches.forEach(b=>{if(branchResult(b,facts,ops)===U)b.forEach(c=>{if(!known(facts[c.fact])&&!out.includes(c.fact))out.push(c.fact)})});
  return out;
}
function evaluate(scheme, facts, ops=OPS){
  const jurisdiction=scheme.jurisdiction||{};
  if(jurisdiction.level==='state'&&facts.state&&facts.state!==jurisdiction.region)
    return {scheme,trace:[],outcome:'not_applicable',met:0,total:0};
  const trace = scheme.rules.map(r=>{
    const v = facts[r.fact];
    let result;
    if(r.op==='any_of'){const a=anyOf(r,facts,ops);return {...r,used:a.used,result:a.result}}
    if(r.op==='conditional_lte'){
      const education=facts[r.value.fact];
      result=!known(v)?U:v<=r.value.threshold?T:!known(education)?U:education===r.value.required?T:F;
    }else if(r.op==='conditional_required'){
      const evidence=facts[r.value.evidence_fact];
      result=!known(v)?U:v===false?T:!known(evidence)?U:evidence===r.value.required?T:F;
    }else result = !known(v) ? U : (ops[r.op](v,r.value) ? T : F);
    return {...r, used: known(v)?v:null, result};
  });
  const outcome = trace.some(t=>t.result===F) ? 'not' : trace.some(t=>t.result===U) ? 'unknown' : 'eligible';
  return {scheme, trace, outcome, met: trace.filter(t=>t.result===T).length, total: trace.length};
}
/* Ask the fact that is unknown in the most schemes that are still open. */
function nextQuestion(schemes, facts){
  const count={};
  schemes.filter(s=>relevant(s,facts)).map(s=>evaluate(s,facts)).filter(e=>e.outcome==='unknown')
    .forEach(e=>new Set(e.trace.filter(t=>t.result===U).flatMap(t=>{
      const r=e.scheme.rules.find(x=>x.id===t.id);
      if(r.op==='any_of'){const m=anyOfMissing(r,facts);return m.length?m:[t.fact]}
      if(r.op==='conditional_lte'&&known(facts[r.fact])&&facts[r.fact]>r.value.threshold)return r.value.fact;
      if(r.op==='conditional_required'&&facts[r.fact]===true)return r.value.evidence_fact;
      return t.fact;
    })).forEach(f=>count[f]=(count[f]||0)+1));
  const best=Object.entries(count).sort((a,b)=>b[1]-a[1])[0];
  return best ? {fact:best[0], helps:best[1]} : null;
}
/* Text to facts. Offline fallback for the LLM extraction on the server.
   parseStoryDetailed also reports which facts were inferred (and from what), the optional name, and notes. */
const _WB=w=>new RegExp(`(?<![\\p{L}\\p{M}\\p{N}])(?:${w})(?![\\p{L}\\p{M}\\p{N}])`,'gu');
const _esc=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const _nat=x=>['us','uk','usa','uae'].includes(x)?x.toUpperCase():_title(x);
const _title=x=>String(x).trim().replace(/(^|[\s-])(\p{L})/gu,(a,b,c)=>b+c.toUpperCase());
const STATE_PLACES={
 'Maharashtra':['maharashtra','महाराष्ट्र','mumbai','pune','nagpur','nashik','thane','kalyan','kolhapur','solapur'],
 'Karnataka':['karnataka','कर्नाटक','bengaluru','bangalore','mysuru','mysore','mangaluru','hubballi'],
 'Tamil Nadu':['tamil nadu','தமிழ்நாடு','तमिलनाडु','chennai','coimbatore','madurai','tiruchirappalli'],
 'Delhi':['delhi','दिल्ली','new delhi'],
 'Andhra Pradesh':['andhra pradesh','visakhapatnam','vijayawada','tirupati','amaravati'],
 'Arunachal Pradesh':['arunachal pradesh','itanagar'],
 'Assam':['assam','guwahati'],
 'Bihar':['bihar','patna','gaya'],
 'Chhattisgarh':['chhattisgarh','raipur'],
 'Goa':['goa','panaji'],
 'Gujarat':['gujarat','ahmedabad','surat','vadodara','rajkot','gandhinagar'],
 'Haryana':['haryana','gurugram','gurgaon','faridabad'],
 'Himachal Pradesh':['himachal pradesh','shimla'],
 'Jharkhand':['jharkhand','ranchi','jamshedpur'],
 'Kerala':['kerala','thiruvananthapuram','trivandrum','kochi','kozhikode'],
 'Madhya Pradesh':['madhya pradesh','bhopal','indore','gwalior','jabalpur'],
 'Manipur':['manipur','imphal'],
 'Meghalaya':['meghalaya','shillong'],
 'Mizoram':['mizoram','aizawl'],
 'Nagaland':['nagaland','kohima'],
 'Odisha':['odisha','orissa','bhubaneswar','cuttack'],
 'Punjab':['punjab','ludhiana','amritsar'],
 'Rajasthan':['rajasthan','jaipur','jodhpur','udaipur'],
 'Sikkim':['sikkim','gangtok'],
 'Telangana':['telangana','hyderabad','warangal'],
 'Tripura':['tripura','agartala'],
 'Uttar Pradesh':['uttar pradesh','lucknow','kanpur','varanasi','agra','noida','ghaziabad','prayagraj','meerut'],
 'Uttarakhand':['uttarakhand','dehradun','haridwar','nainital','haldwani'],
 'West Bengal':['west bengal','kolkata','howrah','siliguri'],
 'Jammu and Kashmir':['jammu and kashmir','jammu & kashmir','kashmir','srinagar','jammu'],
 'Ladakh':['ladakh','leh'],
 'Puducherry':['puducherry','pondicherry'],
 'Chandigarh':['chandigarh']
};
const _NAT='nepali|nepalese|bangladeshi|pakistani|sri lankan|srilankan|bhutanese|afghan|burmese|chinese|american|british|canadian|australian|german|french|italian|spanish|dutch|japanese|korean|russian|iranian|iraqi|saudi|emirati|nigerian|kenyan|south african|ethiopian|egyptian|brazilian|mexican|maldivian|thai|vietnamese|indonesian|malaysian|singaporean|filipino|turkish|irish|swiss|swedish|norwegian|danish|finnish|polish|ukrainian|israeli|new zealander|belgian|portuguese|greek|tibetan';
const _CTRY='nepal|bangladesh|pakistan|sri lanka|bhutan|afghanistan|myanmar|burma|china|the usa|usa|the us|the united states|united states|america|the uk|uk|united kingdom|britain|canada|australia|germany|france|italy|spain|netherlands|holland|japan|south korea|russia|iran|iraq|saudi arabia|the uae|uae|nigeria|kenya|south africa|ethiopia|egypt|brazil|mexico|maldives|thailand|vietnam|indonesia|malaysia|singapore|the philippines|philippines|turkey|ireland|switzerland|sweden|norway|denmark|finland|poland|ukraine|israel|new zealand|belgium|portugal|greece|tibet';
const _REL=new RegExp('(?:\\b(?:my|our)\\s+(?:(?:elder|younger|late|older|eldest|youngest)\\s+)?(?:father|mother|dad|mom|mum|parents?|son|daughter|brother|sister|husband|wife|spouse|uncle|aunt|grandfather|grandmother|grandparents?|friend|neighbou?r|in-laws?|children|kids?|boss)\\b|\\bmi\\s+(?:padre|madre|hijo|hija|esposo|esposa|hermano|hermana)\\b|\\bmijn\\s+(?:vader|moeder|zoon|dochter|man|vrouw|broer|zus)\\b|मेरे\\s+(?:पिता|पिताजी|पापा|बेटे|बेटा|बेटी|भाई|बहन|पति|पत्नी)|मेरी\\s+(?:माँ|बेटी|बहन|पत्नी)|मेरा\\s+(?:बेटा|भाई|पति))','gu');
const _SELF=/\b(?:i am|i'm|i work|i run|i own|i study|i cultivate|i have been)\b|मैं|\bsoy\b|\bestoy\b|\bik ben\b|\bik\b|\byo\b/gu;
/* True when the word at idx is about a relative ("my son is a student"), not about the person. */
function _aboutRelative(s,idx,len){
  const b=s.slice(0,idx); let k=-1; for(const ch of '.;!?\n,।')k=Math.max(k,b.lastIndexOf(ch));
  let c=b.slice(k+1); const cut=[...c.matchAll(/\b(?:although|though|but|while|whereas|however|yet)\b/g)].pop(); if(cut)c=c.slice(cut.index+cut[0].length);
  if(/^\s*(?:family|household|relatives)\b/.test(s.slice(idx+len)))return true;
  const rel=[...c.matchAll(_REL)].pop(); if(!rel)return false;
  const self=[...c.matchAll(_SELF)].pop(); return !(self&&self.index>rel.index);
}
const _OCC=[
 ['Farmer','farmers?|cultivators?|agricultur(?:ist|alist)s?|kisaan|kisan(?!\s+(?:credit|samman|maan))|agricultor(?:es|a)?|boer|boerin|किसान|i cultivate'],
 ['Student','students?|estudiante|studying|pursuing\\s+(?:a|my|an)?\\s*(?:degree|b\\.?tech|m\\.?tech|b\\.?sc|b\\.?com|b\\.?a|mba|diploma|graduation|post-?graduation|phd|studies|course)|i study|ik studeer|विद्यार्थी|छात्र|छात्रा'],
 ['Entrepreneur','entrepreneurs?|co-?founders?|founders?|start-?ups?|business\\s*(?:owner|woman|man)|(?:run|running|own|owns)\\s+(?:a|my|an|our)\\s+(?:own\\s+)?(?:[a-z]+\\s+){0,2}(?:business|company|shop|enterprise)|emprendedor(?:a)?|ondernemer|उद्यमी|व्यवसायी'],
 ['Retired','retired|pensioners?|retirees?|jubilad[oa]|retirado|gepensioneerd|सेवानिवृत्त|पेंशनभोगी'],
 ['Salaried','salaried|empleado|loondienst|वेतनभोगी|(?:i am|i\'m)\\s+employed|i work (?:in|at|for) (?:a|an)\\s+(?:company|firm|bank|office)'],
 ['Unemployed','unemployed|jobless|out of work|desempleado|werkloos|बेरोज़गार|बेरोजगार']
];
const _NOT=/\b(?:not|never|no longer)\s+(?:(?:a|an|currently|really|been)\s+){0,3}$/;
function _otherPerson(s,idx,len){
  const clause=s.slice(0,idx).split(/[.;!?\n,।]/).pop();
  return /\b(?:mere|meri|mera)\s+(?:papa|pitaji|mummy|maa|beta|beti|bhai|behen|pati|patni|dad|mom)\b/.test(clause)||_aboutRelative(s,idx,len);
}
function parseStoryDetailed(text){
  const t=String(text||'').normalize('NFC').replace(/\brs\.(?=\s*\d)/gi,'rs'), s=t.toLowerCase(), o=s.length===t.length?t:s, f={}, inferred={}, notes={}; let m;
  const place=h=>_title(o.substr(h.idx,h.len));
  const amount=x=>{let v=String(x).replace(/[₹$€\s]/g,'');if(/^\d{1,3}(,\d{2,3})+$/.test(v))v=v.replace(/,/g,'');else if(v.includes(',')&&!v.includes('.'))v=v.replace(',','.');else v=v.replace(/,/g,'');return Number(v)};
  const ageRx=[/\b(?:i am|i'm|aged)\s+(?:an?\s+)?(\d{1,3})\b(?!\s*(?:%|lakh|acre|hectare))/g,/\b(\d{1,3})[\s-]*(?:years?|yrs?)[\s-]*old\b/g,
    /\b(?:tengo|edad(?: de)?|ik ben|leeftijd(?: is)?)\s*(\d{1,3})\s*(?:años|jaar)?/g,/(?:^|\s)(\d{1,3})\s*(?:वर्ष|साल|saal\b)/g,/(?:मेरी\s+(?:आयु|उम्र)\s+है|आयु)\s*(\d{1,3})/g];
  for(const rx of ageRx){for(const x of s.matchAll(rx))if(!_otherPerson(s,x.index,x[0].length)){f.age=+x[1];break}if(f.age!==undefined)break}

  /* places: every Indian state or well-known city named */
  const hits=[];
  for(const [st,names] of Object.entries(STATE_PLACES))for(const n of names)for(const x of s.matchAll(_WB(_esc(n))))hits.push({state:st,idx:x.index,len:x[0].length});
  hits.sort((a,b)=>a.idx-b.idx);
  const states=[...new Set(hits.map(h=>h.state))];
  if(states.length===1)f.state=states[0];
  else if(states.length>1){
    const res=[...new Set(hits.filter(h=>/(?:live|living|lives|reside|residing|resident|based|staying|settled|located)\b[^.;,!?\n]*$/.test(s.slice(Math.max(0,h.idx-40),h.idx))).map(h=>h.state))];
    if(res.length===1)f.state=res[0];
  }

  /* citizenship: what the person says wins; residence in India is only a labelled inference */
  const neg=/not an indian citizen|not a citizen of india|not indian\b|non[- ]indian|i am not an indian|no soy ciudadan[oa] india|geen indiaas staatsburger|भारतीय नागरिक नहीं/.test(s);
  const pos=/indian citizen|indian national|citizen of india|(?:i am|i'm)\s+(?:an?\s+)?indian\b|ciudadan[oa] (?:indio|india)|ciudadanía india|indiaas staatsburger|indiase burger|भारतीय नागरिक/.test(s);
  let other=null;
  const otherRx=[
   [new RegExp(`(?:\\bi am|\\bi'm|\\bi hold|\\bi have)\\s+(?:an?\\s+|the\\s+)?(${_NAT}|us|uk|usa|uae)\\s+(?:citizen|national|passport)`,'gu'),x=>`${_nat(x[1])} citizen stated`],
   [new RegExp(`(?:\\bi am|\\bi'm)\\s+(?:an?\\s+)?(${_NAT})\\b(?!\\s*-?\\s*(?:indian|origin))`,'gu'),x=>`${_nat(x[1])} stated`],
   [new RegExp(`(?<![\\p{L}])(${_NAT})\\s+(?:citizen|national)\\b`,'gu'),x=>`${_nat(x[1])} citizen stated`],
   [new RegExp(`(?:citizen(?:ship)?|national|passport)\\s+(?:of|from)\\s+(${_CTRY})\\b`,'gu'),x=>`citizen of ${_title(x[1])} stated`]
  ];
  for(const [rx,lab] of otherRx){for(const x of s.matchAll(rx)){if(!_aboutRelative(s,x.index,x[0].length)){other=lab(x);break}}if(other)break}
  const ambiguous=/\b(?:oci|nri|pio|overseas citizen of india|person of indian origin|international student|foreign student|foreign national)\b/.test(s);
  if(neg)f.indian_citizen=false;
  else if(pos)f.indian_citizen=true;
  else if(other){f.indian_citizen=false;inferred.indian_citizen={label:other,kind:'stated'}}
  else if(!ambiguous&&hits.length){f.indian_citizen=true;inferred.indian_citizen={label:place(hits.find(h=>h.state===f.state)||hits[0]),kind:'inferred'}}
  else if(!ambiguous&&/₹/.test(s)){f.indian_citizen=true;inferred.indian_citizen={label:'₹ amounts',kind:'inferred'}}

  /* occupation: only what the person says about themselves, never a relative */
  let best=null;
  for(const [value,words] of _OCC)for(const x of s.matchAll(_WB(words))){if(_otherPerson(s,x.index,x[0].length)||_NOT.test(s.slice(0,x.index)))continue;if(!best||x.index<best.idx)best={value,idx:x.index};break}
  if(best)f.occupation=best.value;

  /* income: family income wins; a personal or monthly figure is not used as family income */
  const money=/(annual family income|family income|household income|annual income|income|ingreso familiar|ingresos?|gezinsinkomen|inkomen|वार्षिक पारिवारिक आय|परिवार की आय|वार्षिक आय|आय)\s*(?:is|of|:|=|है|में)?\s*(?:₹|rs\.?|rupees?|रुपये|रुपया|eur|€)?\s*([\d][\d,.]*)\s*(lakh|lakhs|lac|lacs|लाख)?/gi;
  let fam,unspec,personal;
  for(const x of s.matchAll(money)){
    const n=amount(x[2]); if(!Number.isFinite(n))continue; const v=Math.round(n*(x[3]?100000:1));
    const pre=s.slice(Math.max(0,x.index-20),x.index)+x[1], post=s.slice(x.index+x[0].length,x.index+x[0].length+20);
    if(/family|household|familiar|gezins|परिवार|combined/.test(pre)){fam??=v}
    else if(/\b(?:my own|my personal|personal|own|individual|my salary|i earn|i make|monthly)\b/.test(pre)||/per month|a month|monthly|\/month|महीने|al mes|per maand/.test(post)){personal??=v}
    else unspec??=v;
  }
  if(fam??unspec!==undefined)f.income=fam??unspec;
  else if(personal!==undefined)notes.income=`You gave a personal or monthly income (₹${personal.toLocaleString('en-IN')}). Schemes use annual family income, so please enter that.`;

  /* gender: only from "I am a …" statements */
  const gw=(words)=>new RegExp(`(?:\\bi am|\\bi'm|मैं|\\bsoy|\\bik ben|my gender is)([^.;!?\\n।]{0,50}?)(?<![\\p{L}\\p{M}])(${words})(?![\\p{L}\\p{M}])`,'gu');
  let gbest=null;
  for(const [val,words] of [['Female','woman|female|girl|lady|mujer|vrouw|महिला|लड़की|औरत'],['Male','man|male|boy|gentleman|hombre|mannelijk|पुरुष|लड़का']])
    for(const x of s.matchAll(gw(words))){if(!new RegExp(_REL.source,'u').test(x[1])){if(!gbest||x.index<gbest.idx)gbest={val,idx:x.index};break}}
  if(gbest)f.gender=gbest.val;

  /* optional name: only when the person states it */
  if((m=o.match(/(?:my name is|my name's|i am called|i'm called|me llamo|mi nombre es|mijn naam is|ik heet|मेरा नाम)\s+((?:\p{L}\.|\p{L}[\p{L}\p{M}'’-]*)(?:\s+(?:\p{L}\.|\p{L}[\p{L}\p{M}'’-]*)){0,3})/iu))){
    const stop=new Set(['and','i','i\'m','y','en','और','मैं','from','is','am','a','an','the','है','hai','but','im']);
    const w=m[1].split(/\s+/); while(w.length&&stop.has(w[w.length-1].toLowerCase()))w.pop();
    if(w.length)w[w.length-1]=w[w.length-1].replace(/[.,;:’']+$/u,'');
    if(w.length&&w[w.length-1])notes.name=w.map(x=>x===x.toLowerCase()?_title(x):x).join(' ');
  }

  const bankNeg=/\b(?:no|don't have|do not have|no tengo|geen|heb geen)\s+(?:a\s+)?(?:savings?\s+)?bank account\b|बैंक खाता नहीं/.test(s);
  const bankPos=/bank account|cuenta bancaria|spaarrekening|bankrekening|बैंक खाता/.test(s);
  if(bankNeg)f.bank=false;else if(bankPos)f.bank=true;
  const taxNeg=/(?:do not|don't|not an|no soy|geen|betaal geen)\s+(?:(?:pay|pagar|betaal)\s+)?(?:an?\s+)?(?:income[- ]?tax|taxpayer)|no pago (?:el )?impuesto sobre la renta|आयकर नहीं|आयकरदाता नहीं/.test(s);
  const taxPos=/pay income tax|income[- ]tax payer|pago impuesto sobre la renta|inkomstenbelastingbetaler|inkomstenbelasting betaal|आयकर देता|आयकरदाता हूँ/.test(s);
  if(taxNeg)f.income_tax=false;else if(taxPos)f.income_tax=true;
  if(/in my (?:family's )?name in the land records|tierra.*(?:registro|registrada)|grond.*geregistreerd|भूमि अभिलेख.*दर्ज|मेरे नाम.*भूमि/.test(s)) f.land_record=true;
  if(/since before 2019|before 1 feb(?:ruary)? 2019|antes de 2019|vóór 2019|2019 से पहले/.test(s)) f.land_2019=true;
  if(/regular degree|carrera regular|reguliere opleiding|नियमित डिग्री|नियमित पाठ्यक्रम/.test(s)) f.regular_course=true;
  if(/top 20 percent|top 20%|20 por ciento superior|beste 20%|शीर्ष 20 प्रतिशत|शीर्ष 20%/.test(s)) f.top20=true;
  if(/no other scholarship|no recibo otra beca|geen andere beurs|कोई अन्य छात्रवृत्ति नहीं/.test(s)) f.other_scholarship=false;
  if(/new manufacturing (?:enterprise|unit)|new enterprise.*manufactur|nueva empresa.*fabricación|nieuw productiebedrijf|नई विनिर्माण इकाई/.test(s)){f.new_enterprise=true;f.manufacturing=true}
  if((m=s.match(/(?:project cost|coste del proyecto|projectkosten|परियोजना लागत)\s*(?:is|of|:|=|है)?\s*(?:₹|rs\.?|rupees?)?\s*([\d][\d,.]*)\s*(lakh|lakhs|lac|lacs|लाख)?/i))){const n=amount(m[1]);if(Number.isFinite(n))f.project_cost=Math.round(n*(m[2]?100000:1));}
  if(/nobody .*excluded government service|no one .*excluded government service|ningún familiar.*servicio público|niemand.*overheidsdienst|किसी को.*अपवर्जित सरकारी सेवा/.test(s)) f.govt_service=false;
  if(/nobody .*listed public office|no one .*listed public office|ningún familiar.*cargo público|niemand.*openbaar ambt|किसी ने.*सार्वजनिक पद/.test(s)) f.public_office=false;
  if(/nobody .*practising registered professional|no one .*practising registered professional|nadie.*profesional colegiado|niemand.*geregistreerd beroepsbeoefenaar|कोई.*पंजीकृत पेशेवर/.test(s)) f.professional=false;
  if(/passed class (?:8|viii)|aprobé? la clase 8|klas 8 afgerond|कक्षा 8 उत्तीर्ण|कक्षा आठ पास/.test(s)) f.education8=true;
  const mine=x=>!_otherPerson(s,x.index,x[0].length)&&!_NOT.test(s.slice(0,x.index));
  for(const rx of [/\b(sc|st|obc|ews)[\s-]*(?:category|caste|community)\b/g,/\b(?:category|caste)\s*(?:is|:)?\s*(sc|st|obc|ews)\b/g,/\bscheduled (caste|tribe)\b/g]){
    const x=[...s.matchAll(rx)].find(mine); if(x){f.social_category={caste:'SC',tribe:'ST'}[x[1]]||x[1].toUpperCase();break}}
  if(/\bbpl\b|below[- ]poverty[- ]line/.test(s))f.bpl=!/(?:\bno|\bnot|don't have|do not have|without)\s+(?:(?:a|an|on|the|in)\s+){0,2}(?:bpl|below)/.test(s);
  if([...s.matchAll(/\b(?:doing|pursuing|studying|in)\s+(?:my\s+)?(?:(?:first|second|third|final|1st|2nd|3rd)[- ]year\s+(?:of\s+)?)?(?:b\.?\s?tech|engineering|polytechnic)\b|\b(?:b\.?\s?tech|engineering)\s+(?:first|second|third|final|1st|2nd|3rd)[- ]year\b/g)].some(mine)){f.occupation='Student';f.study_level='AICTE technical degree or diploma'}
  if(f.income===undefined&&(m=s.match(/\b(?:dad|father|mom|mother|husband|wife|papa)\s+(?:earns|makes)\s+(?:₹|rs\.?\s*)?([\d][\d,.]*)\s*(lakhs?|lac)?/)))
    notes.income=`You mentioned one family member earning ₹${Math.round(amount(m[1])*(m[2]?100000:1)).toLocaleString('en-IN')}. Schemes use yearly family income, so please enter the total.`;
  if(/\bi (?:own|have) (?:\w+ )?(?:farm ?land|agricultural land)\b|\bi own (?:a )?farm\b/.test(s))f.land_relation='Owner';
  return {facts:f,inferred,name:notes.name||'',notes};
}
function parseStory(text){return parseStoryDetailed(text).facts}
/* Smallest set of failed or missing conditions, labelled by whether a person can legitimately act on it. */
function pathway(ev){
  const actionable=ev.scheme.actionable_facts||[];
  return ev.trace.filter(t=>t.result!==T).map(t=>({...t,
    kind: t.result===U?'provide' : actionable.includes(t.fact)?'act' : 'fixed'}));
}
function auditDoc(fields, facts, applicant, today){
  const days=Math.floor((today-new Date(fields.issued))/864e5);
  const norm=x=>String(x||'').toLowerCase().replace(/[^a-z]/g,'');
  return [
    {label:'Issued within the last 12 months',ok:days>=0&&days<=365,detail:Number.isNaN(days)?'Issue date not read':`Issued ${days} days ago`,fix:'Request a fresh certificate.'},
    {label:'Issued by an accepted authority',ok:['Tehsildar','Revenue Officer'].includes(fields.authority),detail:fields.authority,fix:'Obtain it from the revenue office.'},
    {label:'Signature visible',ok:!!fields.signature,detail:fields.signature?'Found':'Not found',fix:'Get the certificate signed.'},
    {label:'Office stamp visible',ok:!!fields.stamp,detail:fields.stamp?'Found':'Not found',fix:'Get the office stamp, then rescan.'},
    String(applicant||'').trim()
      ? {label:'Name matches your profile',ok:norm(fields.name)===norm(applicant),detail:`Document: ${fields.name}. Profile: ${applicant}`,fix:'Correct whichever record is wrong.'}
      : {label:'Name matches your profile',ok:true,na:true,detail:`Document: ${fields.name||'not read'}. Profile: name not given`,fix:'Add your name on the first tab if you want this checked.'},
    known(facts.income)
      ? {label:'Income agrees with your profile',ok:+fields.income===facts.income,detail:`Document: ₹${(+fields.income).toLocaleString('en-IN')}`,fix:'Confirm which figure is correct.'}
      : {label:'Income agrees with your profile',ok:true,na:true,detail:`Document: ₹${(+fields.income).toLocaleString('en-IN')}. Profile: family income not given`,fix:'Add your family income on the first tab to check this.'}
  ];
}
/* Verifier: a claim passes only if the proof trace supports it. */
function verifyClaim(text, ev){
  const s=text.toLowerCase();
  if(/guarantee|definitely (get|receive|be approved)|will be approved|certain to|garantiz|aprobaci[oó]n (?:est[aá] )?garantizada|gegarandeerd|zeker goedgekeurd|garantiert|गारंटी|निश्चित रूप से (?:पात्र|लाभ)|पक्का स्वीकृत/.test(s))
    return {verdict:'blocked',why:'No rule can promise approval. The government authority decides.'};
  const neg=/not eligible|ineligible|do not qualify|don't qualify|cannot apply/.test(s);
  const pos=!neg&&/eligible|qualify|qualifies/.test(s);
  if(!neg&&!pos) return {verdict:'unclear',why:'This claim is outside what the proof trace can check.'};
  const want=neg?'not':'eligible';
  if(ev.outcome===want) return {verdict:'supported',why:`The proof trace agrees: ${ev.met} of ${ev.total} conditions are met.`};
  if(ev.outcome==='unknown') return {verdict:'blocked',why:'The outcome is Unknown because facts are missing.'};
  return {verdict:'blocked',why:`The engine's outcome is ${ev.outcome==='eligible'?'Eligible':'Not eligible'}.`};
}
function decode(remark, remarks){
  const s=remark.toLowerCase();
  const hit=remarks.map(r=>({r,n:r.keys.filter(k=>s.includes(k)).length})).sort((a,b)=>b.n-a.n)[0];
  return hit&&hit.n ? hit.r : null;
}
/* Cases come from data.js (browser) or backend/data/regression.json. */
/* Injected defect: "at most" silently becomes "less than". */
const BUGGY={...OPS, lte:(a,b)=>a<b};
function runSuite(schemes, buggy, cases){
  return (cases||CASES).map(c=>{const got=evaluate(schemes.find(s=>s.id===c.scheme),c.facts,buggy?BUGGY:OPS).outcome;return {...c,got,pass:got===c.expect}});
}
if (typeof module!=='undefined') module.exports={relevant,userAudiences,evaluate,nextQuestion,parseStory,parseStoryDetailed,pathway,auditDoc,verifyClaim,decode,runSuite};
