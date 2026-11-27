from pathlib import Path
from html.parser import HTMLParser
from html import escape,unescape
import json,re,copy
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]; DIST=ROOT/'dist'; ORIGIN='https://higor-cesar-creative-portfolio.higorcesarlima.chatgpt.site'
VOID=set('area base br col embed hr img input link meta param source track wbr'.split())
class Node:
    def __init__(self,tag='',attrs=(),children=None):self.tag=tag;self.a=dict(attrs);self.c=children or []
    def has(self,cls):return cls in (self.a.get('class') or '').split()
    def all(self,pred):return [n for c in self.c if isinstance(c,Node) for n in ([c] if pred(c) else [])+c.all(pred)]
    def one(self,pred):return next(iter(self.all(pred)),None)
    def remove(self,target):
        if target in self.c:self.c.remove(target);return True
        return any(c.remove(target) for c in self.c if isinstance(c,Node))
    def text(self):return unescape(''.join(c.text() if isinstance(c,Node) else c for c in self.c))
    def render(self):
        inner=''.join(c.render() if isinstance(c,Node) else c for c in self.c)
        if not self.tag:return inner
        attrs=''.join(' '+k+('="'+escape(str(v),quote=True)+'"' if v is not None else '') for k,v in self.a.items())
        return '<'+self.tag+attrs+'>'+('' if self.tag in VOID else inner+'</'+self.tag+'>')
class Parser(HTMLParser):
    def __init__(self,s):super().__init__(convert_charrefs=False);self.root=Node();self.stack=[self.root];self.feed(s)
    def handle_starttag(self,t,a):
        n=Node(t,a);self.stack[-1].c.append(n)
        if t not in VOID:self.stack.append(n)
    def handle_endtag(self,t):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i].tag==t:self.stack=self.stack[:i];break
    def handle_data(self,d):self.stack[-1].c.append(d)
    def handle_entityref(self,n):self.handle_data('&'+n+';')
    def handle_charref(self,n):self.handle_data('&#'+n+';')
def fragment(s):return Parser(s).root.c
def node(s):return next(n for n in fragment(s) if isinstance(n,Node))
def byid(root,id):return root.one(lambda n:n.a.get('id')==id)
def cls(root,name):return root.one(lambda n:n.has(name))
def addclass(n,c):n.a['class']=((n.a.get('class') or '')+' '+c).strip()

raw=(ROOT/'content/home.html').read_text('utf-8')
main_data=json.loads(re.search(r'const projects=(\[.*?\]);projects.push',raw,re.S)[1])
extra=json.loads('['+re.search(r'projects.push\((.*?)\);const featured',raw,re.S)[1]+']')
projects=[]
for i,p in enumerate(main_data+extra):
    slug=Path(p[4]).stem
    projects.append(dict(slug=slug,title=p[0],description=p[1],expertise=p[2],year=p[3],category=p[6],category_key={'Branding':'branding','Campaigns':'campaigns','AI & Digital':'digital'}[p[6]],featured=slug in ['rebranding-centro-oeste', 'brand-german', 'fragma-studio', 'caramuru-girassol', '6th-grain', 'flora-fruto'],case_study=i<len(main_data)))
track_catalog = ROOT / 'data/track-projects.json'
if track_catalog.exists():
    updated = {p['slug']: p for p in json.loads(track_catalog.read_text('utf-8'))}
    projects = [updated.pop(p['slug'], p) for p in projects
                if p['slug'] not in {'opening-campaign', 'farming-show-2023'}]
    projects.extend(updated.values())
(ROOT/'data/projects.json').write_text(json.dumps(projects,ensure_ascii=False,indent=2),'utf-8')

def header(prefix='',active=''):
    home=prefix+'preview-agenzo.html'; work=prefix+'work.html'
    def link(href,label,key):return f'<a href="{href}"'+(' aria-current="page"' if active==key else '')+f'>{label}</a>'
    links=link(work,'Work','work')+link(home+'#about','About','about')+link(home+'#contact','Contact ↗','contact')
    return fragment(f'''<header class="site-header"><a class="site-logo" href="{home}" aria-label="Higor César — home"><img src="{prefix}assets/higor-logo.png" alt="Higor César" width="138" height="40"></a><nav class="site-nav" aria-label="Main navigation">{links}</nav><button class="site-menu-button" type="button" aria-controls="site-menu" aria-expanded="false">Menu <span aria-hidden="true">☰</span></button></header><dialog id="site-menu" class="site-dialog" aria-label="Navigation"><div class="dialog-bar"><span>HIGOR CÉSAR®</span><button type="button" data-close-menu aria-label="Close navigation">Close ×</button></div><nav aria-label="Mobile navigation"><a href="{home}">Home</a><a href="{work}">Work</a><a href="{home}#about">About</a><a href="{home}#contact">Contact ↗</a></nav><p>Creative direction · Design · Visual systems</p></dialog>''')
