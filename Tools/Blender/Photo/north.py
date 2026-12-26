"""Additional northern landmarks. Dimensions inside the surveyed footprints are estimates."""
from math import sin,cos,pi,ceil

def build(b):
    Z,es,on,box,beam,pipe,face=b.Z,b.es,b.on,b.box,b.beam,b.pipe,b.face
    def shape(key):return [es(*p) for p in b.PLAN['north'][key]]
    corners=shape('156615894')
    c=sum(corners,es(0,0))/4
    u=b.axis(corners[2],corners[1])
    v=b.side(u)
    def pos(x,y,h=0):return on(c+u*x+v*y,h)
    for o in ['DT_Fence_mini-park-0','DT_Swing_156615894','DT_Sand_156615894','DT_Seat_156615894']:
        b.hide(b.S.objects[o])
    b.group('Play')
    def fence(a,d,wall=False):
        length=(d-a).length;w=b.axis(a,d)
        n=ceil(length/(3.0 if wall else 1.85))
        h=1.73 if wall else .81
        for j in range(n):
            l=a.lerp(d,j/n);r=a.lerp(d,(j+1)/n)
            for p in ([l,r] if j==0 else [r]):
                base=on(p,-.13)
                thick=.37 if wall else .095
                box(base+Z*(h/2+.11),thick,thick,h+.22,'Coral' if wall else 'Oak',w)
                if wall:box(base+Z*(h+.26),.46,.46,.088,'Sand',w)
            for z in ([.94,1.52] if wall else [.19,.61]):
                beam(on(l,z),on(r,z),.065,.083,'Boards')
            if wall:beam(on(l,.36),on(r,.36),.235,.904,'Coral')
            count=ceil((r-l).length/.158)
            for j2 in range(count):
                p=on(l.lerp(r,(j2+.5)/count))
                box(p+Z*(1.21 if wall else .43),.091,.045,.84 if wall else .73,'Boards' if wall else 'Oak',w)
    fence(corners[1],corners[2])
    fence(corners[2],corners[3])
    fence(corners[3]-u*5,corners[0]+u*1.6,True)
    fence(corners[1],corners[0]-v*1.95)
    def bench(x,y):
        p=pos(x,y)
        for t in [-1,1]:
            box(p+u*t*.68+Z*.22,.08,.42,.56,'Iron',u)
            box(p+u*t*.68+Z*.62+v*.214,.08,.055,.65,'Iron',u)
        for j in range(4):box(p+Z*.51+v*(j*.11-.17),1.69,.105,.054,'Slide',u)
        for j in range(2):box(p+Z*(.73+j*.14)+v*.18,1.71,.054,.12,'Oak',u)
    for x in [-.25,2.1,4.35]:bench(x,3.54)
    p=pos(3.43,.41)
    box(p+Z*.124,3.04,3.04,.214,'Pale',u)
    for i in range(4):
        a,d=[(u,v),(v,-u),(-u,-v),(-v,u)][i]
        box(p+a*1.55+Z*.162,3.15,.161,.477,'Boards',d)
        box(p+a*1.55+Z*.417,3.32,.235,.06,'Shade',d)
        for j in range(25):box(p+a*1.64+d*(j-12)*.124+Z*.161,.106,.043,.423,'Oak',d)
        q=p+a*.78+d*.47
        pipe(q+Z*.235,q+Z*.386,.076,['Sun','Slide','Sign','Berry'][i],8,.112)
    p=pos(-3.97,1.31)
    for i in [-1,1]:
        for j in [-1,1]:
            q=p+u*.631*i+v*j*.58
            pipe(q-Z*.26,q+Z*2.35,.067,'Boards')
            pipe(q+Z*2.35,q+Z*2.42,.09,'Sun')
        box(p+v*.572*i+Z*1.87,1.33,.092,.89,'Slide',u)
    box(p+Z*1.39,1.35,1.23,.117,'Oak',u)
    for j in range(7):
        box(p-u*(.687+.143*j)+Z*(1.27-j*.19),.162,.92,.07,'Oak',u)
    for x1,z1,x2,z2 in [(.66,1.47,1.07,1.34),(1.07,1.34,2.77,.32),(2.77,.32,3.29,.29)]:
        a=p+u*x1+Z*z1;d=p+u*x2+Z*z2
        beam(a,d,.71,.065,'Slide')
        for sign in (-1,1):
            q=v*sign*.342+Z*.075
            beam(a+q,d+q,.058,.176,'Slide')
    # Roundabout, balance bars, bin and outdoor table.
    q=pos(-1.6,-1.69)
    pipe(q-Z*.12,q+Z*.72,.104,'Iron')
    pipe(q+.19*Z,q+.27*Z,.966,'Shade',20)
    pipe(q+.67*Z,q+.74*Z,.405,'Sun')
    for j in range(12):
        def arc(i):return q+u*.826*cos(i*pi/6)+v*.826*sin(i*pi/6)
        beam(arc(j)+Z*.56,arc(j+1)+Z*.56,.169,.069,'Berry')
        if j%2==0:pipe(arc(j)+Z*.253,arc(j)+Z*.54,.044,'Sign')
    for i in range(4):
        q=pos(1.38+i*.92,-2.67)
        pipe(q-Z*.24,q+Z*(.95+.12*i),.063,['Sign','Berry','Sun','Slide'][i])
        if i:pipe(prev,q+Z*(.79+.12*i),.021,'Steel')
        prev=q+Z*(.91+.12*i)
    q=pos(6.89,-1.72)
    pipe(q-Z*.1,q+Z*.73,.213,'Sand')
    pipe(q+Z*.73,q+Z*.88,.223,'Zinc')
    box(q+Z*.783+u*.202,.03,.24,.068,'Dark',u)
    q=pos(-10.69,.06)
    for t in [-1,1]:
        box(q+u*t*.73+Z*.29,.204,1.15,.865,'Sand',u)
        box(q+v*t*.751+Z*.792,2.73,.023,.009,'White',u)
    box(q+Z*.746,2.74,1.52,.087,'Screen',u)
    box(q+Z*.792,2.74,.021,.009,'White',u)
    box(q+Z*.864,.018,1.63,.151,'Dark',u)
    b.stats['playgrounds']=1
    # Sparse context. Avoid guessing the path to the bus apron or tunnel coordinates.
    b.group('ParkTrees')
    for i,(x,y) in enumerate([(-7,6),(-2,6.8),(6,6.6),(-9,-5.7),(-5,-6.8),(1,-7),(8,-7.2),(13,5),(16,1)]):
        p=pos(x,y);h=7+i%4
        pipe(p-Z*.44,p+Z*h,.219,'Boards',9,.049)
        if i in (0,4,8):
            for j in range(5):pipe(p+Z*(1.5+j*1.25),p+Z*(5.83+j*1.25),2.28-.28*j,'Hedge',9,.07)
        else:
            for j in range(14):
                a=p+Z*(2.54+j*.31)
                w=(u*sin(j*2.4)+v*cos(j*2.4))
                r=a+w*(2.6-.117*j)+Z*2.39
                pipe(a,r,.098,'Boards',6,.029)
                for k in (-1,1):
                    pipe(a.lerp(r,.7),r+Z*1.14+b.side(w)*k*.92,.046,'Boards',5,.009)
    # The long factory roof and raised central bay have distinct profiles on both sides.
    b.group('Factory')
    points=shape('14544644')
    a=points[18];end=points[7];u=b.axis(a,end);v=b.side(u)
    z=5.05
    def P(x,y,h):return a+u*x-v*y+Z*h
    w=(end-a).length
    for side in [0,14.06]:
        outer=side-.22 if not side else side+.22
        inner=1.62 if not side else 12.44
        for l,r in [(0,20.8),(20.8,26.4),(26.4,w)]:
            k='Rust' if l==20.8 else 'RedTin'
            face([P(l,outer,z-.07),P(r,outer,z-.07),P(r,inner,6.87),P(l,inner,6.87)],k)
            beam(P(l,outer,z-.07),P(r,outer,z-.07),.13,.14,'Zinc')
            face([P(l,inner,6.87),P(r,inner,6.87),P(r,7,8.48),P(l,7,8.48)],'Zinc' if l==0 else 'Steel')
            for j in range(ceil(r-l)):
                x=l+j
                beam(P(x,outer,z),P(x,inner,6.9),.044,.034,k)
                beam(P(x,inner,6.9),P(x,7,8.519),.036,.025,'Zinc')
    # Retain the original hip below. Add the raised lantern over the middle break.
    q=P(23.61,6.26,8.68)
    box(q,4.14,4.08,2.84,'Shade',u)
    for sign in [-1,1]:
        for d in (u,v):
            for j in [-1,0,1]:
                box(q+d*2.075*sign+b.side(d)*1.114*j+Z*.52,.764,.085,1.09,'Iron',b.side(d))
    pipe(q+Z*1.43,q+Z*2.91,3.27,'RedTin',4,.3)
    pipe(q+Z*2.86,q+Z*4.43,.061,'Iron')
    b.stats['factory_roof']=1
