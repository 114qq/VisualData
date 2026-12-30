// Test context only. Observe each exported Memory without retaining its buffer.
(() => {
  const refs = [];
  for (const name of ["instantiate", "instantiateStreaming"]) {
    const original = WebAssembly[name];
    if (typeof original !== "function") continue;
    WebAssembly[name] = async function (...args) {
      const value = await Reflect.apply(original, this, args);
      const instance = value.instance || value;
      for (const item of Object.values(instance.exports)) {
        if (item instanceof WebAssembly.Memory && !refs.some(ref => ref.deref() === item)) {
          refs.push(new WeakRef(item));
        }
      }
      return value;
    };
  }
  Object.defineProperty(window, "__vdLinearBytes", {
    value: () => refs.map(ref => ref.deref()?.buffer.byteLength).filter(n => n !== undefined)
  });
})();
