"""Generate static multilingual pages from the catalog. Python 3, stdlib only."""
import html, json, os, re
from pathlib import Path
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xml
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
def read(p): return json.loads(Path(p).read_text())
cfg=read('data/config.json')
apps=[a for a in read('data/extensions.json') if a.get('published',True)]
releases=read('data/releases.json')
langs=('ca','es','en')
locales={l:read(f'locales/{l}.json') for l in langs}
base=cfg['siteUrl'].rstrip('/')+'/' if cfg['siteUrl'] else ''
if base and (urlparse(base).scheme!='https' or not urlparse(base).netloc or urlparse(base).query or urlparse(base).fragment): raise ValueError('siteUrl must be an HTTPS directory URL')
def esc(v): return html.escape(str(v),quote=True)
def route(l,p): return ('' if l=='ca' else l+'/')+p
def local(p): return isinstance(p,str) and not p.startswith('/') and '..' not in Path(p).parts and Path(p).is_file()
def repo(a): return (cfg['githubOwner']+'/'+cfg['githubRepository']) if available(a) and a.get('version') and cfg['githubOwner'] and cfg['githubRepository'] else None
def available(a): return local(a.get('download'))
def icon(n,r): return f'<span aria-hidden="true" class="icon" style="--icon:url({r}assets/icons/{esc(n)}.svg)"></span>'
def btn(url,label,secondary=False,extra=''): return f'<a class="button{" secondary" if secondary else ""}" href="{esc(url)}" {extra}>{esc(label)}</a>'
def disabled(label): return f'<button class="disabled" disabled>{esc(label)}</button>'
def listing(items,l): return '<ul>'+''.join(f'<li>{esc(v)}</li>' for v in items)+'</ul>'
def releases_html(items,l,t,show_name=False):
 return ''.join(f'<article class="panel"><h3>{esc((next((a["name"] for a in apps if a["id"]==x["extension"]),x["extension"])+" · " if show_name else "")+x.get("version",""))}</h3><time datetime="{esc(x.get("date",""))}">{esc(x.get("date",""))}</time><p>{esc(x["description"][l])}</p></article>' for x in items) or f'<p>{t("historyPending")}</p>'
