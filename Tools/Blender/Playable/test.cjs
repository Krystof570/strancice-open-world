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
