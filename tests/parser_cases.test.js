const test=require('node:test'),assert=require('node:assert');
const {parseStory}=require('../frontend/js/engine.js');
for(const [text,want,absent] of require('./parser_cases.json'))test(text,()=>{
  const got=parseStory(text);
  for(const [k,v] of Object.entries(want))assert.strictEqual(got[k],v,k);
  for(const k of absent)assert.ok(!(k in got),k);
});
