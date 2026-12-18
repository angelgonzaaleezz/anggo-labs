const assert=require('node:assert/strict'), vm=require('node:vm'),fs=require('node:fs');
const handlers=new Map(),storage=new Map();
function node(value='',dataset={}){return {value,dataset,hidden:false,textContent:'',addEventListener(k,f){handlers.set(this.value+'|'+k,f);this[k]=f}}}
const search=node(),category=node(),empty=node(),theme=node('auto'),meta={},lang=node(),browser=node('chrome'),url=node(),detected=node('',{label:'Detected'}),downloads=node('',{repo:'owner/repo',error:'Unavailable'});
const items=[node('',{category:'productivity',search:'WebNotes notes'}),node('',{category:'browsing',search:'CleanWeb'}),node('',{category:'browsing',search:'LinkPreview'})];
const selectors={'#search':search,'#category':category,'#empty':empty,'#theme':theme,'meta[name=theme-color]':meta,'#language':lang,'#browser':browser,'#browser-url':url,'#detected':detected,'#downloads':downloads};
const doc={querySelector:s=>selectors[s],querySelectorAll:()=>items,documentElement:{lang:'ca',dataset:{}},body:{dataset:{root:'./'}},referrer:''};
const loc={href:'https://test.invalid/project/catalog/',pathname:'/project/catalog/',protocol:'https:'};
const ctx={document:doc,location:loc,URL,Intl,Date,JSON,AbortSignal,localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},matchMedia:()=>({matches:false,addEventListener(){}}),navigator:{userAgent:'Chrome/120',brave:{isBrave:async()=>true}},fetch:async()=>({ok:true,json:async()=>[{assets:[{download_count:7},{download_count:5}]}],headers:{get:()=>null}})};
vm.runInNewContext(fs.readFileSync('assets/js/main.js','utf8'),ctx);
search.value='webnotes';search.input();assert.deepEqual(items.map(i=>i.hidden),[false,true,true]);category.value='browsing';category.change();assert.equal(empty.hidden,false);search.value='';search.input();assert.deepEqual(items.map(i=>i.hidden),[true,false,false]);
theme.value='dark';theme.change();assert.equal(doc.documentElement.dataset.theme,'dark');assert.equal(storage.get('anggo-theme'),'dark');
lang.value='../es/catalog/';lang.selectedOptions=[{dataset:{lang:'es'}}];lang.change();assert.equal(storage.get('anggo-language'),'es');assert.equal(loc.href,'../es/catalog/');
setImmediate(()=>{assert.equal(browser.value,'brave');assert.equal(url.textContent,'brave://extensions/');browser.value='edge';browser.change();assert.equal(url.textContent,'edge://extensions/');assert.equal(downloads.textContent,'12');assert.ok(storage.get('anggo-releases:owner/repo'));console.log('OK: simulated search, filters, empty state, theme, language, Brave detection, manual browser and GitHub count/cache.')});
