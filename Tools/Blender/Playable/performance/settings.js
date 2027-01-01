const graphics={scale:1,limit:0,distance:1,shadow:1,reflections:true}
let renderScale=1,lastRender=-Infinity,pacingMean=16.7,pacingSamples=0,tuneAt=0
function resetResolution(){
 renderScale=1;pacingMean=16.7;pacingSamples=0;tuneAt=performance.now()+2400
}
function tuneResolution(elapsed,now){
 if(!auto||profile===4||document.hidden||elapsed<=0)return
 pacingMean+=(Math.min(elapsed,140)-pacingMean)*.08
 pacingSamples++
 if(pacingSamples<8||now<tuneAt)return
 const target=1000/(graphics.limit===30?30:60)
 const next=pacingMean>target*1.23?Math.max(.5,renderScale-.1):
   pacingMean<target*.88?Math.min(1,renderScale+.05):renderScale
 if(Math.abs(next-renderScale)<.001)return
 renderScale=next
 tuneAt=now+(next<1&&pacingMean>target?1800:5500)
 dirty=true
}
function mayRender(now){
 return !graphics.limit||now-lastRender>=1000/graphics.limit-1.6
}