def render(l,p,kind,a=None):
 d=locales[l]
 def t(k): return esc(d[k])
 path=route(l,p); r='../'*len(Path(path).parts); r=r or './'
 def link(q): return r+route(l,q) if route(l,q) else r
 def appurl(x): return link('extensions/'+x['id']+'/')
 def card(x):
  desc=x['description'][l]
  return f'<a class="tile app-card" data-category="{esc(x["category"])}" data-search="{esc(x["name"]+" "+desc+" "+d[x["category"]])}" href="{appurl(x)}">{icon(x["icon"],r)}<h3>{esc(x["name"])}</h3><p>{esc(desc)}</p><span class="status">{t("available" if available(x) else "pending")}</span></a>'
 def hero(title,subtitle): return f'<section class="hero"><h1>{title}</h1><p>{subtitle}</p></section>'
 title=d.get(kind,'Anggo Labs'); desc=d['catalogIntro']
 if kind=='home' and not apps:
  title='Anggo Labs';desc=d['intro'];body=hero('Anggo Labs',t('intro'))+'<section class="panel"><p>'+t('empty')+'</p></section>'
 elif kind=='home':
  title='Anggo Labs';desc=d['intro'];f=next((x for x in apps if x['id']=='webnotes'),apps[0])
  body=hero('Anggo Labs',t('intro'))+f'<section class="bento section"><article class="tile featured"><div><p class="kicker">{t("featured")}</p><h2>{esc(f["name"])}</h2><p>{esc(f["description"][l])}</p>{btn(appurl(f),d["details"])}</div><div class="visual">{icon(f["icon"],r)}</div></article>'+''.join(card(x) for x in apps if x!=f)+'</section>'+f'<section class="section"><div class="section-head"><h2>{t("catalog")}</h2>{btn(link("catalog/"),d["explore"],True)}</div></section><section class="info"><h2>{t("about")}</h2><p>{t("aboutText")}</p><div>{btn(link("about/"),d["details"],True)}</div></section>'
 elif kind=='catalog':
  body=hero(t(kind),t('catalogIntro'))+f'<div class="filterbar"><input id="search" type="search" aria-label="{t("search")}" placeholder="{t("search")}"><select id="category" aria-label="{t("catalog")}"><option value="">{t("all")}</option>'+''.join(f'<option value="{esc(c)}">{t(c)}</option>' for c in sorted({x['category'] for x in apps}))+'</select></div><div class="bento" id="results">'+''.join(card(x) for x in apps)+f'</div><p id="empty" role="status" hidden>{t("empty")}</p>'
 elif kind=='detail':
  title=a['name'];desc=a['description'][l];rp=repo(a);dl=available(a)
  body=f'<section class="detail-top">{icon(a["icon"],r)}<div><h1>{esc(title)}</h1><p>{esc(desc)}</p><div class="actions">'+(btn(r+a['download'],d['download'],extra='download') if dl else disabled(d['unavailable']))+(btn('https://github.com/'+rp+'/releases/tag/'+a['id']+'-v'+a['version'],d['releaseGithub'],True) if rp else disabled(d['repoPending']))+btn(link('install/'),d['install'],True)+'</div></div></section>'
  body+=f'<dl class="facts"><div><dt>{t("version")}</dt><dd>{esc(a["version"] or d["pending"])}</dd></div><div><dt>{t("compat")}</dt><dd>{t("compatText")}</dd></div><div><dt>{t("githubCount")}</dt><dd id="downloads" data-repo="{esc(rp or "")}" data-prefix="{esc(a["id"]+"-v")}" data-error="{t("countError")}" aria-live="polite">{t("countLoading" if rp else "countError")}</dd><small>{t("countNote")}</small></div></dl>'
  pics=''.join(f'<img src="{r+esc(s["path"])}" alt="{esc(s["alt"][l])}" loading="lazy">' for s in a['screenshots'] if local(s['path']))
  body+=f'<section class="detail-grid"><article class="panel"><h2>{t("features")}</h2>{listing(a["features"][l],l)}</article><article class="panel"><h2>{t("limitations")}</h2>{listing(a["limitations"][l],l)}</article><article class="panel"><h2>{t("screenshots")}</h2>{pics or "<p>"+t("screensPending")+"</p>"}</article><article class="panel"><h2>{t("install")}</h2><p>{t("manual")}</p><div>{btn(link("install/"),d["install"],True)}</div></article></section><section class="section"><div class="section-head"><h2>{t("history")}</h2></div>'+releases_html([x for x in releases if x['extension']==a['id']],l,t)+'</section>'
 elif kind=='install':
  desc=d['installIntro'];body=hero(t(kind),t('installIntro'))+f'<section class="panel"><label for="browser">{t("browser")}</label><select class="browser-select" id="browser"><option value="chrome">Google Chrome</option><option value="brave">Brave</option><option value="edge">Microsoft Edge</option></select><p id="detected" data-label="{t("detected")}" hidden></p><ol class="steps"><li>{t("step1")}</li><li>{t("step2")}<code id="browser-url">chrome://extensions/</code></li><li>{t("step3")}</li><li>{t("step4")}</li></ol><p>{t("manual")}</p><div>{btn(link("catalog/"),d["explore"],True)}</div></section>'
 elif kind=='about':
  desc=d['aboutText'];repos=sorted({repo(x) for x in apps if repo(x)} | ({cfg['githubOwner']+'/'+cfg['githubRepository']} if cfg['githubOwner'] and cfg['githubRepository'] else set()))
  body=hero('Anggo Labs',t('aboutText'))+f'<section class="panel"><h2>{t("repositories")}</h2>'+(''.join(f'<a href="https://github.com/{esc(x)}">{esc(x)}</a>' for x in repos) or '<p>'+t('repoPending')+'</p>')+'</section>'
 else:
  desc=d['newsIntro'];body=hero(t(kind),t('newsIntro'))+'<section class="bento">'+releases_html(sorted([x for x in releases if any(a['id']==x['extension'] for a in apps)],key=lambda x:x.get('date',''),reverse=True),l,t,True)+'</section>'
 full=title if kind=='home' else title+' · Anggo Labs'
 canonical=base+path if base else link(p)
 alternate=''.join(f'<link rel="alternate" hreflang="{k}" href="{esc(base+route(k,p) if base else r+route(k,p) or r)}">' for k in langs)
 nav=''.join(f'<a href="{link(q)}"'+(' aria-current="page"' if kind==k else '')+f'>{t(k)}</a>' for k,q in [('home',''),('catalog','catalog/'),('install','install/'),('about','about/'),('news','news/')])
 options=''.join(f'<option value="{esc(r+route(k,p) or r)}" data-lang="{k}"'+(' selected' if k==l else '')+f'>{name}</option>' for k,name in zip(langs,['Català','Español','English']))
 ogurl=f'<meta property="og:url" content="{esc(base+path)}">' if base else ''
 schema=''
 if a and a.get('version') and available(a) and base:
  obj={'@context':'https://schema.org','@type':'SoftwareApplication','name':a['name'],'description':desc,'softwareVersion':a['version'],'applicationCategory':'BrowserApplication','downloadUrl':base+a['download'] if base else r+a['download']}
  schema='<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False).replace('<','\\u003c')+'</script>'
 doc=f'''<!doctype html>
<html lang="{l}"><head><meta charset="utf-8"><meta name="google-site-verification" content="o4JQyIlGc0B5Dr5yzQ2pZAUhwM040RlE3W4cLjjEdbM"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(full)}</title><meta name="description" content="{esc(desc)}"><meta name="theme-color" content="#ffffff"><meta property="og:title" content="{esc(full)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website">{ogurl}<link rel="canonical" href="{esc(canonical)}">{alternate}<link rel="icon" href="{r}assets/icons/logo.svg" type="image/svg+xml"><link rel="manifest" href="{r}manifest.webmanifest"><link rel="stylesheet" href="{r}assets/css/main.css"><script src="{r}assets/js/theme.js"></script><script type="module" src="{r}assets/js/main.js"></script>{schema}</head>
<body data-root="{r}"><a class="skip" href="#main">{t("skip")}</a><header><nav class="nav"><a class="brand" href="{link('')}">{icon('logo',r)}Anggo Labs</a><div class="navlinks">{nav}</div><div class="settings"><select id="language" aria-label="{t('language')}">{options}</select><select id="theme" aria-label="{t('theme')}"><option value="auto">{t('auto')}</option><option value="light">{t('light')}</option><option value="dark">{t('dark')}</option></select></div></nav></header><main id="main" class="shell">{body}</main><footer><div class="shell footer-inner"><span>Anggo Labs</span><a href="{link('about/')}">{t('about')}</a></div></footer></body></html>'''
 out=Path(path)/'index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(doc)
 return path
