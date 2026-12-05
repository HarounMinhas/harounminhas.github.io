"""Assemble the combined static GitHub Pages site and validate the important routes."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, unquote
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deploy"
ORIGIN = "https://harounminhas.be"
STATIC_APPS = ("MusicDiscovery", "workforce-scheduler", "regex-playground", "zen-writer", "colorhunt")
APPS = STATIC_APPS + ("phase10",)

class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.references = []
        self.canonicals = []
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        if tag in {"a", "link"} and values.get("href"):
            self.references.append((tag, values.get("rel", ""), values["href"]))
        if tag in {"script", "img"} and values.get("src"):
            self.references.append((tag, "", values["src"]))
        if tag == "link" and values.get("rel") == "canonical":
            self.canonicals.append(values.get("href"))
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

def parse(path):
    parser = Markup()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser

def locate(url):
    path = unquote(urlsplit(url).path)
    relative = path.lstrip("/")
    candidate = (OUT / relative).resolve()
    if not candidate.is_relative_to(OUT):
        raise ValueError(f"Unsafe internal URL: {url}")
    if candidate.is_dir():
        candidate = candidate / "index.html"
    if not candidate.is_file():
        raise ValueError(f"Missing deployed URL: {url}")
    return candidate

def route_for(path):
    name = path.relative_to(OUT).as_posix()
    return "/" + (name[:-len("index.html")] if name.endswith("index.html") else name)

def check_page(path, assets_only=False):
    markup = parse(path)
    base = ORIGIN + route_for(path)
    for tag, rel, href in markup.references:
        if assets_only and not (tag == "script" or (tag == "link" and rel in {"stylesheet", "icon", "modulepreload"})):
            continue
        if not href or href == "#":
            continue
        absolute = urljoin(base, href)
        parsed = urlsplit(absolute)
        if parsed.scheme not in {"http", "https"} or parsed.netloc != "harounminhas.be":
            continue
        target = locate(absolute)
        if not assets_only and parsed.fragment and target.suffix == ".html":
            if unquote(parsed.fragment) not in parse(target).ids:
                raise ValueError(f"Missing fragment in {path}: {href}")
    return markup

def assemble():
    if OUT.is_symlink():
        raise ValueError("Deployment directory cannot be a symlink")
    if OUT.exists():
        shutil.rmtree(OUT)
    source = ROOT / "freelance"
    if not (source / "index.html").is_file() or source.is_symlink():
        raise ValueError("Missing freelance snapshot")
    freelance_pages = [p.relative_to(source) for p in source.rglob("*.html")]
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Unexpected symlink in public snapshot")
    shutil.copytree(source, OUT)
    # Reserve these paths exclusively for the existing portfolio and apps.
    for name in ("apps",) + APPS:
        if (OUT / name).exists():
            raise ValueError(f"Freelance snapshot collides with existing route: {name}")
    (OUT / "apps").mkdir()
    shutil.copyfile(ROOT / "portfolio-index.html", OUT / "apps/index.html")
    for name in STATIC_APPS:
        shutil.copytree(ROOT / name, OUT / name)
    shutil.copytree(ROOT / "phase10/dist", OUT / "phase10")
    (OUT / ".nojekyll").touch()
    for name in APPS:
        check_page(OUT / name / "index.html", assets_only=True)
    portfolio = check_page(OUT / "apps/index.html")
    app_urls = {href for tag, rel, href in portfolio.references if tag == "a"}
    if not {f"/{name}/" for name in APPS}.issubset(app_urls):
        raise ValueError("Portfolio project links are incomplete")
    for relative in freelance_pages:
        path = OUT / relative
        markup = check_page(path)
        if path.name != "404.html":
            expected = ORIGIN + route_for(path)
            if markup.canonicals != [expected]:
                raise ValueError(f"Unexpected canonical for {path}")
            if not any(tag == "a" and href == ORIGIN + "/apps/" for tag, rel, href in markup.references):
                raise ValueError(f"Missing projects link: {path}")
    sitemap = ET.parse(OUT / "sitemap.xml")
    for loc in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
        if not loc.text or not loc.text.startswith(ORIGIN + "/"):
            raise ValueError("Wrong sitemap domain")
        locate(loc.text)
    print(f"Validated {len(freelance_pages)} freelance pages, /apps/ and {len(APPS)} existing apps.")

if __name__ == "__main__":
    assemble()
