import {connect,$,fmt,label} from './data.js'
import rivers from './water.js'
const merc=lat=>Math.asinh(Math.tan(lat*Math.PI/180))
const xy=({lat,lon})=>[(lon-79.7)/8.9,(merc(30.8)-merc(lat))/(merc(30.8)-merc(26.1))]
const relief=new Image()
relief.src='/media/relief.webp'
let dispose
connect((d,out)=>{
  dispose?.()
  const sites=d.sites
  let focus=0,zoom=1,scene
  out.innerHTML='<div class="atlas"><section><div class="map"><canvas id="flat" width="2000" height="1202" aria-label="Relief of Nepal with selected model points"></canvas><div id="gl"></div></div>'+
  '<div class="tools"><button id="depth" aria-pressed="false">3D terrain</button><button id="closer" aria-label="Zoom in">＋</button><button id="far" aria-label="Zoom out">−</button><button id="reset">Reset</button><small id="hint">Select a point below or on the map.</small></div>'+
  '<small>Mapzen elevation · Natural Earth major rivers · Model inputs may fall off the generalized channels. Points are grid requests, not gauges.</small></section>'+
  '<aside><div class="label">Model locations</div><div id="locations"></div><div id="siteinfo"></div></aside></div><div class="weather"></div>'
  const c=$('#flat'), ctx=c.getContext('2d')
  const positions=sites.map(xy)
  const base=document.createElement('canvas')
  base.width=c.width;base.height=c.height
  const g=base.getContext('2d')
  function texture(){
    g.drawImage(relief,0,0,base.width,base.height)
    g.strokeStyle='#72d5ea';g.lineWidth=4
    for(const line of rivers){
      g.beginPath()
      line.forEach(([lon,lat])=>{const [x,y]=xy({lon,lat});g.lineTo(x*base.width,y*base.height)})
      g.stroke()
    }
  }
  function draw(){
    if(!relief.naturalWidth)return
    const [x,y]=positions[focus]
    const clamp=u=>Math.min(1-1/zoom,Math.max(0,u-.5/zoom))
    const left=clamp(x),top=clamp(y)
    ctx.drawImage(base,left*c.width,top*c.height,c.width/zoom,c.height/zoom,0,0,c.width,c.height)
    positions.forEach(([u,v],i)=>{
      ctx.beginPath()
      ctx.arc((u-left)*zoom*c.width,(v-top)*zoom*c.height,i===focus?24:15,0,2*Math.PI)
      ctx.fillStyle=i===focus?'#b83120':'#123d3a';ctx.fill()
      ctx.strokeStyle='white';ctx.lineWidth=5;ctx.stroke()
    })
    c.onclick=e=>{
      let nearest=50,idx=-1
      positions.forEach(([u,v],i)=>{
        const distance=Math.hypot(((u-left)*zoom)*c.clientWidth-e.offsetX,((v-top)*zoom)*c.clientHeight-e.offsetY)
        if(distance<nearest){nearest=distance;idx=i}
      })
      if(idx>=0)choose(idx)
    }
    scene?.move(focus,zoom)
  }
  function choose(i){
    focus=i
    const s=sites[i]
    $('#locations').innerHTML=sites.map((p,j)=>'<button aria-pressed="'+(j===i)+'">'+label(p.name)+'<small>'+(j?'Upstream':'Target')+'</small></button>').join('')
    document.querySelectorAll('#locations button').forEach((b,j)=>b.onclick=()=>choose(j))
    $('#siteinfo').innerHTML='<small>'+s.lat+'° N &nbsp; '+s.lon+'° E</small><h3>'+fmt(d.observations[s.field])+' m³/s</h3><small>Daily modeled discharge</small>'
    draw()
  }
  choose(0)
  relief.decode().then(()=>{texture();draw()}).catch(()=>{$('#hint').textContent='Map unavailable. Use the location list.'})
  $('#closer').onclick=()=>{zoom=Math.min(6,zoom*1.6);draw()}
  $('#far').onclick=()=>{zoom=Math.max(1,zoom/1.6);draw()}
  $('#reset').onclick=()=>{zoom=1;scene?.reset();choose(0)}
  const gl=$('#gl'), depth=$('#depth'), hint=$('#hint')
  depth.onclick=async()=>{
    if(scene){scene.dispose();scene=null;gl.replaceChildren();depth.setAttribute('aria-pressed','false');hint.textContent='Flat relief';return}
    depth.disabled=true
    try{
      const module=await import('./terrain.js')
      if(!gl.isConnected)return
      scene=await module.build(gl,base,positions)
      if(!gl.isConnected){scene.dispose();return}
      depth.setAttribute('aria-pressed','true')
      hint.textContent='Drag to rotate · Height exaggerated · Use the list to select points'
      draw()
    }catch(e){gl.replaceChildren();hint.textContent='3D unavailable. Showing flat relief.'}
    finally{depth.disabled=false}
  }
  dispose=()=>scene?.dispose()
  const m=d.observations
  $('.weather').innerHTML=[['Valley rain',m.valley_rain_sum,'mm'],['Glacier snowfall',m.glacier_snowfall_sum,'cm'],['Surface soil water',m.soil,'m³/m³'],['Glacier melt index',d.forecast.melt_index,'proxy']].map(([k,v,u])=>'<div>'+k+'<h3>'+fmt(v)+' <small>'+u+'</small></h3></div>').join('')
})
