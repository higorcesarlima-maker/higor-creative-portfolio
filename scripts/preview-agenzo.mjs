import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import {enhance} from './interactive-preview.mjs';
import {applyEvolution} from './portfolio-evolution.mjs';
const root=path.resolve('higor-release/dist');
let s=fs.readFileSync(path.join(root,'index.html'),'utf8');
const start=s.indexOf('<section aria-label="Higor César creative direction"');
const end=s.indexOf('<section class="works wrap"',start);
const allProjects=JSON.parse(fs.readFileSync('higor-release/data/projects.json','utf8'));
const projects=['rebranding-centro-oeste','brand-german','indutar','winner-circle-sankhya','inttegra-campaign','6th-grain','flora-fruto','fragma-studio'].map(slug=>allProjects.find(p=>p.slug===slug));
const curated={'kebab-gourmet':'assets/evolution/kebab-shirt-full.svg','brand-german':'assets/curated/german-33.png','nectar-sistemas':'assets/curated/nectar-uiux.jpg','winner-circle-sankhya':'assets/curated/winner-circle.png','inttegra-campaign':'assets/curated/inttegra.jpg'};
const extraPreviews=[
 ['Bénies','benies.webp'],
 ['Persa','persa.webp'],
 ['Valoriza Forte Café','forte-cafe.webp']
].map(([title,file])=>`<div class="agenzo-slide"><img src="assets/track/${file}" alt="${title}" width="642" height="400" loading="lazy"><span>${title}</span></div>`).join('');
const cards=projects.map(p=>{const html=fs.readFileSync(path.join(root,'projects',p.slug+'.html'),'utf8');const images=[...html.matchAll(/<img\b[^>]*src="([^"]+)"[^>]*>/g)].map(m=>m[1]);const img=curated[p.slug]||(p.slug==='rebranding-centro-oeste'?'assets/centro-oeste-cover.png':images.find(i=>!i.includes('higor-logo')&&!i.includes('higor-symbol'))?.replace(/^\.\.\//,''));return `<a class="agenzo-slide" href="projects/${p.slug}.html"><img src="${img}" alt="${p.title}" width="642" height="400"><span>${p.title} <b aria-hidden="true">↗</b></span></a>`}).join('')+extraPreviews;
const carousel=`<div class="agenzo-carousel" role="region" aria-label="Project previews"><div class="agenzo-track"><div class="agenzo-slide-group">${cards}</div><div class="agenzo-slide-group" aria-hidden="true" inert>${cards}</div></div></div>`;
const hero=`<section class="hero-v10 hero-agenzo" id="home" aria-label="Higor César creative direction">
<div class="hero-film" aria-hidden="true"><video autoplay loop muted playsinline poster="assets/agenzo-abstract-poster.png" preload="auto"><source src="assets/agenzo-abstract.mp4" type="video/mp4"></video></div><div class="agenzo-shade" aria-hidden="true"></div>
<div class="agenzo-content"><div class="agenzo-title"><h1>Higor César<sup>®</sup></h1><p><span></span> CREATIVE DIRECTION &amp; DESIGN</p></div>
<div class="agenzo-bottom"><div class="agenzo-intro"><p>I turn ideas into distinctive brands, campaigns and visual experiences. Where strategy, craft and emerging technology meet.</p><div class="agenzo-actions"><a class="agenzo-work" href="#selected">View selected work <span aria-hidden="true">↗</span></a><a class="agenzo-contact" href="#contact">Let’s talk <span aria-hidden="true">↗</span></a></div></div><a class="agenzo-scroll" href="#selected">SCROLL TO EXPLORE <span aria-hidden="true">↓</span></a></div></div><button class="motion-toggle" type="button" aria-pressed="false" data-toggle-motion>Pause motion Ⅱ</button></section>`;
if(start<0||end<start)throw Error('Hero boundaries missing');
s=s.slice(0,start)+hero.replace('</section>',carousel+'</section>')+s.slice(end);
s=s.replace('</head>','<link rel="stylesheet" href="assets/hero-agenzo.css"></head>').replaceAll('href="index.html#','href="preview-agenzo.html#');
const coverFor=slug=>{if(curated[slug])return curated[slug];const h=fs.readFileSync(path.join(root,'projects',slug+'.html'),'utf8');return slug==='rebranding-centro-oeste'?'assets/centro-oeste-cover.png':[...h.matchAll(/<img\b[^>]*src="([^"]+)"[^>]*>/g)].map(m=>m[1]).find(i=>!i.includes('higor-logo')&&!i.includes('higor-symbol')).replace(/^\.\.\//,'')};
let [proof,expertise,detail]=fs.readFileSync('higor-release/content/preview-sections.html','utf8').split(/<!-- SPLIT:\w+ -->/);
expertise=expertise.replace(/data-cover="([^"]+)">/g,(_,slug)=>`><img src="${coverFor(slug)}" alt="${projects.find(p=>p.slug===slug)?.title||slug}" loading="lazy">`);
const galleryCard=slug=>`<a href="projects/${slug}.html"><img src="${coverFor(slug)}" alt="${JSON.parse(fs.readFileSync('higor-release/data/projects.json','utf8')).find(p=>p.slug===slug).title}" loading="lazy"></a>`;
const orbit=JSON.parse(fs.readFileSync('higor-release/content/evolution/detail-carousel.json','utf8'));
const gallery=orbit.map(({file,alt})=>`<div class="orbit-card"><img src="assets/track/orbit/${file}" alt="${alt.replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;')}" loading="lazy" decoding="async"></div>`).join('');
detail=detail.replace('{{DETAIL_CARDS}}',gallery);
const ribbon=`<section class="image-ribbon" aria-label="Visual explorations"><div class="image-ribbon-track">${['brand-german','winner-circle-sankhya','indutar','inttegra-campaign','congeo-microworld','agro-social-2025'].map(galleryCard).join('')}<a class="archive-ribbon-card" href="work.html"><img src="assets/curated/archive-mosaic.png" alt="A selection of Higor’s campaigns, packaging and brand imagery" loading="lazy"></a></div></section>`;
s=s.replace('<section class="intro"',ribbon+'<section class="intro"');
s=s.replace('<section class="approach"',proof+'<section class="approach"');
s=s.replace(/<section class="capabilities wrap"[\s\S]*?<\/section>/,expertise);
s=s.replace('<footer class="site-footer"',detail+'<footer class="site-footer"');
s=s.replace('</head>','<link rel="stylesheet" href="assets/preview-sections.css"></head>');
s=s.replace("I'm Higor César, a creative director and designer working across brand identity, art direction and visual storytelling. I bring together concept, craft and AI-assisted experimentation to develop meaningful visual experiences for brands and people.","I’m Higor César, a creative director and art director with 12+ years of experience connecting strategy, design and advertising. I build brand identities and integrated campaigns, lead creative teams and use emerging tools to explore new visual possibilities.");
s=enhance(s,{coverFor});
s=applyEvolution(s);
fs.writeFileSync(path.join(root,'preview-agenzo.html'),s);
if(process.argv.includes('--generate-only'))process.exit(0);
const mime={'.svg':'image/svg+xml','.avif':'image/avif','.pdf':'application/pdf','.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.mp4':'video/mp4','.woff2':'font/woff2'};
http.createServer((req,res)=>{let name;try{name=decodeURIComponent(new URL(req.url,'http://localhost').pathname)}catch{res.writeHead(400).end();return}const file=path.resolve(root,'.'+(name==='/'?'/preview-agenzo.html':name));if(!file.startsWith(root+path.sep)){res.writeHead(403).end();return}fs.stat(file,(err,stat)=>{if(err||!stat.isFile()){res.writeHead(404).end();return}const headers={'Content-Type':mime[path.extname(file)]||'application/octet-stream','Accept-Ranges':'bytes','Cache-Control':'no-cache'};const range=req.headers.range?.match(/^bytes=(\d+)-(\d*)$/);if(range){const start=Number(range[1]),end=range[2]?Math.min(Number(range[2]),stat.size-1):stat.size-1;if(start>end||start>=stat.size){res.writeHead(416).end();return}res.writeHead(206,{...headers,'Content-Range':`bytes ${start}-${end}/${stat.size}`,'Content-Length':end-start+1});fs.createReadStream(file,{start,end}).pipe(res)}else{res.writeHead(200,{...headers,'Content-Length':stat.size});fs.createReadStream(file).pipe(res)}})}).listen(4173,'127.0.0.1',()=>console.log('Local: http://127.0.0.1:4173/preview-agenzo.html'));
