def install(patch):
    patch('const z=p.map(([x,s])=>height(x,s)),base', '''const [entry,side]=spec.doors[id]||[1,1]
 const seed=Math.abs(+id),row=terraces.has(+id)
 const z=p.slice(1).map(([x,s])=>height(x,s)),base''')
    patch('school?1.92:3.34','school?1.92:3.04+(seed%6)*.124')
    patch('along(.5,eave-.07,d,.15,.25,0x5c5148)','''along(.5,eave-.07,d,.15,.25,0x5c5148)
  const front=i===entry
  const door=count>2&&seed%3===0?count>>1:seed%2?count-1:0
  if(front||d>7){
   const pipe=side*.128/d
   m.box(x+(u-x)*.04-(v-s)*pipe,(base+eave)/2,s+(v-s)*.04+(u-x)*pipe,.104,eave-base,.104,0x676768,yaw)
   along(.5,eave-.177,d+.06,.083,.32,0x696768)
  }
  if(row&&front)continue''')
    patch('if(!school&&i===1&&level===0&&j===0){','''if(front&&!level&&j===door&&!row){
    const foot=height(x+(u-x)*f,s+(v-s)*f)
    const threshold=clamp(foot,base-.75,base+.49)
    along(f,threshold+1.105,1.33,2.38,.16,0xe5ddd0)
    along(f,threshold+1.11,1.09,2.24,.21,[0x564738,0x41494b,0x5b3931,0x414e45][seed%4])
    along(f,threshold+1.56,seed%2?.33:.79,.8,.237,0x304453,2)
    along(f+.37/d,threshold+1.06,.048,.29,.27,0xd1c9b2)
    along(f,threshold+2.42,1.65,.112,1.14,0x494e4e)
    along(f,threshold+.016,1.49,.145,.92,0xb8aea1)
    continue
   }
   if(false){''')
    patch('''   if(false){
    along(f,base+1.21,1.14,2.34,.16,0x544436)
    along(f,base+2.49,1.51,.12,.98,0x535151)
    continue
   }
''','')
    patch('const w=school?1.47:1.26','const w=school?1.47:1.07+(seed%5)*.117')
    patch('along(f,h,.052,1.42,.19,0xe1e0df)','''along(f,h,.052,1.42,.19,modern?0x525458:0xe1e0df)
   if(seed%3===1||school)along(f,h+.31,w,.048,.19,0xe1e0df)
   if(front&&seed%4===0&&!school)along(f,h+.83,w+.32,.114,.27,0xe2d6c6)''')
    patch('m.quad(A,l,t,D,tile);m.quad(B,C,t,l,tile)','''m.quad(A,l,t,D,tile);m.quad(B,C,t,l,tile)
 if(near){
  const u=t[0]-l[0],v=t[2]-l[2],angle=Math.atan2(v,u)
  m.box(l[0]+u/2,top,l[2]+v/2,Math.hypot(u,v)+.15,.122,.18,tile,angle)
  if(!modern&&seed%3!==0&&Math.hypot(u,v)>5){
   const a=l[0]+u*.24,b=l[2]+v*.24
   m.box(a,top+.23,b,.59,1.31,.53,0x916254,angle,28)
   m.box(a,top+.89,b,.7,.12,.66,0x655f59,angle)
  }
 }''')
    patch('const isYard=nearHomes(x,z,24)||high||hedge','const isYard=nearHomes(x,z,24)||high')
    patch('const [l,r]=point(j-1)','''if(!hedge){
      m.box(a,y+h+.206,b,2,.057,.154,0x444746,yaw)
      if(high||seed%3===0)for(let k=1;k<=3;k++)m.box(a,y+.2+h*k/4,b,1.95,.022,.11,0x52534e,yaw)
     }
     const [l,r]=point(j-1)''')
    patch('const y=height(x,z)\n m.box(x,y+.22*h','h*=.91+.14*Math.sin(i*1.6+x*.43)\n const y=height(x,z)\n m.box(x,y+.22*h')
    patch('r,b+(t-.23)*r*1.98','r*(1+.14*Math.cos(k+j*2.0944)),b+(t-.23)*r*1.98+.09*r*Math.sin(k+j*2.0944)')
    patch('if(core(a,b))continue\n  m.quad(p(a,b)', '''if(core(a,b)){
   if(Math.min(a-630,1054-a,b-734,1214-b)<12){
    const q=(x,z)=>[x,earth(x,z,1009)-.071*clamp(Math.min(x-630,1056-x,z-734,1216-z)*.5,0,1),z]
    m.quad(q(a,b),q(a,b+2),q(a+2,b+2),q(a+2,b),color,1)
   }
   continue
  }
  m.quad(p(a,b)''')
    patch('smoothstep(span*.38,span,dist)*.96','smoothstep(span*.55,span,dist)*.976')
    patch('vec3(.59,.629,.695)+.104*n.y+sun*occlusion*vec3(.56,.506,.422)', 'vec3(.545,.592,.659)+.092*n.y+sun*occlusion*vec3(.65,.594,.501)')
    patch('float occlusion=sampleLight(sun);','''if(kind==1.||kind==6.){
       float tone=.055*sin(dot(pos.xz,vec2(.51,.28)))+.04*sin(pos.z*.77);
       base=mix(base,vec3(.29,.384,.243),.18)+tone*base;
     }
     if(kind==22.||kind==4.){
       float stains=sin(pos.x*1.73+pos.z*.53+sin(pos.x*.81))*sin(pos.z*.64);
       base=mix(base,vec3(.276,.291,.302),.22)+.013*stains;
     }
     if(kind==23.)base*=vec3(.972,.957,.939);
     if(kind==3.)base=mix(base,vec3(.146,.282,.242),.42);
     float occlusion=sampleLight(sun);''')
