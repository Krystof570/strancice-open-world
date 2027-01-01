// Compare the preserved bridge approach on the real terrain and walking code.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path')
const source=path.resolve(__dirname,'../v086/regress.cjs'),fixture={exports:{}}
vm.runInNewContext(fs.readFileSync(source,'utf8'),{module:fixture,require,__dirname:path.dirname(source),process,Buffer,console})
const a=require('node:assert/strict')
const sample=version=>{
 const {world}=fixture.exports.load(version)
 return vm.runInContext(`(()=>{
  const [[x,z],[a,b]]=spec.region.lines[2902],dx=a-x,dz=b-z,L=Math.hypot(dx,dz),n=Math.ceil(L/.125);
  return [-.21,0,.21].map(side=>Array.from({length:n+1},(_,i)=>{
   const u=x+dx*i/n+dz*side/L,v=z+dz*i/n-dx*side/L
   return [height(u,v),roadType(u,v),passable(u,v)&&!blocked(u,v)]
  }))
 })()`,world)
}
const before=sample('V094'),after=sample('V095')
a.deepEqual(JSON.parse(JSON.stringify(after)),JSON.parse(JSON.stringify(before)))
const grades=after.flatMap(band=>band.slice(1).map((p,i)=>Math.abs(p[0]-band[i][0])))
console.log('PASS bridge approach',after.flat().length,'samples, maximum 0.125 m step [m]',Math.max(...grades))
