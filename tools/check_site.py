from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import collections,json,re

PUBLIC=Path(__file__).resolve().parents[1]/'public'
class Page(HTMLParser):
    def __init__(self):super().__init__();self.refs=[];self.ids=set();self.errors=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id'in a:self.ids.add(a['id'])
        keys=('href',) if tag in ('a','link') else ('src',) if tag in ('img','script','iframe','source','video','audio') else ()
        for key in keys:
            if a.get(key):self.refs.append((tag,key,a[key]))
        if 'katex-error'in (a.get('class') or ''):self.errors.append(a.get('title','KaTeX error'))

pages={}
for p in PUBLIC.rglob('*.html'):
    parser=Page();parser.feed(p.read_text(encoding='utf-8'));pages[p]=parser
issues=[];links=0;images=0
for p,page in pages.items():
    for error in page.errors:issues.append((str(p.relative_to(PUBLIC)),error))
    for tag,key,url in page.refs:
        u=urlsplit(url)
        if u.scheme or u.netloc or url.startswith('//'):continue
        name=unquote(u.path)
        if name=='/biology-notes':name='/'
        elif name.startswith('/biology-notes/'):name=name[len('/biology-notes/'):]
        target=((PUBLIC if name.startswith('/') else p.parent)/name.lstrip('/')).resolve() if name else p
        if target.is_dir():target=target/'index.html'
        if not target.exists() and Path(str(target)+'.html').exists():target=Path(str(target)+'.html')
        links+=key=='href';images+=tag=='img'
        if not target.exists():issues.append((str(p.relative_to(PUBLIC)),url))
        elif u.fragment and target in pages and tag=='a':
            anchor=unquote(u.fragment)
            if anchor not in pages[target].ids:issues.append((str(p.relative_to(PUBLIC)),'anchor '+url))
if any('```dataview'in p.read_text(encoding='utf-8') for p in PUBLIC.rglob('*.html')):issues.append(('export','unresolved Dataview'))
index=json.loads((PUBLIC/'static/contentIndex.json').read_text(encoding='utf-8'))
report=dict(html_pages=len(pages),indexed_pages=len(index),local_references=links,image_references=images,issues=issues)
print(json.dumps(report,ensure_ascii=True))
(PUBLIC.parent/'.quartz-cache/site-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
if issues:raise SystemExit(1)
