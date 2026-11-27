(()=>{
 document.querySelectorAll('video[data-reset-poster]').forEach(video=>video.addEventListener('ended',()=>video.load()));
 const buttons=[...document.querySelectorAll('[data-case-filter]')];
 const gallery=buttons[0]?.closest('section');
 const all=[...(gallery||document).querySelectorAll('.import-gallery-stream [data-media-type]')];
 buttons.forEach(b=>b.addEventListener('click',()=>{let count=0;const value=b.dataset.caseFilter;buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));all.forEach(e=>{e.hidden=value!=='all'&&e.dataset.mediaType!==value;if(!e.hidden)count++;if(e.hidden)e.querySelector('video')?.pause()});const status=document.querySelector('.gallery-status');if(status)status.textContent=count+(count===1?' piece':' pieces')}));
 const dialog=document.querySelector('.image-dialog'),display=dialog?.querySelector('img');let opener;
 function open(img){opener=img;display.src=img.dataset.fullSrc||img.src;display.alt=img.alt;dialog.showModal();document.body.classList.add('dialog-open')}
 document.querySelectorAll('.source-media img').forEach(img=>{img.setAttribute('role','button');img.setAttribute('aria-label','Enlarge: '+img.alt);img.addEventListener('click',()=>open(img));img.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();open(img)}})});
 dialog?.addEventListener('close',()=>{display.removeAttribute('src');document.body.classList.remove('dialog-open');opener?.focus({preventScroll:true})});
})();

