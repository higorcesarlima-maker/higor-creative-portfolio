from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,collections
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist'
class Audit(HTMLParser):
    def __init__(self):super().__init__();self.tags=[]
    def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
pages={}
for p in DIST.rglob('*.html'):
    a=Audit();a.feed(p.read_text('utf-8'));pages[p.resolve()]=a.tags
errors=[];images=0
for p,tags in pages.items():
    ids=[a['id'] for t,a in tags if 'id' in a]
    for id,count in collections.Counter(ids).items():
        if count>1:errors.append(f'{p.name}: duplicate ID {id}')
    for tag in ('main','h1','header','footer'):
        if sum(t==tag for t,a in tags)!=1:errors.append(f'{p.name}: expected one {tag}')
    if sum(t=='script' and a.get('src','').endswith('/site.js') for t,a in tags)!=1:errors.append(f'{p.name}: shared JS missing/duplicated')
    for t,a in tags:
        if t=='script' and not a.get('src'):errors.append(f'{p.name}: inline script')
        if t=='img' and a.get('src') and not a.get('src','').startswith('https:'):
            images+=1
            if not a.get('width') or not a.get('height'):errors.append(f'{p.name}: image without dimensions')
        for attr in ('src','href','poster'):
            u=a.get(attr,'');parsed=urlsplit(u)
            if not u or parsed.scheme or u.startswith('//'):continue
            target=(p.parent/unquote(parsed.path)).resolve() if parsed.path else p
            if not target.exists():errors.append(f'{p.name}: missing {u}');continue
            if attr=='href' and parsed.fragment and target in pages:
                target_ids={a.get('id') for t,a in pages[target]}
                if parsed.fragment not in target_ids:errors.append(f'{p.name}: missing anchor {u}')
        if a.get('srcset'):
            for candidate in a['srcset'].split(','):
                if not (p.parent/candidate.strip().split(' ')[0]).exists():errors.append(f'{p.name}: missing srcset')
home=(DIST/'index.html').read_text('utf-8');work=(DIST/'work.html').read_text('utf-8')
if not home.index('id="selected"')<home.index('id="about"')<home.index('id="approach"')<home.index('id="expertise"')<home.index('id="contact"'):errors.append('Home order')
if work.count('data-work-project=')!=23:errors.append('Archive project count')
if home.count('class="stack-item"')!=3:errors.append('Featured project count')
report={'pages':len(pages),'local_images_with_reserved_dimensions':images,'errors':errors}
print(json.dumps(report,ensure_ascii=False,indent=2))
if errors:raise SystemExit(1)
