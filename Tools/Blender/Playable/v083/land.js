let overD1=false
const decks=[[268.055,1791.355,33.21],[264.875,1806.085,33.24]].map(([a,b,y])=>{
 const theta=Math.atan2(13.77,33.21)
 return {a,b,y,c:Math.cos(theta),d:Math.sin(theta)}
})
function upperD1(x,z,l){
 const t=(x-l.a)*l.c+(z-l.b)*l.d
 const f=clamp((Math.abs(t)-22)/32,0,1)
 const y=l.y-t*.005
 return y+(earth(x,z)+roadTop-y)*f*f*(3-2*f)
}
function deckD1(x,z,dir){
 if(x<209||x>325||z<1760||z>1836)return null
 for(const l of decks){
  const u=(x-l.a)*l.c+(z-l.b)*l.d,w=(z-l.b)*l.c-(x-l.a)*l.d
  if(Math.abs(w)>5.44||Math.abs(u)>54)continue
  if(dir!=null?Math.abs(Math.sin(dir)*l.c-Math.cos(dir)*l.d)<.63:Math.abs(u)<10)return null
  return upperD1(x,z,l)
 }
 return null
}
function bodyHeight(x,z,dir){
 const top=deckD1(x,z,dir)
 if(top!=null)return top
 return height(x,z)
}
function stepHeight(x,z){
 if(x>209&&x<325&&z>1760&&z<1836){
  const elevated=deckD1(x,z,Math.PI/2)
  if(elevated!==null&&(overD1||Math.abs((x-267)*.975+(z-1798)*.224)>10))return elevated
 }
 return null
}
function plantSite(a,b){
 return passable(a,b)&&!overlapsPaving(a,b,1,0,.33,.33)&&!railSample(a,b,2.52)
}
function grove(m,a,b,h,i){
 for(const [x,z] of [[a,b],[a+2,b-2],[a-2,b+2],[a+3,b+2],[a-4,b-2]]){
  if(plantSite(x,z)){tree(m,x,z,h,i);return}
 }
}
