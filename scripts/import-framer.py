from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin, urlsplit
from concurrent.futures import ThreadPoolExecutor, as_completed
import json, re, hashlib, time
import sys, mimetypes, copy
from html import escape
from lxml import html, etree

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'source-import/raw';RAW.mkdir(parents=True,exist_ok=True)
BASE='https://xn--higorcsar-g4a.framer.ai'
def fetch(url):
    err=None
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=90) as r:
                return r.read(),r.headers.get('Content-Type','')
        except Exception as e:
            err=e
            if attempt<2:time.sleep(attempt+1)
    raise err

def pages():
    urls=re.findall(r'<loc>(.*?)</loc>',(RAW/'sitemap.xml').read_text('utf8'))
    urls=[u for u in urls if '/works/' in u]
    def one(u):
        p=RAW/(u.rsplit('/',1)[-1]+'.html')
        if not p.exists():p.write_bytes(fetch(u)[0])
        return {'url':u,'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size}
    results=[]
    with ThreadPoolExecutor(max_workers=4) as ex:
        for f in as_completed([ex.submit(one,u) for u in urls]):results.append(f.result())
    (ROOT/'source-import/pages.json').write_text(json.dumps(results,indent=2),'utf8')
    print(json.dumps({'pages':len(results),'bytes':sum(r['bytes'] for r in results)}),flush=True)

MAPPING={'rebrandingcentrooeste':'rebranding-centro-oeste','kebabrebranding':'kebab-gourmet','keyvisual':'key-visuals','girassol':'caramuru-girassol','olivagro':'olivagro','6thgrain':'6th-grain','fragmastudio':'fragma-studio','floraefrutoff':'flora-fruto','brandgerman':'brand-german','mystic':'mystic-summer'}
def text(e):return ' '.join(e.text_content().split())
def canonical(url):
    if not url:return ''
    url=urljoin(BASE,url)
    return url.split('?')[0] if 'framerusercontent.com/' in url else url
def blocks(parent):
    result=[]
    for e in parent.xpath('.//p|.//h1|.//h2|.//h3|.//h4|.//h5|.//h6|.//li'):
        if e.xpath('ancestor::p|ancestor::li'):continue
        value=text(e)
        if not value:continue
        # Preserve paragraph boundaries, emphasis and authored links, stripping presentation spans.
        c=copy.deepcopy(e)
        for child in c.xpath('.//span'):
            child.drop_tag()
        for child in c.iter():
            href=child.get('href') if child.tag=='a' else None
            child.attrib.clear()
            if href and urlsplit(urljoin(BASE,href)).scheme in ['https','http','mailto']:
                child.set('href',urljoin(BASE,href));child.set('rel','noopener');child.set('target','_blank')
        markup=html.tostring(c,encoding='unicode',with_tail=False)
        if not result or result[-1]['text']!=value:result.append({'tag':e.tag,'text':value,'html':markup})
    return result
def extract():
    records=[];assets={}
    def asset(url):
        u=canonical(url)
        if not u:return None
        if not u.startswith('https://framerusercontent.com/'):return None
        ext=Path(urlsplit(u).path).suffix.lower() or '.bin'
        local='assets/framer/'+hashlib.sha256(u.encode()).hexdigest()[:20]+ext
        assets.setdefault(u,{'url':u,'local':local})
        return local
    def media(sec):
        items=[]
        for e in sec.iter():
            if e.tag=='img':
                url=canonical(e.get('src'));local=asset(url)
                if local:items.append({'type':'image','url':url,'local':local,'alt':e.get('alt','')})
            elif e.tag=='video':
                src=e.get('src') or next(iter(e.xpath('./source/@src')),None);url=canonical(src);local=asset(url)
                if local:items.append({'type':'video','url':url,'local':local,'poster':asset(e.get('poster'))})
            elif e.tag=='iframe':
                src=e.get('src')
                if src:items.append({'type':'embed','url':urljoin(BASE,src),'title':e.get('title','Project film')})
            else:
                for u in re.findall(r'url\([\"\']?(https://framerusercontent.com/[^\)\"\']+)',(e.get('style') or '')):
                    local=asset(u)
                    if local:items.append({'type':'image','url':canonical(u),'local':local,'alt':''})
        # Preserve authored repetition and source order. The asset registry alone deduplicates bytes.
        return items
    for srcslug,slug in MAPPING.items():
        r=html.fromstring((RAW/(srcslug+'.html')).read_text('utf8'));main=r.xpath('//main')[0];sections=list(main)
        hero,details,gallery=sections[:3]
        headings=hero.xpath('.//h1');title=text(headings[0])
        hblocks=[b for b in blocks(hero) if b['text']!=title]
        metadata=[]
        for name in ['Services','Client','Location','Year','Credits']:
            match=details.xpath('.//*[@data-framer-name="'+name+'"]')
            if match:
                values=blocks(match[0]);values=[b for b in values if b['text'].lower()!=name.lower()]
                metadata.append({'label':name,'blocks':values})
        description=details.xpath('.//*[@data-framer-name="Project Description"]')
        if not description:description=details.xpath('.//*[@data-framer-name="Description"]')
        info=blocks(description[0]) if description else []
        records.append({'slug':slug,'sourceSlug':srcslug,'sourceUrl':BASE+'/works/'+srcslug,'title':title,'intro':hblocks,'metadata':metadata,'description':info,'hero':media(hero),'gallery':media(gallery),'galleryText':[b for b in blocks(gallery) if b['text']!='Load More'],'externalLinks':[{'label':text(a),'url':a.get('href')} for a in details.xpath('.//a')]})
    archive=html.fromstring((RAW/'archives.html').read_text('utf8')).xpath('//main')[0]
    archive_items=media(archive)
    payload={'source':BASE,'importedAt':'2026-11-04','projects':records,'archives':archive_items,'assets':list(assets.values())}
    (ROOT/'source-import/content.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),'utf8')
    print(json.dumps({'projects':len(records),'assets':len(assets),'images':sum(x['type']=='image' for p in records for x in p['hero']+p['gallery']),'videos':sum(x['type']=='video' for p in records for x in p['hero']+p['gallery']),'archive':len(archive_items)}),flush=True)
    return payload
def download():
    p=json.loads((ROOT/'source-import/content.json').read_text('utf8'));results=[]
    def one(a):
        dest=ROOT/'dist'/a['local'];dest.parent.mkdir(exist_ok=True,parents=True)
        try:
            if not dest.exists():
                data,mime=fetch(a['url']);tmp=dest.with_suffix(dest.suffix+'.part');tmp.write_bytes(data);tmp.replace(dest)
            size=dest.stat().st_size
            if not size:raise ValueError('empty file')
            result={**a,'bytes':size,'status':'ok'}
            if dest.suffix.lower() in ['.png','.jpg','.jpeg','.webp','.gif','.avif']:
                from PIL import Image
                with Image.open(dest) as im:result.update(width=im.width,height=im.height)
            return result
        except Exception as e:return {**a,'status':'failed','error':str(e)}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for f in as_completed([ex.submit(one,a) for a in p['assets']]):
            results.append(f.result())
            if len(results)%20==0:print(json.dumps({'downloaded':len(results),'total':len(p['assets']),'failed':sum(r['status']=='failed' for r in results)}),flush=True)
    (ROOT/'source-import/assets.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf8')
    print(json.dumps({'complete':len(results),'failed':sum(r['status']=='failed' for r in results),'MB':round(sum(r.get('bytes',0) for r in results)/1000000,1)}),flush=True)

def render():
    payload=json.loads((ROOT/'source-import/content.json').read_text('utf8'))
    statuses=json.loads((ROOT/'source-import/assets.json').read_text('utf8'))
    asset_data={x['local']:x for x in statuses}
    failures=[x for x in statuses if x['status']!='ok']
    if failures:raise RuntimeError(f'{len(failures)} media downloads incomplete; resolve before replacing cases')
    backup=ROOT/'source-import/before-import';backup.mkdir(exist_ok=True)
    def header(prefix='../'):
        return f'''<a class="skip-link" href="#main-content">Skip to content</a><header class="site-header"><a class="site-logo" href="{prefix}preview-agenzo.html" aria-label="Higor César — home"><img src="{prefix}assets/higor-logo.png" alt="Higor César" width="2047" height="288"></a><nav class="site-nav" aria-label="Main navigation"><a href="{prefix}work.html">Work</a><a href="{prefix}archives.html">Archive</a><a href="{prefix}preview-agenzo.html#about">About</a><a href="{prefix}preview-agenzo.html#contact">Contact ↗</a></nav><button class="site-menu-button" type="button" aria-controls="site-menu" aria-expanded="false">Menu ☰</button></header><dialog id="site-menu" class="site-dialog" aria-label="Navigation"><div class="dialog-bar"><span>HIGOR CÉSAR</span><button data-close-menu type="button">Close ×</button></div><nav><a href="{prefix}preview-agenzo.html">Home</a><a href="{prefix}work.html">Work</a><a href="{prefix}archives.html">Archive</a><a href="{prefix}preview-agenzo.html#contact">Contact ↗</a></nav></dialog>'''
    def head(title,prefix='../'):
        return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0b0b0b"><title>{escape(title)} — Higor César</title><link rel="icon" href="{prefix}assets/higor-symbol.png"><link rel="stylesheet" href="{prefix}assets/site.css"><link rel="stylesheet" href="{prefix}assets/imported-cases.css"><script src="{prefix}assets/site.js" defer></script><script src="{prefix}assets/imported-cases.js" defer></script></head><body class="imported-case">'''
    def media_html(item,title,index,prefix='../',hero=False):
        if item['type']=='embed':
            return f'<figure class="source-media embed-media"><iframe src="{escape(item["url"],quote=True)}" title="{escape(item.get("title",title),quote=True)}" loading="lazy" allowfullscreen></iframe></figure>'
        data=asset_data[item['local']];src=prefix+item['local'];size=f'width="{data.get("width",1600)}" height="{data.get("height",900)}"'
        if item['type']=='video':
            poster=item.get('poster')
            attr=f' poster="{prefix+poster}"' if poster else ''
            return f'<figure class="source-media video-media" data-media-type="video"><video controls playsinline preload="metadata" data-project-video{attr} aria-label="{escape(title,quote=True)} — film {index}"><source src="{src}" type="video/mp4"></video><figcaption>Motion / {index:02d}</figcaption></figure>'
        # Originals stay local; display derivatives do not alter their composition or gallery order.
        display=item.get('display',item['local']);src=prefix+display
        return f'<figure class="source-media" data-media-type="image"><img src="{src}" data-full-src="{prefix+item["local"]}" alt="{escape(item.get("alt") or title+" — visual "+str(index),quote=True)}" {size} loading="{"eager" if hero else "lazy"}" decoding="async" tabindex="0"><figcaption>{index:02d} / {escape(title)}</figcaption></figure>'
    report=[]
    for i,p in enumerate(payload['projects']):
        dest=ROOT/'dist/projects'/f'{p["slug"]}.html'
        if dest.exists() and not (backup/dest.name).exists():(backup/dest.name).write_bytes(dest.read_bytes())
        title=p['title'];meta=''.join('<div><dt>'+escape(m['label'])+'</dt><dd>'+''.join(b['html'] for b in m['blocks'])+'</dd></div>' for m in p['metadata'])
        intro=''.join(b['html'] for b in p['intro']);story=''.join(b['html'] for b in p['description']);hero=''.join(media_html(m,title,j+1,hero=True) for j,m in enumerate(p['hero']))
        # Use every authored gallery item, in source order, without template Next Projects media.
        gallery=''.join(media_html(m,title,j+1) for j,m in enumerate(p['gallery']))
        image_count=sum(m['type']=='image' for m in p['gallery']);video_count=sum(m['type']!='image' for m in p['hero']+p['gallery'])
        nxt=payload['projects'][(i+1)%len(payload['projects'])]
        doc=head(title)+header()+f'''<nav class="case-rail" aria-label="Project sections"><a href="../work.html">← All work</a><div><a href="#overview">Overview</a><a href="#story">Story &amp; credits</a><a href="#gallery">Gallery <span>{len(p['gallery']):02d}</span></a></div><span class="case-position">{i+1:02d} / {len(payload['projects']):02d}</span></nav><main id="main-content"><section class="import-hero site-container" id="overview"><span class="case-eyebrow">Selected project / {i+1:02d}</span><h1>{escape(title)}</h1><div class="import-intro">{intro}</div><div class="case-quick"><a href="#gallery">Explore the gallery <span>↓</span></a><span>{image_count} gallery images · {video_count} {'film' if video_count==1 else 'films'}</span></div></section><section class="import-cover">{hero}</section><section class="import-story site-container" id="story"><dl class="source-meta">{meta}<div><dt>Published source</dt><dd><a href="{p['sourceUrl']}" target="_blank" rel="noopener">View original project ↗</a></dd></div></dl><div class="source-story"><span class="case-eyebrow">The idea behind the work</span>{story}</div></section><section class="import-gallery" id="gallery" aria-label="{escape(title,quote=True)} gallery"><div class="gallery-heading site-container"><h2>The visual story<span>.</span></h2><p>{len(p['gallery']):02d} pieces / in sequence</p></div><div class="gallery-filters site-container" role="group" aria-label="Filter gallery"><button type="button" data-case-filter="all" aria-pressed="true">All work</button><button type="button" data-case-filter="image" aria-pressed="false">Images</button><button type="button" data-case-filter="video" aria-pressed="false">Films</button><span class="gallery-status" aria-live="polite">{len(p['gallery'])} pieces</span></div><div class="import-gallery-stream">{gallery}</div></section><section class="case-next site-container"><span class="case-eyebrow">Continue exploring</span><a href="{nxt['slug']}.html"><h2>{escape(nxt['title'])}</h2><b>↗</b></a><div><a href="../work.html">All projects</a><a href="../preview-agenzo.html#contact">Let’s create together ↗</a></div></section></main><footer class="case-bottom site-container"><span>Higor César / Creative Direction &amp; Art Direction</span><a href="#overview">Back to top ↑</a></footer><dialog class="image-dialog" aria-label="Project image"><button type="button" data-close-image aria-label="Close image">Close ×</button><img alt=""></dialog></body></html>'''
        evolution = ROOT / 'content/evolution'
        if p['slug'] == 'kebab-gourmet' and (evolution / 'kebab-cover.html').exists():
            doc = doc.replace('assets/imported-cases.css"', 'assets/imported-cases.css?v=kebab"').replace('<section class="import-cover">' + hero, '<section class="import-cover">' + (evolution / 'kebab-cover.html').read_text('utf-8'), 1)
        if p['slug'] == 'flora-fruto' and (evolution / 'flora-social.html').exists():
            doc = doc.replace('</head>', '<link rel="stylesheet" href="../assets/track/cases.css"></head>', 1)
            doc = doc.replace('</div><span class="case-position">', '<a href="#social">Redes sociais</a></div><span class="case-position">', 1)
            doc = doc.replace('<section class="case-next site-container">', (evolution / 'flora-social.html').read_text('utf-8') + '<section class="case-next site-container">', 1)
        restored = ROOT / 'content/projects' / dest.name
        if restored.exists():
            checked = restored.read_text('utf-8')
            if 'data-portfolio-quality=' in checked:
                doc = checked
        dest.write_text(doc,'utf8')
        report.append({'slug':p['slug'],'title':title,'source':p['sourceUrl'],'galleryImages':image_count,'films':video_count,'galleryItems':len(p['gallery']),'descriptionBlocks':len(p['description'])})
    archive_cards=''.join(media_html(m,'Archive',i+1,prefix='') for i,m in enumerate(payload['archives']))
    (ROOT/'dist/archives.html').write_text(head('The archive','')+header('')+'<main id="main-content"><section class="import-hero site-container"><span class="case-eyebrow">Studies / experiments / visual culture</span><h1>The archive.</h1><p>A wider view of the creative practice.</p></section><section class="import-gallery-stream">'+archive_cards+'</section><section class="case-next site-container"><a href="work.html"><h2>Explore all projects ↗</h2></a></section></main><dialog class="image-dialog" aria-label="Project image"><button data-close-image type="button">Close ×</button><img alt=""></dialog></body></html>','utf8')
    (ROOT/'source-import/report.json').write_text(json.dumps({'projects':report,'mediaFiles':len(statuses),'mediaBytes':sum(x['bytes'] for x in statuses),'archiveImages':sum(x['type']=='image' for x in payload['archives']),'archiveVideos':sum(x['type']=='video' for x in payload['archives']),'failures':failures},ensure_ascii=False,indent=2),'utf8')
    print(json.dumps({'rendered':len(report),'archiveImages':sum(x['type']=='image' for x in payload['archives']),'archiveVideos':sum(x['type']=='video' for x in payload['archives']),'failures':len(failures)}),flush=True)

def optimize():
    from PIL import Image
    payload=json.loads((ROOT/'source-import/content.json').read_text('utf8'));count=0
    replacements={};out=ROOT/'dist/assets/framer/display';out.mkdir(exist_ok=True)
    for item in payload['assets']:
        source=ROOT/'dist'/item['local']
        if source.suffix.lower() not in ['.jpg','.jpeg','.png','.webp','.avif']:continue
        with Image.open(source) as im:
            if im.width<=1800 and im.height<=16000 and source.stat().st_size<700000:continue
            target=out/(source.stem+'.webp')
            if not target.exists():
                im.thumbnail((1800,16000));im.save(target,'WEBP',quality=88,method=4)
            replacements[item['local']]='assets/framer/display/'+target.name
            count+=1
    for p in payload['projects']:
        for m in p['hero']+p['gallery']:
            if m.get('local') in replacements:m['display']=replacements[m['local']]
    for m in payload['archives']:
        if m.get('local') in replacements:m['display']=replacements[m['local']]
    (ROOT/'source-import/content.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),'utf8')
    print(json.dumps({'displayCopies':count,'originalsPreserved':True}),flush=True)

if __name__=='__main__':
    if '--extract' in sys.argv:extract()
    elif '--download' in sys.argv:download()
    elif '--render' in sys.argv:render()
    elif '--optimize' in sys.argv:optimize()
    else:pages()



