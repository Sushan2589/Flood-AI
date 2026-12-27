export const $ = s=>document.querySelector(s)
export const fmt = n=>n==null?'Unavailable':(Math.abs(n)<.005?0:n).toLocaleString('en-US',{maximumFractionDigits:2})
export const names={tamakoshi:'Tamakoshi',koshi:'Koshi',karnali:'Karnali',narayani:'Narayani'}
export const label = name=>name.replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase())
const published=document.documentElement.hasAttribute('data-snapshot')
const select=$('#basin')
const out=$('#readout')
let attempt=0
export function connect(render){
  const choice=new URLSearchParams(location.search).get('basin')||sessionStorage.basin
  select.innerHTML=Object.entries(names).map(([k,n])=>'<option value="'+k+'">'+n+'</option>').join('')
  if(Object.hasOwn(names,choice)) select.value=choice
  async function update(){
    const key=select.value, token=++attempt
    sessionStorage.basin=key
    history.replaceState(null,'','?basin='+key)
    delete out.dataset.loaded
    out.replaceChildren()
    $('#status').textContent='Loading '+names[key]+(published?' · Reading saved estimates…':' · First load may take several minutes while we verify the model and fetch data…')
    try{
      const response=await fetch(published?'./snapshots/'+key+'.json':'../api/'+key,{signal:AbortSignal.timeout(published ? 120000 : 360000)})
      if(published && !response.ok)throw Error('Saved forecast unavailable')
      const d=await response.json()
      if(token!==attempt)return
      if(!response.ok)throw Error(d.detail||'Data unavailable')
      if(d.basin!==key || !d.experimental || d.uncertainty.calibrated)throw Error('Unexpected research data')
      $('#status').textContent=(published?'Saved AI forecast · '+d.target+' UTC · No live alerts · ':'')+'Open-Meteo / GloFAS · Modeled inputs through '+d.observations.date+' · Retrieved '+d.retrieved.slice(0,16).replace('T',' ')+' UTC'
      render(d,out)
      out.dataset.loaded='yes'
    }catch(err){
      if(token!==attempt)return
      out.replaceChildren()
      $('#status').textContent='No estimate available · '+err.message
      const retry=document.createElement('button')
      retry.textContent='Retry data request'
      retry.onclick=update
      out.append(retry)
    }
  }
  select.onchange=update
  update()
}
