# Anggo Labs

Catàleg estàtic en català, castellà i anglès. Distribució per ZIP i GitHub Releases.

## Publicació ràpida (només administradors de GitHub)

1. [Puja el ZIP original](https://github.com/angelgonzaaleezz/anggo-labs/upload/master/downloads) a la carpeta downloads/. El manifest.json ha de ser a l'arrel del ZIP; el nom i la versió es llegeixen automàticament. Per a una actualització, incrementa la versió del manifest i usa preferiblement un nom de ZIP nou.
2. Obre [Publish Anggo Labs](https://github.com/angelgonzaaleezz/anggo-labs/actions/workflows/publish.yml), prem Run workflow i selecciona master.
3. Tria publish, escriu l'ID únic, el nom exacte del ZIP, categoria i descripcions en els tres idiomes. Per editar un projecte existent, utilitza el mateix ID i deixa buits els camps que vulguis conservar.
4. Prem Run workflow. Es valida el ZIP, es desa el catàleg, es genera l'historial, es crea una Release si no existeix i es desplega la web.
5. Per retirar una fitxa, selecciona unpublish i l'ID. La fitxa desapareix del catàleg i del sitemap; els ZIP i les Releases històriques es conserven. Rebuild regenera i publica la web sense modificar dades.

Opcional: puja un SVG a assets/icons/ amb el nom de l'ID abans de publicar. Si no n'hi ha, s'utilitza el logotip. Les funcionalitats, limitacions i captures específiques es poden completar a data/extensions.json. El formulari suporta extensions Chromium; les aplicacions d'escriptori necessiten adaptar la fitxa.

## Desenvolupament

Python 3, sense dependències: python3 build.py i python3 -m http.server 8000. El Service Worker necessita HTTPS o localhost. La font de GitHub Pages és GitHub Actions.

## Indexació

Propietat de prefix d'URL: https://angelgonzaaleezz.github.io/anggo-labs/. Sitemap: https://angelgonzaaleezz.github.io/anggo-labs/sitemap.xml. El generador conserva l'etiqueta de verificació de Google i crea els canònics, hreflang i sitemap automàticament. Envia el sitemap a Google Search Console; la indexació efectiva depèn de Google.

## Descàrregues

El comptador de cada extensió suma exclusivament els actius de Releases amb el prefix del seu ID. No inclou els ZIP descarregats directament del web. El comptador té memòria cau d'una hora i mostra errors sense inventar dades.
