// The two tracks share an outer guard line across the eastern bridge.
// sign is in the rotated track frame. Leave the space between tracks open.
const outsideBridgeGuard=(track,sign)=>(track===0&&sign===1)||(track===1&&sign===-1);
