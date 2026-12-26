import {copyFileSync, mkdirSync} from 'node:fs'
mkdirSync('site/lib', {recursive:true})
for(const name of ['three.module.min.js','three.core.min.js'])
  copyFileSync('node_modules/three/build/'+name, 'site/lib/'+name)
copyFileSync('node_modules/three/LICENSE','site/lib/three.txt')
for(const font of ['dm-sans','fraunces']){
  const dir='node_modules/@fontsource-variable/'+font
  copyFileSync(dir+'/LICENSE','site/lib/'+font+'.txt')
  for(const style of font==='fraunces'?['normal','italic']:['normal'])
    copyFileSync(dir+'/files/'+font+'-latin-wght-'+style+'.woff2','site/lib/'+font+'-'+style+'.woff2')
}
