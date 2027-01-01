(() => {
  const phase = () => window.benchPhase || 'scene'
  const stores = new Map()
  const buffers = new WeakMap()
  const bound = new Map()
  let bytes = 0, count = 0, metrics = {}, frameStart = 0
  const p = WebGL2RenderingContext.prototype
  const wrap = (name, fn) => {
    const original = p[name]
    p[name] = function (...args) { return fn(this, original, args) }
  }
  wrap('bindBuffer', (gl, original, args) => {
    bound.set(args[0], args[1])
    return original.apply(gl, args)
  })
  wrap('bufferData', (gl, original, args) => {
    const result = original.apply(gl, args)
    const buffer = bound.get(args[0])
    if (buffer) {
      const size = typeof args[1] === 'number' ? args[1] : args[1]?.byteLength || 0
      if (!buffers.has(buffer)) count++
      bytes += size - (buffers.get(buffer) || 0)
      buffers.set(buffer, size)
    }
    return result
  })
  wrap('deleteBuffer', (gl, original, args) => {
    if (buffers.has(args[0])) {
      bytes -= buffers.get(args[0])
      count--
      buffers.delete(args[0])
    }
    for (const [target, buffer] of bound)
      if (buffer === args[0]) bound.delete(target)
    return original.apply(gl, args)
  })
  for (const [name,n] of [['drawArrays',2],['drawElements',1],['drawArraysInstanced',2],['drawElementsInstanced',1]]) {
    wrap(name, (gl, original, args) => {
      const bucket = metrics[phase()] ||= [0,0]
      bucket[0]++
      if (args[0] === gl.TRIANGLES) bucket[1] += args[n] / 3 * (name.endsWith('Instanced') ? args.at(-1) : 1)
      return original.apply(gl, args)
    })
  }
  window.sceneProbe = {
    begin() { frameStart = performance.now(); metrics = {} },
    end() {
      if (!window.benchRows) return
      window.benchRows.push({cpu: performance.now()-frameStart, at: performance.now(), calls: metrics, ms:window.benchTimings, bytes, buffers:count})
    },
    memory() { return {bytes,buffers:count} }
  }
})()
