"""Interior animation and materials for the existing packed ČD 471 unit."""
def apply(p):
    p.replace("  const k=stair.up?stair.t:1-stair.t\n  u=stair.side*(9.03-3.49*k)\n  h=1.27+1.27*k;v=.69*Math.sin(Math.PI*k)",
              """   const k=stair.t
  const bottom=[stair.side*9.04,.721,1.27],top=[stair.side*6.37,.721,2.54]
  const enter=stair.up?bottom:top,leave=stair.up?top:bottom
  const finish=[stair.side*(stair.up?5.54:9.03),0,stair.up?2.54:1.27]
  const lerp=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t))
  const point=k<.21?lerp(stair.from,enter,ease(k/.21)):
       k<.81?lerp(enter,leave,(k-.21)/.60):lerp(leave,finish,ease((k-.81)/.19))
  ;[u,v,h]=point""")
    p.replace("function placeRider(){","function placeRider(dt=0){")
    p.replace(" x=a;s=b;eye=y+(seat?1.13:1.602)", """ const goal=seat?1.13:1.602
 rider.bodyEye=Number.isFinite(rider.bodyEye)?response(rider.bodyEye,goal,dt,.13):goal
 x=a;s=b;eye=y+rider.bodyEye""")
    p.replace("r.stair={up:!r.level,t:0,side:Math.sign(r.u)}",
              "r.stair={up:!r.level,t:0,side:Math.sign(r.u),from:[r.u,r.v,r.level?2.54:floorAt(r.u)]}")
    p.replace("q.t=Math.min(1,q.t+dt/1.94)", "q.t=Math.min(1,q.t+dt/2.42)")
    p.replace(" placeRider()\n}\nlet oldText", " placeRider(dt)\n}\nlet oldText")
    start=" for(const [u,l] of seats[i]){\n  const h=l?2.54:.55,sign=u<0?-1:1"
    end=" return m.upload()\n}\nfunction makeRow()"
    p.cut(start,end,''' // Tactile strips and grab rails stay inside the original interior envelope.
 for(const side of [-1,1]){
  const end=side*6.55
  box(end,4.14,.91,.29,.196,.055,0x293f4c)
  cabLabel(m,'2',end,4.151,.876,0,.19,.16,0xeef1e8)
  for(const z of [-1,1]){
   box(side*7.61,1.512,z*.493,1.108,.036,.042,0xd4a933)
   box(side*8.04,1.003,z*.51,.034,1.010,.041,0xc58e22)
   for(let j=0;j<4;j++){
    box(side*(2.5+j*.48),.574,z*.268,.265,.012,.021,0xbeb9a6)
    box(side*(2.5+j*.48),2.564,z*.268,.265,.012,.021,0xbeb9a6)
   }
  }
 }
''')
    p.replace(" level(motor[0].frequency,72+speed*23)",
              " level(motor[0].frequency,44+speed*15.3+Math.max(0,dir*(t-start))*0.0007)")
    p.replace(" level(motor[1],speed>.01?.068:0)",
              " level(motor[1],speed>.01?.05+.031*Math.exp(-speed*.10):0)")
    p.replace("return {station,block,key,use,draw,step:stepTrain,riders93,get inside()",
              """return {station,block,key,use,draw,step:stepTrain,riders93,experiencePassengers(){
 if(!rider)return []
 const i=rider.i,l=rider.level,px=poses[i]
 return [-2.428,2.428].flatMap((pos,k)=>{
  if(Math.abs(rider.u-pos)<1.02&&rider.seat)return []
  const [a,h,b]=local(px,pos,k?.766:-.766,l?2.54:.55)
  return [{x:a,s:b,h,y:px[3]+Math.PI/2,index:k+i,seated:true,fixed:true}]
 })
},get inside()""")
