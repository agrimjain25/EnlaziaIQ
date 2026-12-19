const test=require('node:test'), assert=require('node:assert');
const D=require('../frontend/js/data.js'), E=require('../frontend/js/engine.js');
test('approved cases pass in the browser engine',()=>assert.ok(E.runSuite(D.SCHEMES,false,D.CASES).every(c=>c.pass)));
test('gate catches the injected defect',()=>assert.ok(E.runSuite(D.SCHEMES,true,D.CASES).some(c=>!c.pass)));
test('example people reach their scheme',()=>{
  const want={farmer:'pmkisan',student:'csss',senior:'vayvandana',founder:'pmegp'};
  for(const [p,id] of Object.entries(want)){
    const f=E.parseStory(D.PERSONAS[p].story);
    if(p==='farmer'){assert.strictEqual(E.evaluate(D.SCHEMES.find(s=>s.id==='apy'),f).outcome,'eligible');assert.strictEqual(E.evaluate(D.SCHEMES.find(s=>s.id===id),f).outcome,'eligible')}
    else assert.strictEqual(E.evaluate(D.SCHEMES.find(s=>s.id===id),f).outcome,'eligible');
  }
});
test('state packs are filtered and conditional rules stay unknown',()=>{
  const lek=D.SCHEMES.find(s=>s.id==='lek_ladki'), pme=D.SCHEMES.find(s=>s.id==='pmegp');
  assert.strictEqual(E.evaluate(lek,{state:'Karnataka'}).outcome,'not_applicable');
  assert.strictEqual(E.evaluate(pme,{age:31,new_enterprise:true,manufacturing:true,project_cost:4000000}).outcome,'unknown');
});

test('offline story extraction covers all four supported languages',()=>{
  const stories=[
    ['I am a 38 year old Indian citizen farmer in Maharashtra. Family income is 2.5 lakh. I have a bank account.',250000],
    ['मैं 38 वर्ष का भारतीय नागरिक किसान हूँ। मेरी वार्षिक आय 2.5 लाख रुपये है। मेरे पास बैंक खाता है।',250000],
    ['Ik ben 38 jaar oud, Indiaas staatsburger en boer. Gezinsinkomen: 250000 roepies. Ik heb een bankrekening.',250000],
    ['Tengo 38 años, soy ciudadano indio y agricultor. Ingreso familiar: 250000 rupias. Tengo una cuenta bancaria.',250000]
  ];
  for(const [story,income] of stories){const f=E.parseStory(story);assert.strictEqual(f.age,38);assert.strictEqual(f.indian_citizen,true);assert.strictEqual(f.occupation,'Farmer');assert.strictEqual(f.income,income,story);assert.strictEqual(f.bank,true)}
});
test('offline parser handles Indian comma grouping and project costs',()=>{
  const f=E.parseStory('Project cost is ₹40,00,000. Annual family income is ₹4,50,000.');
  assert.strictEqual(f.project_cost,4000000);assert.strictEqual(f.income,450000);
});
test('APY requires all four encoded checks including citizenship',()=>{
  const apy=D.SCHEMES.find(s=>s.id==='apy');
  assert.strictEqual(E.evaluate(apy,{age:30,bank:true,income_tax:false}).outcome,'unknown');
  assert.strictEqual(E.evaluate(apy,{age:30,bank:true,income_tax:false,indian_citizen:true}).outcome,'eligible');
});

test('each audience sees exactly its own six schemes, and old people also see senior schemes',()=>{
  const shown=f=>D.SCHEMES.filter(s=>E.relevant(s,f));
  for(const [occ,aud] of [['Farmer','farmer'],['Student','student'],['Entrepreneur','founder'],['Retired','senior']]){
    const s=shown({occupation:occ,age:30});assert.strictEqual(s.length,6);assert.ok(s.every(x=>x.audience.includes(aud)));
  }
  assert.strictEqual(shown({}).length,D.SCHEMES.length);
  assert.ok(shown({occupation:'Farmer',age:70}).some(s=>s.id==='ignoaps'));
});
test('any_of rule is three-valued and blank category is never assumed',()=>{
  const scss=D.SCHEMES.find(s=>s.id==='scss'), su=D.SCHEMES.find(s=>s.id==='standup');
  assert.strictEqual(E.evaluate(scss,{indian_citizen:true,age:57,retired_superannuation:true}).outcome,'eligible');
  assert.strictEqual(E.evaluate(scss,{indian_citizen:true,age:57}).outcome,'unknown');
  const f={age:30,new_enterprise:true,loan_amount:2000000,loan_defaulter:false};
  assert.strictEqual(E.evaluate(su,f).outcome,'unknown');
  assert.strictEqual(E.evaluate(su,{...f,gender:'Male',social_category:'General'}).outcome,'not');
});

