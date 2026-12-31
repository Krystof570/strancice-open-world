// Fixed world-space eye height, computed once from the V085 game.
const fs = require('node:fs');
const vm = require('node:vm');
const zlib = require('node:zlib');
const [file,viewsPath] = process.argv.slice(2);
const page = fs.readFileSync(file,'utf8');
const spec = JSON.parse(page.split('const spec=')[1].split(';')[0]);
const unzip = encoded => new Uint8Array(zlib.gunzipSync(Buffer.from(encoded,'base64'))).buffer;
const grid = unzip(page.split('const grid=await unzip("')[1].split('"')[0]);
const dem = new Uint16Array(unzip(spec.region.raw));
const sections = new Uint16Array(unzip(spec.paving.raw));
const rows = JSON.parse(fs.readFileSync(viewsPath,'utf8'));
const context = vm.createContext({spec,grid,dem,sections,rows});
const start=page.indexOf('const W=853');
const elevations=vm.runInContext('const clamp=(v,l,h)=>Math.max(l,Math.min(v,h));'+
    page.slice(start,page.indexOf('function program(',start))+
    `Object.fromEntries(rows.map(([,,,mode,x,z,lookX,lookZ,,alt])=>{
        if(mode!=='řidič')return [[x,z],height(x,z)+1.72+alt];
        const yaw=Math.atan2(lookX-x,z-lookZ);
        const a=x+1.92*Math.sin(yaw),b=z-1.92*Math.cos(yaw);
        return [[x,z],Math.max(height(a,b)+1.15,bodyHeight(x,z,yaw)+1.23)];
     }))`, context);
console.log(JSON.stringify(elevations));