pages=[]
for l in langs:
 for p,k in [('','home'),('catalog/','catalog'),('install/','install'),('about/','about'),('news/','news')]: pages.append(render(l,p,k))
 for a in apps: pages.append(render(l,'extensions/'+a['id']+'/','detail',a))
# GitHub Pages serves this file for missing URLs; configured base avoids relative-depth problems.
Path('404.html').write_text(f'''<!doctype html><html lang="ca"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>404 · Anggo Labs</title><style>body{{font:18px system-ui;margin:12vh auto;max-width:620px;padding:24px;color:#151515;background:#fff}}h1{{font-size:clamp(48px,10vw,90px);letter-spacing:-.08em}}a{{color:inherit}}@media(prefers-color-scheme:dark){{body{{background:#000;color:white}}}}</style><h1>404</h1><p id="msg">Pàgina no trobada</p><a id="home" href="{esc(base or './')}">Torna a l’inici</a><script>const L={json.dumps({l:[locales[l]['notFound'],locales[l]['backHome']] for l in langs},ensure_ascii=False)};let b={json.dumps(base)};if(!b){{b=location.hostname.endsWith('.github.io')?'/'+location.pathname.split('/')[1]+'/':'/';if(b==='//')b='/'}}let l='ca';try{{l=localStorage.getItem('anggo-language')||'ca'}}catch{{}}if(!L[l])l='ca';document.documentElement.lang=l;document.querySelector('#msg').textContent=L[l][0];const a=document.querySelector('#home');a.textContent=L[l][1];a.href=b+(l==='ca'?'':l+'/');</script></html>''')
Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+xml(base+p)+'</loc></url>' for p in pages if base)+'</urlset>\n')
Path('robots.txt').write_text('User-agent: *\nAllow: /\n'+('Sitemap: '+base+'sitemap.xml\n' if base else ''))
static=['./'+p+'index.html' for p in pages]+['./','./404.html','./manifest.webmanifest','./assets/css/main.css','./assets/js/main.js','./assets/js/theme.js']+['./'+str(x) for x in Path('assets/icons').glob('*')]+['./'+str(x) for x in Path('assets/images').rglob('*') if x.is_file() and not x.name.startswith('.')]+['./'+str(x) for x in Path('data').glob('*.json')]+['./'+str(x) for x in Path('locales').glob('*.json')]
import hashlib
digest=hashlib.sha256(b''.join(Path(x).read_bytes() for x in static if Path(x).is_file())+Path('sw-template.js').read_bytes()).hexdigest()[:12]
Path('sw.js').write_text(Path('sw-template.js').read_text().replace('__VERSION__',digest).replace('__FILES__',json.dumps(static)))
print(f'Generated {len(pages)} static pages')
