from pathlib import Path
from lxml import html
from urllib.parse import urlsplit
import json,hashlib

R=Path(__file__).resolve().parents[1];D=R/'dist'
p=json.loads((R/'source-import/content.json').read_text('utf8'));errors=[];summary=[]
for case in p['projects']:
    page=D/'projects'/(case['slug']+'.html');doc=html.fromstring(page.read_bytes())
    source=html.fromstring((R/'source-import/raw'/(case['sourceSlug']+'.html')).read_bytes())
    source_gallery=list(source.xpath('//main')[0])[2]
    source_media=source_gallery.xpath('.//img|.//video|.//iframe')
    rendered=doc.xpath('//*[@class="import-gallery-stream"]/figure')
    if len(source_media)!=len(case['gallery']) or len(rendered)!=len(case['gallery']):errors.append(case['slug']+': gallery count mismatch')
    info=doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," source-story ")]')[0]
    for b in case['description']:
        if b['text'] not in ' '.join(info.text_content().split()):errors.append(case['slug']+': missing text '+b['text'][:30])
    images=doc.xpath('//img[@data-full-src]/@data-full-src')
    expected=['../'+m['local'] for m in case['hero']+case['gallery'] if m['type']=='image']
    if images!=expected:errors.append(case['slug']+': image order mismatch')
    for value in doc.xpath('//@src|//@href|//@data-full-src'):
        if urlsplit(value).scheme or value.startswith('#'):continue
        name=value.split('#')[0].split('?')[0]
        if name and not (page.parent/name).exists():errors.append(case['slug']+': missing '+value)
    if doc.xpath('//video//source[starts-with(@src,"http")]'):errors.append(case['slug']+': remote video')
    summary.append({'slug':case['slug'],'gallery':len(rendered),'textBlocks':len(case['description'])})
home=html.fromstring((D/'preview-agenzo.html').read_bytes())
if home.xpath('//*[@data-toggle-motion or @data-orbit-play]'):errors.append('Pause buttons remain in preview')
for a in p['assets']:
    f=D/a['local']
    if not f.exists() or not f.stat().st_size:errors.append('Missing asset '+a['local'])
result={'sourceProjects':len(p['projects']),'renderedProjects':len(summary),'sourceMediaFiles':len(p['assets']),'originalsBytes':sum((D/a['local']).stat().st_size for a in p['assets']),'archiveImages':sum(x['type']=='image' for x in p['archives']),'archiveVideos':sum(x['type']=='video' for x in p['archives']),'cases':summary,'errors':errors}
(R/'source-import/verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
print(json.dumps(result,ensure_ascii=True))
raise SystemExit(bool(errors))

