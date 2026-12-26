import {connect,fmt,label} from './data.js'
connect((d,out)=>{
  const r=d.risk,a=d.anomalies
  out.innerHTML=`<div class="warningGrid">
    <div><h3>${label(d.sites[0].name)}</h3><p>For ${d.target} UTC · Experimental discharge of ${fmt(d.forecast.discharge)} m³/s is <b>${r.level==='below watch'?'below the research watch level':'at or above the research '+r.level+' level'}</b>.</p>
    <p>Watch · ${fmt(r.watch)} m³/s<br>Danger · ${fmt(r.danger)} m³/s</p>
    <small>These are model thresholds. They do not establish safety, affected settlements or flood probability.</small></div>
    <div><h3>Upstream signal</h3>
    <p>Combined upstream flow changed by ${fmt(a.upstream_change)} m³/s in a day. This ${a.surge?'exceeds':'does not exceed'} the model’s 99th percentile cutoff of ${fmt(a.cutoff)} m³/s.</p>
    <p>A sudden change alone cannot identify a landslide or a glacial lake outburst.</p>
    <b>Simulation only · Delivery disabled</b></div></div>`
})
