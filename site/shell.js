const routes = {index:'Home',monitor:'Monitoring',forecast:'Forecast',intelligence:'AI Intelligence',warnings:'Warnings',about:'About'}
const page = location.pathname.split('/').pop().split('.')[0] || 'index'
const mark = '<svg width="46" height="40" viewBox="0 0 55 44" aria-hidden="true"><path fill="currentColor" d="M1 28 19 7 24 13 33 1 54 27 35 13 32 17 29 11 21 22 17 17Z"/><path fill="#bb3828" d="M9 32 Q15 26 32 23 Q50 21 31 30 Q12 36 45 37 L29 42 Q4 39 24 31 Q40 24 9 32"/></svg>'
document.body.classList.add(page)
document.querySelector('header').innerHTML = '<a class="skip" href="#main">Skip to content</a><a class="logo" href="./">'+mark+'Flood AI</a>'+
 '<button id="menu" aria-expanded="false" aria-controls="links">Menu</button><nav id="links">'+
 Object.entries(routes).map(([k,title])=>'<a '+(k===page?'aria-current="page"':'')+' href="'+(k==='index'?'./':'./'+k+'.html')+'">'+title+'</a>').join('')+'</nav>'
const menu = document.querySelector('#menu')
function toggle(open){
  menu.setAttribute('aria-expanded',open)
  menu.textContent=open?'Close':'Menu'
}
menu.onclick=()=>toggle(menu.getAttribute('aria-expanded')==='false')
document.addEventListener('keydown',e=>{if(e.key==='Escape')toggle(false)})
document.querySelector('footer').innerHTML='<b>Flood AI &nbsp; / &nbsp; Nepal</b><span>Research prototype · No emergency alerts</span><a href="./about.html#sources">Sources & credits ↗</a>'
if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
  const observer=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting)e.target.classList.add('seen')}))
  document.querySelectorAll('.spread,.finish').forEach(s=>observer.observe(s))
}
