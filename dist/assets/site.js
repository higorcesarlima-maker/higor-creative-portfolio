(() => {
  'use strict';
  const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
  const reduce=matchMedia('(prefers-reduced-motion: reduce)');
  const storage={get(k){try{return JSON.parse(sessionStorage.getItem(k))}catch{return null}},set(k,v){try{sessionStorage.setItem(k,JSON.stringify(v))}catch{}}};
  const menu=$('#site-menu'), menuButton=$('.site-menu-button');
  const lock=()=>document.body.classList.toggle('dialog-open',$$('dialog[open]').length>0);
  const openDialog=(dialog)=>{if(!dialog?.open){dialog?.showModal();lock()}};
  const closeDialog=dialog=>{dialog?.close();lock()};
  menuButton?.addEventListener('click',()=>{openDialog(menu);menuButton.setAttribute('aria-expanded','true')});
  $('[data-close-menu]')?.addEventListener('click',()=>closeDialog(menu));
  $$('a',menu||document.createElement('div')).forEach(a=>a.addEventListener('click',()=>closeDialog(menu)));
  $$('dialog').forEach(dialog=>{
    dialog.addEventListener('close',()=>{lock();if(dialog===menu)menuButton?.setAttribute('aria-expanded','false')});
    dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)closeDialog(dialog)}});
  });
  const wide=matchMedia('(min-width: 761px)');wide.addEventListener('change',()=>{if(wide.matches&&menu?.open)closeDialog(menu)});

  // Filter in place: URL, keyboard focus and the static project list stay intact.
  const filterButtons=$$('[data-work-filter]'),rows=$$('[data-work-project]');
  const category=()=>{const v=new URL(location.href).searchParams.get('category')||'all';return filterButtons.some(button=>button.dataset.workFilter===v)?v:'all'};
  function applyFilter(value,updateURL=false){
    let count=0;rows.forEach(row=>{row.hidden=value!=='all'&&row.dataset.category!==value&&!row.dataset.workTags?.split(' ').includes(value);if(!row.hidden)count++});
    filterButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.workFilter===value)));
    const label=filterButtons.find(b=>b.dataset.workFilter===value)?.textContent;
    if($('#work-count'))$('#work-count').textContent=`${count} project${count===1?'':'s'}${value==='all'?'':` · ${label}`}`;
    if(updateURL){const u=new URL(location.href);if(value==='all')u.searchParams.delete('category');else u.searchParams.set('category',value);history.pushState(null,'',u);storage.set('workReturn',null)}
  }
  const archiveURL=()=>{const c=category();return 'work.html'+(c==='all'?'':'?category='+c)};
  function rememberWork(project){storage.set('workReturn',{url:archiveURL(),y:scrollY,project:project||null})}
  if(filterButtons.length){
    applyFilter(category());
    filterButtons.forEach(b=>b.addEventListener('click',()=>applyFilter(b.dataset.workFilter,true)));
    rows.forEach(row=>row.addEventListener('click',()=>rememberWork(row.dataset.workProject)));
    addEventListener('pagehide',()=>{const current=storage.get('workReturn');rememberWork(current?.project)});
    addEventListener('popstate',()=>applyFilter(category()));
    const restore=()=>{applyFilter(category());const state=storage.get('workReturn');if(state?.url!==archiveURL())return;requestAnimationFrame(()=>{const row=rows.find(r=>r.dataset.workProject===state.project);if(row&&!row.hidden)row.focus({preventScroll:true});scrollTo({top:Number(state.y)||0,behavior:'instant'})})};
    addEventListener('pageshow',restore);restore();
  }
  const previousWork=storage.get('workReturn');
  if(previousWork?.url&&/^work\.html(?:\?category=(branding|campaigns|digital))?$/.test(previousWork.url))$$('[data-return-work]').forEach(a=>a.href=(location.pathname.includes('/projects/')?'../':'')+previousWork.url);
  // Keep bookmarked legacy archive links useful after the home reorganization.
  if(document.body.classList.contains('page-home')&&location.hash==='#all')location.replace('work.html');

  $$('[data-copy-email]').forEach(button=>button.addEventListener('click',async()=>{
    const status=$('.copy-status',button.parentElement);try{await navigator.clipboard.writeText('higorcesarlima@gmail.com');status.textContent='Email copied';button.textContent='Copied ✓'}catch{status.textContent='Select and copy: higorcesarlima@gmail.com'}
    clearTimeout(button._timer);button._timer=setTimeout(()=>{button.textContent='Copy email';status.textContent=''},4000);
  }));

  // One optional, restrained entrance system. Important text is visible by default.
  if(!reduce.matches&&'IntersectionObserver' in window){
    const observer=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('is-visible');observer.unobserve(e.target)}}),{threshold:0,rootMargin:'0px 0px 60px 0px'});
    $$('.section-head,.intro-content,.approach-item,.cap,.story-row,.project-outro').forEach(el=>{el.classList.add('site-reveal');observer.observe(el)});
    reduce.addEventListener('change',()=>{if(reduce.matches){$$('.site-reveal').forEach(el=>el.classList.add('is-visible'));observer.disconnect()}});
  }
  const hero=$('.hero-v10'),film=$('.hero-film video'),motionButton=$('[data-toggle-motion]');
  let paused=reduce.matches||(!!motionButton&&storage.get('motionPaused')===true);
  function syncMotion(){if(!hero)return;hero.classList.toggle('motion-paused',paused);if(motionButton){motionButton.textContent=paused?'Play motion ↗':'Pause motion Ⅱ';motionButton.setAttribute('aria-pressed',String(paused));}if(paused)film?.pause();else film?.play().catch(()=>{})}
  motionButton?.addEventListener('click',()=>{paused=!paused;storage.set('motionPaused',paused);syncMotion()});
  reduce.addEventListener('change',()=>{paused=reduce.matches||(!!motionButton&&storage.get('motionPaused')===true);syncMotion()});syncMotion();
  const mark=$('#hero-object');let frame=0;
  hero?.addEventListener('pointermove',e=>{if(paused||reduce.matches||e.pointerType!=='mouse'||!mark)return;cancelAnimationFrame(frame);frame=requestAnimationFrame(()=>{const r=hero.getBoundingClientRect();mark.style.setProperty('--art-x',((e.clientX-r.left)/r.width-.5)*16+'px');mark.style.setProperty('--art-y',((e.clientY-r.top)/r.height-.5)*12+'px')})},{passive:true});
  hero?.addEventListener('pointerleave',()=>{mark?.style.setProperty('--art-x','0px');mark?.style.setProperty('--art-y','0px')});
  const projectVideos = $$('main video, .home-grid-art video').filter(video =>
    video !== film && !video.matches('.flora-cover-video, .mystic-cover-video'));
  const videoEmbeds = $$('iframe[data-video-embed]');
  const visibleMedia = new Set();
  const playPreview = video => {
    if (document.hidden || reduce.matches || video.ended || !video.paused) return;
    video.muted = true;
    video.playsInline = true;
    video.play().catch(() => {});
  };
  const updateEmbed = (frame, visible) => {
    const url = new URL(frame.dataset.videoEmbed);
    const isVimeo = url.hostname === 'player.vimeo.com';
    const shouldPlay = visible && !document.hidden && !reduce.matches;
    if (!frame.hasAttribute('src')) {
      if (!visible || document.hidden) return;
      if (shouldPlay) url.searchParams.set('autoplay','1');
      url.searchParams.set(isVimeo ? 'muted' : 'mute','1');
      if (!isVimeo) {
        url.searchParams.set('enablejsapi','1');
        url.searchParams.set('origin',location.origin);
      }
      frame.src = url.href;
      return;
    }
    const command = isVimeo
      ? {method: shouldPlay ? 'play' : 'pause'}
      : {event:'command', func:shouldPlay ? 'playVideo' : 'pauseVideo', args:[]};
    frame.contentWindow?.postMessage(isVimeo ? command : JSON.stringify(command), url.origin);
  };
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      film?.pause();
      projectVideos.forEach(video => video.pause());
    } else if (!paused) film?.play().catch(() => {});
    videoEmbeds.forEach(frame => updateEmbed(frame, visibleMedia.has(frame)));
  });
  projectVideos.forEach(video => {
    if (!video.hasAttribute('data-play-on-open')) return;
    if (reduce.matches) {
      video.autoplay = false;
      video.pause();
      return;
    }
    video.addEventListener('ended', () => {
      video.autoplay = false;
      video.load();
    });
    playPreview(video);
  });
  if ('IntersectionObserver' in window) {
    const updateMedia = new IntersectionObserver(entries => entries.forEach(({target, isIntersecting}) => {
      if (isIntersecting) visibleMedia.add(target);
      else visibleMedia.delete(target);
      if (target instanceof HTMLIFrameElement) {
        updateEmbed(target, isIntersecting);
      } else if (isIntersecting) {
        playPreview(target);
      } else if (!target.hasAttribute('data-play-on-open') || target.dataset.wasVisible) {
        target.pause();
      }
      if (isIntersecting) target.dataset.wasVisible = 'true';
    }), {threshold: 0.15});
    [...projectVideos, ...videoEmbeds].forEach(media => updateMedia.observe(media));
  }

  const imageDialog=$('.image-dialog');let imageOpener=null;
  const openImage=img=>{if(!imageDialog||!img.naturalWidth)return;imageOpener=img;const large=$('img',imageDialog);large.src=img.dataset.fullSrc||img.src;large.alt=img.alt;openDialog(imageDialog)};
  $$('.gallery-item img,.media-image img,.cover img').forEach(img=>{img.tabIndex=0;img.setAttribute('role','button');img.setAttribute('aria-label','Enlarge: '+img.alt);img.addEventListener('click',()=>openImage(img));img.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();openImage(img)}})});
  $('[data-close-image]')?.addEventListener('click',()=>closeDialog(imageDialog));
  imageDialog?.addEventListener('close',()=>imageOpener?.focus({preventScroll:true}));

  const materialButtons=$$('[data-material-filter]'),stream=$('[data-material-stream]');
  if(stream){
    const blocks=[...stream.children],labels=Object.fromEntries(materialButtons.map(b=>[b.dataset.materialFilter,b.textContent]));
    const fromHash=()=>location.hash.startsWith('#material-')?location.hash.slice(10):'todos';
    const apply=value=>{if(!labels[value])value='todos';materialButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.materialFilter===value)));let count=0;blocks.forEach(block=>{block.hidden=value!=='todos'&&!(block.dataset.categories||'').split(' ').includes(value);if(!block.hidden)count++});$('.case-filter-info').textContent=`${labels[value]} · ${count} sections`;$('.case-empty').hidden=count>0};
    materialButtons.forEach(b=>b.addEventListener('click',()=>{const value=b.dataset.materialFilter;apply(value);history.replaceState(null,'',value==='todos'?'#visual-story':'#material-'+value)}));
    addEventListener('hashchange',()=>{if(location.hash.startsWith('#material-'))apply(fromHash());else if(location.hash==='#visual-story'||location.hash==='#motion')apply('todos')});apply(fromHash());
  }
  const chapters=$$('.case-chapters div a');
  if(chapters.length&&'IntersectionObserver' in window){const observer=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)chapters.forEach(a=>{if(a.hash==='#'+e.target.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})}),{rootMargin:'-140px 0px -55% 0px'});chapters.forEach(a=>{const target=$(a.hash);if(target)observer.observe(target)})}
})();


