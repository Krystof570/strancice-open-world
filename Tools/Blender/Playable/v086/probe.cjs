// Reuse the V085 road / collision / CityElefant probe and inspect the V086
// mesh emitted by the actual game builder. No WebGL buffers are required.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const zlib = require('node:zlib');
const [file, output, mode] = process.argv.slice(2);
const older = path.resolve(__dirname, '../v085');
const page = fs.readFileSync(file, 'utf8');
const spec = JSON.parse(page.split('const spec=')[1].split(';')[0]);
const groundCells86 = spec.surface86 && new Uint8Array(zlib.gunzipSync(Buffer.from(spec.surface86.cells,'base64')));
const legacy = new vm.Script(fs.readFileSync(path.join(older,'probe.cjs'),'utf8').replace(
    '{spec,grid,dem,sections,crossings, mode,console,',
    '{spec,grid,dem,sections,crossings, mode,console,groundCells86,'
), {filename:path.join(older,'probe.cjs')});
legacy.runInNewContext({require,Buffer,process,__dirname:older,console,groundCells86});
if(mode==='--markings-only')process.exit(0);
if(!groundCells86)throw Error('Missing compiled terrain layer');

const unzip = s => new Uint8Array(zlib.gunzipSync(Buffer.from(s,'base64'))).buffer;
const grid = unzip(page.split('const grid=await unzip("')[1].split('"')[0]);
const dem = new Uint16Array(unzip(spec.region.raw));
const sections = new Uint16Array(unzip(spec.paving.raw));
const start=page.indexOf('const W=853');
const context = vm.createContext({spec,grid,dem,sections,groundCells86,console});
vm.runInContext('const clamp=(v,l,h)=>Math.max(l,Math.min(v,h));'+
    page.slice(start,page.indexOf('function program(',start)), context);
const result = vm.runInContext(`(()=>{
 const sectors=Array.from({length:441},()=>({
  faces:0,ySamples:0,negativeCover:0,layers:0,visibleArea:0,maxDelta:0,
  maxGroundOvershoot:0,gradeSeams:0
 }));
 const area=([a,,b],[c,,d],[e,,f])=>((c-a)*(f-b)-(d-b)*(e-a))*.5;
 const warnings=[];
 const deckRegions=[[153,574,188,625],[209,1759,325,1837],[1943,1225,1991,1285],[1271,871,1277,890]];
 const separate=(x,z)=>deckRegions.some(([l,t,r,b])=>x>=l&&x<=r&&z>=t&&z<=b);
 let physical=0,paint=0,walls=0;
 const probe={
  quad(){walls++},
  tri(a,b,c,rgb,kind){
   if(kind===0||kind===41){paint++;return}
   const x=(a[0]+b[0]+c[0])/3,z=(a[2]+b[2]+c[2])/3;
   const size=Math.abs(area(a,b,c));
   const bin=sectors[Math.min(20,Math.floor(x/100))+21*Math.min(20,Math.floor(z/100))];
   bin.faces++;physical++;bin.visibleArea+=size;
   if(!Number.isFinite(x+z+a[1]+b[1]+c[1])||!size){bin.negativeCover++;return}
   // Inspect the geometry of every face. The grade sample is systematic
   // within each sector, with every face sampled at both P+R entrances.
   const parking=x>1044&&x<1133&&z>817&&z<924;
   if(bin.faces%6!==1&&!parking)return;
   const y=(a[1]+b[1]+c[1])/3;
   if(onPlatform(x,z)||stepHeight(x,z)!==null){bin.layers++;return}
   if(size>4e-7){
    const type=roadType(x,z);
    if(type<0){bin.negativeCover++;return}
    const diff=Math.abs(y-height(x,z));
    bin.ySamples++;bin.maxDelta=Math.max(bin.maxDelta,diff);
    if(diff>.012){bin.gradeSeams++;if(warnings.length<150)warnings.push({x,z,value:diff,type:'povrch_kolize'})}
    if(!core(x,z)&&!separate(x,z)){
     const gap=groundY86(x,z)-y;
     bin.maxGroundOvershoot=Math.max(bin.maxGroundOvershoot,gap);
     if(gap>.008&&warnings.length<150)warnings.push({x,z,value:gap,type:'teren_nad_povrchem'});
    }
   }
  }
 };
 for(const key of Object.keys(spec.paving.tiles)){
  const i=Number(key)%128,j=Number(key)>>7;
  pave(probe,i*32,j*32);
 }
 return {sectors,warnings,physical,paint,walls};
})()`,context);
fs.writeFileSync(output.replace(/\.json$/,'-surface.json'),JSON.stringify(result));
console.log('Surface mesh',result.physical,'faces,',result.warnings.length,'surface warnings');
