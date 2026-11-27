const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const projects=JSON.parse(fs.readFileSync('data/projects.json','utf8'));
const source=fs.readFileSync('dist/assets/site.js','utf8');
function boot(href='https://example.test/work.html',saved=null){
 const buttons=['all','branding','campaigns','digital'].map((key,i)=>({dataset:{workFilter:key},textContent:['All','Branding','Campaigns','AI & Digital'][i],attrs:{},events:{},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,fn){this.events[k]=fn}}));
 const rows=projects.map(p=>({dataset:{workProject:p.slug,category:p.category_key},hidden:false,events:{},addEventListener(k,fn){this.events[k]=fn},focus(){this.focused=true}}));
 const status={textContent:''},listeners={},store=new Map();if(saved)store.set('workReturn',JSON.stringify(saved));
 const loc={href,pathname:'/work.html',hash:'',replace(){throw Error('Unexpected redirect')}};
 const doc={body:{classList:{contains(){return false},toggle(){}}},hidden:false,querySelector(s){return s==='#work-count'?status:null},querySelectorAll(s){return s==='[data-work-filter]'?buttons:s==='[data-work-project]'?rows:[]},createElement(){return{querySelectorAll(){return[]}}},addEventListener(){}};
 let scroll=0;
 const context={document:doc,window:{},location:loc,URL,history:{pushState(a,b,u){loc.href=String(u)}},sessionStorage:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v)},matchMedia:()=>({matches:false,addEventListener(){}}),addEventListener:(k,fn)=>{listeners[k]=fn},requestAnimationFrame:fn=>{fn();return 1},scrollTo:o=>{scroll=o.top},scrollY:300,navigator:{},setTimeout,clearTimeout};
 vm.runInNewContext(source,context);return{buttons,rows,status,listeners,store,loc,scroll:()=>scroll};
}
const page=boot();assert.equal(page.rows.filter(r=>!r.hidden).length,23);
for(const key of ['branding','campaigns','digital','all']){
 const button=page.buttons.find(b=>b.dataset.workFilter===key);button.events.click();
 assert.equal(page.rows.filter(r=>!r.hidden).length,projects.filter(p=>key==='all'||p.category_key===key).length);
 assert.equal(button.attrs['aria-pressed'],'true');assert.equal(page.buttons.filter(b=>b.attrs['aria-pressed']==='true').length,1);
 assert.equal(new URL(page.loc.href).searchParams.get('category'),key==='all'?null:key);
}
const direct=boot('https://example.test/work.html?category=branding');assert(direct.rows.filter(r=>!r.hidden).every(r=>r.dataset.category==='branding'));
const row=direct.rows.find(r=>!r.hidden);row.events.click();const state=JSON.parse(direct.store.get('workReturn'));assert.equal(state.project,row.dataset.workProject);assert.equal(state.y,300);assert.equal(state.url,'work.html?category=branding');
const returned=boot('https://example.test/work.html?category=branding',state);assert.equal(returned.scroll(),300);assert(returned.rows.find(r=>r.dataset.workProject===state.project).focused);
console.log('Navigation checks passed: category links, in-place filters, selected state, saved scroll and project focus.');
