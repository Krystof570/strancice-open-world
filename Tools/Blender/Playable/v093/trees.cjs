// Verify actual generated tree geometry, ground clearance and finite attributes.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path')
const source=path.resolve(__dirname,'../v086/regress.cjs'),fixture={exports:{}}
vm.runInNewContext(fs.readFileSync(source,'utf8'),{module:fixture,require,__dirname:path.dirname(source),process,Buffer,console})
const {world:w}=fixture.exports.load(process.argv[2]||'V093')
w.assert=require('node:assert/strict')
vm.runInContext(`
let seen=0, trees=0, tufts=0, minClear=Infinity
for(const tile of buckets.values())for(const p of tile.orchard||[]){
 let quads=0
 const check=(...a)=>assert(a.flat().every(Number.isFinite))
 garden93({
  tri(...a){check(...a);if(a.at(-1)===55)tufts++},
  quad(...a){check(...a);if(a.at(-1)===54)quads++}
 },{orchard:[p]},true)
 seen++
 if(quads){
  trees++
  const [a,b]=p
  assert(passable(a,b)&&!blocked(a,b)&&!overlapsPaving(a,b,1,0,.42,.42))
  minClear=Math.min(minClear,railAt(a,b)[0])
  assert.equal(quads,36)
 }
}
console.log({seen,trees,grassTriangles:tufts,minRailDistance:minClear})
assert(seen===spec.green93.length&&trees>0&&tufts>0&&minClear>3.1)
`,w)
