/* Uses the server when it is there; the page still works on its own without it. */
const API={on:false,ai:false};
async function call(path,payload,method){
  const opts=payload instanceof FormData?{method:method||'POST',body:payload}:payload?{method:method||'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}:method?{method}:{};
  const res=await fetch('/api/'+path,opts), data=await res.json();
  if(!res.ok) throw new Error(data.error||'Request failed');
  return data;
}
if(location.protocol.startsWith('http')) call('health').then(h=>{
  API.on=!!h.ok;API.ai=!!h.ai;if(API.on&&typeof render==='function')render(false);
}).catch(()=>{});
