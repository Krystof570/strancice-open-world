const pack=$('market')
const weekdays=['Pondělí','Úterý','Středa','Čtvrtek','Pátek','Sobota','Neděle']
function counter(){
 if(flight||ride||train.inside||drivingNow||deck!==null)return -1
 return market.stores.findIndex(({point:[a,b],out:[u,v]})=>{
  const dx=x-a,dz=s-b,d=Math.hypot(dx,dz)
  return d<=2.85&&dx*u+dz*v>.12&&dz*Math.cos(yaw)-dx*Math.sin(yaw)>.25*d
 })
}
const hhmm=m=>String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0')
function panel(id=-1,note=''){
 const shop=market.stores[id],hour=environment.state().hour
 const {cash,counts,day,full}=market.state
 const available=shop&&market.open(id,hour)
 $('packClock').textContent=weekdays[day]+'  ·  '+hhmm(Math.floor(hour*60))
 $('packCash').textContent=cash.toLocaleString('cs-CZ')+' Kč'
 $('packFood').textContent='Sytost '+Math.round(full)+' %'
 $('packTitle').textContent=shop?shop.title:'Batoh'
 $('packHours').textContent=shop?((available?'Otevřeno':'Zavřeno')+'  ·  '+(market.hours(id).map(([a,b])=>hhmm(a)+'–'+hhmm(b)).join(', ')||'Dnes se neprodává')):'Kapesné '+marketRate+' Kč za herní týden'
 $('packMsg').textContent=note
 $('packTip').textContent=shop?'Ceny i otevírací doba jsou herní. Jídlo najdeš v batohu pod klávesou P.':'U okénka nebo dveří stiskni E. Uložením procházky v menu uložíš i nákup.'
 const list=$('packList')
 list.replaceChildren()
 const rows=shop?shop.stock:counts.map((n,i)=>n?i:-1).filter(i=>i>=0)
 for(const i of rows){
  const g=market.goods[i]
  const row=document.createElement('div'),title=document.createElement('b'),action=document.createElement('button')
  row.className='item'
  title.textContent=g.name
  const hint=document.createElement('small')
  hint.textContent='+'+g.food+' sytosti  ·  V batohu '+counts[i]+'×'
  title.append(hint)
  row.append(title,action);list.append(row)
  action.id=(shop?'buy':'eat')+i
  action.textContent=shop?(!available?'Zavřeno':'Koupit · '+g.price+' Kč'):'Sníst'
  if(!shop&&g.name==='Mléko')action.textContent='Vypít'
  action.disabled=shop?!available:full>=99.99
  action.onclick=()=>{
   if(!pack.open||shop&&id!==counter())return
   const result=shop?market.buy(id,i,environment.state().hour):market.eat(i)
   const status=result||(shop?'V batohu je '+g.name.toLowerCase()+' za '+g.price+' Kč.':'Sytost se zvýšila.')
   panel(id,status)
   ;($(action.id)||$('packClose')).focus({preventScroll:true})
  }
 }
 if(!rows.length)list.textContent='Batoh je prázdný. Zkus kiosek u nádraží nebo potraviny na Revoluční.'
 if(shop){
  const toggle=document.createElement('button')
  toggle.id='toBag';toggle.textContent='Otevřít batoh'
  toggle.onclick=()=>panel()
  list.append(toggle)
 }
 if(!pack.open){releaseLook();reset();braking=false;pack.showModal()}
}
function shopAction(){
 const id=counter()
 if(id<0)return false
 panel(id);return true
}
pack.onclose=()=>{reset();dirty=true}
$('packClose').onclick=()=>pack.close()
$('packButton').onclick=()=>{if(!ride&&!drivingNow)panel()}
