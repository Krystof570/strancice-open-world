"""Validate RGB8 history copies from an opaque canvas. The RGBA8 case is an expected negative control."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
 p=b.new_page()
 p.on('console',lambda msg:print(msg.text,flush=True))
 print(p.evaluate('''() => {
 let out=[]
 for(const alpha of [false,true]){
 const canvas=document.createElement("canvas")
 const g=canvas.getContext("webgl2",{alpha,antialias:false,preserveDrawingBuffer:false,powerPreference:'high-performance'})
 for(const useRGBA of [true,false]){
 g.bindTexture(g.TEXTURE_2D,g.createTexture());
 g.texImage2D(g.TEXTURE_2D,0,useRGBA?g.RGBA8:g.RGB8,256,100,0,useRGBA?g.RGBA:g.RGB,g.UNSIGNED_BYTE,null)
 g.copyTexSubImage2D(g.TEXTURE_2D,0,0,0,0,0,256,100)
 out.push([alpha,useRGBA,g.getError()])
 }
 }
 return out
 }'''))
 b.close()
