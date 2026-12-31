// Coordinate checks specific to the new frontage, against the game's masks.
const {load}=require('../v084/rides.cjs')
const assert=require('node:assert/strict')
const vm=require('node:vm')
const {world}=load('V09_RC')
const result=vm.runInContext(`(()=>{
 const contours=[[1411.88,964.04],[1413.14,962.58],[1416.62,963.14],[1417.45,969.67],
                 [1416.02,971.86],[1414.38,971.29],[1414.19,967.15],[1411.88,964.04]]
 let samples=0,road=0,blockedGround=0
 for(let x=1411.75;x<1417.5;x+=.25)for(let z=962.5;z<972;z+=.25){
  if(!contains(contours,x,z))continue
  samples++
  const k=roadType(x,z)
  if(k>=0&&k<5)road++
  if(!passable(x,z))blockedGround++
 }
 const gates=[[1395.5,1017,1405.6,1020.3],[1398.15,957.44,1398.9,952.87]]
 const open=gates.map(([a,b,c,d])=>{
  let blockedSteps=0
  for(let i=0;i<=100;i++){
   const x=a+(c-a)*i/100,z=b+(d-b)*i/100
   if(!passable(x,z)||blocked(x,z))blockedSteps++
  }
  return blockedSteps
 })
 return {samples,road,blockedGround,open}
})()`,world)
console.log(JSON.stringify(result))
assert.equal(result.blockedGround,0)
assert.equal(result.road,0)
assert.equal(result.open.reduce((a,b)=>a+b,0),0)
