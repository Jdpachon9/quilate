/* El sello de los contratos, calculado en el navegador: las mismas cuentas de contratos/sello.py, para que cualquiera compruebe
   un contrato sin pedirle nada a Quilate. El contrato no sale del celular de quien lo revisa. */
const Sello = (() => {
  'use strict';
  const hex = b => Array.from(b, x => x.toString(16).padStart(2, '0')).join('');
  const bytes = h => Uint8Array.from(h.match(/../g) || [], x => parseInt(x, 16));
  const utf8 = t => new TextEncoder().encode(t);

  /* SHA-256 (norma FIPS 180-4). El navegador trae uno propio, pero responde con demora y no existe en páginas sin https;
     este permite recalcular la huella con cada tecla. Las pruebas lo comparan con el de Node y el de Python. */
  const PRIMOS = []; for (let n = 2; PRIMOS.length < 64; n++) if (PRIMOS.every(p => n % p)) PRIMOS.push(n);
  const fraccion = x => ((x - Math.floor(x)) * 4294967296) | 0;
  const INICIO = PRIMOS.slice(0, 8).map(p => fraccion(Math.sqrt(p))), K = PRIMOS.map(p => fraccion(Math.cbrt(p)));
  const giro = (x, n) => (x >>> n) | (x << (32 - n));
  function sha256(datos) {
    const n = datos.length, m = new Uint8Array((n + 72) & ~63), v = new DataView(m.buffer), h = Int32Array.from(INICIO), w = new Int32Array(64);
    m.set(datos); m[n] = 128;
    v.setUint32(m.length - 8, Math.floor(n / 536870912)); v.setUint32(m.length - 4, n << 3);
    for (let p = 0; p < m.length; p += 64) {
      for (let i = 0; i < 16; i++) w[i] = v.getInt32(p + i * 4);
      for (let i = 16; i < 64; i++) {
        const x = w[i - 15], y = w[i - 2];
        w[i] = w[i - 16] + (giro(x, 7) ^ giro(x, 18) ^ (x >>> 3)) + w[i - 7] + (giro(y, 17) ^ giro(y, 19) ^ (y >>> 10));
      }
      let [a, b, c, d, e, f, g, z] = h;
      for (let i = 0; i < 64; i++) {
        const t1 = (z + (giro(e, 6) ^ giro(e, 11) ^ giro(e, 25)) + ((e & f) ^ (~e & g)) + K[i] + w[i]) | 0;
        const t2 = ((giro(a, 2) ^ giro(a, 13) ^ giro(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) | 0;
        z = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      [a, b, c, d, e, f, g, z].forEach((x, i) => { h[i] += x; });
    }
    const s = new Uint8Array(32), r = new DataView(s.buffer);
    h.forEach((x, i) => r.setInt32(i * 4, x));
    return s;
  }

  /* El contrato como se firma: claves en orden alfabético, sin espacios, y solo textos y números enteros */
  function texto(x) {
    if (Array.isArray(x)) return '[' + x.map(texto).join(',') + ']';
    if (x && typeof x === 'object') return '{' + Object.keys(x).sort().map(k => JSON.stringify(k) + ':' + texto(x[k])).join(',') + '}';
    if (typeof x === 'string' || Number.isSafeInteger(x)) return JSON.stringify(x);
    throw new TypeError('Un contrato solo lleva textos y números enteros');
  }
  const huella = contrato => hex(sha256(utf8(texto(contrato))));

  /* Del contrato a la raíz del acta: «i:» es un vecino a la izquierda y «d:», a la derecha */
  const unir = (marca, ...partes) => { const t = new Uint8Array(1 + partes.reduce((a, p) => a + p.length, 0)); t[0] = marca; let n = 1; partes.forEach(p => { t.set(p, n); n += p.length; }); return sha256(t); };
  function llegaALaRaiz(h, camino, raiz) {
    let nudo = unir(0, bytes(h));
    for (const p of camino) { const v = bytes(p.slice(2)); nudo = p.startsWith('i:') ? unir(1, v, nudo) : unir(1, nudo, v); }
    return hex(nudo) === raiz;
  }

  /* true o false; null si el navegador no permite comprobar firmas */
  async function firmaValida(clave, firma, contrato) {
    const s = globalThis.crypto && crypto.subtle;
    if (!s) return null;
    try {
      const k = await s.importKey('raw', bytes(clave), {name: 'ECDSA', namedCurve: 'P-256'}, false, ['verify']);
      return await s.verify({name: 'ECDSA', hash: 'SHA-256'}, k, bytes(firma), utf8(texto(contrato)));
    } catch (e) { return false; }
  }

  return {sha256, hex, utf8, texto, huella, llegaALaRaiz, firmaValida};
})();
if (typeof module !== 'undefined') module.exports = Sello;
