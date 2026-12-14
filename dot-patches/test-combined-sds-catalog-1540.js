const fs=require('fs'),vm=require('vm'),assert=require('assert');
const root=process.argv[2]||'test';
class N {constructor(tag){this.tag=tag;this.children=[];this.dataset={};this.events={};this.value='';this.classList={add(){},remove(){},toggle(){}};this.style={};} append(...a){this.children.push(...a);} prepend(...a){this.children.unshift(...a);} replaceChildren(...a){this.children=a;} setAttribute(){} addEventListener(t,f){this.events[t]=f;} querySelectorAll(){return this.children.filter(n=>n.tag==='details');}}
const m=JSON.parse(fs.readFileSync('combined.json','utf8'));
const h=fs.readFileSync(root+'/index.html','utf8'),asset=h.match(/\/assets\/home-search-[0-9a-f]+\.js/)[0];
const ns={},node=k=>ns[k]??=new N(k);const doc={querySelector:node,getElementById:node,createElement:t=>new N(t),createTextNode:t=>new N('text')};const window={addEventListener(){}};
const c=vm.createContext({document:doc,window,Promise,URL,URLSearchParams,setTimeout,clearTimeout,console,fetch:()=>new Promise(()=>{})});
vm.runInContext(fs.readFileSync(root+asset,'utf8')+'\ncatalogLoadState.pending=0;window.doSearch=x=>{query.value=x;render();}',c);
function flat(n){return [n,...n.children.filter(x=>x instanceof N).flatMap(flat)];}
const prefix={wurth:'한국뷔르트',octoral:'옥토랄',debeer:'드비어',cromax:'크로맥스',spies:'스피스헤커',rauh:'라우화학',dowenterprise:'다우기업',universaloils:'유니버셜오일'};
for(const x of m) {
 const q=x.brand==='rauh'?(x.code?'21030':'에어로졸'):x.code.replaceAll(' ','');
 window.doSearch(prefix[x.brand]+' '+q);
 for(const d of node('#results').querySelectorAll('details')){if(!d.open){d.open=true;d.events.toggle?.();}}
 const href=flat(node('#results')).map(a=>a.href);
 assert(href.includes(x.url),x.name+' exact official URL');assert(href.includes('/'+x.path),x.name+' matching detail');
}
console.log(m.length,'search result links matched and canonical detail paths found');
window.doSearch('록타이트 401');
for(const d of node('#results').querySelectorAll('details'))if(!d.open){d.open=true;d.events.toggle?.();}
const nodes=flat(node('#results'));
assert(nodes.some(x=>typeof x.href==='string'&&x.href.includes('gcSeqno=406442')));
console.log('Preserved prior 401 verified link.');