def footer(prefix='',large=False):
    home=prefix+'index.html'
    return node(f'''<footer class="site-footer"{' id="contact"' if large else ''}>{'<div class="contact-heading"><span class="small muted">05 / Contact</span><h2>Let’s make<br>something matter.</h2><p>Have a brand, a challenge or an idea in mind?</p><a class="button button-primary" href="mailto:higorcesarlima@gmail.com?subject=Creative%20collaboration">Discuss a project <span aria-hidden="true">↗</span></a></div>' if large else ''}<div class="footer-line"><a href="mailto:higorcesarlima@gmail.com">higorcesarlima@gmail.com ↗</a><button class="copy-email" type="button" data-copy-email>Copy email</button><span class="copy-status" role="status" aria-live="polite"></span><a href="{prefix}work.html" data-return-work>All Work ↗</a><a href="{home}#home">Back to top ↑</a></div><div class="footer-bottom"><span>HIGOR CÉSAR® ©2026</span><span>Creative Direction &amp; Design</span></div></footer>''')

def clean(root,page_kind):
    head=root.one(lambda n:n.tag=='head');body=root.one(lambda n:n.tag=='body')
    styles=root.all(lambda n:n.tag=='style')
    if styles:
        css='\n'.join(n.text() for n in styles)
        (DIST/'assets'/('home.css' if page_kind=='home' else 'centro-oeste.css')).write_text(css,'utf-8')
        for n in styles:root.remove(n)
        head.c.append(node(f'<link rel="stylesheet" href="{("" if page_kind=="home" else "../")}assets/{"home" if page_kind=="home" else "centro-oeste"}.css">'))
    for n in root.all(lambda n:n.tag=='script' or n.has('site-menu') or n.has('menu-overlay') or n.has('lightbox') or n.has('page-progress') or n.tag=='header' or n.has('skip-link')):root.remove(n)
    for n in root.all(lambda n:n.tag=='link' and ('portfolio.css' in n.a.get('href',''))):root.remove(n)
    for n in root.all(lambda n: any(n.has(c) for c in ('reveal','scroll-enter','enter-section','case-rise'))):
        n.a['class']=' '.join(c for c in n.a.get('class','').split() if c not in ('reveal','scroll-enter','enter-section','case-rise'))
    prefix='' if page_kind in ('home','work') else '../'
    head.c.extend(fragment(f'<link rel="stylesheet" href="{prefix}assets/site.css"><script src="{prefix}assets/site.js?v=track-v1" defer></script>'))
    body.c[0:0]=[node('<a class="skip-link" href="#main-content">Skip to content</a>'),*header(prefix,'work' if page_kind!='home' else '')]
    body.a['class']='page-'+page_kind
    return head,body

home=Parser(raw).root;head,body=clean(home,'home');main=byid(home,'main-content')
about=byid(home,'about');selected=byid(home,'selected');philosophy=cls(home,'manifesto');cap=byid(home,'expertise');method=byid(home,'approach');hero=byid(home,'home')
about.one(lambda n:n.has('intro-top')).one(lambda n:n.tag=='span').c=['02']
cls(selected,'section-meta').c=['01 / A curated selection<br>Three perspectives. One creative practice.']
cls(philosophy,'section-kicker').one(lambda n:n.tag=='span').c=['03']
cls(cap,'section-meta').c=['04 / Creative capabilities']
cls(method,'section-kicker').one(lambda n:n.tag=='span').c=['03']
featured=byid(selected,'featured-stack');featured.c=[]
for i,p in enumerate(projects[:3]):
    featured.c.extend(fragment(f'''<article class="stack-item" style="--z:{i+1}"><a class="stack-card" href="projects/{p['slug']}.html"><div class="stack-top"><span>SELECTED WORK / 0{i+1}</span><span>{escape(p['expertise'])}</span></div><div class="stack-bottom"><div><span class="small">{escape(p['expertise'])}</span><h3>{escape(p['title'])}</h3><p>{escape(p['description'])}</p></div><div class="stack-next"><span>{p['year']}</span><span class="circle" aria-hidden="true">↗</span></div></div></a></article>'''))
selected.c.extend(fragment('<div class="work-more"><p>More identities, campaigns and digital explorations.</p><a class="button" href="work.html">Explore all work <span aria-hidden="true">↗</span></a></div>'))
# Method contains the philosophy as a short editorial preface, keeping the home focused.
method_intro=cls(philosophy,'manifesto-grid').one(lambda n:n.tag=='h2').render()
method.c.insert(0,node('<div class="method-intro wrap">'+method_intro+'</div>'))
main.c=[hero,selected,about,method,cap,footer(large=True)]
hero.c.append(node('<button class="motion-toggle" type="button" aria-pressed="false" data-toggle-motion>Pause motion Ⅱ</button>'))

