// Feed the V084 driving test the extra terrain layer used by the V086 world.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = path.resolve(__dirname,'../v084/rides.cjs');
const init = 'vm.createContext({grid,spec,dem,sections,console,Math})';
const script = fs.readFileSync(source,'utf8');
if (!script.includes(init)) throw Error('V084 ride fixture changed');
const adapter = script.replace(init, `vm.createContext({
    grid,spec,dem,sections,console,Math,
    groundCells86:spec.surface86 && new Uint8Array(unzip(spec.surface86.cells))
})`);
vm.runInNewContext(adapter,{require,console,Buffer,process,module},{filename:source});
