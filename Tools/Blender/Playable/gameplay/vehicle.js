let lampMesh=null,lastLampKey='',hardBrake=false
const parkingAccess=[[308.5,1199.54],[317.9,1199.54],[327,1199.54],[356,1199.54],[365.2,1199.54]]
function vehicleControls(code){
 const lights=life.state.signals
 if(!drivingNow)return false
 if(code==='KeyL')lights.head=!lights.head
 else if(code==='KeyZ')lights.turn=lights.turn===-1?0:-1
 else if(code==='KeyX')lights.turn=lights.turn===1?0:1
 else if(code==='KeyH')lights.turn=lights.turn===2?0:2
 else return false
 playCue('switch');changedLife();return true
}
function drawCarLights(inView){
 const {head,turn}=life.state.signals
 if(!inView([car.x,height(car.x,car.s)+.65,car.s,3,1.3,3]))return
 if(drivingNow&&camera===1)return
 const lit=turn!==0&&Math.floor(sim*2.7)%2===0
 const key=[car.x,car.s,car.y,head,hardBrake,turn,lit,car.v<-.2].join('/')
 if(key!==lastLampKey){
  const m=builder(), y=bodyHeight(car.x,car.s,car.y)+.035
  const side=Math.cos(car.y),forward=Math.sin(car.y),rot=car.y-Math.PI/2
  const lamp=(u,v,h,w,H,c)=>m.box(car.x+u*forward+v*side,y+h,car.s-u*side+v*forward,.082,H,w,c,rot,31)
  for(const n of [-1,1]){
   lamp(1.985,n*.685,.674,.32,.11,head?0xffeed3:0x9b9e91)
   lamp(-1.966,n*.686,.727,.27,.12,hardBrake?0xff4a39:head?0xc63930:0x6f252b)
   if(lit&&(turn===n||turn===2)){
    lamp(-1.971,n*.843,.749,.135,.093,0xffbb39);lamp(1.989,n*.867,.676,.117,.086,0xffbb39)
   }
  }
  if(car.v<-.2)lamp(-1.968,.47,.74,.12,.08,0xf5ebca)
  lampMesh=m.upload(lampMesh);lastLampKey=key
 }
 display(lampMesh)
}
