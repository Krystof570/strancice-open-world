// Extend the V0.9.1 offline map with selectable building footprints and routes.
const shapes={
 building:['Stavby','#ddb285'],walk:['Pěší obchůzky','#90e0d8'],
 asphalt:['Asfalt','#819591'],blocks:['Zámková dlažba','#e3c9a9'],
 concrete:['Beton','#dae1da'],stone:['Kamenná dlažba','#dea07b'],gravel:['Štěrk','#b9ac86']
}
const $=id=>document.getElementById(id)
const map=$('map'),picker=$('filter'),list=$('list')
function add(tag,attrs,parent=map){
 const node=document.createElementNS('http://www.w3.org/2000/svg',tag)
 Object.entries(attrs).forEach(([k,v])=>node.setAttribute(k,v));parent.append(node)
 return node
}
for(const [id,[label]] of Object.entries(shapes))
 if(data.features.some(f=>f.surface===id))picker.add(new Option(label,id))
const line=p=>p.map(([x,z],i)=>(i?'L':'M')+x+','+z).join('')
const area=({coordinates,type})=>{
 if(type==='LineString')return line(coordinates)
 return (type==='Polygon'?[coordinates]:coordinates).flatMap(p=>p.map(r=>line(r)+'Z')).join('')
}
for(let i=1;i<8;i++){
 const a=i*252
 add('path',{d:'M'+a+',0V2016M0,'+a+'H2016',stroke:'#426051','stroke-width':2})
}
for(const [a,b,k] of data.lines)
 add('path',{d:line([a,b]),stroke:k==='rail'?'#ad9587':'#6c8676','stroke-width':k==='rail'?2.8:1.8,fill:'none'})
const layer=add('g',{})
let selected='',items=[]
function reset(){
 selected='';map.setAttribute('viewBox','0 0 2016 2016')
 $('title').textContent='Vyber místo na mapě'
 $('info').textContent=data.summary
 render()
}
function choose(f){
 selected=f.id
 $('title').textContent=f.name
 $('info').textContent=f.source
 const path=items.find(a=>a[0]===f.id)?.[1]
 if(path){
  const b=path.getBBox(),d=Math.max(b.width,b.height,44)+37
  map.setAttribute('viewBox',[(b.x+b.width/2-d/2),(b.y+b.height/2-d/2),d,d].join(' '))
 }
 render()
}
function render(){
 layer.replaceChildren();list.replaceChildren();items=[]
 for(const f of data.features){
  if(picker.value&&picker.value!==f.surface)continue
  const color=shapes[f.surface][1],walk=f.surface==='walk'
  const path=add('path',{d:area(f.geometry),fill:walk?'none':color,stroke:color,
   class:'surface'+(f.id===selected?' chosen':''),'stroke-width':walk?4:1,
   'fill-rule':'evenodd',tabindex:0,'aria-label':f.name},layer)
  items.push([f.id,path]);path.onclick=()=>choose(f)
  path.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();choose(f)}}
  const li=document.createElement('li'),b=document.createElement('button')
  b.textContent=f.name;if(f.id===selected)b.className='active'
  b.onclick=()=>choose(f);li.append(b);list.append(li)
 }
}
picker.onchange=reset
$('overview').onclick=reset
reset()
