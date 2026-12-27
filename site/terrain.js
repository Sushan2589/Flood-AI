import * as T from './lib/three.module.min.js'

export async function build(host,base,sites){
  const height=new Image()
  height.src='./media/height.png'
  await height.decode()
  const sampler=document.createElement('canvas')
  sampler.width=height.width;sampler.height=height.height
  const ctx=sampler.getContext('2d')
  ctx.drawImage(height,0,0)
  const pixels=ctx.getImageData(0,0,height.width,height.height).data
  const z=(u,v)=>pixels[4*(Math.round(u*(height.width-1))+height.width*Math.round(v*(height.height-1)))]/255*.92
  const small=host.clientWidth<620
  const renderer=new T.WebGLRenderer({antialias:!small})
  renderer.setPixelRatio(Math.min(devicePixelRatio,small?1:1.5))
  renderer.setClearColor(0x16332f)
  host.append(renderer.domElement)
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(42,1,.1,90)
  const geometry=new T.PlaneGeometry(10,6.0083,small?128:288,small?78:172)
  const p=geometry.attributes.position
  for(let i=0;i<p.count;i++)p.setZ(i,z(p.getX(i)/10+.5,.5-p.getY(i)/6.0083))
  const tex=new T.CanvasTexture(base)
  tex.colorSpace=T.SRGBColorSpace
  const ground=new T.Mesh(geometry,new T.MeshBasicMaterial({map:tex,side:T.DoubleSide}))
  scene.add(ground)
  const markers=sites.map(([x,y])=>{
    const obj=new T.Mesh(new T.SphereGeometry(.096,12,10),new T.MeshBasicMaterial({depthTest:false}))
    obj.renderOrder=2
    obj.position.set(x*10-5,(.5-y)*6.0083,z(x,y)+.1)
    scene.add(obj)
    return obj
  })
  let yaw=0,pitch=.78,index=0,zoom=1,id=0
  const center=new T.Vector3(),target=new T.Vector3()
  const staticMode=matchMedia('(prefers-reduced-motion: reduce)').matches
  function render(){
    cancelAnimationFrame(id)
    center.lerp(target,staticMode?1:.16)
    const r=10/zoom
    camera.position.set(Math.sin(yaw)*Math.cos(pitch)*r,-Math.cos(yaw)*Math.cos(pitch)*r,Math.sin(pitch)*r).add(center)
    camera.up.set(0,0,1);camera.lookAt(center)
    renderer.render(scene,camera)
    if(center.distanceTo(target)>.002)id=requestAnimationFrame(render)
  }
  const observer=new ResizeObserver(()=>{
    const w=host.clientWidth,h=host.clientHeight
    if(!w||!h)return
    camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h)
    render()
  })
  observer.observe(host)
  renderer.domElement.onpointerdown=e=>renderer.domElement.setPointerCapture(e.pointerId)
  renderer.domElement.onpointermove=e=>{
    if(!renderer.domElement.hasPointerCapture(e.pointerId))return
    yaw-=e.movementX*.009;pitch=T.MathUtils.clamp(pitch+e.movementY*.007,.25,1.54);render()
  }
  return {
    move(i,value){
      index=i;zoom=value
      target.copy(markers[index].position).multiplyScalar(1-1/zoom)
      markers.forEach((m,j)=>{m.material.color.set(j===i?0xbd2516:0xfff9cb);m.scale.setScalar((j===i?1.6:1)/Math.sqrt(zoom))})
      render()
    },
    reset(){yaw=0;pitch=.78},
    dispose(){
      observer.disconnect();cancelAnimationFrame(id)
      for(const mesh of scene.children){mesh.geometry.dispose();mesh.material.dispose()}
      tex.dispose();renderer.dispose()
    }
  }
}
