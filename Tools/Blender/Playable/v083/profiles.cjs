// Complement the 20 live physics runs with an exhaustive sweep of the OSM
// axes and a list of the biggest residual changes. Exclude flight and rails.
const {load}=require('./rides.cjs'),fs=require('node:fs')
const old=load('V082'),current=load('V083')
const rows=[]
for(const [a,b,n,k,mat] of current.spec.region.lines){
 if(['paths','rail','track','motorway'].includes(k)||['ground','grass','gravel'].includes(mat))continue
 const dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz)
 if(L<.01)continue
 const N=Math.ceil(L)
 for(let i=0;i<N;i++){
  const t=(i+.5)/N,x=a[0]+t*dx,z=a[1]+t*dz
  if(x<=1||z<=1||x>=2015||z>=2015)continue
  const get=w=>{
   const y=f=>w.height(x+dx*f/L,z+dz*f/L)
   const left=y(-.5),mid=y(0),right=y(.5)
   const type=w.roadType(x,z)
   return [type,mid,Math.abs(right+left-2*mid)*200,Math.max(Math.abs(right-mid),Math.abs(mid-left)),w.passable(x,z)&&!w.blocked(x,z)]
  }
  rows.push([n||k,x,z,get(old.world),get(current.world)])
 }
}
const road=r=>r[0]>=0&&r[0]<5
const compare=rows.filter(r=>road(r[3])&&road(r[4]))
console.log('Samples',rows.length,'with asphalt/sett/paving in both builds',compare.length)
for(const j of [3,4]){
 const data=compare.map(r=>r[j])
 const delta=data.map(r=>r[2]).sort((a,b)=>a-b)
 const pct=q=>delta[Math.floor(q*delta.length)]
 console.log(j===3?'V082':'V083','mean',delta.reduce((x,y)=>x+y)/delta.length,'p50 p95 p99 max',pct(.5),pct(.95),pct(.99),delta.at(-1),
 'step above .18m',data.filter(r=>r[3]>.18).length,'axis point blocked',data.filter(r=>!r[4]).length)
}
const csv=['osa;X;Z;změna_sklonu_082_pb;změna_sklonu_083_pb;max_krok_083_m;volný_bod']
const sorted=compare.sort((a,b)=>b[4][2]-a[4][2])
for(const [n,x,z,a,b] of sorted.slice(0,40)){
 csv.push([n,x.toFixed(2),z.toFixed(2),a[2].toFixed(3),b[2].toFixed(3),b[3].toFixed(3),b[4]?'ano':'ne'].join(';'))
}
fs.writeFileSync('Saved/Review/profiles.csv','\ufeff'+csv.join('\n')+'\n')
for(const [n,x,z,a,b] of compare)if(!b[4]||b[3]>.18) console.log(n,x.toFixed(2),z.toFixed(2),b[3].toFixed(3),current.world.blocked(x,z),current.world.passable(x,z))
const excluded=['osa;X;Z;vrstva_V082;vrstva_V083;volno_V082;volno_V083']
const status={}
for(const [name,x,z,a,b] of rows){
 if(road(a)&&road(b))continue
 const key=a[0]+' -> '+b[0]
 status[key]=(status[key]||0)+1
 excluded.push([name,x.toFixed(2),z.toFixed(2),a[0],b[0],a[4]?'ano':'ne',b[4]?'ano':'ne'].join(';'))
}
console.log('Outside paired sample',status)
fs.writeFileSync('Saved/Review/excluded.csv','\ufeff'+excluded.join('\n')+'\n')
const added=rows.filter(r=>!road(r[3])&&road(r[4]))
const max=(rs,i)=>Math.max(...rs.map(r=>r[4][i]))
console.log('New samples',added.length,'max pp / step',max(added,2),max(added,3),'blocked',added.filter(r=>!r[4][4]).length)
console.log('All paved samples',rows.filter(r=>road(r[4])).length,'max pp / step',max(rows,2),max(rows,3))
