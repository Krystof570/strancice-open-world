// Adapt only fictional prices, hunger effects, opening windows and a pocket budget.
// Calendar changes on natural midnight. Moving the graphics slider grants no cash.
function makeMarket(rules){
 const {goods,stores}=rules
 const fresh=()=>({cash:rules.initial,full:58,counts:goods.map(()=>0),day:0,weekSeconds:0})
 let state=fresh()
 const valid=v=>v&&Number.isSafeInteger(v.cash)&&v.cash>=0&&v.cash<=1000000&&
  Number.isFinite(v.full)&&v.full>=0&&v.full<=100&&Number.isInteger(v.day)&&v.day>=0&&v.day<7&&
  Number.isFinite(v.weekSeconds)&&v.weekSeconds>=0&&v.weekSeconds<10080&&
  Array.isArray(v.counts)&&v.counts.length===goods.length&&v.counts.every(n=>Number.isInteger(n)&&n>=0&&n<=12)
 function restore(v){
  if(v===undefined){state=fresh();return}
  if(!valid(v))throw Error('Neplatný batoh')
  const {cash,full,day,weekSeconds,counts}=v
  state={cash,full,day,weekSeconds,counts:[...counts]}
 }
 function tick(dt,midnight){
  if(midnight)state.day=(state.day+1)%7
  state.full=Math.max(0,state.full-dt/18)
  state.weekSeconds+=dt
  if(state.weekSeconds>=10080){
   state.weekSeconds-=10080
   state.cash=Math.min(1000000,state.cash+rules.allowance)
   return true
  }
  return false
 }
 const hours=id=>stores[id].week[state.day]
 const open=(id,hour)=>hours(id).some(([a,b])=>hour*60>=a&&hour*60<b)
 function buy(id,index,hour){
  const item=goods[index]
  if(!item||!stores[id]?.stock.includes(index))return 'Tady zboží nenajdeš.'
  if(!open(id,hour))return 'Teď je zavřeno.'
  if(state.cash<item.price)return 'Na nákup nemáš dost peněz.'
  if(state.counts[index]>=12)return 'Od jednoho zboží uneseš nejvýše 12 kusů.'
  state.counts[index]++;state.cash-=item.price
  return ''
 }
 function eat(index){
  if(!state.counts[index])return 'Tohle v batohu nemáš.'
  if(state.full>=99.99)return 'Už máš plné břicho.'
  state.counts[index]--;state.full=Math.min(100,state.full+goods[index].food)
  return ''
 }
 return {get state(){return state},goods,stores,hours,valid,restore,open,tick,buy,eat}
}
