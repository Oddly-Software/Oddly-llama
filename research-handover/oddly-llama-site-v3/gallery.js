// Showcase gallery: one section per prompt, one card per model run. Data comes from gallery-data.js.
(function(){
const g=window.ODDLY_GALLERY||{runs:[],prompts:[]};const root=document.getElementById('gallery');const sel=document.getElementById('gallery-model');
const el=(tag,txt,parent,cls)=>{let a=document.createElement(tag);if(txt)a.textContent=txt;if(cls)a.className=cls;if(parent)parent.append(a);return a};
const models=[...new Set(g.runs.map(r=>r.model_name))];models.forEach(m=>{let o=el('option',m,sel);o.value=m});
function stats(r){let bits=[];if(r.wall_s!=null)bits.push((r.wall_s/60).toFixed(1)+' min');if(r.tokens!=null)bits.push(r.tokens.toLocaleString('en-AU')+' tokens');if(r.gen_tps)bits.push(r.gen_tps.toFixed(1)+' tokens/s');return bits.join(' / ')}
function verdict(r){if(r.error)return 'Request failed';if(!r.page)return 'No page in the answer';if(r.finish==='length')return 'Cut off at the length limit';if(r.console_errors)return r.console_errors+' console error'+(r.console_errors>1?'s':'');return 'Page loaded without console errors'}
function settingText(st){if(!st)return '';let bits=[],k=st.chat_template_kwargs||{};if(k.reasoning_effort!=null)bits.push('thinking effort '+k.reasoning_effort);for(const n of ['temperature','top_p','top_k'])if(st[n]!=null)bits.push(n.replace('_',' ')+' '+st[n]);return bits.length?', '+bits.join(', '):''}
function render(){root.replaceChildren();let runs=g.runs.filter(r=>!sel.value||r.model_name===sel.value);
if(!runs.length){el('p','No showcase runs yet.',root,'status');return}
for(const p of g.prompts){if(!runs.some(run=>run.results[p.id]))continue;let sec=el('section','',root,'section');el('h2',p.title,sec);let c=el('p','',sec,'status');c.append(p.credit);if(p.source){c.append(' / ');let a=el('a','original prompt',c);a.href=p.source;a.rel='noopener'}
let grid=el('div','',sec,'tiles');for(const run of runs){const r=run.results[p.id];if(!r)continue;let card=el('article','',grid,'tile');el('div',run.model_name,card,'eyebrow');
if(r.images.length){let img=el('img','',card);img.src=r.images[r.images.length-1];img.alt=p.title+' by '+run.model_name+', screenshot';img.loading='lazy';img.style.width='100%';img.style.borderRadius='var(--oddly-radius-sm)'}
el('strong',verdict(r),card);el('p',stats(r),card);el('p','Run '+run.run+', '+run.date+settingText(run.settings),card,'status');
if(r.page){let a=el('a','Open the page',card);a.href=r.page;a.target='_blank';a.rel='noopener'}}}}
sel.onchange=render;render();
})();
