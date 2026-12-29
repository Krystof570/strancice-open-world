// OSM 23038563 on Rudé armády. Keep the terrain and railway below the slab.
// Use a feathered, monotone deck at the road approaches (DMR outside the cut).
function deckLift(x,z){
 if(x<151||x>196||z<554||z>644)return 0
 // Blend laterally as well: K Měnírně branches within the southern approach.
 const t=clamp(Math.min(z-554,644-z)/12,0,1)
 const u=clamp(Math.min(x-151,196-x)/16,0,1)
 return u*u*(3-2*u)*t*t*(3-2*t)*(-12.22+(z-560)*.0196-earth(x,z))
}
// Return only the exposed sides of the approaches to the DMR. Across the
// railway, the soffit stays above the cutting instead of forming a solid dam.
function edgeLift(x,z){
 if(x<151||x>196||z<554||z>644)return 0
 const w=x-(172.62+(z-571.38)*1.14/54.93)
 return z>=573&&z<=625&&w>=-4.8&&w<=3.35?deckLift(x,z):Math.min(0,deckLift(x,z))
}
