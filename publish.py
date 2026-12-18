"""Publish or unlist an extension through the authenticated GitHub Actions form."""
import datetime, json, os, re, zipfile
from pathlib import Path

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def write(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def main():
    op=os.environ.get("OP","rebuild")
    if op=="rebuild":
        return
    apps=read("data/extensions.json")
    releases=read("data/releases.json")
    ident=os.environ.get("APP_ID","").strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}",ident):
        raise ValueError("ID: minúscules, números i guions")
    existing=next((x for x in apps if x["id"]==ident),None)
    if op=="unpublish":
        if not existing:
            raise ValueError("Projecte no trobat")
        existing["published"]=False
        write("data/extensions.json",apps)
        return
    if op!="publish":
        raise ValueError("Operació desconeguda")
    filename=os.environ.get("ZIP_NAME","").strip()
    if not filename and existing:
        filename=Path(existing.get("download") or "").name
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.zip",filename):
        raise ValueError("Indica el nom exacte del ZIP de downloads/")
    path=Path("downloads")/filename
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP corrupte")
        manifest=json.loads(archive.read("manifest.json"))
    name, version=manifest["name"],manifest["version"]
    if not isinstance(name,str) or not name.strip() or name.startswith("__MSG_"):
        raise ValueError("El manifest necessita un nom explícit")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,3}",version):
        raise ValueError("Versió no vàlida")
    category=os.environ.get("CATEGORY","").strip()
    if category=="keep" or not category:
        category=existing["category"] if existing else "productivity"
    if category not in ("productivity","browsing"):
        raise ValueError("Categoria no vàlida")
    desc={}
    for lang in ("ca","es","en"):
        value=os.environ.get("DESC_"+lang.upper(),"").strip()
        desc[lang]=value or (existing["description"][lang] if existing else "")
    if not all(desc.values()):
        raise ValueError("Un projecte nou necessita les tres descripcions")
    record=existing if existing else {"id":ident,"type":"extension","repository":None,"screenshots":[],"features":{l:[] for l in desc},"limitations":{l:[] for l in desc}}
    icon=ident if Path(f"assets/icons/{ident}.svg").is_file() else record.get("icon","logo")
    record.update(name=name,version=version,category=category,download=str(path),description=desc,icon=icon,published=True)
    if not existing:
        apps.append(record)
    if not any(x["extension"]==ident and x["version"]==version for x in releases):
        releases.append({"extension":ident,"version":version,"date":datetime.date.today().isoformat(),"description":{"ca":"Publicació de la versió "+version,"es":"Publicación de la versión "+version,"en":"Release "+version}})
    write("data/extensions.json",apps)
    write("data/releases.json",releases)

if __name__=="__main__":
    main()