def row(p,i):
    label='Case study' if p['case_study'] else 'Archive entry'
    tags=' '.join(p.get('tags', []))
    thumbnail = f"assets/work-thumbnails/{p['slug']}.webp"
    if p["slug"] == "kebab-gourmet": thumbnail = "assets/evolution/kebab-shirt-full.svg"
    image = f'<img src="{thumbnail}" alt="" loading="lazy" decoding="async">' if (DIST/thumbnail).is_file() else ''
    return f'''<a class="work-row" href="projects/{p['slug']}.html" data-work-project="{p['slug']}" data-category="{p['category_key']}" data-work-tags="{tags}"><span class="work-number">{i+1:02}</span><span class="work-identity"><span class="work-thumb" aria-hidden="true">{image}</span><span class="work-name">{escape(p['title'])}<span class="work-kind">{label}</span></span></span><span class="work-category">{escape(p['expertise'])}</span><span aria-hidden="true">↗</span></a>'''
work=copy.deepcopy(home);wh=work.one(lambda n:n.tag=='head');wb=work.one(lambda n:n.tag=='body')
wh.one(lambda n:n.tag=='title').c=['All Work — Higor César']
wh.c.append(node('<link rel="stylesheet" href="assets/work-thumbnails.css?v=kebab">'))
for n in wh.all(lambda n:n.tag=='meta' and n.a.get('property') in ('og:title','og:description','og:url')):
    n.a['content']={'og:title':'All Work — Higor César','og:description':'Selected identities, campaigns and digital explorations by Higor César.','og:url':ORIGIN+'/work.html'}[n.a['property']]
wh.one(lambda n:n.tag=='link' and n.a.get('rel')=='canonical').a['href']=ORIGIN+'/work.html'
wh.one(lambda n:n.tag=='meta' and n.a.get('name')=='description').a['content']='Selected identities, campaigns and digital explorations by Higor César.'
wb.a['class']='page-work';wb.c=[node('<a class="skip-link" href="#main-content">Skip to content</a>'),*header(active='work')]
buttons=''.join(f'<button type="button" data-work-filter="{k}" aria-pressed="{str(k=="all").lower()}">{v}</button>' for k,v in [('all','All'),('branding','Branding'),('campaigns','Campaigns'),('digital','AI & Digital'),('uiux','UI/UX'),('social','Social Media'),('print','Print design')])
case_count=sum(p['case_study'] for p in projects)
wb.c.append(node(f'''<main id="main-content"><section class="work-intro site-container"><a class="text-link" href="preview-agenzo.html#selected">← Selected work</a><p class="small muted">The wider perspective</p><h1>All work<span>.</span></h1><p class="work-lead">Brand identities, campaigns and digital explorations.<br>A collection of ideas shaped into distinctive visual worlds.</p><div class="archive-explainer"><span>{case_count} case studies</span><span>{len(projects)-case_count} archive entries</span><p>Case studies include visual presentations. Archive entries offer a brief introduction and a link to the published source.</p></div></section><section class="site-container work-index" aria-label="Project index"><div class="work-toolbar"><div class="work-filters" role="group" aria-label="Filter projects">{buttons}</div><p id="work-count" role="status" aria-live="polite">{len(projects)} projects</p></div><div id="work-list">{''.join(row(p,i) for i,p in enumerate(projects))}</div><noscript><p>All projects are shown. Open any title to explore it.</p></noscript></section></main>'''))
wb.c.append(footer())

def optimize(root,page):
    for img in root.all(lambda n:n.tag=='img'):
        src=img.a.get('src','')
        if src.startswith(('http','data:')):continue
        f=(page.parent/src.split('?')[0]).resolve()
        if not f.exists():continue
        try:
            with Image.open(f) as im:
                w,h=im.size;img.a.update(width=str(w),height=str(h),decoding='async')
                if w>1280 and 'imported' in str(f) and h/w<8:
                    out=DIST/'assets'/'responsive';out.mkdir(exist_ok=True)
                    versions=[]
                    for size in (640,1280):
                        target=out/(f.stem+f'-{size}.webp')
                        if not target.exists():
                            resized=im.copy();resized.thumbnail((size,round(h*size/w)));resized.save(target,'WEBP',quality=86,method=4)
                        versions.append(('../' if page.parent.name=='projects' else '')+'assets/responsive/'+target.name+f' {size}w')
                    img.a['data-full-src']=src;img.a['srcset']=', '.join(versions)
                    img.a['sizes']='(max-width: 760px) 100vw, (max-width: 1600px) 90vw, 1510px'
        except Exception:pass
    for video in root.all(lambda n:n.tag=='video'):
        if not cls(root,'hero-film') or video not in cls(root,'hero-film').all(lambda n:n.tag=='video'):
            video.a.pop('autoplay',None);video.a['controls']=None;video.a['preload']='none';video.a['data-project-video']=''

