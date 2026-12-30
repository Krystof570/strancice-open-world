// Run the assembled world logic with a buffer recorder in place of WebGL.
const fs = require('node:fs');
const vm = require('node:vm');
const zlib = require('node:zlib');
const [file, output, mode] = process.argv.slice(2);
const page = fs.readFileSync(file, 'utf8');
const spec = JSON.parse(page.split('const spec=')[1].split(';')[0]);
const unzip = s => Uint8Array.from(zlib.gunzipSync(Buffer.from(s, 'base64'))).buffer;
const grid = unzip(page.split('const grid=await unzip("')[1].split('"')[0]);
const dem = new Uint16Array(unzip(spec.region.raw));
const sections = new Uint16Array(unzip(spec.paving.raw));
const segment = (a,b) => page.slice(page.indexOf(a),page.indexOf(b,page.indexOf(a)));
const geometry = [];
const crossings = JSON.parse(fs.readFileSync(require('node:path').join(__dirname,'crossings.json')));
const unit = JSON.parse(page.slice(page.lastIndexOf('})({"doors"')+3).split('},[[')[0]+'}');
const context = vm.createContext({spec,grid,dem,sections,crossings, mode,console,
    record: (tag, values, modules) => {
        if (values.length || modules.length) geometry.push({tag, values, modules});
    }
});
const builder = segment('function builder(){','function display(m)').replace(
    / function upload\(reuse\)\{[\s\S]*?\n return \{box,beam,tri,quad,upload,module\}/,
    ' function upload(){ record(tag,[...a],[...mods]);return {} }\n return {box,beam,tri,quad,upload,module}'
);
const district = segment('const districts=[]','const lifts=spec.lifts').replace(
    ' const m=builder(),{box}=m\n function post',
    ' tag=["district",a,b]; recording=a>149&&a<1987&&railAt(a,b)[0]<r+8;\n const m=builder(),{box}=m\n function post'
);
const scopedBuilder = builder.replace('record(tag,[...a],[...mods])','if(recording&&mode!=="--markings-only")record(tag,a,mods)');
vm.runInContext(
    `const clamp=(v,l,h)=>Math.max(l,Math.min(v,h));
      const lamps84=[],document={createElement:()=>({getContext:()=>({fillText:()=>{},getImageData:()=>({data:[]})})})};
      let tag,recording=false;` +
    segment('const W=853','function program(') + segment('function driving(','if(typeof module') +
    scopedBuilder + district + segment('// Local details in the original metric frame.','const train=await'), context
);
const payload = vm.runInContext(`(()=>{
    const size = 21;
    const sectors=Array.from({length:size*size},()=>({roads:0,walks:0,rails:0,heights:0,assets:0,steps:0}));
    const sector=(x,z)=>sectors[Math.min(20,Math.max(0,Math.floor(x/100)))+
        size*Math.min(20,Math.max(0,Math.floor(z/100)))];
    const warnings=[], railSamples=[], crossingSamples=[], markings=[], walkEdges=[];
    for(const c of crossings){
        const changed=typeof crossings85!=='undefined';
        if(!changed&&!c.old){markings.push({id:c.id,missing:true});continue}
        const [x,z,yaw,n]=changed?[c.x,c.z,c.yaw,c.count]:c.old;
        if(!n){markings.push({id:c.id,removed:true});continue}
        const u=Math.cos(yaw),v=Math.sin(yaw);
        const points=[...Array(n)].map((_,j)=>{
            const d=(j-(n-1)/2)*(changed?c.spacing:.815);
            const p=[x-d*v,z+d*u];
            return {p,type:roadType(...p),clear:passable(...p)&&!blocked(...p)};
        });
        const side=sign=>Array.from({length:11},(_,i)=>{
            const d=sign*((n-1)*(changed?c.spacing:.815)/2+i*.27);
            const a=x-d*v,b=z+d*u;
            return [a,b,roadType(a,b),passable(a,b)&&!blocked(a,b),height(a,b)];
        });
        markings.push({id:c.id,x,z,yaw,marks:n,points,ends:[side(-1),side(1)]});
    }
    if(mode==='--markings-only')return {markings};
    const contacts=[];
    const trunkColors=new Set([0x635043,0x584838]);
    const noop=()=>{};
    const recorder={quad:noop,tri:noop,module:noop,beam:noop,box(x,y,z,w,h,d,c){
        if(trunkColors.has(c))contacts.push([x,z,y-h/2,w,d]);
    }};
    const funcs=[terrainTile,pave,drawWays,house];
    terrainTile=noop;pave=noop;drawWays=noop;house=noop;
    for(const [key,tile] of buckets){
        if(!(tile.cover.length||tile.panels?.length))continue;
        tileObjects(recorder,tile,key%128*32,(key>>7)*32,true);
    }
    [terrainTile,pave,drawWays,house]=funcs;
    const report=(type,id,x,z,value)=>warnings.push({type,id,x,z,value});
    const car=driving(spec.route,passable,height,hitsWall);
    for(let i=0;i<geoData.lines.length;i++){
        const [a,b,name,kind]=geoData.lines[i];
        const dx=b[0]-a[0],dz=b[1]-a[1],length=Math.hypot(dx,dz);
        if(!length)continue;
        const yaw=Math.atan2(dx,-dz),steps=Math.ceil(length/.9);
        let last=null,ok=0,visited=0;
        for(let j=0;j<=steps;j++){
            const t=j/steps,x=a[0]+t*dx,z=a[1]+t*dz,key=kind==='rail'?'rails':kind==='paths'?'walks':'roads';
            if(x<0||x>2016||z<0||z>2016)continue;
            const s=sector(x,z);visited++;
            s[key]++;
            const h=kind==='motorway'?bodyHeight(x,z,yaw):height(x,z);
            if(last!==null&&Math.abs(h-last)>.3&&kind!=='rail'){
                s.steps++;report('skok_vysky','osa-'+i,x,z,{name,kind,delta:h-last});
            }
            last=h;
            if(kind==='paths'){
                if(passable(x,z)&&!blocked(x,z))ok++;
                else if(x>1&&x<2015&&z>1&&z<2015)report('pesina_kolize','osa-'+i,x,z,{name});
            }
            if(kind!=='paths'&&kind!=='rail'&&kind!=='track'&&kind!=='motorway'&&x>3&&x<2013&&z>3&&z<2013&&roadType(x,z)>=0&&!car.fit({x,s:z,y:yaw})){
                report('vozovka_kolize','osa-'+i,x,z,{name,wall:hitsWall(x,z,Math.cos(yaw),Math.sin(yaw))});
            }
        }
        if(kind==='paths'&&visited)walkEdges.push({id:i,a,b,visited,ok});
    }
    for(const [i,[x,z,base,w,d]] of contacts.entries()){
        if(!passable(x,z)||overlapsPaving(x,z,1,0,w/2,d/2))
            report('strom_v_pevne_plose','strom-'+i,x,z,{});
        const gap=base-height(x,z);
        if(gap>.12||gap<-.75)report('kontakt_kmene','strom-'+i,x,z,{gap});
        sector(x,z).assets++;
    }
    for(let z=1;z<2016;z+=4)for(let x=1;x<2016;x+=4){
        sector(x,z).heights++;
        if(!Number.isFinite(height(x,z)))report('neplatna_vyska','DEM-'+x+'-'+z,x,z,{});
    }
    for(let i=0;i<spec.gardens.length;i++){
        const [x,z,u,v,w,d]=spec.gardens[i];sector(x,z).assets++;
        if(![x,z,u,v,w,d].every(Number.isFinite)||w<=0||d<=0||Math.abs(Math.hypot(u,v)-1)>.01){
            report('transformace','plot-'+i,x,z,{});
        }else if(overlapsPaving(x,z,u,v,w,d))report('plot_pres_zpevneni','plot-'+i,x,z,{});
    }
    for(const [x,y,z] of lamps84)sector(x,z).assets++;
    for(const [p,id] of geoData.homes){sector(...p[0]).assets++}
    for(const [key,tile] of buckets){
        if(!tile.rails?.length)continue;
        const x=key%128*32,z=(key>>7)*32;
        recording=true;tag=['rail-tile',x,z];
        const m=builder();
        drawWays(m,tile,true);
        m.upload();
    }
    ${segment('const train=await (async function(unit,line){','// A separate coach').split('\n').slice(1).join('\n')}
    station();
    const gaps=[];
    for(let i=0;i<3;i++)for(const u of doors[i]){
        const [x,y,z]=local(poses[i],u,-1.425,.55),edge=platformBounds(1,x)[1];
        gaps.push({i,u,x,z,gap:z-edge,vertical:y-platformY(x),walkable:passable(x,edge-.5)&&!blocked(x,edge-.5)});
    }
    for(let s=west;s<=end;s+=.75){
        railSamples.push([s,...offsets.map(offset=>pose(s+offset))]);
    }
    for(let i=0;i<2;i++)for(let x=810;x<1036;x+=.5){
        const [lo,hi]=platformBounds(i+1,x);
        if(Number.isFinite(lo))crossingSamples.push([i+1,x,lo,hi,platformY(x)]);
    }
    return {sectors,warnings,gaps,railSamples,platforms:crossingSamples,lamps:lamps84,markings,walkEdges};
})()`,Object.assign(context,{line:spec.rail83.line,doors:unit.doors}));
fs.writeFileSync(output,JSON.stringify({...payload,geometry}));
if(mode==='--markings-only'){ console.log(payload.markings.length,'crossings');process.exit(0) }
console.log(file, payload.warnings.length, 'sample alerts',geometry.length,'mesh groups',payload.railSamples.length,'train frames');
