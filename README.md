# Anggo Labs

Catàleg estàtic de programari independent, en català, castellà i anglès. No necessita backend ni dependències de producció.

## Desenvolupament

Amb Python 3, des de l'arrel del projecte:

```sh
python3 build.py
python3 -m http.server 8000
```

Obre http://localhost:8000. El Service Worker necessita HTTPS o localhost. Les pàgines HTML generades es poden publicar directament.

## Publicació a GitHub Pages

1. Crea o utilitza un repositori autoritzat i puja-hi el contingut de l'arrel del projecte.
2. A `data/config.json`, indica la URL HTTPS definitiva de Pages, incloent-hi el subdirectori si n'hi ha. Opcionalment, configura el propietari i el repositori reals de la plataforma.
3. Executa `python3 build.py` i puja els fitxers generats.
4. A Settings → Pages, selecciona Deploy from a branch, branca principal i carpeta / (root).
5. Comprova l'URL de Pages. No cal cap secret.

Sense `siteUrl`, els canònics i hreflang utilitzen rutes relatives; el sitemap no enumera URLs fins que s’hagi configurat el domini definitiu. GitHub Pages pot no servir robots.txt a l'arrel del domini quan la web és un projecte sota un subdirectori; el sitemap es pot enviar directament.

## Afegir o publicar una extensió

- Afegeix una entrada a `data/extensions.json` seguint les existents, amb ID únic, categoria, tipus, icona i textos en ca/es/en. Les categories noves necessiten la seva clau traduïda a les tres localitzacions. 
- Col·loca el ZIP original a `downloads/` i configura la ruta relativa `download`, la versió verificada, i `repository` amb el format propietari/repositori si existeix. No s'activa cap descàrrega si el fitxer no existeix.
- Afegeix icones pròpies a `assets/icons/` i captures reals a `assets/images/`, amb `screenshots` com una llista d'objectes que continguin `path` i `alt` traduït.
- Per a cada actualització, afegeix un registre a `data/releases.json` amb `extension`, `version`, `date` (AAAA-MM-DD) i `description` (ca/es/en).
- Executa el generador i publica els fitxers. El catàleg, les fitxes, novetats, sitemap i memòria cau es regeneren. El camp `type` permet classificar futurs programes; adapta les instruccions de la fitxa quan s'introdueixin aplicacions d'escriptori.

## Indexació

Un cop publicada la URL real, afegeix la propietat (prefix d'URL) a Google Search Console i verifica-la amb un fitxer HTML de verificació a l'arrel del projecte o el mètode que Google indiqui. Envia la URL completa de `sitemap.xml` i utilitza la inspecció d'URL per comprovar les pàgines. La presència del sitemap no garanteix indexació.

## Recursos pendents

- ZIP originals de WebNotes, CleanWeb i LinkPreview. No s'han recreat.
- Versions, repositoris, historial, captures i compatibilitat verificada.
- URL definitiva de GitHub Pages.
- El comptador només sumarà els actius de GitHub Releases (memòria cau d'una hora); no mesura descàrregues des del web. Sense repositori verificat, mostra dada no disponible.
- Els fitxers descarregables no formen part de la memòria cau offline.
