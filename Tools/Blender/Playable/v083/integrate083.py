patch=replace
patch('function height(x,z){','''function height(x,z){
 if(onPlatform(x,z))return platformY(x)
 const elevated=stepHeight(x,z)
 if(elevated!==null)return elevated''')
patch('const h=height(a,b);\n     if(deck!==null)', '''if(a>209&&a<325&&b>1760&&b<1836){
       const top=deckD1(a,b,Math.PI/2)
       if(top===null&&overD1&&Math.abs((a-267)*.975+(b-1798)*.224)<24)return false
       if(top===null)overD1=false
       else if(Math.abs((a-267)*.975+(b-1798)*.224)>21)overD1=true
     }else overD1=false
     const h=height(a,b);
     if(deck!==null)''')
patch('id=(i+places.length)%places.length;', 'overD1=false;id=(i+places.length)%places.length;')
# CP frontage at U Parku is inside the road margin. Keep the piers set back.
patch('[950.78,720.12],[957.08,693.08]','[952.87,714.82],[955.02,693.08]')
patch('i<10;i++){\n  const x=950.78+i*.70,z=720.12-i*3','i<=8;i++){\n  const x=952.87+i*2.15/8,z=714.82-i*21.74/8')
patch('0xa54a3d,.22','0xa54a3d,.099')
# The green gallery follows the actual long north face, not the diagonal to p[5].
patch('const {box}=front(p[5],p[1])','const {box}=front(p[4],p[1])')
patch('box(0,.69,eave-.07,14.18,.18,1.63,0x405441)','''box(0,.69,eave-.07,14.18,.18,1.63,0x405441)
  for(const d of [-6.88,-2.62,2.52,6.88]){
   box(d,1.38,(base+3.26+eave)/2,.115,eave-base-3.26,.105,0x394b3c)
  }
  for(const y of [base+3.26,base+6.2]){
   box(0,1.49,y-.05,13.93,.128,.071,0x405842)
   for(const d of [-4.78,0,4.7])box(d,.12,y+.83,2.93,.064,.24,0xd4d0c4)
  }''')
patch('height(x+a,s+b)-height(x-a,s-b)','height(x+a,s+b,y)-height(x-a,s-b,y)')
patch('driving(spec.route,clear,height,hitsWall)','driving(spec.route,clear,bodyHeight,hitsWall)')
patch('v.x,height(v.x,v.s)+.03','v.x,bodyHeight(v.x,v.s,v.y)+.03')
patch('height(x,s)+[3.1,1.23,8]', 'bodyHeight(x,s,car.y)+[3.1,1.23,8]')
patch('1014,847.37],[1036,847.66','1014,846.48],[1036,846.88')
patch('1042,847.83],[1051,848.04','1042,846.96],[1051,847.08')
patch(' jump(0);quality(1);begin();',local('areas.js')+'\n jump(0);quality(1);begin();')

patch('renderLand(span,f);renderCentre(span);','''const inView=viewTest([ex,ey,es],f,r,vUp,lensX,lens,span)
   renderLand(span,f,inView);renderCentre(span,inView);''')
patch('function renderLand(span,dir){','function renderLand(span,dir,inView){')
patch('display(e.mesh);displayModules(e.mesh)','if(inView&&!inView(e.mesh.bounds))continue;display(e.mesh);displayModules(e.mesh)')
patch('function renderCentre(span){','function renderCentre(span,inView){')
patch('d.range??Infinity))display(d.mesh)','d.range??Infinity)&&(!inView||inView(d.mesh.bounds)))display(d.mesh)')
patch('near=d<63+profile*16','near=d<(profile<2?45+profile*11:63+profile*16)')
