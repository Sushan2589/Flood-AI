import {connect,fmt,label,$} from './data.js'

connect((d,out)=>{
  const f=d.forecast,u=d.uncertainty
  const band=u.lower!==null&&u.upper!==null
  out.innerHTML=`<div class="prediction"><section>
    <div class="label">${label(d.sites[0].name)} / ${d.target} UTC</div>
    <h2>${fmt(f.discharge)} <small>m³/s</small></h2>
    <p>Experimental next-day estimate using inputs through ${d.observations.date}. Repeating that day’s flow would give <b>${fmt(f.persistence)} m³/s</b>.</p>
    <div class="interval"><b>Experimental range</b><h3>${band?fmt(u.lower)+' – '+fmt(u.upper)+' m³/s':'Unavailable'}</h3>
    <p>The padded quantiles covered ${u.recent_hits} of the last ${u.days} modeled days. This range has no verified coverage guarantee.</p></div>
    <a href="./intelligence.html">See the model outputs →</a>
    </section><section class="plot"><div class="tools"><b>Daily discharge · m³/s</b>
    <button aria-pressed="false">14 days</button><button aria-pressed="true">45 days</button></div>
    <div id="chart"></div>
    <label for="scrub">Inspect day</label>
    <input id="scrub" type="range" min="0" step="1">
    <output id="value" for="scrub"></output>
    <p>Solid line · modeled past &nbsp; / &nbsp; Dashed line · forecast<br>Red bar · experimental range</p>
    </section></div>
    <p class="note">The lead time depends on when inputs become available. This is a daily grid estimate, with no verified 24-hour warning time or downstream inundation model.</p>`
  const slider=$('#scrub')
  function chart(n){
    const dates=d.history.slice(-n).map(v=>v.date).concat(d.target)
    const q=d.history.slice(-n).map(v=>v.q_target).concat(f.discharge)
    const vals=band?[...q,u.lower,u.upper]:q
    const min=Math.min(...vals),max=Math.max(...vals)
    const x=i=>72+i*590/n, y=v=>305-263*(v-min)/(max-min||1)
    const pt=i=>x(i)+','+y(q[i])
    const ticks=Array.from({length:5},(_,i)=>min+(max-min)*i/4)
    $('#chart').innerHTML=`<svg viewBox="0 0 700 365" role="img" aria-label="Modeled daily discharge and next-day estimate">
      ${ticks.map(v=>`<path d="M70 ${y(v)}H680" stroke="#92afa6" opacity=".4"/><text x="68" y="${y(v)+5}" text-anchor="end">${Math.abs(v)>=100?v.toFixed(0):fmt(v)}</text>`).join('')}
      <path d="M${pt(0)} ${q.slice(1,-1).map((v,i)=>'L'+pt(i+1)).join(' ')}" fill="none" stroke="#00776f" stroke-width="4"/>
      <path d="M${pt(n-1)}L${pt(n)}" stroke="#a33224" stroke-width="3" stroke-dasharray="4 3"/>
      ${band?`<path d="M650 ${y(u.lower)}h24m-12 0V${y(u.upper)}m-12 0h24" stroke="#ac3524" stroke-width="3"/>`:''}
      <circle cx="662" cy="${y(q[n])}" r="6" fill="#ac3524"/>
      <circle id="cursor" r="9" fill="none" stroke="#132f28" stroke-width="2"/>
      <text x="72" y="345">${dates[0]}</text><text x="662" y="345" text-anchor="end">${d.target}</text></svg>`
    slider.max=n;slider.value=n
    slider.oninput=()=>{
      const i=+slider.value
      $('#cursor').setAttribute('cx',x(i));$('#cursor').setAttribute('cy',y(q[i]))
      $('#value').textContent=dates[i]+' · '+(i===n?'Forecast':'Modeled')+' · '+fmt(q[i])+' m³/s'
    }
    slider.oninput()
    document.querySelectorAll('.tools button').forEach(button=>{
      const count=parseInt(button.textContent)
      button.setAttribute('aria-pressed',count===n)
      button.onclick=()=>chart(count)
    })
  }
  chart(45)
})
