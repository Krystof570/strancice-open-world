// One wallet and one inventory. A basket holds requests until an atomic sale.
const boxCapacity = [24,36,60]
const taskList = {
  parcel:{title:'Zásilka na Revoluční', reward:85, steps:['Doruč zásilku ke službám v potravinách.']},
  clean:{title:'Úklid čekárny', reward:55, steps:['Sesbírej tři papírky v čekárně.','Nahlas úklid u služeb.']},
  stock:{title:'Doplnění regálu', reward:70, steps:['Vyzvedni přepravku v zadní části prodejny.','Přenes přepravku k regálu s občerstvením.','Nahlas doplnění u pokladní.']}
}
function createLife(market){
  const maxStock = 10
  const stores = market.stores
  const goods = market.goods
  const total = a=>a.reduce((n,x)=>n+x,0)
  const row = value=>goods.map(()=>value)
  const assortment = (id,quantity)=>row(0).map((_,i)=>stores[id].stock.includes(i)?quantity:0)
  const count = (n,limit)=>Number.isInteger(n)&&n>=0&&n<=limit
  const vector = (a,size,limit)=>Array.isArray(a)&&a.length===size&&a.every(n=>count(n,limit))
  const fresh = pocket => ({
    store:stores.map((_,id)=>assortment(id,maxStock)),
    basket:stores.map(()=>row(0)),
    quick:[0,3,4], stash:row(0), capacity:boxCapacity.find(cap=>cap>=total(pocket.counts))??60,
    receipt:null, job:null, done:[], stockClock:0, signals:{head:false,turn:0}
  })
  let state=fresh(market.state)
  function validReceipt(r){
    if(r===null)return true
    if(!r||!count(r.store,stores.length-1)||!vector(r.lines,goods.length,12)||!r.lines.some(Boolean)||!count(r.day,6)||!count(r.minute,1439))return false
    return r.total===r.lines.reduce((cost,q,i)=>cost+q*goods[i].price,0)&&
      r.lines.every((q,i)=>!q||stores[r.store].stock.includes(i))
  }
  function valid(saved,pocket){
    if(!saved||!boxCapacity.includes(saved.capacity)||total(pocket.counts)>saved.capacity||
       !vector(saved.stash,goods.length,12)||total(saved.stash)>24||!vector(saved.quick,3,goods.length-1)||new Set(saved.quick).size!==3||
       !Number.isFinite(saved.stockClock)||saved.stockClock<0||saved.stockClock>=50||
       !Array.isArray(saved.done)||saved.done.length>Object.keys(taskList).length||
       new Set(saved.done).size!==saved.done.length||!saved.done.every(id=>typeof id==='string'&&Object.hasOwn(taskList,id))||
       !saved.signals||typeof saved.signals.head!=='boolean'||![-1,0,1,2].includes(saved.signals.turn)||
       !validReceipt(saved.receipt))return false
    for(const [key,limit] of [['store',maxStock],['basket',12]]){
      const matrix=saved[key]
      if(!Array.isArray(matrix)||matrix.length!==stores.length||
         !matrix.every((a,id)=>vector(a,goods.length,limit)&&a.every((q,i)=>!q||stores[id].stock.includes(i))))return false
    }
    const job=saved.job
    return job===null||Boolean(job&&typeof job.id==='string'&&Object.hasOwn(taskList,job.id)&&!saved.done.includes(job.id)&&
      count(job.progress,job.id==='clean'?7:job.id==='stock'?2:0)&&
      (job.id!=='stock'||saved.done.length>0))
  }
  function restore(saved){
    state=saved===undefined?fresh(market.state):JSON.parse(JSON.stringify(saved))
  }
  function transfer(i,putAway){
    if(!count(i,goods.length-1))return 'Neznámý předmět.'
    const source=putAway?market.state.counts:state.stash
    const target=putAway?state.stash:market.state.counts
    if(!source[i])return 'Předmět tu není.'
    if(target[i]>=12||total(target)>=(putAway?24:state.capacity))return 'Úložný prostor je plný.'
    source[i]--;target[i]++
    return ''
  }
  function available(id,i){return state.store[id][i]-state.basket[id][i]}
  function pick(id,i,hour){
    if(!market.open(id,hour))return 'Prodej je zavřený. Košík můžeš odložit.'
    if(!stores[id].stock.includes(i)||available(id,i)<=0)return 'Další kus zatím na regálu není.'
    if(total(state.basket[id])>=12)return 'Košík má místo na 12 kusů.'
    state.basket[id][i]++
    return ''
  }
  function remove(id,i){if(state.basket[id][i]>0)state.basket[id][i]--}
  function checkout(id,hour){
    const order=state.basket[id]
    if(!total(order))return 'Košík je prázdný.'
    if(!market.open(id,hour))return 'Pokladna je zavřená. Zboží můžeš odložit.'
    if(order.some((q,i)=>q>state.store[id][i]))return 'Změnila se dostupnost. Uprav košík.'
    const price=order.reduce((n,q,i)=>n+q*goods[i].price,0)
    const result=market.purchase(id,order,hour,state.capacity)
    if(result)return result
    state.receipt={store:id,lines:[...order],total:price,day:market.state.day,minute:Math.floor(hour*60)}
    state.store[id]=state.store[id].map((q,i)=>q-order[i])
    state.basket[id]=row(0)
    return ''
  }
  function tick(dt){
    state.stockClock+=dt
    if(state.stockClock<50)return
    state.stockClock-=50
    state.store=state.store.map((r,id)=>r.map((q,i)=>stores[id].stock.includes(i)?Math.min(maxStock,q+2):0))
  }
  function begin(id){
    if(typeof id!=='string'||state.job||state.done.includes(id)||!Object.hasOwn(taskList,id)||(id==='stock'&&!state.done.length))return false
    state.job={id,progress:0}
    return true
  }
  function progress(action,room,index){
    const job=state.job
    if(!job)return ''
    if(job.id==='clean'&&room==='station'&&action==='collect'&&count(index,2)){
      const bit=1<<index
      if(job.progress&bit)return ''
      job.progress|=bit
      return job.progress===7?'Čekárna je čistá. Nahlas hotovou práci u služeb.':'Papírek sebraný.'
    }
    if(job.id!=='stock'||room!=='shop')return ''
    if(job.progress===0&&action==='crate'){job.progress=1;return 'Neseš přepravku k regálu s občerstvením.'}
    if(job.progress===1&&action==='stock'){
      job.progress=2
      state.store[1]=assortment(1,maxStock)
      return 'Regál je doplněný. Nahlas hotovou práci u pokladní.'
    }
    return ''
  }
  function finish(room){
    const job=state.job
    if(!job)return 0
    const eligible=(room==='shop'&&(job.id==='parcel'||job.id==='stock'&&job.progress===2))||
      room==='station'&&job.id==='clean'&&job.progress===7
    if(!eligible)return 0
    const reward=taskList[job.id].reward
    market.credit(reward)
    state.done.push(job.id)
    state.job=null
    if(state.done.length>=2&&state.capacity<36)state.capacity=36
    return reward
  }
  return {get state(){return state},restore,valid,transfer,pick,remove,available,checkout,tick,begin,progress,finish,
    resetBasket:id=>{state.basket[id]=row(0)},total,
    setCapacity(n){if(boxCapacity.includes(n)&&n<=(state.done.length>=2?36:24)&&n>=total(market.state.counts))state.capacity=n},
    setQuick(slot,index){
      if(!count(slot,2)||!count(index,goods.length-1))return
      const old=state.quick.indexOf(index)
      if(old>=0)state.quick[old]=state.quick[slot]
      state.quick[slot]=index
    }}
}
