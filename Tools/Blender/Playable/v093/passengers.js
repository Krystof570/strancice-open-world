// Two through passengers use different vestibules while S9 is at the station.
// v is signed transverse distance from the rigid-body centre in metres.
let quick93=null
function exchange93(i){
 if(phase!=='station')return 0
 if(quick93)return quick93[i]*ease(clamp((hold-2.2)/(quick93.duration-2.2),0,1))
 const delay=i*.49
 return ease(clamp((37.4-hold-delay)/5.5,0,1))*ease(clamp((hold-7.5-delay)/5.5,0,1))
}
function riders93(){
 const rows=[]
 for(const i of [0,2]){
  const p=poses[i],d=unit.doors[i][i===0?0:1]
  const f=exchange93(i),v=.79-4.00*f
  const [a,y,b]=local(p,d,v,.55)
  const ground=v< -1.65?platformY(a):y
  const pause=f===0||f===1
  const facing=p[3]+(pause?.91:hold>19?0:Math.PI)
  rows.push({x:a,s:b,h:ground,y:facing,moving:!pause,i,v})
 }
 return rows
}
function callDeparture93(){
 const a=exchange93(0),b=exchange93(2)
 // Give a passenger already outside sufficient time to clear the threshold.
 const duration=4+3.1*Math.max(a,b)
 if(hold>duration){
  quick93={0:a,2:b,duration}
  hold=duration
 }
}