def write(root,page):
    optimize(root,page);page.write_text('<!doctype html>\n'+root.render(),'utf-8')
write(home,DIST/'index.html');write(work,DIST/'work.html')

for p in projects:
    source=ROOT/'content/projects'/f"{p['slug']}.html"
    source_html=source.read_text('utf-8')
    if p['slug'] in ('gojob', 'carpal-e-voce') or 'class="imported-case track-case"' in source_html or 'data-portfolio-quality=' in source_html:
        # These cases already use the portfolio layout and their own chapters.
        (DIST/'projects'/source.name).write_text(source_html,'utf-8')
        continue
    root=Parser(source_html).root
    is_centro=p['slug']=='rebranding-centro-oeste';head,body=clean(root,'centro' if is_centro else 'case');main=byid(root,'main-content')
    title=cls(root,'top') if is_centro else cls(root,'case-hero');title.a['id']='overview'
    details=cls(root,'details');details.a['id']='direction'
    gallery=cls(root,'project-media') if is_centro else byid(root,'gallery')
    if gallery:gallery.a['id']='visual-story'
    # Keep editorial information before the visual sequence.
    cover=cls(root,'cover')
    if cover:
        main.remove(cover);main.c.insert(main.c.index(details)+1,cover)
    for n in root.all(lambda n:n.has('case-nav') or n.has('closing') or n.tag=='footer'):root.remove(n)
    for a in root.all(lambda n:n.tag=='a' and n.a.get('href','').endswith('index.html#all')):a.a['href']='../work.html';a.a['data-return-work']=''
    # Partial archive pages remain factual and clearly identified.
    if not p['case_study']:
        for n in root.all(lambda n:n.tag=='p' and 'complete visual sequence' in n.text()):n.c=['A selected entry from the wider portfolio. Visit the published portfolio on Behance for more work and project context.']
    else:
        for n in root.all(lambda n:n.has('info-label') or n.has('meta-label')):
            if n.text().strip()=='Credits':n.c=['Role & credits']
    navlinks='<a href="#overview">Overview</a><a href="#direction">Direction</a>'
    if gallery:navlinks+='<a href="#visual-story">Visual story</a>'
    videos=root.all(lambda n:n.tag=='video')
    if videos:
        videos[0].a['id']='motion';navlinks+='<a href="#motion">Motion</a>'
    subnav=node('<nav class="case-chapters" aria-label="Project sections"><a class="back-to-work" href="../work.html" data-return-work>← All Work</a><div>'+navlinks+'</div></nav>')
    body.c.insert(body.c.index(main),subnav)
    if is_centro:
        # Retain categories and artwork order, use the shared material filter controller.
        for b in root.all(lambda n:n.tag=='button' and 'data-filter' in n.a):b.a['data-material-filter']=b.a.pop('data-filter')
        stream=cls(root,'media-stream')
        if stream:stream.a['data-material-stream']=''
    related=next((x for x in projects if x['case_study'] and x['category_key']==p['category_key'] and x['slug']!=p['slug']),projects[0])
    main.c.append(node(f'''<section class="project-outro site-container"><span class="small muted">Continue exploring</span><a class="next-project" href="{related['slug']}.html"><span>Next case study</span><h2>{escape(related['title'])} <span aria-hidden="true">↗</span></h2></a><div class="outro-actions"><a class="button" href="../work.html" data-return-work>All Work</a><a class="text-link" href="mailto:higorcesarlima@gmail.com?subject=Creative%20collaboration">Discuss a project ↗</a></div></section>'''))
    body.c.append(footer('../'))
    if gallery:
        body.c.append(node('<dialog class="image-dialog" aria-label="Project image"><button type="button" data-close-image aria-label="Close image">Close ×</button><img alt=""></dialog>'))
    write(root,DIST/'projects'/f"{p['slug']}.html")
urls=[ORIGIN+'/',ORIGIN+'/work.html']+[ORIGIN+'/projects/'+p['slug']+'.html' for p in projects]
(DIST/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in urls)+'</urlset>','utf-8')
print(json.dumps({'pages':len(urls),'case_studies':len(main_data),'archive_entries':len(extra),'responsive_images':len(list((DIST/'assets/responsive').glob('*')))}))

# Preserve the complete source-site migration on subsequent local rebuilds.
if (ROOT/'source-import/content.json').exists() and (ROOT/'source-import/assets.json').exists():
    import subprocess,sys
    subprocess.run([sys.executable,str(ROOT/'scripts/import-framer.py'),'--render'],check=True)
