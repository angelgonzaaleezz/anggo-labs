const $=s=>document.querySelector(s);
const read=k=>{try{return localStorage.getItem(k)}catch{return null}};
const save=(k,v)=>{try{localStorage.setItem(k,v)}catch{}};
const theme=$('#theme'),mq=matchMedia('(prefers-color-scheme: dark)');
function apply(){const m=theme.value;const dark=m==='dark'||(m==='auto'&&mq.matches);document.documentElement.dataset.theme=dark?'dark':'light';$('meta[name=theme-color]').content=dark?'#000000':'#ffffff'}
if(theme){const m=read('anggo-theme');theme.value=['auto','light','dark'].includes(m)?m:'auto';theme.addEventListener('change',()=>{save('anggo-theme',theme.value);apply()});mq.addEventListener('change',apply);apply()}
const lang=$('#language');
if(lang){const preferred=read('anggo-language');const root=new URL(document.body.dataset.root,location.href);const isRoot=location.pathname===root.pathname||location.pathname===root.pathname+'index.html';if(isRoot&&['es','en'].includes(preferred)&&(!document.referrer||!document.referrer.startsWith(root.href))){location.replace(new URL(preferred+'/',root).href)}lang.addEventListener('change',()=>{save('anggo-language',lang.selectedOptions[0].dataset.lang);location.href=lang.value})}
const search=$('#search'),category=$('#category');
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function filter(){let count=0;document.querySelectorAll('.app-card').forEach(el=>{const show=(!category.value||el.dataset.category===category.value)&&norm(el.dataset.search).includes(norm(search.value.trim()));el.hidden=!show;count+=Number(show)});$('#empty').hidden=count>0}
if(search){search.addEventListener('input',filter);category.addEventListener('change',filter)}
const browser=$('#browser');
if(browser){const ua=navigator.userAgent;const names={chrome:'Google Chrome',brave:'Brave',edge:'Microsoft Edge'};const update=()=>{$('#browser-url').textContent=browser.value+'://extensions/'};browser.addEventListener('change',()=>{browser.dataset.manual='true';update();$('#detected').hidden=true});const detect=async()=>{let b=/Edg\//.test(ua)?'edge':/Chrome\//.test(ua)?'chrome':null;try{if(await navigator.brave?.isBrave?.())b='brave'}catch{};if(b&&!browser.dataset.manual){browser.value=b;update();const el=$('#detected');el.textContent=el.dataset.label+': '+names[b];el.hidden=false}};detect()}
const downloads=$('#downloads');
async function githubCount(el){const repo=el.dataset.repo;if(!repo)return;const key='anggo-releases:'+repo;let cached;try{cached=JSON.parse(read(key))}catch{};const display=n=>{el.textContent=new Intl.NumberFormat(document.documentElement.lang).format(n)};if(cached&&Date.now()-cached.time<3600000){display(cached.count);return}try{let count=0,page=1;while(true){const response=await fetch('https://api.github.com/repos/'+repo+'/releases?per_page=100&page='+page,{headers:{Accept:'application/vnd.github+json'},signal:AbortSignal.timeout(10000)});if(!response.ok)throw Error('HTTP '+response.status);const rows=await response.json();if(!Array.isArray(rows))throw Error('Invalid response');for(const release of rows)for(const asset of release.assets||[])count+=Number(asset.download_count)||0;if(!response.headers.get('Link')?.includes('rel="next"')&&rows.length<100)break;page++}save(key,JSON.stringify({count,time:Date.now()}));display(count)}catch{el.textContent=el.dataset.error}}
if(downloads)githubCount(downloads);
if('serviceWorker'in navigator&&location.protocol!=='file:')navigator.serviceWorker.register(document.body.dataset.root+'sw.js').catch(()=>{});
