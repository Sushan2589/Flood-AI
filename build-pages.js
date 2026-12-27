// Build a new, standalone directory without bundling private runtime files.
import {copyFileSync, mkdirSync, readFileSync, readdirSync, writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const out=process.argv[2] || 'artifacts/pages/Flood-AI'
mkdirSync('artifacts/pages',{recursive:true})
mkdirSync(out)
for(const dir of ['lib','media','snapshots'])mkdirSync(out+'/'+dir)
for(const f of readdirSync('site')){
  if(f.endsWith('.html')){
    const html=readFileSync('site/'+f,'utf8')
    assert(html.includes('<html lang="en">') && !/(href|src)="\//.test(html))
    writeFileSync(out+'/'+f,html.replace('<html lang="en">','<html lang="en" data-snapshot>'))
  }else if(/^[a-z]+\.(js|css)$/.test(f))copyFileSync('site/'+f,out+'/'+f)
}
for(const [dir,pattern] of [['lib',/\.(woff2|txt|min\.js)$/],['media',/\.(png|webp)$/]]){
  for(const f of readdirSync('site/'+dir))if(pattern.test(f))copyFileSync('site/'+dir+'/'+f,out+'/'+dir+'/'+f)
}
copyFileSync('site/media/devpost.mp4',out+'/media/devpost.mp4')
const dates=new Set()
for(const k of ['tamakoshi','koshi','karnali','narayani']){
  const path='snapshots/'+k+'.json'
  const data=JSON.parse(readFileSync('site/'+path,'utf8'))
  assert(data.basin===k && data.experimental && !data.uncertainty.calibrated)
  assert(data.history.length===45 && data.history.at(-1).date===data.observations.date)
  assert(Object.keys(data.forecast.members).length===6)
  dates.add(data.target)
  copyFileSync('site/'+path,out+'/'+path)
}
assert.equal(dates.size,1)
console.log('Static research site prepared for',...dates)
