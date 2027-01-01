"""Add optional resolution, distance, frame pacing and effects controls."""
def apply(p):
    p.replace('<label>Automaticky snižovat detaily<input id="adaptive" type="checkbox" checked></label>',
              p.read('settings.html'))
    p.replace("const ranges=[50,70,112,154,222],widths=[576,752,1152,1920,3840]",
              "const ranges=[50,70,112,154,222],widths=[576,752,1152,1920,3840]\n"+p.read('settings.js'))
    p.replace("const span=ranges[profile]*(flight?1.6:1);", "const span=ranges[profile]*graphics.distance*(flight?1.6:1);")
    p.replace("const ratio=Math.min(devicePixelRatio,widths[profile]/innerWidth,widths[profile]*.75/innerHeight);",
              "const ratio=Math.min(devicePixelRatio,widths[profile]/innerWidth,widths[profile]*.75/innerHeight)*graphics.scale*renderScale;")
    p.replace("   shadowSize=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),[768,1024,1536,2048,4096][profile]);",
              "   shadowSize=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),Math.round([768,1024,1536,2048,4096][profile]*graphics.shadow));")
    p.replace("   const side=profile<3?1:shadowSize/2;", "   const side=profile<3?1:Math.floor(shadowSize/2);")
    p.replace(" if(src.a<.73&&tier>=3)c=reflected", " if(src.a<.73&&tier>=3&&localReflections)c=reflected")
    mark=" if(src.a<.73&&tier>=3&&localReflections)c=reflected"
    shader_at=p.text.rfind("uniform int tier;",0,p.text.index(mark))
    p.text=p.text[:shader_at]+"uniform bool localReflections;\n"+p.text[shader_at:]
    p.replace("uniforms(post,W,H);gl.uniform1i(u(post,'picture'),3);",
              "uniforms(post,W,H);gl.uniform1i(u(post,'localReflections'),Number(graphics.reflections));gl.uniform1i(u(post,'picture'),3);")
    p.replace("function quality(i){\n profile=i;", """function quality(i){
 if(!Number.isInteger(i)||i<0||i>4)return
 if(profile!==i)resetResolution()
 profile=i;""")
    p.replace("function pause(){releaseLook();reset();braking=false;menu.showModal()}",
              p.read('settings-panel.js')+"\nfunction pause(){releaseLook();reset();braking=false;menu.showModal()}")
    p.replace("let slow=0,last=0", "let last=0")
    p.cut(" if(drivingNow&&elapsed>42)slow++", " window.playStats=", " tuneResolution(elapsed,now)\n")
    p.replace("frameMs:elapsed,instances:", "frameMs:elapsed,raster:[canvas.width,canvas.height],scale:graphics.scale*renderScale,instances:")
    p.replace("   if(dirty)draw();\n }", """   if(dirty&&mayRender(now))draw();
 }""")
    p.replace("perfFrames++;const span", "perfFrames++;lastRender=started;const span")
