import {connect,$,fmt,label} from './data.js'
import rivers from './water.js'
const merc=lat=>Math.asinh(Math.tan(lat*Math.PI/180))
const xy=({lat,lon})=>[(lon-79.7)/8.9,(merc(30.8)-merc(lat))/(merc(30.8)-merc(26.1))]
const relief=new Image()
relief.src='./media/relief.webp'
let dispose
connect((d,out)=>{
  dispose?.()
  const sites=d.sites
  let focus=0,zoom=1,scene
  out.innerHTML='<div class="atlas"><section><div class="map"><canvas id="flat" width="2000" height="1202" aria-label="Relief of Nepal with selected model points"></canvas><div id="gl"></div></div>'+
  '<div class="tools"><button id="depth" aria-pressed="false">3D terrain</button><button id="closer" aria-label="Zoom in">＋</button><button id="far" aria-label="Zoom out">−</button><button id="reset">Reset</button><small id="hint">Select a point below or on the map.</small></div>'+
  '<small>Mapzen elevation · Natural Earth major rivers · Model inputs may fall off the generalized channels. Points are grid requests, not gauges.</small></section>'+
  '<aside><div class="label">Model locations</div><div id="locations"></div><div id="siteinfo"></div></aside></div><div class="weather"></div><section class="network"></section>'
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
  if(document.documentElement.hasAttribute('data-snapshot')){
    const button=document.createElement('button')
    const result=document.createElement('p')
    button.textContent='Check latest modeled flow'
    result.className='status'
    result.setAttribute('role','status')
    out.querySelector('aside').append(button,result)
    button.onclick=async()=>{
      const s=sites[focus]
      button.disabled=true
      result.textContent='Requesting Open-Meteo…'
      try{
        const params=new URLSearchParams({latitude:s.lat,longitude:s.lon,daily:'river_discharge',forecast_days:1,timezone:'GMT'})
        const response=await fetch('https://flood-api.open-meteo.com/v1/flood?'+params,{signal:AbortSignal.timeout(12000)})
        const r=await response.json(), q=r.daily.river_discharge[0], day=r.daily.time[0]
        if(!response.ok || !Number.isFinite(q) || q<0 || r.daily_units.river_discharge!=='m³/s' ||
           r.utc_offset_seconds!==0 || day!==new Date().toISOString().slice(0,10) ||
           !(Math.abs(r.latitude-s.lat)<=.05 && Math.abs(r.longitude-s.lon)<=.05))throw Error()
        result.textContent=label(s.name)+' · '+day+' UTC · Open-Meteo '+fmt(q)+' m³/s. Saved AI results unchanged.'
      }catch{result.textContent='Latest estimate unavailable. The map still shows the saved snapshot.'}
      finally{button.disabled=false}
    }
    button.style.marginTop='14px'
  }
  const m=d.observations
  const upstream=sites.slice(1)
  $('.network').innerHTML=`<div><div class="label">Upstream inputs</div><h3>What reaches the model?</h3>
    <p>Combined upstream discharge changed by ${fmt(d.anomalies.upstream_change)} m³/s over the last day. The model compares this with earlier flows to capture delayed changes.</p>
    <a href="./forecast.html">Read the next-day estimate →</a></div>
    <div class="links"><div>${upstream.map((s,i)=>`<button>${label(s.name)}<br><strong>${fmt(m[s.field])} m³/s</strong></button>`).join('')}</div>
    <svg viewBox="0 0 600 110" aria-hidden="true">${upstream.map((s,i)=>`<path d="M${600*(i+.5)/upstream.length} 0 Q${600*(i+.5)/upstream.length} 55 300 90 V110"/>`).join('')}</svg>
    <b>${label(sites[0].name)} · ${fmt(m.q_target)} m³/s</b>
    <small>Input diagram · Lines show model relationships, not mapped channels or travel times.</small></div>`
  document.querySelectorAll('.links button').forEach((button,i)=>button.onclick=()=>{
    zoom=3;choose(i+1);c.scrollIntoView({block:'center'})
  })
  $('.weather').innerHTML=[['Valley rain',m.valley_rain_sum,'mm'],['Glacier snowfall',m.glacier_snowfall_sum,'cm'],['Surface soil water',m.soil,'m³/m³'],['Glacier melt index',d.forecast.melt_index,'proxy']].map(([k,v,u])=>'<div>'+k+'<h3>'+fmt(v)+' <small>'+u+'</small></h3></div>').join('')
})
