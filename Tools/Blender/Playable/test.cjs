const fs=require('fs'),assert=require('node:assert/strict')
const track=JSON.parse(fs.readFileSync('Saved/Walk/track.json'))
const html=fs.readFileSync('Saved/Review/Strancice_V076_prochazka.html','utf8')
const grid=require('zlib').gunzipSync(Buffer.from(html.split("unzip('")[2].split("'")[0],'base64'))
const field=new Int16Array(grid.buffer,grid.byteOffset,969*853)
const clear=(x,s)=>x>641&&x<1045&&s>744&&s<1204&&!grid[field.byteLength+Math.round((s-732)*8)*3409+Math.round((x-630)*8)]
function height(x,s){
 let u=(x-630)*2,v=(s-732)*2,a=Math.floor(u),b=Math.floor(v),i=b*853+a
 u-=a;v-=b
 return ((1-v)*((1-u)*field[i]+u*field[i+1])+v*((1-u)*field[i+853]+u*field[i+854]))*.001
}
const d=require('./drive.js')(track,clear,height),car=d.spawn()
for(let i=0;i<track.length;i++)assert(d.fit(d.spawn(i)),String(i))
assert(!d.fit({...car,x:810,s:1145}))
d.advance(car,1,0,false,.5);assert(car.v>0)
d.advance(car,0,0,true,.4);assert(!car.v)
d.advance(car,-1,0,false,.3);assert(car.v<0)
Object.assign(car,d.spawn())
let laps=0,off=0
for(let t=0;t<18000;t++){
 const prev=car.i
 assert(d.follow(car,4.6,1/30),'collision '+JSON.stringify(car))
 if(prev>500&&car.i<10)laps++
 off=Math.max(off,d.near(car.x,car.s)[1])
}
console.log({laps,off,car});assert(laps>=3)
// Run the same traffic update as the game without a DOM or a GPU.
const code=fs.readFileSync(__dirname+'/game.js','utf8').split('function drawActors')[0]
const spec=JSON.parse(fs.readFileSync('Saved/Review/Strancice_V077.html','utf8').split('const spec=')[1].split(';')[0])
const world=Function('spec','driving','clear','height',`
 let x=930,s=980,deck=null,flight=0,dirty=false,profile=1,ranges=[56,78]
 const $=()=>({getContext:()=>null})
 ${code}
 return {car,traffic,walkers,tick,activeCars,activeWalkers,pedestrian}
`)(spec,require('./drive.js'),clear,height)
let stopped=false,resumed=false,crossed=false
const first=world.traffic[0]
Object.assign(world.car,d.spawn(62))
for(let i=0;i<3600;i++){
 if(i===240)Object.assign(world.car,{x:930,s:980})
 world.tick(1/30,0,0)
 if(i===230)stopped=first.v===0&&first.i>45&&first.i<62
 if(i===350)resumed=first.v>2
 if(world.walkers[0].d>70)crossed=true
 for(const c of world.activeCars()){
   assert(d.fit(c))
   assert(Math.hypot(c.x-world.car.x,c.s-world.car.s)>=4.64)
   for(const p of world.activeWalkers()){
     const pt=world.pedestrian(p)
     assert(Math.hypot(c.x-pt.x,c.s-pt.s)>=2.34)
   }
 }
}
console.log({stopped,resumed,crossed})
assert(stopped&&resumed&&crossed)
