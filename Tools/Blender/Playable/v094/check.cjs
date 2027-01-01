const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const page=v=>fs.readFileSync('Saved/Review/Strancice_V'+v+'.html','utf8')
const old=page('093'),now=page('094')
for(const key of ['const spec=','const grid=await unzip(','const train=await (async function(unit,line){']){
 const part=text=>key.startsWith('const train=')?text.slice(text.indexOf(key),text.indexOf(' jump(0);quality(2);begin();')):text.split(key)[1].split('\n')[0]
 assert(part(old).length>1000&&part(old)===part(now).replace(",$('market')]","]"),key)
}
console.log('PASS unchanged geography, collision grid and train logic except modal mute')
const src=now.slice(now.indexOf('function makeMarket('),now.indexOf("const saveKey='strancice-play-v094'"))
vm.runInNewContext(src+`
assert.equal(market.state.cash,300)
let checks=0
for(let d=0;d<7;d++){
 for(let m=0;m<1440;m++){
  const h=m/60
  assert.equal(market.open(0,h),d<5&&h>=6&&h<18)
  assert.equal(market.open(1,h),h>=(d===6?8:7)&&h<21)
  checks+=2
 }
 market.tick(.1,true)
}
assert.equal(market.state.day,0)
assert(market.buy(0,1,9)&&market.buy(0,0,18)&&market.eat(0))
assert.equal(market.state.cash,300)
for(let i=0;i<12;i++)assert.equal(market.buy(0,0,7),'')
assert(market.buy(0,0,7))
assert.equal(market.state.cash,252)
for(let i=0;i<4;i++)assert.equal(market.buy(0,4,8),'')
assert(market.buy(0,4,8))
assert.equal(market.state.cash,16)
assert.equal(market.eat(4),'')
assert.equal(market.eat(4),'')
assert(market.eat(4))
assert.equal(market.state.full,100)
const snapshot=JSON.parse(JSON.stringify(market.state))
for(const invalid of [{cash:-5},{cash:1.75},{counts:[1]},{counts:[0,0,0,0,13]},{full:101},{day:7},{weekSeconds:NaN}]){
 assert.throws(()=>market.restore({...snapshot,...invalid}))
 assert.deepEqual(market.state,snapshot)
}
market.restore(snapshot)
snapshot.counts[0]=0
assert.equal(market.state.counts[0],12)
let pays=0
for(let n=0;n<100800;n++)if(market.tick(.1,false))pays++
assert(pays===1&&market.state.cash===216&&market.state.full===0)
market.restore()
assert(market.state.cash===300&&market.state.counts.every(n=>n===0))
console.log('PASS',checks,'shop minutes, 7 rollovers, closed and stock guards, funds, 12-item cap, food, 7 invalid states, allowance and reset')
`,{console,assert})
