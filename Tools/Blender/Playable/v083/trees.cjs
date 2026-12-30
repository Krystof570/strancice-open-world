// Re-evaluate the exact vegetation candidates, including the builder cutoff.
const fs=require('node:fs'),vm=require('node:vm'),{load}=require('./rides.cjs')
const {world}=load('V083')
const file='Saved/Review/auditV083core.json',audit=JSON.parse(fs.readFileSync(file))
world.sites=audit.candidates||audit.trees
const emitted=vm.runInContext(`sites.filter(([x,z])=>{
 let drew=false
 tree({...builder(),box:()=>{drew=true}},x,z,6,0)
 return drew
})`,world)
console.log(world.sites.length,'suspect candidates,',emitted.length,'emitted trunks overlapping pavement')
audit.candidates=world.sites
audit.trees=emitted
fs.writeFileSync(file,JSON.stringify(audit))
