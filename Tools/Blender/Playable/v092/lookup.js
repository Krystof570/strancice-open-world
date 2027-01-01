const layers=spec.paving.tiles
// Each tile is indexed once on first use. Preserve the existing triangle order,
// including overlaps, so rendering and collision keep the same material owner.
const surfaceRuns=new Map()
function surfaceCells(tile){
 let cells=surfaceRuns.get(tile)
 if(cells)return cells
 const [start,count]=layers[tile]
 cells=new Array(64)
 for(let j=start;j<start+count*7;j+=7){
  if(sections[j]===8||sections[j]===9)continue
  const p=sections[j+1],q=sections[j+2],r=sections[j+3],s=sections[j+4],t=sections[j+5],v=sections[j+6]
  for(let z=Math.min(q,s,v)>>11;z<=Math.max(q,s,v)>>11;z++){
   for(let x=Math.min(p,r,t)>>11;x<=Math.max(p,r,t)>>11;x++){
    const i=x+z*8
    ;(cells[i]??=[]).push(j)
   }
  }
 }
 surfaceRuns.set(tile,cells)
 return cells
}