const pack=$('market')
const hhmm=m=>String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0')
const weekdays=['Pondělí','Úterý','Středa','Čtvrtek','Pátek','Sobota','Neděle']
let panelKind='bag'
function textIn(id,value){const element=$(id);if(element.textContent!==value)element.textContent=value}
function money(n){return n.toLocaleString('cs-CZ')+' Kč'}
function notice(text){message(text)}
function actionButton(list,name,handler,{id,disabled=false,quiet=false}={}){
 const b=document.createElement('button')
 b.textContent=name;b.disabled=disabled
 if(id)b.id=id
 if(quiet)b.className='quiet'
 b.onclick=handler
 list.append(b)
 return b
}
function line(list,name,desc){
 const row=document.createElement('div'),label=document.createElement('b'),sub=document.createElement('small')
 row.className='item';label.textContent=name;sub.textContent=desc;label.append(sub);row.append(label);list.append(row)
 return row
}
function canPay(id){
 const target=actionTarget()
 return insideRoom&&rooms[insideRoom.id].store===id&&target?.title==='Přejít k pokladně'||
  id===0&&counter()===0
}
function panel(kind='bag',id=-1,note=''){
 panelKind=kind
 const hour=environment.state().hour,minute=Math.floor(hour*60)
 const {cash,counts,day,full}=market.state
 const list=$('packList'),buttons=$('packActions'),shop=market.stores[id]
 list.replaceChildren();buttons.replaceChildren()
 const names={bag:'Batoh',basket:'Košík',checkout:'Pokladna',kiosk:'Kiosek u nádraží',jobs:'Služby',log:'Deník zakázek',receipt:'Účtenka',locker:'Úschovní skříňka'}
 textIn('packClock',weekdays[day]+'  ·  '+hhmm(minute))
 textIn('packCash',money(cash));textIn('packFood','Sytost '+Math.round(full)+' %')
 textIn('packTitle',names[kind]);textIn('packMsg',note)
 textIn('packTip','')
 textIn('packHours',shop?shop.title+'  ·  '+(market.open(id,hour)?'Otevřeno':'Zavřeno')+'  ·  '+
    (market.hours(id).map(([a,b])=>hhmm(a)+'–'+hhmm(b)).join(', ')||'Dnes bez prodeje'):'')
 const back=(kind,id=-1,note='',focus='')=>{
  panel(kind,id,note)
  if(focus)($(focus)||$('packClose')).focus({preventScroll:true})
 }
 if(kind==='bag'){
  textIn('packHours',life.total(counts)+' / '+life.state.capacity+' kusů')
  counts.forEach((count,i)=>{
   if(!count)return
   const g=market.goods[i]
   const row=line(list,g.name,(i===2?'Nápoj':'Potravina')+' · '+count+'× · +'+g.food+' sytosti')
   actionButton(row,i===2?'Vypít':'Sníst',()=>{
    const error=market.eat(i)
    if(!error){changedLife();playCue('eat')}
    back('bag',-1,error||g.name+' použito.','eat'+i)
   },{id:'eat'+i,disabled:full>=99.99})
  })
  if(!life.total(counts))line(list,'Batoh je prázdný','Zboží v prodejně vezmeš z regálu a zaplatíš u pokladny.')
  const controls=line(list,'Rychlý přístup','Klávesy 1–3 použijí zvolenou položku.')
  life.state.quick.forEach((slot,i)=>{
   const select=document.createElement('select')
   select.setAttribute('aria-label','Rychlá volba '+(i+1))
   market.goods.forEach((g,k)=>select.add(new Option((i+1)+' · '+g.name,k)))
   select.value=slot;select.onchange=()=>{life.setQuick(i,Number(select.value));changedLife();back('bag')}
   controls.append(select)
  })
  const size=document.createElement('select')
  size.setAttribute('aria-label','Kapacita batohu')
  for(const n of boxCapacity){
    if(n>(life.state.done.length>=2?36:24)&&n!==life.state.capacity)continue
    const option=new Option(n+' kusů',n);option.disabled=life.total(counts)>n;size.add(option)
  }
  size.value=life.state.capacity;size.onchange=()=>{life.setCapacity(Number(size.value));changedLife();back('bag')}
  line(list,'Kapacita batohu','Větší batoh odemknou dvě zakázky.').append(size)
  actionButton(buttons,'Deník zakázek',()=>back('log'),{quiet:true})
  if(life.state.receipt)actionButton(buttons,'Poslední účtenka',()=>back('receipt'),{quiet:true})
  textIn('packTip','Kapacita na kusy je samostatná od limitu 12 kusů jednoho zboží.')
 }else if(kind==='locker'){
  textIn('packHours',life.total(life.state.stash)+' / 24 kusů')
  for(const [i,g] of market.goods.entries()){
   const row=line(list,g.name,'Batoh '+counts[i]+'× · Skříňka '+life.state.stash[i]+'×')
   for(const away of [true,false]){
    actionButton(row,away?'Uložit':'Vyjmout',()=>{
     if(actionTarget()?.title!=='Otevřít skříňku')return
     const error=life.transfer(i,away)
     if(!error)changedLife()
     back('locker',-1,error||'Předmět přesunutý.')
    },{quiet:!away,disabled:!(away?counts[i]:life.state.stash[i])})
   }
  }
 }else if(['checkout','basket','kiosk'].includes(kind)){
  if(kind==='kiosk')for(const i of shop.stock){
   const g=market.goods[i],r=line(list,g.name,money(g.price)+' · '+Math.max(0,life.available(id,i))+' ks k dispozici')
   actionButton(r,'Přidat',()=>{
    if(counter()!==0)return
    const err=life.pick(id,i,environment.state().hour)
    if(!err){changedLife();playCue('pick')}
    back(kind,id,err)
   },{disabled:!market.open(id,hour)||life.available(id,i)<=0})
  }
  const basket=life.state.basket[id]
  const total=basket.reduce((n,q,i)=>n+q*market.goods[i].price,0)
  for(const [i,n] of basket.entries())if(n){
   const g=market.goods[i],row=line(list,g.name,n+'× · '+money(g.price*n))
   actionButton(row,'Odebrat kus',()=>{life.remove(id,i);changedLife();back(kind,id)},{id:'remove'+i,quiet:true})
  }
  if(!total&&kind!=='kiosk')line(list,'Košík je prázdný','Obrať se k regálu a klávesou E přidej zboží.')
  if(kind!=='basket'){
   actionButton(buttons,'Zaplatit · '+money(total),()=>{
    if(!canPay(id))return back(kind,id,'Přijdi k pokladně.')
    const error=life.checkout(id,environment.state().hour)
    if(error){back(kind,id,error,'purchase');return}
    playCue('receipt');changedLife();back('receipt')
   },{id:'purchase',disabled:!total||!market.open(id,hour)})
   if(kind==='checkout'&&id===1)actionButton(buttons,'Promluvit s pokladní',()=>back('jobs',id),{id:'shopJobs',quiet:true})
  }
  if(total)actionButton(buttons,'Odložit košík',()=>{life.resetBasket(id);changedLife();back(kind,id)},{quiet:true})
  textIn('packTip',kind==='basket'?'Před zaplacením dojdi s košíkem k pokladně.':'Platba proběhne v herních korunách. Zboží se přidá do batohu po úhradě.')
 }else if(kind==='receipt'){
  const r=life.state.receipt
  if(r){
   textIn('packHours',market.stores[r.store].title+'  ·  '+weekdays[r.day]+' '+hhmm(r.minute))
   r.lines.forEach((n,i)=>{if(n)line(list,n+'× '+market.goods[i].name,money(n*market.goods[i].price))})
   line(list,'Zaplaceno',money(r.total))
   actionButton(buttons,'Otevřít batoh',()=>back('bag'),{id:'receiptBag'})
  }
 }else{
  const {job,done}=life.state
  if(job)line(list,taskList[job.id].title,jobInstruction(job))
  else line(list,'Žádná aktivní zakázka',kind==='log'?'Zakázky přijmeš u služeb v čekárně nebo u pokladní.':'Vyber jednu z dostupných zakázek.')
  if(kind==='jobs'&&insideRoom){
   if(job&&canFinishJob()){
    actionButton(buttons,'Odevzdat úkol',()=>back('jobs',id,finishJob()),{id:'jobFinish'})
   }else if(!job){
    const choices=insideRoom.id==='station'?['parcel','clean']:['stock']
    for(const key of choices){
     const t=taskList[key],ready=!done.includes(key)&&(key!=='stock'||done.length>0)
     const r=line(list,t.title,money(t.reward)+(done.includes(key)?' · hotovo':!ready?' · odemkne první zakázka':' · k přijetí'))
     actionButton(r,'Přijmout',()=>{
      if(validJobsCounter()&&life.begin(key)){changedLife();playCue('pick');back('jobs',id,'Zakázka přijata.','jobClose')}
     },{id:'job-'+key,disabled:!ready})
    }
   }
  }
  for(const key of done)line(list,taskList[key].title,'Dokončeno · '+money(taskList[key].reward))
 }
 if(!pack.open){releaseLook();reset();braking=false;pack.showModal()}
 dirty=true
}
function validJobsCounter(){
 if(!insideRoom)return false
 return ['Promluvit u služeb','Přejít k pokladně'].includes(actionTarget()?.title)
}
function canFinishJob(){
 const job=life.state.job
 if(!job||!validJobsCounter())return false
 return insideRoom.id==='shop'&&(job.id==='parcel'||job.id==='stock'&&job.progress===2)||
   insideRoom.id==='station'&&job.id==='clean'&&job.progress===7
}
function jobInstruction(job){
 if(job.id==='clean'&&job.progress!==7){
   return 'Sebráno '+[1,2,4].filter(i=>job.progress&i).length+' ze 3 papírků.'
 }
 const step=job.id==='clean'?1:job.progress
 return taskList[job.id].steps[step]
}
function refreshHUD(){
 document.body.classList.toggle('lifeRoom',Boolean(insideRoom))
 document.body.classList.toggle('lifeBus',Boolean(busRide))
 $('lifeBand').hidden=pack.open||menu.open
 $('reticleLife').hidden=Boolean(flight||drivingNow||doorMotion||pack.open||menu.open)
 const {hour}=environment.state()
 textIn('worldTime',weekdays[market.state.day]+' '+hhmm(Math.floor(hour*60)))
 textIn('worldCash',money(market.state.cash))
 textIn('worldRoom',insideRoom?rooms[insideRoom.id].title:busRide?'Autobus':'')
 const target=actionTarget()
 $('lifeFocus').hidden=!target||pack.open||menu.open||mapDialog.open
 if(target){textIn('focusTitle',target.title);textIn('focusHint',target.hint)}
 const job=life.state.job
 if(!insideRoom)updateSigns(null)
 $('lifeJob').hidden=!job||pack.open||menu.open
 if(job){
  const m=taskList[job.id].title+'\n'+jobInstruction(job)
  if($('lifeJob').dataset.value!==m){
   $('lifeJob').dataset.value=m
   const title=document.createElement('strong'),sub=document.createElement('small')
   title.textContent=taskList[job.id].title;sub.textContent=jobInstruction(job)
   $('lifeJob').replaceChildren(title,sub)
  }
 }
}
$('lifeFocus').onclick=interact
pack.onclose=()=>{reset();dirty=true}
$('packClose').onclick=()=>pack.close()
$('packButton').onclick=()=>{if(!ride&&!drivingNow)panel()}
