function paintMap(){
 const map=$('map-view'),ctx=map.getContext('2d'),scale=map.width/2016
 if(!mapBackground){
  ctx.fillStyle='#203932';ctx.fillRect(0,0,map.width,map.height)
  ctx.save();ctx.scale(scale,scale)
  for(const [p,t] of geoData.cover){
   ctx.fillStyle=t==='farmland'?'#3a4936':t==='industrial'?'#364445':'#2d503b'
   ctx.beginPath();for(const a of p)ctx.lineTo(...a);ctx.fill()
  }
  ctx.fillStyle='#80999a'
  for(const [p] of geoData.homes){
   ctx.beginPath();for(const a of p)ctx.lineTo(...a);ctx.fill()
  }
  for(const [a,b,,k] of geoData.lines){
   ctx.strokeStyle=k==='rail'?'#dbb388':k==='paths'?'#77958a':'#abbbab'
   ctx.lineWidth=k==='tertiary'?6:k==='rail'?2:3
   ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.stroke()
  }
  for(const p of geoData.ponds){
   ctx.fillStyle='#5094ae';ctx.beginPath();for(const a of p)ctx.lineTo(...a);ctx.fill()
  }
  ctx.beginPath();for(const a of spec.route)ctx.lineTo(...a)
  ctx.strokeStyle='#c8fd81';ctx.lineWidth=7;ctx.closePath();ctx.stroke()
  ctx.restore()
  mapBackground=ctx.getImageData(0,0,map.width,map.height)
 }
 ctx.putImageData(mapBackground,0,0)
 const goal=places[waypoint]
 function dot(a,b,r,c){ctx.beginPath();ctx.fillStyle=c;ctx.arc(a*scale,b*scale,r,0,7);ctx.fill()}
 places.forEach(([,a,b])=>dot(a,b,4,'#fbfff4'))
 dot(car.x,car.s,8,'#48a8fb')
 if(goal)dot(goal[1],goal[2],13,'#ffb854')
 ctx.save();ctx.translate(x*scale,s*scale);ctx.rotate(yaw)
 ctx.beginPath();ctx.moveTo(0,-18);ctx.lineTo(13,13);ctx.lineTo(0,7);ctx.lineTo(-13,13);ctx.closePath()
 ctx.fillStyle='#d5fe89';ctx.fill();ctx.strokeStyle='#173335';ctx.lineWidth=3;ctx.stroke()
 ctx.restore()
 ctx.fillStyle='#0c201cd9';ctx.fillRect(12,12,365,45)
 ctx.font='25px system-ui';ctx.fillStyle='white';ctx.fillText('↑ S   ·   '+Math.round(x)+' E   '+Math.round(s)+' J   /   m',25,44)
 map.setAttribute('aria-label','Strančice 2 016 m · '+(goal?goal[0]:'bez cíle'))
}
