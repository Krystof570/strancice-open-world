const fs = require('node:fs')
const assert = require('node:assert/strict')
const zlib = require('node:zlib')
const page = fs.readFileSync(process.argv[2], 'utf8')
const rail = page.split('const train=await (async function(unit,line){')[1]
const start = rail.indexOf('})({"doors"') + 3
const end = rail.indexOf('},[[',start)+1
const unit = JSON.parse(rail.slice(start,end))
const bytes = zlib.gunzipSync(Buffer.from(unit.raw,'base64'))
let triangles = 0
for(const key of ['body0','body1','body2']){
 const [offset,length]=unit.ranges[key]
 assert.equal(length%3,0)
 let glass=0
 for(let v=offset;v<offset+length;v+=3){
  const k=[0,1,2].map(n=>bytes[(v+n)*10+9])
  assert(k.every(n=>n===k[2]), `Mixed material in ${key} at ${v}`)
  glass+=Number(k[2]===1)
 }
 console.log(key,'opaque',length/3-glass,'glass',glass)
 triangles+=length/3
}
assert(page.includes("const ranges=coachRanges.get(mesh)"))
console.log('For the three outward body meshes:',2*triangles,'before,',triangles,'after.')
