import fs from 'node:fs';
import path from 'node:path';
const featured=['rebranding-centro-oeste','brand-german','fragma-studio','caramuru-girassol','6th-grain','flora-fruto'];
export function applyEvolution(s){
 const read=name=>fs.readFileSync(path.resolve('higor-release/content/evolution',name+'.html'),'utf8');
 const linkedin='<a href="https://www.linkedin.com/in/higorcesarlima/" target="_blank" rel="noopener noreferrer">LinkedIn ↗</a>';
 const nav='<a href="#selected">Work</a><a href="#about">About</a><a href="#services">Services</a><a href="#experience">Experience</a><a href="#contact">Contact ↗</a>'+linkedin;
 s=s.replace('<body class="page-home">','<body class="page-home" id="higor-real-home">');
 s=s.replace(/<nav class="site-nav"[\s\S]*?<\/nav>/,'<nav class="site-nav" aria-label="Main navigation">'+nav+'</nav>');
 s=s.replace(/<nav aria-label="Mobile navigation">[\s\S]*?<\/nav>/,'<nav aria-label="Mobile navigation">'+nav+'<a href="work.html">View all projects ↗</a></nav>');
 s=s.replace('<button class="site-menu-button"',read('languages')+'<button class="site-menu-button"');
 s=s.replace(/<section class="works wrap"[\s\S]*?<\/section>/,()=>read('selected'));
 s=s.replace(/<div class="ribbon-shell">[\s\S]*?<\/section><p class="ribbon-hint wrap">[\s\S]*?<\/p><\/div>/,'');
 s=s.replace(/(<section class="intro" id="about">[\s\S]*?<\/section>)/,match=>match.replace('</section>',read('brands')+'</section>')+read('all-work')+read('behind-visual'));
 s=s.replace(/(<div class="intro-bio">)(<img\b[^>]*>)(<p>[\s\S]*?<\/p>)(<a class="cv-download cv-v2"[\s\S]*?<\/a>)(<\/div>)/,(_,open,image,bio,cv,close)=>open+image+'<div class="intro-bio-copy">'+bio+cv+'</div>'+close);
 s=s.replace('<section class="reel-section wrap"',read('credentials')+read('career')+read('experience')+'<section class="reel-section wrap"');
 s=s.replace('<footer class="site-footer" id="contact">',read('portraits')+'<footer class="site-footer" id="contact">');
 s=s.replace('CREATIVE DIRECTION &amp; DESIGN','CREATIVE DIRECTION · BRAND STRATEGY · GENERATIVE AI');
 s=s.replace(/(<section class="service-section\b[\s\S]*?<\/section>)/,match=>match.replace(/<img\b[^>]*>/g,''));
 // Keep capabilities available with services, without another large section.
 const capabilities=s.match(/<section class="expertise-columns wrap"[\s\S]*?<\/section>/)?.[0];
 if(capabilities){s=s.replace(capabilities,'');const lists=capabilities.match(/<div class="expertise-grid">[\s\S]*$/)?.[0].replace(/<\/section>$/,'')||'';s=s.replace(/(<section class="service-section\b[\s\S]*?)(<\/section>)/,(_,start,end)=>start+'<details class="capabilities-details"><summary>Explore capabilities <span>+</span></summary>'+lists+'</details>'+end)}
 s=s.replace(/<section class="career-proof wrap"[\s\S]*?<\/section>/,'');

 s=s.replaceAll('Three perspectives. One creative practice.','Six perspectives. One creative practice.').replaceAll('Three projects, three different perspectives on one creative practice.','Six projects, six different perspectives on one creative practice.');
 s=s.replace('data-count="3" data-suffix="">03</strong>','data-count="6" data-suffix="">06</strong>');
 s=s.replace('preload="auto"','preload="metadata"');
 s=s.replace('<div class="contact-editorial-meta">','<div class="contact-editorial-meta"><a href="https://www.linkedin.com/in/higorcesarlima/" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M20.45 2H3.55A1.55 1.55 0 0 0 2 3.55v16.9A1.55 1.55 0 0 0 3.55 22h16.9A1.55 1.55 0 0 0 22 20.45V3.55A1.55 1.55 0 0 0 20.45 2ZM8 19H5V9h3ZM6.5 7.7a1.7 1.7 0 1 1 0-3.4 1.7 1.7 0 0 1 0 3.4ZM19 19h-3v-5.1c0-1.4-.5-2.1-1.6-2.1-1.2 0-1.9.8-1.9 2.1V19h-3V9h2.9v1.4c.6-.9 1.6-1.6 3-1.6 2.4 0 3.6 1.4 3.6 4.1Z"/></svg><span>LinkedIn</span></a>');
 s=refineControls(s);
 s=s.replace('<div class="footer-line">',read('brief')+'<div class="footer-line">');
 s=s.replace('</head>','<script src="assets/track/project-brief.js" defer></script></head>');
 // Responsive image variants retain all full-resolution originals.
 const images=JSON.parse(fs.readFileSync(path.resolve('higor-release/content/evolution/image-manifest.json'),'utf8'));
 s=s.replace(/<img\b[^>]*src="([^"]+)"[^>]*>/g,(tag,src)=>{const m=images[src];if(!m)return tag;tag=tag.replace('src="'+src+'"','src="'+m.src+'"');if(!tag.includes('srcset='))tag=tag.replace('<img','<img srcset="'+m.srcset+'" sizes="(max-width: 600px) 92vw, (max-width: 1000px) 48vw, 42vw"');if(!/\bwidth=/.test(tag))tag=tag.replace('<img','<img width="'+m.width+'" height="'+m.height+'"');return tag});
 s=s.replace('</head>','<link rel="stylesheet" href="assets/portfolio-evolution.css?v=mystic"><link rel="stylesheet" href="assets/track/track-v1.css?v=3"><script src="assets/portfolio-evolution.js?v=track-v1" defer></script></head>');
 s=s.replace('</body>',read('whatsapp')+'</body>');
 const dataPath=path.resolve('higor-release/data/projects.json');const projects=JSON.parse(fs.readFileSync(dataPath,'utf8'));projects.forEach(p=>p.featured=featured.includes(p.slug));fs.writeFileSync(dataPath,JSON.stringify(projects,null,2)+'\n');
 return s;
}


function refineControls(s) {
 s = s.replace(/<a class="agenzo-scroll"[^>]*>[\s\S]*?<\/a>/, '');
 s = s.replace(/(<a class="agenzo-contact" href="#contact">)Let’s talk/, '$1Contact');
 s = s.replace(/<span class="section-meta small">[\s\S]*?<\/span>/, '<span class="section-meta small">Six projects in creative direction, branding and AI</span>');
 s = s.replace(/(<a class="button" href="#all-projects">)Explore all work\s*(?:<span[^>]*>[^<]*<\/span>)?/, '$1See more projects <span aria-hidden="true">↓</span>');
 s = s.replace('<span class="small muted">The complete collection</span>', '');
 s = s.replace(/(<div class="home-grid-heading">[\s\S]*?<h2[^>]*>)All work/i, '$1More projects');
 s = s.replaceAll('Archive / Behance', 'Project page · Behance link');
 s = s.replace('Explore the case ↗</a>', 'View 6th Grain case ↗</a>');
 s = s.replace('<div class="behind-tabs" role="group"', '<div class="behind-tabs" role="tablist"');
 s = s.replace(/data-behind="(\w+)" aria-pressed="(true|false)"/g, (_,key,selected) =>
  'data-behind="'+key+'" id="behind-tab-'+key+'" role="tab" aria-controls="behind-panel" aria-selected="'+selected+'" tabindex="'+(selected==='true'?'0':'-1')+'"');
 s = s.replace('<div class="behind-layout">', '<div class="behind-layout" id="behind-panel" role="tabpanel" aria-labelledby="behind-tab-grain">');
 s = s.replace(/(<section class="service-section\b[\s\S]*?<\/section>)/, section => {
  const names = {'rebranding-centro-oeste':'Centro Oeste','fragma-studio':'Fragma Studio','6th-grain':'6th Grain','flora-fruto':'Flora &amp; Fruto','nectar-sistemas':'Néctar Sistemas','brand-german':'German','agro-social-2025':'Agro Social Media 2025'};
  return section.replace(/<div class="service-filter"[^>]*>[\s\S]*?<\/div>/,'')
   .replace(/<p class="service-count"[^>]*>[\s\S]*?<\/p>/,'')
   .replace(/(<a href="projects\/([\w-]+)\.html"[^>]*>)(?:<span>)?[\s\S]*?<\/a>/g,(link,open,slug)=>names[slug]?open+'<span>See example: '+names[slug]+' ↗</span></a>':link);
 });
 const disclosures = {'Explore 14 tools':'View 14 tools','Earlier experience':'View earlier experience','More portraits':'View 2 more portraits','Explore capabilities':'View capabilities'};
 for (const [oldLabel,label] of Object.entries(disclosures)) {
  s = s.replace('<summary>'+oldLabel+' <span>+</span></summary>', '<summary>'+label+' <span class="disclosure-chevron" aria-hidden="true"></span></summary>');
 }
 s = s.replace('>Start a conversation</span>', '>Send email</span>');
 s = s.replace('<div class="contact-editorial-meta">', '<div class="contact-editorial-meta"><a href="https://wa.me/5534992199212" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.87 1.21 3.07.15.2 2.1 3.2 5.07 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.88.12.57-.08 1.76-.72 2-1.41.25-.69.25-1.29.17-1.41-.07-.12-.27-.2-.57-.35M12.04 21.79a9.86 9.86 0 0 1-5.04-1.38l-.36-.21-3.75.98 1-3.65-.24-.38a9.88 9.88 0 1 1 8.39 4.64M20.45 3.55A11.87 11.87 0 0 0 1.73 17.87L.05 24l6.27-1.64A11.88 11.88 0 0 0 20.45 3.55"/></svg><span>WhatsApp</span></a>');
 return s;
}