/* Reading the person's own words: citizenship, relatives, income, gender, name */
test('Test 1: every stated fact is read, citizenship is inferred and labelled, no name is invented',()=>{
  const r=E.parseStoryDetailed("I am 52 years old. I am a farmer in Maharashtra, although my son is a student. My land is in my name in the land records since before 2019. Our family income is Rs. 2,40,000. I do not pay income tax. Nobody in my family is in excluded government service. Nobody in my family has listed public office. Nobody in my family is a practising registered professional.");
  assert.deepStrictEqual(r.facts,{age:52,state:'Maharashtra',indian_citizen:true,occupation:'Farmer',income:240000,income_tax:false,land_record:true,land_2019:true,govt_service:false,public_office:false,professional:false});
  assert.deepStrictEqual(r.inferred.indian_citizen,{label:'Maharashtra',kind:'inferred'});
  assert.strictEqual(r.name,'');
});
test('a student from Dehradun is an Indian student in Uttarakhand',()=>{
  const r=E.parseStoryDetailed('I am a 20 year old student from Dehradun. My father is a farmer.');
  assert.strictEqual(r.facts.state,'Uttarakhand');assert.strictEqual(r.facts.indian_citizen,true);assert.strictEqual(r.facts.occupation,'Student');
  assert.strictEqual(r.inferred.indian_citizen.label,'Dehradun');
});
test('a stated foreign citizenship beats living in India',()=>{
  for(const t of ['I am a Nepali citizen living in Delhi. I am a student.','I hold a US passport and live in Pune.','I am a citizen of Bangladesh living in Kolkata.']){
    const r=E.parseStoryDetailed(t);assert.strictEqual(r.facts.indian_citizen,false,t);assert.strictEqual(r.inferred.indian_citizen.kind,'stated');
  }
  assert.strictEqual(E.parseStory('My wife is a Nepali citizen. I am a farmer in Goa.').indian_citizen,true);
  assert.strictEqual(E.parseStory('I am an Indian citizen and an American citizen in Pune.').indian_citizen,true);
});
test('citizenship stays unknown when it is genuinely unclear',()=>{
  for(const t of ['I am an OCI holder studying in Dehradun.','I am a student in Kathmandu.','I am an international student in Pune.','I am a student.'])
    assert.strictEqual(E.parseStory(t).indian_citizen,undefined,t);
});
test('occupation and gender come from the person, not relatives',()=>{
  assert.strictEqual(E.parseStory('I am a student in Pune, my father is a farmer.').occupation,'Student');
  assert.strictEqual(E.parseStory('My son is a student and I am a farmer in Karnataka.').occupation,'Farmer');
  assert.strictEqual(E.parseStory('I run a startup in Bengaluru.').occupation,'Entrepreneur');
  assert.strictEqual(E.parseStory('I am a pensioner in Kerala.').occupation,'Retired');
  assert.strictEqual(E.parseStory('I am a 72 year old retired woman in Tamil Nadu.').gender,'Female');
  assert.strictEqual(E.parseStory('I am a woman and a pensioner, my husband is a man.').gender,'Female');
});
test('family income wins; a personal or monthly figure is never used as family income',()=>{
  assert.strictEqual(E.parseStory('My own income is 1 lakh but family income is 5 lakh.').income,500000);
  const p=E.parseStoryDetailed('My own income is 1 lakh. I am a farmer.');assert.strictEqual(p.facts.income,undefined);assert.match(p.notes.income,/family income/);
  assert.strictEqual(E.parseStory('My income is 20000 per month.').income,undefined);
});
test('the name is only read when it is stated',()=>{
  assert.strictEqual(E.parseStoryDetailed('My name is Suresh Kumar and I am a farmer.').name,'Suresh Kumar');
  assert.strictEqual(E.parseStoryDetailed('I am a farmer in Bihar.').name,'');
});
test('every Indian state or well-known city is recognised; two places need a residence word',()=>{
  assert.strictEqual(E.parseStory('I live in Lucknow.').state,'Uttar Pradesh');
  assert.strictEqual(E.parseStory('I was born in Bihar but I live in Delhi.').state,'Delhi');
  assert.strictEqual(E.parseStory('I am from Bihar and Delhi.').state,undefined);
});
test('document name and income checks say "not checked" when the profile lacks them',()=>{
  const f={name:'Sample Applicant',income:250000,issued:new Date().toISOString().slice(0,10),authority:'Tehsildar',signature:true,stamp:true};
  const none=E.auditDoc(f,{},'',new Date());
  assert.ok(none.filter(c=>c.na).length===2&&none.every(c=>c.ok));
  const bad=E.auditDoc(f,{income:250000},'Someone Else',new Date());
  assert.ok(bad.find(c=>c.label.startsWith('Name')).ok===false);
});
