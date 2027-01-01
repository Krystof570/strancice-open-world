 function purchase(id,order,hour,capacity){
  if(!stores[id]||!Array.isArray(order)||order.length!==goods.length||
     !order.every((n,i)=>Number.isInteger(n)&&n>=0&&n<=12&&(!n||stores[id].stock.includes(i))))
    return 'Neplatný obsah košíku.'
  if(!open(id,hour))return 'Teď je zavřeno.'
  const total=order.reduce((n,count,i)=>n+count*goods[i].price,0)
  const contents=state.counts.map((n,i)=>n+order[i])
  if(contents.some(n=>n>12)||contents.reduce((a,b)=>a+b,0)>capacity)return 'V batohu nemáš místo.'
  if(total>state.cash)return 'Na nákup nemáš dost peněz.'
  state.counts=contents
  state.cash-=total
  return ''
 }
 function credit(czk){
  if(Number.isSafeInteger(czk)&&czk>0)state.cash=Math.min(1000000,state.cash+czk)
 }
