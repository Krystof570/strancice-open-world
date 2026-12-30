// Offline deterministic steering runs through the actual physics in both HTML files.
// A car must advance from rest under throttle. No position overrides during a drive.
const fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib')
function load(version){
 const page=fs.readFileSync('Saved/Review/Strancice_'+version+'.html','utf8')
 const spec=JSON.parse(page.split('const spec=')[1].split(';')[0])
 const unzip=b=>Uint8Array.from(zlib.gunzipSync(Buffer.from(b,'base64'))).buffer
 const grid=unzip(page.split('const grid=await unzip("')[1].split('"')[0])
 const dem=new Uint16Array(unzip(spec.region.raw)),sections=spec.paving&&new Uint16Array(unzip(spec.paving.raw))
 const world=vm.createContext({grid,spec,dem,sections,capture84:global.capture84,console,Math})
 const segment=(a,b)=>{const i=page.indexOf(a);if(i<0)throw Error(a);return page.slice(i,page.indexOf(b,i))}
 vm.runInContext('const clamp=(v,l,h)=>Math.max(l,Math.min(v,h));'+segment('const W=853','function program(')+segment('function driving(','if(typeof module'),world)
 if(spec.paving)vm.runInContext(`
 const noop=()=>{},document={createElement:()=>({getContext:()=>({fillText:noop,getImageData:()=>({data:[]})})})}
 const builder=()=>({module:noop,box:noop,tri:noop,quad:noop,beam:noop,upload:noop})
 for(const tile of buckets.values())verges(builder(),tile,true)
 `+segment('const districts=[]','const lifts=spec.lifts')+
 segment('// Local details in the original metric frame.',version==='V083'||version==='V084A'?'const train=await':' jump(0);quality(1);begin();'),world)
 return {world,spec}
}
module.exports={load}
