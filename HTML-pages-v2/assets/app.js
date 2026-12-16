const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],root=document.body.dataset.root,id=+document.body.dataset.id
let done=new Set(),key='rl-course-v2',args=new URLSearchParams(location.search)
try{done=new Set(JSON.parse(localStorage.getItem(key)||'[]'));if(localStorage.dark=='1')document.body.classList.add('dark')}catch{}
if(args.has('p') && !done.size)done=new Set(args.get('p').split('.').map(Number).filter(x=>x>0&&x<=45))
function link(h){let u=new URL(h,location.href);if(u.protocol==location.protocol&&u.pathname.endsWith('.html'))u.searchParams.set('p',[...done].join('.'));return u.href}
function paint(){
try{localStorage.setItem(key,JSON.stringify([...done]))}catch{}
$('#count').textContent=done.size+' / 45'
if(id)$('#finish').textContent=done.has(id)?'✓ Пройдено · отменить':'Отметить пройденным'
if($('#resume')){let item=catalog.slice(0,45).find((_,i)=>!done.has(i+1));if(item&&done.size){$('#resume').href=item[1];$('#resume').textContent='Продолжить → '+item[0]}else{$('#resume').href=catalog[0][1];$('#resume').textContent=done.size?'Повторить курс':'Начать курс →'}}
all('a').forEach(a=>{let h=a.getAttribute('href');if(h&&!h.startsWith('#')&&!h.startsWith('http')&&h.includes('.html')){a.href=link(h);let i=catalog.slice(0,45).findIndex(x=>a.pathname.endsWith(x[1]));a.classList.toggle('done',done.has(i+1))}})
}
paint()
if(id)$('#finish').onclick=()=>{done.has(id)?done.delete(id):done.add(id);paint()}
if($('#save')){
$('#save').onclick=()=>{let a=document.createElement('a');a.href='data:application/json,'+encodeURIComponent(JSON.stringify([...done]));a.download='progress.json';a.click()}
$('#load').onchange=async e=>{try{let v=JSON.parse(await e.target.files[0].text());if(!Array.isArray(v)||v.some(x=>!Number.isInteger(x)||x<1||x>45))throw Error();done=new Set(v);paint();$('#status').textContent='Загружено'}catch{$('#status').textContent='Проверьте файл прогресса'}}}
$('#theme').onclick=()=>{let v=document.body.classList.toggle('dark');try{localStorage.dark=v?'1':'0'}catch{}}
$('#menu').onclick=()=>document.body.classList.toggle('menu')
let input=$('header input'),results=$('#results')
input.oninput=()=>{let q=input.value.trim().toLowerCase();results.hidden=!q;results.replaceChildren();let matches=catalog.filter(x=>(x[0]+' '+x[2]).toLowerCase().includes(q)).sort((a,b)=>Number(b[0].toLowerCase().includes(q))-Number(a[0].toLowerCase().includes(q)))
matches.slice(0,30).forEach(([t,h])=>{let a=document.createElement('a');a.href=link(root+h);a.textContent=t;results.append(a)})
if(!matches.length)results.textContent='Совпадений нет'}
document.addEventListener('click',e=>{if(e.target!==input)results.hidden=true})
if($('#filter'))$('#filter').oninput=e=>all('article').forEach(a=>a.hidden=!a.textContent.toLowerCase().includes(e.target.value.toLowerCase()))
all('fieldset button').forEach(b=>b.onclick=()=>{let p=b.parentNode;b.className=b.dataset.right==='1'?'yes':'no';p.querySelector('details').open=true})
all('.copy').forEach(b=>b.onclick=async()=>{try{await navigator.clipboard.writeText(b.nextElementSibling.textContent);b.textContent='Скопировано'}catch{b.textContent='Выделите код и нажмите Ctrl+C'}})
all('.math:not(.rendered)').forEach(m=>katex.render(m.textContent,m,{displayMode:true,throwOnError:false}))
all('code.language-python').forEach(c=>hljs.highlightElement(c))
if(location.hash){let el=document.getElementById(location.hash.slice(1));if(el?.querySelector('details'))el.querySelector('details').open=true}
