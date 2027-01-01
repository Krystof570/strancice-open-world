// South entrance by the shelter, reference 0039_0246–0247.
 // The existing accessible strip between the lift, curb and station remains open.
 model('south-lift-cycle-stands',914.13,884.22,-.39,height(914.13,884.22),({part,box,ground,solid,m,at})=>{
  part('rack')
  for(let i=0;i<5;i++){
   const x=(i-2)*.303,d=.31,y1=ground(x,-d),y2=ground(x,d),y=Math.max(y1,y2)+.55
   const [a,z]=at(x,-d),[b,s]=at(x,d)
   m.beam([a,z,y+height(914.13,884.22)],[b,s,y+height(914.13,884.22)],.032,.034,0x939797,47)
   for(const [t,h] of [[-d,y1],[d,y2]])box(x,(h+y)*.5,t,.036,y-h,.036,0x898c8b,'metal')
  }
  solid(0,0,1.33,.68)
 })

 // The documented southern noise screen continues east from the bridge.
 // x/z follow the wall on orthophoto. Height and panel colours come from 0039_0243–0247.
 {
  const edges=[[912.79,881.56],[930.8,881.72],[942.2,882.00],
               [957.7,882.25],[970.0,882.30],[982.65,882.60],[991.8,882.88]]
  for(let i=1;i<edges.length;i++){
   const [x,z]=edges[i-1],[a,b]=edges[i],w=Math.hypot(a-x,b-z),yaw=Math.atan2(b-z,a-x)
   const Y=height(x,z)
   model('station-screen-'+i,x,z,yaw,Y,({part,box,face,solid,ground})=>{
    const n=Math.ceil(w/2.95),span=w/n,level=t=>ground(t,0)
    part('concrete-plinth')
    for(let j=0;j<n;j++){
     const l=j*span,r=l+span,h=level(l),H=level(r)
     for(const side of [-.123,.123])
      face('base',0x96948a,[l,h-.06,side],[l,h+.37,side],[r,H+.37,side],[r,H-.06,side])
     face('base',0xa8a399,[l,h+.37,-.123],[l,h+.37,.123],[r,H+.37,.123],[r,H+.37,-.123])
    }
    part('painted-panels')
    for(let j=0;j<n;j++){
     const l=j*span+.028,r=(j+1)*span-.028,h=level(l),H=level(r)
     const c=i===1&&j<3?[0x486f4d,0x56905b,0xb1a347][j]:0x88aa8a
     for(const side of [-.09,.09])
      face('render',c,[l,h+.36,side],[l,h+2.35,side],[r,H+2.35,side],[r,H+.36,side])
     face('metal',0x646862,[l,h+2.35,-.1],[l,h+2.35,.1],[r,H+2.35,.1],[r,H+2.35,-.1])
     const t=j*span,g=level(t)
     box(t,g+1.16,0,.104,2.38,.233,0x65706b,'metal')
    }
    solid(w*.5,0,w,.26)
   })
  }
 }
 district(921.4,890.2,8,m=>{
  const a=[917.8,891.1],b=[924.82,887.97],c=[925.66,889.71],d=[918.68,892.8]
  const line=(u,v)=>[u[0]*v+u[1]*(1-v),u[2]*v+u[3]*(1-v)]
  for(const [p,q] of [[a,b],[b,c],[c,d],[d,a]])ribbon(m,p,q,.085,0xc0ad5a,0,.014)
  for(let i=1;i<5;i++){
   const v=i/5,w=(i-.75)/5
   ribbon(m,line([a[0],b[0],a[1],b[1]],v),line([d[0],c[0],d[1],c[1]],w),.085,0xc0ad5a,0,.014)
  }
 })
