/* Quilate: la app de la página, las propuestas de negocio y el chat de Mary. Los datos de quien se registra se quedan en su celular. */
{
const $ = id => document.getElementById(id);
const WHATSAPP = ''; // número del chat de Mary con indicativo y sin +, por ejemplo 573001112233
const MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
const cop = n => '$\u00a0' + Math.round(n).toLocaleString('es-CO');
const mill = n => '$ ' + (n / 1e6).toLocaleString('es-CO', {maximumFractionDigits: 1}) + ' M';
const gr = n => (Math.round(n * 10) / 10).toLocaleString('es-CO') + ' g';
const num = (el, max) => { const v = parseFloat(el.value); return isFinite(v) && v > 0 ? Math.min(v, max) : 0; };
const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const ico = n => `<svg class="i" aria-hidden="true"><use href="#i-${n}"/></svg>`;
const tiene = (o, k) => Object.prototype.hasOwnProperty.call(o, k); // solo las claves propias: «constructor» o «toString» no cuentan
const norm = s => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[¿?¡!.,;:]/g, ' ').replace(/\s+/g, ' ').trim();
const BASE = 400000, TRM = 3496;
// Los minerales: regalías de la Ley 141 de 1994, modificada por la Ley 756 de 2002, y topes de la minería de
// subsistencia de la Resolución 40103 de 2017, al mes y al año. Son los mismos del chat de WhatsApp (bot/minerales.py).
const MIN = {
  oro: {n: 'Oro', t: 'oro', reg: 4, u: 'g', ul: 'gramos finos', pl: 'gramos', s: 'gramo', el: 'el gramo', tope: [35, 420], ico: 'gold', ej: 28, max: 5000},
  plata: {n: 'Plata', t: 'plata', reg: 4, u: 'g', ul: 'gramos', pl: 'gramos', s: 'gramo', el: 'el gramo', tope: [35, 420], ico: 'gold', ej: 100, max: 50000},
  platino: {n: 'Platino', t: 'platino', reg: 5, u: 'g', ul: 'gramos', pl: 'gramos', s: 'gramo', el: 'el gramo', tope: [35, 420], ico: 'gold', ej: 10, max: 5000},
  esmeraldas: {n: 'Esmeraldas', t: 'esmeralda', reg: 1.5, u: 'quilates', ul: 'quilates', pl: 'quilates', s: 'quilate', el: 'el quilate', tope: [50, 600], ico: 'gem', ej: 20, max: 100000},
  gemas: {n: 'Otras gemas', t: 'gemas', reg: 1.5, u: 'quilates', ul: 'quilates', pl: 'quilates', s: 'quilate', el: 'el quilate', tope: [1000, 12000], ico: 'gem', ej: 200, max: 1000000},
  carbon: {n: 'Carbón', t: 'carbón', reg: 5, u: 't', ul: 'toneladas', pl: 'toneladas', s: 'tonelada', el: 'la tonelada', tope: null, ico: 'rock', ej: 30, max: 100000},
  metalicos: {n: 'Metálicos y críticos', t: 'mineral metálico', reg: 5, u: 't', ul: 'toneladas', pl: 'toneladas', s: 'tonelada', el: 'la tonelada', tope: null, ico: 'rock', ej: 10, max: 100000},
  no_metalicos: {n: 'Otros no metálicos', t: 'mineral no metálico', reg: 3, u: 't', ul: 'toneladas', pl: 'toneladas', s: 'tonelada', el: 'la tonelada', tope: null, ico: 'rock', ej: 20, max: 100000},
  arenas: {n: 'Arenas y gravas', t: 'arenas y gravas', reg: 1, u: 'm³', ul: 'metros cúbicos', pl: 'metros cúbicos', s: 'metro cúbico', el: 'el metro cúbico', tope: [120, 1440], ico: 'rock', ej: 100, max: 100000},
  arcillas: {n: 'Arcillas', t: 'arcilla', reg: 1, u: 't', ul: 'toneladas', pl: 'toneladas', s: 'tonelada', el: 'la tonelada', tope: [80, 960], ico: 'rock', ej: 50, max: 100000},
  niquel: {n: 'Níquel', t: 'níquel', reg: 12, u: 't', ul: 'toneladas', pl: 'toneladas', s: 'tonelada', el: 'la tonelada', tope: null, ico: 'rock', ej: 10, max: 100000}
};
const qty = (n, m) => { const v = Math.round(n * 10) / 10; return v.toLocaleString('es-CO') + ' ' + (v === 1 && MIN[m].u === 'quilates' ? 'quilate' : MIN[m].u); };
const deLa = m => (MIN[m].el.startsWith('la ') ? 'de la ' : 'del ') + MIN[m].s;
const unaU = m => (MIN[m].el.startsWith('la ') ? 'una ' : 'un ') + MIN[m].s;
const pct = n => n.toLocaleString('es-CO') + ' %';
// Precios de los casos de ejemplo: el del oro es una referencia de mercado; los demás son montos de ejemplo
const REF = {oro: BASE, esmeraldas: 100000, carbon: 220000};
const PNOTE = {
  oro: 'Referencia: unos 115 dólares por gramo a finales de noviembre de 2026.',
  esmeraldas: 'Precio de ejemplo: cada lote de esmeralda se negocia según su calidad.',
  carbon: 'Precio de ejemplo, cerca del precio base de regalías del carbón térmico de consumo interno en 2026 (<a href="https://docs.upme.gov.co/Normatividad/Anexo_Tecnico_Suscrito_202601400002966_signed.pdf" target="_blank" rel="noopener">UPME</a>).'
};
const BUYERS = {
  oro: [{name: 'Comercializadora Oro Andino', ok: true}, {name: 'Planta de beneficio La Esperanza', ok: true}, {name: 'Compraventa sin registro', ok: false}],
  esmeraldas: [{name: 'Comercializadora Piedra Verde', ok: true}, {name: 'Taller de talla El Cerro', ok: true}, {name: 'Comprador sin registro', ok: false}],
  carbon: [{name: 'Coquizadora del Altiplano', ok: true}, {name: 'Acopio Carbones del Centro', ok: true}, {name: 'Patio de acopio sin registro', ok: false}]
};
// La persona no tiene compradores de ejemplo: elige entre uno con RUCOM y otro sin registro
const BUY_YO = [{name: 'Comercializadora con RUCOM', ok: true}, {name: 'Comprador sin RUCOM', ok: false}];
const buyersOf = p => BUYERS[p.min] || BUY_YO;
const now = new Date(), Y = now.getFullYear(), M = now.getMonth(), D = now.getDate();
const day = d => new Date(Y, M, Math.min(d, D));
const fmtDate = d => d.getDate() + ' ' + MES[d.getMonth()];
const months = [];
for (let i = 5; i >= 0; i--) months.push(MES[new Date(Y, M - i, 1).getMonth()]);
const trz = n => 'TRZ-' + (480000 + n * 7919 % 100000);
let lot = 7, panel = 'comprador', cur = 'luis', exM = 'oro';

const PROF = {
  luis: {k: 'luis', name: 'Luis Carvajal', first: 'Luis', ini: 'LC', kind: 'titular', min: 'oro', role: 'Minero con título', sub: 'Mina de oro de una asociación minera, título HFM-0042',
    ver: 'Verificado: identidad, título, ubicación y listas restrictivas', cap: 120, P: {reg: 4, fon: 3, cuo: 12}, g0: 28, loan: true,
    hist: [84, 92, 78, 101, 95], prev: 0, sen: 6, saldo0: 3250000, tel: '4521',
    sales: [{code: 'LOTE-0006', n: 6, date: day(2), buyer: 1, g: 16, price: BASE, loan: true}, {code: 'LOTE-0005', n: 5, date: day(1), buyer: 0, g: 14, price: BASE, loan: true}]},
  rosa: {k: 'rosa', name: 'Rosa Elena Díaz', first: 'Rosa', ini: 'RD', kind: 'barequero', min: 'oro', role: 'Barequera', sub: 'Barequeo de oro, inscrita en Génesis',
    ver: 'Verificada: identidad, inscripción en Génesis, ubicación y listas restrictivas', cap: 35, P: {reg: 4, fon: 0, cuo: 10}, g0: 8, loan: false,
    hist: [22, 0, 26, 33, 28], prev: 150, sen: 12, saldo0: 640000, tel: '7310',
    sales: [{code: 'LOTE-0004', n: 4, date: day(1), buyer: 0, g: 12, price: BASE, loan: false}]},
  marta: {k: 'marta', name: 'Marta Rincón', first: 'Marta', ini: 'MR', kind: 'titular', min: 'esmeraldas', role: 'Minera con título', sub: 'Mina de esmeraldas, título GLK-0117',
    ver: 'Verificada: identidad, título, ubicación y listas restrictivas', cap: 400, P: {reg: 1.5, fon: 3, cuo: 12}, g0: 60, loan: false,
    hist: [310, 260, 340, 295, 330], prev: 0, sen: 9, saldo0: 4100000, tel: '2209',
    sales: [{code: 'LOTE-0003', n: 3, date: day(2), buyer: 0, g: 85, price: 100000, loan: false}, {code: 'LOTE-0002', n: 2, date: day(1), buyer: 1, g: 120, price: 95000, loan: false}]},
  jorge: {k: 'jorge', name: 'Jorge Ruiz', first: 'Jorge', ini: 'JR', kind: 'titular', min: 'carbon', role: 'Minero con título', sub: 'Mina de carbón, título JCT-0386',
    ver: 'Verificado: identidad, título, ubicación y listas restrictivas', cap: 900, P: {reg: 5, fon: 3, cuo: 12}, g0: 30, loan: true,
    hist: [610, 680, 590, 720, 700], prev: 0, sen: 18, saldo0: 5800000, tel: '6684',
    sales: [{code: 'LOTE-0001', n: 1, date: day(1), buyer: 0, g: 160, price: 220000, loan: true}]}
};
// Otros vendedores de ejemplo en la vista del comprador, por mineral
const OTHERS = {
  oro: [{who: 'Asociación El Porvenir', g: 47, date: day(4)}, {who: 'Ana Lozano', g: 18, date: day(3)}, {who: 'Pedro Cuéllar', g: 9.5, date: day(3)}, {who: 'Asociación La Esperanza', g: 61, date: day(2)}, {who: 'María Rojas', g: 22, date: day(1)}],
  esmeraldas: [{who: 'Hernán Gil', g: 40, date: day(4)}, {who: 'Asociación El Mirador', g: 210, date: day(3)}, {who: 'Luz Dary Ortiz', g: 25, date: day(2)}],
  carbon: [{who: 'Mina La Cumbre', g: 340, date: day(4)}, {who: 'Asociación Vereda Alta', g: 520, date: day(3)}, {who: 'Édgar Patiño', g: 95, date: day(1)}]
};
const pf = () => PROF[cur];
const monthG = p => p.sales.reduce((a, s) => a + s.g, 0);
const year12 = p => p.prev + p.hist.reduce((a, b) => a + b, 0) + monthG(p);
const split = (g, price, loan, P) => {
  const gross = g * price, reg = gross * P.reg / 100, fon = gross * P.fon / 100, cuo = loan ? gross * P.cuo / 100 : 0;
  return {gross, reg, fon, cuo, net: gross - reg - fon - cuo};
};
Object.values(PROF).forEach(p => { p.inp = {g: p.g0, price: REF[p.min], loan: p.loan}; p.sales.forEach(s => { s.s = split(s.g, s.price, s.loan, p.P); }); });

/* ---------- Tu Quilate: la app con el nombre de quien se registró con Mary ---------- */
// Quien se registra con Mary, aquí en el chat o por WhatsApp, ve la app con su nombre y todo en cero, y simula ventas
// que suman a su cuenta, a su expediente y a su ahorro. El botón de Mary en WhatsApp abre una dirección como
// …/#hola?n=María&p=barequero&m=oro. Lo que va después del # no viaja a ningún servidor: la app lo lee, lo guarda
// solo en este celular y lo quita de la dirección. No hay saldo real: Quilate no recibe depósitos.
const YO_KEY = 'quilate.yo';
const PERFIL_YO = {titular: 'Minería con título', formalizacion: 'Minería en formalización', barequero: 'Barequeo o subsistencia', asociacion: 'Asociación o cooperativa minera', comprador: 'Comprador de minerales', financiera: 'Entidad financiera', inversionista: 'Inversionista o socio', institucion: 'Gremio o entidad pública', otro: 'Aliado del piloto'};
const MINEROS_YO = ['titular', 'formalizacion', 'barequero', 'asociacion'];
function leerYo(q) {
  const s = new URLSearchParams(q), p = s.get('p') || '', m = s.get('m') || '';
  const n = (s.get('n') || '').replace(/[^\p{L}\p{M}'’ -]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 30);
  if (!n || !tiene(PERFIL_YO, p)) return null;
  return {n, p, m: tiene(MIN, m) ? m : '', v: (s.get('v') || '').replace(/[^\p{L}\p{N}$., -]/gu, '').slice(0, 40), f: new Date().toISOString().slice(0, 10), ventas: [], vio: {}};
}
function guardarYo() { try { if (YO) localStorage.setItem(YO_KEY, JSON.stringify(YO)); else localStorage.removeItem(YO_KEY); } catch (e) {} }
// Lo guardado se revisa igual que lo que llega en la dirección: un dato dañado se descarta y la app abre como la primera vez
function revisarYo(g) {
  const y = g && typeof g === 'object' ? leerYo(new URLSearchParams({n: g.n || '', p: g.p || '', m: g.m || '', v: g.v || ''}).toString()) : null;
  if (!y) return null;
  const n = x => typeof x === 'number' && isFinite(x), compradores = (BUYERS[y.m] || BUY_YO).length;
  if (/^\d{4}-\d{2}-\d{2}$/.test(g.f)) y.f = g.f;
  if (g.vio) ['credito', 'fondo'].forEach(k => { if (g.vio[k]) y.vio[k] = 1; });
  y.ventas = (Array.isArray(g.ventas) ? g.ventas : []).filter(v => v && v.s && /^LOTE-\d{4,}$/.test(v.code) && Number.isInteger(v.n) && !isNaN(Date.parse(v.t)) && Number.isInteger(v.buyer) && v.buyer >= 0 && v.buyer < compradores
    && n(v.g) && n(v.price) && ['gross', 'reg', 'fon', 'cuo', 'net'].every(k => n(v.s[k])));
  return y;
}
let YO = null;
try { YO = revisarYo(JSON.parse(localStorage.getItem(YO_KEY) || 'null')); } catch (e) { YO = null; }
if (/^#(hola\?|instalar$)/.test(location.hash)) {
  if (location.hash.startsWith('#hola?')) { const y = leerYo(location.hash.slice(6)); if (y) { YO = y; guardarYo(); } }
  try { history.replaceState(null, '', location.pathname + location.search + (YO ? '#inicio' : '#nosotros')); } catch (e) {}
}
const esMinero = () => !!YO && MINEROS_YO.includes(YO.p);
let modoYo = !!YO;
const primero = n => String(n).trim().split(/\s+/)[0];
const iniDe = n => String(n).trim().split(/\s+/).slice(0, 2).map(w => w.charAt(0)).join('').toUpperCase();
// Volumen de referencia para el expediente: el tope del mes en subsistencia; con título, cuatro veces la venta de ejemplo
const capYo = (m, sub) => !m ? 0 : sub ? MIN[m].tope[0] : MIN[m].ej * 4;
function crearYo() {
  delete PROF.yo;
  if (!YO) return;
  const sub = YO.p === 'barequero', m = YO.m && (!sub || MIN[YO.m].tope) ? YO.m : '';
  PROF.yo = {k: 'yo', yo: true, name: YO.n, first: primero(YO.n), ini: iniDe(YO.n), kind: sub ? 'barequero' : 'titular', min: m,
    role: PERFIL_YO[YO.p], sub: 'tu simulación', ver: '', cap: capYo(m, sub), P: {reg: m ? MIN[m].reg : 0, fon: sub ? 0 : 3, cuo: sub ? 10 : 12}, g0: m ? MIN[m].ej : 0, loan: false,
    hist: [0, 0, 0, 0, 0], prev: 0, sen: 0, saldo0: 0, tel: '', sales: (YO.ventas || []).filter(v => v && v.s).map(v => Object.assign({}, v, {date: new Date(v.t)}))};
  PROF.yo.inp = {g: PROF.yo.g0, price: REF[m] || '', loan: false};
}
crearYo();
function guardarVentasYo() {
  if (!YO || !PROF.yo) return;
  YO.ventas = PROF.yo.sales.map(s => ({code: s.code, n: s.n, t: s.date.toISOString(), buyer: s.buyer, g: s.g, price: s.price, loan: s.loan, flag: !!s.flag, s: s.s}));
  guardarYo();
}
function marcar(k) { if (!YO || !modoYo) return; YO.vio = YO.vio || {}; if (!YO.vio[k]) { YO.vio[k] = 1; guardarYo(); } }
function setMinYo(m) {
  const p = PROF.yo; if (!p) return;
  m = MIN[m] ? m : '';
  if (p.kind === 'barequero' && m && !MIN[m].tope) m = '';
  if (m === p.min) return;
  const habia = p.sales.length;
  YO.m = m; YO.ventas = []; guardarYo(); crearYo(); setProfile('yo');
  if (habia) toast('Cambiaste de mineral: tu simulación empieza otra vez en cero.');
}
const ejemploDe = () => YO && YO.m === 'oro' ? (YO.p === 'barequero' ? 'rosa' : 'luis') : (YO && PERS[YO.m]) || 'luis';
const minYoOpts = p => '<option value="">Elige tu mineral</option>' + Object.keys(MIN).filter(k => p.kind !== 'barequero' || MIN[k].tope).map(k => `<option value="${k}"${k === p.min ? ' selected' : ''}>${MIN[k].n}</option>`).join('');
// «Empieza a simular»: lo que puede probar quien se registró, y lo que ya probó
function renderYo() {
  const p = PROF.yo, sub = p.kind === 'barequero', v = YO.vio || {};
  const pasos = [
    ['data-ir="vender"', p.sales.length > 0, 'Simula una venta', p.min ? 'Escribe cuánto ' + nomMin(p.min) + ' venderías y mira cómo te llega, ya repartido' : 'Elige tu mineral, escribe cuánto venderías y mira cómo te llega'],
    ['data-ir="credito"', !!v.credito, 'Mira tu expediente de crédito', 'Cada venta suma puntos para pedir un crédito'],
    [sub ? 'data-sheet="reparto"' : 'data-sheet="fondo"', !!v.fondo, sub ? 'Mira cómo se reparte cada venta' : 'Revisa tu ahorro para el cierre', sub ? 'Regalías, cuota y lo que te queda' : 'El 3 % de cada venta va al fondo, y tres cuartas partes son tuyas']
  ];
  $('yoT').textContent = pasos.filter(x => x[1]).length >= 3 ? '¡Vas muy bien, ' + p.first + '!' : 'Empieza a simular';
  $('yoSub').textContent = p.sales.length ? 'Ya simulaste ' + (p.sales.length === 1 ? 'una venta' : p.sales.length + ' ventas') + '. Sigue probando lo que haría la app con tus números:' : 'Tu Quilate arranca en cero. Prueba con tus propios números lo que haría la app:';
  $('yoPasos').innerHTML = pasos.map((x, i) => `<button class="row row2${x[1] ? ' ok' : ''}" type="button" ${x[0]}><span class="ck">${x[1] ? ico('check') : i + 1}</span><span class="t"><b>${x[2]}</b><small>${x[3]}</small></span><svg class="i c"><use href="#i-chev"/></svg></button>`).join('');
}
function renderPerfilYo() {
  const el = $('pYo'); el.hidden = !YO;
  if (!YO) { el.innerHTML = ''; return; }
  const m = MIN[YO.m], d = [['Nombre', YO.n], ['Perfil', PERFIL_YO[YO.p]]];
  if (m) d.push(['Mineral', m.n]);
  if (YO.v) d.push(['Ventas al mes', YO.v]);
  if (YO.f) d.push(['Registro', YO.f.split('-').reverse().join('/')]);
  el.innerHTML = `<h2 class="t2">Tu registro con Mary</h2><dl class="dl" style="margin-top:12px">${d.map(x => `<dt>${x[0]}</dt><dd>${esc(x[1])}</dd>`).join('')}</dl><p class="note">Tus datos y tus ventas simuladas están solo en este celular: la app no los manda a ningún lado.</p><div class="pills"><button class="pill" type="button" data-sheet="reiniciar">Empezar de cero</button><button class="pill" type="button" data-sheet="olvidar">Borrar mis datos</button></div>`;
}
function credYoHTML(p) {
  const sub = p.kind === 'barequero';
  const comp = [[sub ? 'Identidad, inscripción en Génesis y ubicación verificadas' : 'Identidad, título y ubicación verificados', 30], ['Meses con ventas trazadas', 25], ['Volumen de lo que vendes', 20],
    [sub ? 'Ventas dentro del tope de subsistencia' : 'Ventas que cuadran con la capacidad de la mina', 15], ['Antigüedad del historial', 10]];
  return '<p class="big">Empieza con tu primera venta</p><p class="sub">Cada venta que simules suma a tu expediente. Con él, una entidad aliada decide si te presta y cuánto, y la cuota sale de cada venta.</p>'
    + `<ul class="checks camino">${comp.map((c, i) => `<li class="info"><span class="ck">${i + 1}</span><span><b>${c[0]}</b><small>Hasta ${c[1]} de 100 puntos</small></span></li>`).join('')}</ul>`
    + '<div class="pills"><button class="pill pri" type="button" data-ir="vender">Simula tu primera venta</button><button class="pill" type="button" data-ejemplo>Ver un expediente de ejemplo</button></div>';
}
function olvidarHTML() {
  return ['Borrar tus datos de este celular', '<p>La app deja de mostrar tu nombre y borra tus ventas simuladas. Si también te registraste por WhatsApp, escríbele a Mary «borrar mis datos» para borrarlos allá.</p><div class="pills"><button class="pill pri" type="button" id="olvidarYa">Borrar de este celular</button><button class="pill" type="button" data-close>Cancelar</button></div>',
    () => $('olvidarYa').addEventListener('click', () => { YO = null; guardarYo(); crearYo(); closeSheet(); setProfile('luis'); go('nosotros'); toast('Listo: borré tus datos de este celular.'); })];
}
function reiniciarHTML() {
  return ['Empezar de cero', '<p>Se borran tus ventas simuladas y todo vuelve a cero. Tu registro se mantiene.</p><div class="pills"><button class="pill pri" type="button" id="reiniciarYa">Volver a cero</button><button class="pill" type="button" data-close>Cancelar</button></div>',
    () => $('reiniciarYa').addEventListener('click', () => { YO.ventas = []; YO.vio = {}; guardarYo(); crearYo(); setProfile('yo'); closeSheet(); go('inicio'); toast('Listo: tu Quilate volvió a cero.'); })];
}
function traerHTML() {
  const per = Object.keys(PERFIL_YO).map(k => `<option value="${k}">${PERFIL_YO[k]}</option>`).join('');
  const min = '<option value="">Prefiero no decir</option>' + Object.keys(MIN).map(k => `<option value="${k}">${MIN[k].n}</option>`).join('');
  return ['¿Ya te registraste?', `<p class="sub">Escribe lo mismo que le contaste a Mary y entra a tu Quilate. Estos datos se quedan en este celular.</p><form id="traerF" novalidate><label class="field" for="tN"><span>Tu nombre</span><input id="tN" type="text" maxlength="30" autocomplete="given-name"></label><label class="field" for="tP"><span>Tu perfil</span><select id="tP">${per}</select></label><label class="field" for="tM"><span>Tu mineral</span><select id="tM">${min}</select></label><div class="pills"><button class="pill pri" type="submit">Entrar a mi Quilate</button></div></form>`,
    () => $('traerF').addEventListener('submit', e => {
      e.preventDefault();
      const y = leerYo(new URLSearchParams({n: $('tN').value, p: $('tP').value, m: $('tM').value}).toString());
      if (!y) { toast('Escribe tu nombre.'); return; }
      YO = y; guardarYo(); crearYo(); closeSheet(); setProfile('yo'); go('inicio'); toast('Te damos la bienvenida a tu Quilate, ' + primero(YO.n) + '.');
    })];
}
const saldo = p => p.saldo0 + p.sales.reduce((a, s) => a + s.s.net, 0);
const parts = (s, kind, P) => [
  ['Regalías', s.reg, 'c-reg', 'Tasa de referencia: ' + pct(P.reg)],
  ['Fondo de cierre', s.fon, 'c-fon', kind === 'titular' ? '75 % a tu subcuenta y 25 % a la bolsa solidaria' : 'No aplica: la minería de subsistencia no tiene título'],
  ['Cuota del crédito', s.cuo, 'c-cuo', s.cuo ? 'Se descuenta antes de girar' : 'Sin crédito activo'],
  ['Te llega', s.net, 'c-net', 'A tu cuenta, por Bre‑B']
];
const barHTML = (s, kind, P, zero) => s.gross > 0 ? parts(s, kind, P).filter(x => x[1] > 0).map(x => `<span class="${x[2]}" data-w="${(x[1] / s.gross * 100).toFixed(2)}" style="width:${zero ? 0 : (x[1] / s.gross * 100).toFixed(2)}%"></span>`).join('') : '';
const legHTML = (s, kind, P) => parts(s, kind, P).map(x => `<li><i class="${x[2]}"></i><span>${x[0]}<small>${x[3]}</small></span><b class="num">${cop(x[1])}</b></li>`).join('');
const grow = el => requestAnimationFrame(() => requestAnimationFrame(() => el.querySelectorAll('.sbar span[data-w]').forEach(x => { x.style.width = x.dataset.w + '%'; })));
const EX = {oro: 28, esmeraldas: 60, carbon: 30};
function exampleHTML(m) {
  const mi = MIN[m], P = {reg: mi.reg, fon: 3, cuo: 12}, s = split(EX[m], REF[m], true, P);
  return `<p class="sub">Neto al minero por ${qty(EX[m], m)} de ${mi.t} a ${cop(REF[m])} ${mi.el}</p><p class="big num">${cop(s.net)}</p><div class="sbar">${barHTML(s, 'titular', P, true)}</div><ul class="lg">${legHTML(s, 'titular', P)}</ul><p class="note">${PNOTE[m]}</p>`;
}
function renderEx() {
  document.querySelectorAll('#exSeg button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.m === exM)));
  $('exSplit').innerHTML = exampleHTML(exM); grow($('exSplit'));
}

const big = x => x >= 1e12 ? (x / 1e12).toLocaleString('es-CO', {maximumFractionDigits: 1}) + ' billones' : Math.round(x / 1e6).toLocaleString('es-CO') + ' millones';
function renderCalc() {
  const b = +$('cT').value || 2, c = +$('cC').value || 0.5;
  const flow = b * 1e12, rev = flow * c / 100;
  $('cTv').textContent = b.toLocaleString('es-CO') + ' billones';
  $('cCv').textContent = c.toLocaleString('es-CO', {minimumFractionDigits: 1, maximumFractionDigits: 1}) + ' %';
  $('cRev').textContent = '$ ' + big(rev);
  $('cSub').textContent = 'Unos US$ ' + (rev / TRM / 1e6).toLocaleString('es-CO', {maximumFractionDigits: 1}) + ' millones al año. Ese flujo equivale al ' + (flow / TRM / 16060e6 * 100).toLocaleString('es-CO', {maximumFractionDigits: 1}) + ' % de las exportaciones mineras de Colombia en 2025.';
}

/* ---------- Qué hacemos: las cinco propuestas de negocio ---------- */
// Estimados del equipo para conversar con aliados e inversionistas; los supuestos de cada ejemplo van escritos al lado.
const PROPS = [
  {k: 'pagos', n: 'Pagos trazados por Bre‑B', paso: 'Cobrar', ico: 'key', fase: 0, cuando: 'Meses 0 a 6',
    frase: 'Cada venta, pagada al instante, repartida y con soporte',
    lead: 'Es la base de todo: el comprador paga una sola vez y el minero recibe su dinero al instante, con las regalías, el ahorro y la cuota del crédito ya separados.',
    nec: 'El minero legal vende y cobra en efectivo o con transferencias sin soporte. Para el banco, ese dinero no tiene un origen demostrable, y ante la duda prefiere no tenerlo de cliente. Mientras tanto, el oro que pasa por canales formales cae y las regalías no se pueden rastrear.',
    facts: [['1 de 4', 'pesos de regalías del oro tiene un origen que se puede rastrear.', 'El Colombiano', 'https://www.elcolombiano.com/negocios/precio-oro-record-historico-colombia-mineria-ilegal-EE29967982'],
      ['36 millones', 'de usuarios y 245 entidades ya están conectados a Bre‑B, los pagos inmediatos del Banco de la República.', 'Banco de la República', 'https://banrep.gov.co/es/noticias/bre-b-cumple-un-anio-en-colombia']],
    como: [['El comprador registra el lote', 'Solo compradores con RUCOM vigente, el registro de comercializadores de minerales. El lote lleva certificado de origen y código de trazabilidad.'],
      ['Los dos firman el contrato', 'Peso, calidad, precio y plazo quedan en un contrato con firma electrónica. Su sello va a una blockchain pública, donde nadie puede cambiarlo. <a href="#contratos">Compruébalo</a>.'],
      ['Paga una sola vez por Bre‑B', 'Desde su banco, a la llave del minero, a cualquier hora.'],
      ['La plataforma reparte el pago', 'Separa las regalías del mineral, el aporte al fondo de cierre y la cuota del crédito; al minero le llega el resto.'],
      ['Cada venta arma el historial', 'Queda en el expediente del minero, que después le abre la cuenta, el crédito y el seguro.']],
    gana: {txt: 'Cobra a quienes ya sienten el problema: el comprador, que necesita probar el origen de lo que compra, y la entidad financiera, que recibe clientes verificados. Para el minero, registrarse no cuesta.',
      filas: [['Comisión al comprador', '0,5 %', 'De cada pago trazado'], ['Tarifa a la entidad financiera', '$ 40.000', 'Por cada expediente verificado que recibe']],
      v: 10000e6, ej: 'Si pasan 2 billones de pesos al año por la plataforma, de cualquier mineral, la comisión deja unos 10.000 millones. En el piloto, 40 mineros que venden 33 millones al mes mueven 1.320 millones mensuales: unos 6,6 millones de comisión al mes.'},
    legal: ['No necesita licencia financiera mientras Quilate no reciba ni guarde el dinero: el pago va de la cuenta del comprador a la del minero por Bre‑B, a través de una entidad vigilada por la Superintendencia Financiera.',
      'Un contrato con un banco o una cooperativa que participe en Bre‑B, o con un proveedor de pagos que ya esté conectado.',
      'Solo compradores con RUCOM vigente y lotes con certificado de origen, conectados con uno de los operadores de trazabilidad que habilitó la Agencia Nacional de Minería. Registrar las compras a mineros de subsistencia será obligatorio desde el 15 de enero de 2027 (Resolución 3824 de 2025).',
      'Contratos con firma electrónica acordada por las partes (Ley 527 de 1999 y Decreto 2364 de 2012), sobre un modelo revisado por un abogado. En la blockchain queda solo la huella, sin datos personales.',
      'Un sistema de prevención del lavado de activos, como el SAGRILAFT que pide la Superintendencia de Sociedades, con oficial de cumplimiento.',
      'Datos personales tratados con autorización del minero, como manda la Ley 1581 de 2012.',
      'Nunca recibir dinero del público: eso es captación ilegal (Decreto 1981 de 1988).'],
    equipo: [['Fundador y director de producto', 'Juan David Pachón: producto, pagos y relación con aliados.'], ['Desarrollador de pagos y servidor', 'Bre‑B, trazabilidad, listas restrictivas y seguridad.'],
      ['Desarrollador de la app', 'La app de la página y el chat de WhatsApp con Mary.'], ['Oficial de cumplimiento', 'Prevención del lavado de activos y verificación de mineros y compradores.'],
      ['Gestor de campo minero', 'Años de trabajo con asociaciones; acompaña el piloto en la mina.'], ['Abogado minero y financiero', 'Asesor por horas para contratos y permisos.']],
    inv: 480e6, uso: [['Equipo durante 9 meses', 265e6], ['Tecnología e integraciones', 85e6, 'Bre‑B, trazabilidad, listas restrictivas y servidores'], ['Piloto en campo', 60e6, 'Viajes, capacitación y acompañamiento a 40 mineros'], ['Cumplimiento y legal', 40e6], ['Reserva', 30e6]],
    sim: ['#vender', 'Simula una venta']},
  {k: 'credito', n: 'Microcrédito minero', paso: 'Financiar', ico: 'file', fase: 1, cuando: 'Meses 6 a 18',
    frase: 'Crédito que se paga solo con cada venta',
    lead: 'Con meses de ventas trazadas, el minero llega a la entidad con su expediente listo. La entidad presta, y la cuota se descuenta de cada venta antes de girarle, como una libranza.',
    nec: 'Sin crédito formal, al minero le quedan el gota a gota o el adelanto del comprador, caros y sin historial. Los recursos para prestar existen; lo que falta es un cliente que la entidad pueda verificar.',
    facts: [['21 %', 'de los mineros de subsistencia tenía algún crédito en 2021; entre los titulares, el 59 %, y sobre todo tarjeta, no financiación para equipos.', 'Banca de las Oportunidades', 'https://www.portafolio.co/economia/finanzas/mineros-de-subsistencia-44-con-producto-financiero-activo-566038'],
      ['70 %', 'de las operaciones de crédito que respaldó FGA Fondo de Garantías entre enero y julio de 2026 las originaron fintech.', 'Valora Analitik', 'https://www.valoraanalitik.com/?p=613158']],
    como: [['El historial arma el expediente', 'Meses con ventas, volumen, coherencia con la mina y antigüedad dan un puntaje y un cupo sugerido.'],
      ['La entidad aprueba y desembolsa', 'Por Bre‑B, a la cuenta del minero, en días y no en semanas.'],
      ['La cuota sale de cada venta', 'Se descuenta antes de girar, con autorización del minero: no tiene que ir a pagar.'],
      ['El cupo crece', 'Si paga bien, pasa de capital de trabajo, como combustible e insumos, a crédito para equipos y producción más limpia.']],
    gana: {txt: 'Quilate no presta recursos propios: origina el crédito y lo recauda. La entidad le paga por cada crédito que le llega listo y por cada cuota que se cobra en la venta. Más adelante, si el volumen lo justifica, se puede crear una cartera propia financiada con capital y deuda, nunca con depósitos del público.',
      filas: [['Comisión de originación', '3 %', 'De cada desembolso, a cargo de la entidad'], ['Tarifa de recaudo', '1 %', 'De cada cuota descontada en la venta']],
      v: 246e6, ej: '1.500 créditos al año de 4 millones en promedio son 6.000 millones desembolsados: 180 millones de originación. Recaudar unos 6.600 millones en cuotas deja otros 66 millones.'},
    legal: ['Presta una entidad vigilada o especializada en microcrédito: un banco, una cooperativa de ahorro y crédito o una compañía de financiamiento. Quilate no presta dinero propio ni recibe depósitos (Decreto 1981 de 1988).',
      'Las modalidades de crédito popular productivo rural y urbano, de hasta 6 salarios mínimos, y el crédito productivo, que creó el Decreto 455 de 2023. La tasa, siempre por debajo de la usura que certifica la Superintendencia Financiera.',
      'Autorización expresa del minero para descontar la cuota de cada venta.',
      'Reportes a centrales de riesgo con las reglas del habeas data financiero (Ley 1266 de 2008) y cobranza con los límites de la Ley 2300 de 2023.',
      'Con autorización del minero, sus datos en otras entidades pueden sumar al puntaje gracias a las finanzas abiertas obligatorias (Decreto 368 de 2026).',
      'Garantías del Fondo Nacional de Garantías o de FGA para bajarle el riesgo a la entidad.'],
    equipo: [['Analista de riesgo y datos', 'Arma el puntaje con el historial de ventas.'], ['Gestor de cobranza y acompañamiento', 'En campo, con trato cercano y sin presión indebida.'],
      ['Responsable de alianzas financieras', 'Negocia con bancos, cooperativas y fondos de garantía.'], ['Abogado financiero', 'Contratos, autorizaciones de descuento y protección al consumidor.']],
    inv: 560e6, uso: [['Garantía de primera pérdida para la entidad', 200e6, 'El 10 % de una cartera piloto de 2.000 millones: si los primeros créditos fallan, Quilate responde primero'], ['Equipo durante 12 meses', 170e6], ['Modelo de puntaje y tecnología de recaudo', 100e6], ['Legal y cumplimiento', 45e6], ['Reserva', 45e6]],
    sim: ['#credito', 'Mira cómo se arma el expediente']},
  {k: 'bolsillos', n: 'Bolsillos con rentabilidad', paso: 'Ahorrar', ico: 'pie', fase: 1, cuando: 'Meses 6 a 18',
    frase: 'La plata de la mina, separada por metas y rindiendo',
    lead: 'De cada venta, el minero separa un porcentaje para el cierre de la mina, la maquinaria o las regalías. Ese dinero no se queda quieto: rinde en un fondo de inversión, como los bolsillos de las billeteras digitales, pero pensados para la mina.',
    nec: 'El minero cobra por temporadas y vive en efectivo. Sin dónde separar la plata, no ahorra para la maquinaria ni para cerrar su mina, y cuando una mina se abandona, el cierre lo termina pagando el Estado. Por eso el gremio propuso en Ibagué que el 3 % de la producción vaya a un fondo de cierre.',
    facts: [['4.900 millones', 'le ahorraría al Estado un distrito de 40 títulos con fondo de cierre, al cubrir 7 cierres por abandono en 15 años, según la simulación presentada en el congreso.', 'APMC, Ibagué, diciembre de 2026', '']],
    como: [['El minero arma sus bolsillos', 'Cierre de la mina, maquinaria, regalías e impuestos, o la familia. A cada uno le pone un porcentaje de cada venta.'],
      ['Se llenan solos con cada venta', 'Al repartir el pago, la plataforma manda a cada bolsillo lo suyo.'],
      ['El dinero rinde', 'Queda en la cuenta del minero en la entidad aliada y se invierte en un fondo de inversión colectiva a la vista: lo administra una fiduciaria vigilada y se puede sacar cualquier día. La rentabilidad sube o baja con el mercado; no está garantizada.'],
      ['El bolsillo de cierre se cuida', 'Es la subcuenta del fondo de cierre: solo se libera con el cierre certificado de la mina, y lo que sobra vuelve al minero.']],
    gana: {txt: 'La fiduciaria cobra una comisión de administración sobre lo ahorrado y comparte una parte con Quilate, que le trae los ahorradores. El fondo de cierre paga además una tarifa por título. No es el negocio más grande: su valor está en que el minero se queda y la entidad recibe ahorro estable y con origen.',
      filas: [['Parte de la comisión de administración', '0,6 %', 'Al año, sobre lo ahorrado'], ['Tarifa del fondo de cierre', '$ 25.000', 'Al mes, por título']],
      v: 222e6, ej: 'Con 2.000 mineros que tienen 6 millones ahorrados en promedio, 12.000 millones en total, la comisión deja 72 millones al año. Con 500 títulos en el fondo de cierre, la tarifa suma otros 150 millones.'},
    legal: ['Quilate no recibe el ahorro: la cuenta la abre una entidad vigilada (banco, compañía de financiamiento, cooperativa o SEDPE) y la inversión va a un fondo de inversión colectiva, regulado por el Decreto 2555 de 2010.',
      'Quilate llega al minero como corresponsal digital de la entidad, una figura que permite el Decreto 222 de 2020, o con un contrato de uso de red.',
      'Quienes expliquen y ofrezcan el fondo deben tener la certificación del Autorregulador del Mercado de Valores (AMV).',
      'Información clara para el consumidor financiero (Ley 1328 de 2009): la rentabilidad es variable y no está garantizada.',
      'El fondo de cierre hoy es una propuesta del gremio: mientras no sea norma, funciona como ahorro voluntario, y si se vuelve obligatorio, se administra con una fiducia por distrito.'],
    equipo: [['Especialista en productos de inversión', 'Con certificación AMV; diseña los bolsillos con la fiduciaria.'], ['Desarrollador de integración', 'Conecta la app con la entidad y con el fondo.'],
      ['Educador financiero de campo', 'Enseña a ahorrar por metas en la mina y en la asociación.'], ['Diseñador de producto', 'Que separar plata sea tan fácil como mover un botón.']],
    inv: 260e6, uso: [['Equipo durante 12 meses', 90e6], ['Integración con la entidad y la fiduciaria', 80e6], ['Educación financiera en campo', 40e6], ['Contratos, certificaciones y cumplimiento', 30e6], ['Reserva', 20e6]],
    sim: ['fondo', 'Mira cómo crece el fondo de cierre']},
  {k: 'tarjeta', n: 'Tarjeta prepagada', paso: 'Gastar', ico: 'card', fase: 2, cuando: 'Meses 18 a 36',
    frase: 'Paga en cualquier comercio sin cargar efectivo por la trocha',
    lead: 'Una tarjeta Visa o Mastercard, física y en el celular, que el minero recarga con sus ventas y que la asociación usa para pagar los jornales. Funciona como las tarjetas prepagadas de Estados Unidos: solo se gasta lo que hay.',
    nec: 'En las zonas mineras casi todo se paga en efectivo. El minero transporta el efectivo de la venta por caminos donde lo pueden robar, y las asociaciones pagan jornales en billetes, sin soporte. En Estados Unidos, las tarjetas prepagadas son una de las formas en que quienes no tienen banco manejan su dinero.',
    facts: [['33,8 %', 'de los hogares sin banco en Estados Unidos usaba tarjetas prepagadas o pagos digitales no bancarios en 2023; los demás vivían solo con efectivo.', 'FDIC', 'https://www.fdic.gov/news/press-releases/2024/fdic-survey-finds-96-percent-us-households-were-banked-2023']],
    como: [['El minero recibe su tarjeta', 'Física y en el celular, ligada a su depósito en la entidad aliada.'],
      ['La recarga con cada venta', 'O la asociación le consigna el jornal ahí mismo, con soporte.'],
      ['Paga y retira', 'En datáfonos, en línea, en corresponsales y en cajeros.'],
      ['No es crédito', 'Solo gasta lo que tiene, y cada compra queda registrada: otro dato para su historial.']],
    gana: {txt: 'Cada vez que el minero paga con la tarjeta, el comercio paga una tasa de intercambio al emisor, y Quilate, como gestor del programa, recibe una parte. Las asociaciones pagan una tarifa pequeña por cada jornal que pagan con la tarjeta.',
      filas: [['Parte de la tasa de intercambio', '0,5 %', 'De cada compra. Supuesto: la mitad del 1 % que paga el comercio'], ['Tarifa por jornal pagado', '$ 1.500', 'La paga la asociación']],
      v: 324e6, ej: '3.000 tarjetas que gastan 1,2 millones al mes dejan 18 millones mensuales de intercambio para Quilate, 216 millones al año. 1.500 trabajadores con cuatro pagos al mes suman 108 millones al año.'},
    legal: ['La tarjeta la emite una entidad vigilada por la Superintendencia Financiera: un banco, una compañía de financiamiento o una SEDPE, las sociedades de depósitos y pagos electrónicos que creó la Ley 1735 de 2014. Quilate gestiona el programa, con marca compartida.',
      'Contratos con el emisor, con un procesador de tarjetas y con la franquicia, Visa o Mastercard.',
      'Depósitos de bajo monto, de apertura sencilla, que reglamenta el Decreto 222 de 2020.',
      'Monitoreo de fraude y de lavado de activos a cargo del emisor; Quilate no guarda los datos de las tarjetas.',
      'Montar una SEDPE propia exige un capital mínimo que en 2015 era de 5.846 millones de pesos y se ajusta cada año: por eso se arranca con un aliado.'],
    equipo: [['Gerente del programa de tarjetas', 'Con experiencia en emisores y franquicias.'], ['Analista de fraude y monitoreo', 'Revisa movimientos raros y bloquea a tiempo.'],
      ['Soporte al cliente', 'Por WhatsApp y por teléfono, también en la mina.'], ['Logística en zona', 'Entrega de tarjetas en las asociaciones.']],
    inv: 420e6, uso: [['Montaje del programa con el emisor y el procesador', 125e6], ['Equipo durante 12 meses', 125e6], ['Primeras 3.000 tarjetas y su entrega en zona', 65e6], ['Fraude, seguridad y cumplimiento', 60e6], ['Reserva', 45e6]]},
  {k: 'seguros', n: 'Microseguros mineros', paso: 'Proteger', ico: 'shield', fase: 2, cuando: 'Meses 18 a 36',
    frase: 'Si pasa algo en la mina, la familia queda cubierta',
    lead: 'Seguros sencillos y baratos de vida, accidentes, incapacidad y equipos, que el minero paga en pedacitos con cada venta y reclama desde el celular.',
    nec: 'La minería es de los oficios más peligrosos del país, y muchos mineros de subsistencia no tienen riesgos laborales ni seguro de vida: si hay un accidente, la familia queda sin ingreso y la mina, parada.',
    facts: [['1.857', 'personas murieron en el sector minero colombiano entre 2005 y 2022, unas 104 al año.', 'El País', 'https://www.elpais.com.co/colombia/crudo-panorama-de-los-mineros-en-han-fallecido-1857-personas.html'],
      ['9 muertos', 'dejó en mayo de 2026 una explosión en una mina de carbón de Sutatausa, Cundinamarca.', 'Portafolio', 'https://www.portafolio.co/economia/regiones/tragedia-en-mina-de-sutatausa-victimas-y-detalles-de-lo-que-se-sabe-hasta-el-momento-tras-la-explosion-493296']],
    como: [['El minero elige un plan', 'Vida y accidentes, incapacidad por días o daño de equipos. La asociación puede asegurar a todos en una póliza colectiva.'],
      ['La prima sale de cada venta', 'En pedacitos, sin ir a pagar y sin que se venza por olvido.'],
      ['Reclama desde el celular', 'Por la app o por WhatsApp con Mary, con fotos y documentos.'],
      ['La aseguradora paga por Bre‑B', 'A la cuenta del minero o de su familia, sin vueltas.']],
    gana: {txt: 'La aseguradora le paga a Quilate una comisión por cada póliza que comercializa y mantiene al día. Para la aseguradora, es llegar a un segmento al que hoy no llega.',
      filas: [['Comisión de comercialización', '25 %', 'De la prima, a cargo de la aseguradora'], ['Prima de ejemplo', '$ 18.000', 'Al mes, por minero']],
      v: 216e6, ej: '4.000 mineros asegurados con una prima de 18.000 pesos al mes suman 72 millones mensuales en primas: 18 millones de comisión al mes.'},
    legal: ['El seguro lo emite una aseguradora vigilada por la Superintendencia Financiera. Quilate lo ofrece por uso de red o como corresponsal de seguros (Decreto 2555 de 2010), que desde el Decreto 222 de 2020 también puede operar por canales digitales.',
      'Si prefiere vender directamente, Quilate puede constituirse como agencia de seguros, con personal certificado en idoneidad.',
      'Seguros inclusivos: sencillos, estandarizados y fáciles de entender, con las exclusiones claras (Ley 1328 de 2009).',
      'No reemplaza la afiliación a riesgos laborales (ARL), obligatoria para los trabajadores con contrato.'],
    equipo: [['Especialista en seguros', 'Diseña el producto con la aseguradora y atiende los reclamos.'], ['Asesores certificados', 'Con la idoneidad que exige la venta de seguros.'],
      ['Atención de siniestros en campo', 'Acompaña a la familia cuando pasa algo.']],
    inv: 200e6, uso: [['Equipo durante 12 meses', 70e6], ['Diseño del producto con la aseguradora', 50e6, 'Incluye el estudio actuarial de riesgos'], ['Reclamos digitales e integración', 40e6], ['Certificaciones y legal', 20e6], ['Reserva', 20e6]]}
];
const FASES = [['Meses 0 a 6: cobrar', 'Pagos trazados y el piloto con 20 a 50 mineros, sin licencia financiera.'],
  ['Meses 6 a 18: financiar y ahorrar', 'Microcrédito y bolsillos con rentabilidad, de la mano de una entidad aliada vigilada.'],
  ['Meses 18 a 36: gastar y proteger', 'Tarjeta prepagada y microseguros, cuando haya miles de mineros activos.']];
const VP = {
  minero: [['key', 'Cobra al instante y con soporte', 'Cada venta llega por Bre‑B, ya repartida en regalías, ahorro, cuota y lo tuyo.'],
    ['pie', 'Ahorra sin pensarlo', 'Un porcentaje de cada venta va a tus bolsillos y al cierre de tu mina, y rinde.'],
    ['file', 'Accede a crédito', 'Tu historial de ventas es tu respaldo, y la cuota sale de cada venta.'],
    ['shield', 'Protege a tu familia', 'Seguros pequeños que se pagan solos con lo que vendes.'],
    ['lock', 'Firma sin temor a cambios', 'Peso, pureza y precio quedan en un contrato sellado en blockchain: nadie puede cambiarlos después.']],
  aliados: [['store', 'Compradores', 'Lotes con origen probado, contrato firmado y pagos con soporte para su cumplimiento.'],
    ['file', 'Entidades financieras', 'Clientes verificados, con historial y con la cuota cobrada en cada venta.'],
    ['leaf', 'Gremios y Estado', 'Regalías trazadas y cierres de mina que no termina pagando el Estado.'],
    ['chart', 'Inversionistas', 'Un riel de pagos que cobra por cada venta, con cinco negocios encima.']]
};
let vpV = 'minero';
const millones = x => '$\u00a0' + Math.round(x / 1e6).toLocaleString('es-CO') + ' millones';
const mCorto = x => '$\u00a0' + Math.round(x / 1e6).toLocaleString('es-CO') + ' M';
const usd = x => 'unos US$ ' + (Math.round(x / TRM / 1000) * 1000).toLocaleString('es-CO');
const INV_TOT = PROPS.reduce((a, p) => a + p.inv, 0);
function renderVP() {
  document.querySelectorAll('#vpSeg button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === vpV)));
  $('vpList').innerHTML = VP[vpV].map(x => `<li><span class="mi">${ico(x[0])}</span><span><b>${x[1]}</b><small>${x[2]}</small></span></li>`).join('');
}
function renderWel() {
  $('welBtns').innerHTML = (YO ? '<a class="pill w" href="#inicio">Ir a mi Quilate</a>' : '<a class="pill w" href="#registro">Regístrate con Mary</a>') + '<a class="pill o" href="#que-hacemos">Qué hacemos</a>';
  $('welTraer').hidden = !!YO;
  $('propCards').innerHTML = PROPS.map((p, i) => `<article class="card"><div class="vis ic"><span class="mi">${ico(p.ico)}</span><span>${i + 1}. ${p.paso}</span></div><div class="cb"><h3>${p.n}</h3><p>${p.frase}</p><a class="pill pri" href="#p-${p.k}">Ver la propuesta</a></div></article>`).join('');
}
function renderQH() {
  $('propList').innerHTML = PROPS.map((p, i) => `<li><a href="#p-${p.k}"><span class="n">${i + 1}</span><span class="tx"><b>${p.n}</b><small>${p.paso}: ${p.frase.charAt(0).toLowerCase() + p.frase.slice(1)}</small></span><span class="chip">${mCorto(p.inv)}</span><svg class="i c"><use href="#i-chev"/></svg></a></li>`).join('');
  $('propFases').innerHTML = FASES.map((f, i) => { const ps = PROPS.filter(p => p.fase === i); return `<li><b>${f[0]}</b><span>${f[1]} Inversión: ${millones(ps.reduce((a, p) => a + p.inv, 0))}.</span></li>`; }).join('');
  $('propInv').innerHTML = PROPS.map(p => `<li><span>${p.n}<small>${p.cuando}</small></span><b class="num">${mCorto(p.inv)}</b></li>`).join('')
    + `<li><span><b style="font-size:17px">Total de las cinco</b><small>${usd(INV_TOT)}</small></span><b class="num">${mCorto(INV_TOT)}</b></li>`;
  $('qhBtns').innerHTML = (YO ? '<a class="pill pri" href="#inicio">Ir a mi Quilate</a>' : '<a class="pill pri" href="#registro">Regístrate con Mary</a>')
    + '<a class="pill" href="#negocio">Ver el modelo de ingresos</a><a class="pill" href="https://www.linkedin.com/in/juan-david-pachon-moya-00554417b/" target="_blank" rel="noopener">Escríbele a Juan David</a>';
}
function renderProp(p) {
  const i = PROPS.indexOf(p), sig = PROPS[(i + 1) % PROPS.length], tot = p.uso.reduce((a, u) => a + u[1], 0);
  const sim = !p.sim ? '' : p.sim[0].startsWith('#') ? `<a class="pill pri" href="${p.sim[0]}">${p.sim[1]}</a>` : `<button class="pill pri" type="button" data-sheet="${p.sim[0]}">${p.sim[1]}</button>`;
  $('propArt').innerHTML = `<p class="kick">Propuesta ${i + 1} de ${PROPS.length} · ${p.paso}</p><h1 class="t1">${p.n}</h1><p class="lead">${p.frase}</p>
<div class="kpis"><div class="kpi"><b class="num">${mCorto(p.inv)}</b><span>de inversión</span></div><div class="kpi"><b>${p.cuando}</b><span>cuándo arranca</span></div><div class="kpi"><b class="num">${mCorto(p.gana.v)}</b><span>de ingreso al año en el ejemplo</span></div><div class="kpi"><b class="num">${p.equipo.length} perfiles</b><span>en el equipo</span></div></div>
<p>${p.lead}</p>
<h2 class="t2">La necesidad que ataca</h2><p style="margin-top:10px">${p.nec}</p>
<ul class="facts" style="margin-top:16px">${p.facts.map(f => `<li><b class="num">${f[0]}</b>${f[1]} ${f[3] ? `<a class="src" href="${f[3]}" target="_blank" rel="noopener">${f[2]}</a>` : `<span class="src">${f[2]}</span>`}</li>`).join('')}</ul>
<h2 class="t2">Cómo funcionaría</h2><ol class="steps">${p.como.map(c => `<li><b>${c[0]}</b><span>${c[1]}</span></li>`).join('')}</ol>
<h2 class="t2">Cómo genera dinero</h2><p style="margin-top:10px">${p.gana.txt}</p>
<ul class="mult">${p.gana.filas.map(f => `<li><span>${f[0]}<small>${f[2]}</small></span><b class="num">${f[1]}</b></li>`).join('')}</ul>
<div class="calc"><p>Ingreso al año en el ejemplo</p><p class="big num">${millones(p.gana.v)}</p><p class="sub">${p.gana.ej}</p>${p.k === 'pagos' ? '<div class="pills" style="margin-top:12px"><a class="pill" style="background:#fff" href="#negocio">Mueve los supuestos</a></div>' : ''}</div>
<h2 class="t2">Requisitos legales</h2><ul class="checks camino" style="margin-top:12px">${p.legal.map((l, j) => `<li class="info"><span class="ck">${j + 1}</span><span>${l}</span></li>`).join('')}</ul>
<h2 class="t2">Talento humano</h2><ul class="mult">${p.equipo.map(e => `<li><span><b style="font-size:16px;font-weight:600">${e[0]}</b><small>${e[1]}</small></span></li>`).join('')}</ul>
<h2 class="t2">Inversión: ${millones(p.inv)}</h2><p class="sub">${usd(p.inv)}. Así se usaría:</p>
<div class="sbar" style="margin-top:14px">${p.uso.map((u, j) => `<span class="c-u${j + 1}" style="width:${(u[1] / tot * 100).toFixed(2)}%"></span>`).join('')}</div>
<ul class="lg">${p.uso.map((u, j) => `<li><i class="c-u${j + 1}"></i><span>${u[0]}${u[2] ? `<small>${u[2]}</small>` : ''}</span><b class="num">${mCorto(u[1])}</b></li>`).join('')}</ul>
<div class="pills">${sim}<a class="pill" href="#mary">Pregúntale a Mary</a></div>
<p class="note">Cifras estimadas por el equipo, con supuestos a validar en el piloto. No es una oferta de inversión ni una asesoría legal.</p>
<a class="row row2" style="margin-top:22px" href="#p-${sig.k}"><svg class="i"><use href="#i-${sig.ico}"/></svg><span class="t"><small>Siguiente propuesta</small><b>${sig.n}</b></span><svg class="i c"><use href="#i-chev"/></svg></a>`;
}

/* ---------- El carrusel de cuatro opciones, igual en Inicio, Nosotros y Qué hacemos ---------- */
const PROMO = [
  ['href="#vender"', 'Simula cuánto te llega por lo que vendes, ya repartido', '<rect x="11" y="30" width="9" height="14" rx="2" fill="#B97A4E"/><rect x="22.5" y="21" width="9" height="23" rx="2" fill="#A3A6A5"/><rect x="34" y="11" width="9" height="33" rx="2" fill="#CDA235"/>'],
  ['href="#credito"', 'Así se arma tu expediente para pedir crédito', '<rect x="12" y="8" width="30" height="38" rx="4" fill="#fff"/><rect x="18" y="30" width="4" height="9" rx="1" fill="#1A5E52"/><rect x="25" y="24" width="4" height="15" rx="1" fill="#1A5E52"/><rect x="32" y="19" width="4" height="20" rx="1" fill="#D9A520"/><rect x="18" y="14" width="12" height="3" rx="1.5" fill="#B9CFC1"/>'],
  ['href="#buscamos"', '¿Eres minero o aliado? Súmate al piloto en Colombia', '<circle cx="27" cy="27" r="19" fill="#fff"/><path d="M27 15c-5 0-8.5 3.8-8.5 8.6C18.5 30 27 39 27 39s8.5-9 8.5-15.4C35.5 18.8 32 15 27 15z" fill="#1A5E52"/><circle cx="27" cy="23.5" r="3.2" fill="#fff"/>'],
  ['href="#que-hacemos"', 'Conoce los cinco negocios que propone Quilate', '<rect x="7" y="35" width="8" height="10" rx="2" fill="#fff"/><rect x="16.5" y="28" width="8" height="17" rx="2" fill="#B97A4E"/><rect x="26" y="21" width="8" height="24" rx="2" fill="#A3A6A5"/><rect x="35.5" y="12" width="8" height="33" rx="2" fill="#CDA235"/><rect x="45" y="6" width="3" height="39" rx="1.5" fill="#1A5E52"/>']
];
function armarPromos() {
  const ops = PROMO;
  document.querySelectorAll('[data-promo]').forEach(box => {
    box.innerHTML = `<div class="promo-t">${ops.map(x => `<a ${x[0]}><span>${x[1]}</span><svg viewBox="0 0 54 54" aria-hidden="true">${x[2]}</svg></a>`).join('')}</div><div class="dots">${ops.map((x, i) => `<button type="button" class="${i ? '' : 'on'}" aria-label="Opción ${i + 1} de ${ops.length}"><i></i></button>`).join('')}</div>`;
    const t = box.querySelector('.promo-t'), ds = box.querySelectorAll('.dots button');
    t.addEventListener('scroll', () => { const i = Math.round(t.scrollLeft / Math.max(t.clientWidth, 1)); ds.forEach((d, j) => d.classList.toggle('on', i === j)); }, {passive: true});
    ds.forEach((d, j) => d.addEventListener('click', () => t.scrollTo({left: j * t.clientWidth, behavior: 'smooth'})));
  });
}

/* ---------- Vender ---------- */
const buyerIdx = () => { const r = document.querySelector('input[name=buyer]:checked'); return r ? +r.value : 0; };
function checks(p, g, b) {
  const m = p.min, out = [b.ok ? ['ok', 'Comprador con RUCOM vigente'] : ['no', 'Comprador sin RUCOM: la venta no se puede registrar']];
  const tot = monthG(p) + g;
  if (p.kind === 'titular') {
    out.push(p.yo ? ['info', 'La capacidad de tu mina se verifica cuando arranque el piloto'] : tot <= p.cap ? ['ok', `Cuadra con la mina: ${qty(tot, m)} de ${qty(p.cap, m)} este mes`] : ['warn', `Supera la capacidad declarada: ${qty(tot, m)} de ${qty(p.cap, m)} este mes; se registra en revisión`]);
  } else {
    const [tm, ta] = MIN[m].tope, y = year12(p) + g;
    out.push(y <= ta ? ['ok', `Tope anual: ${qty(y, m)} de ${qty(ta, m)} en los últimos 12 meses`] : ['no', `Pasa el tope de ${qty(ta, m)} al año (${qty(y, m)} en 12 meses): la venta no se puede registrar`]);
    out.push(tot <= tm ? ['ok', `Tope mensual: ${qty(tot, m)} de ${qty(tm, m)} este mes`] : ['warn', `Pasa los ${qty(tm, m)} del mes (${qty(tot, m)}): se registra en revisión`]);
  }
  out.push(['ok', 'Lote con certificado de origen y código de trazabilidad']);
  return out;
}
const fitG = () => { $('g').style.width = Math.min(7, Math.max(1.4, String($('g').value).length + 0.25)) + 'ch'; };
function renderVenta() {
  const p = pf(), mi = MIN[p.min];
  document.querySelectorAll('#f > .grp:not(#minYoG), #f > .stick').forEach(el => { el.hidden = !mi; });
  if (!mi) return;
  fitG();
  p.P.reg = num($('pReg'), 20); p.P.fon = p.kind === 'titular' ? num($('pFon'), 20) : 0; p.P.cuo = num($('pCuo'), 50);
  const g = num($('g'), 1e6), price = num($('p'), 1e9), loan = $('loan').checked;
  p.inp = {g: $('g').value, price: $('p').value, loan};
  const s = split(g, price, loan, p.P);
  $('neto').textContent = cop(s.net);
  $('gross').textContent = s.gross > 0 ? 'De ' + cop(s.gross) + ' por ' + qty(g, p.min) + ' de ' + mi.t : 'Escribe la cantidad y el precio';
  $('sbar').innerHTML = barHTML(s, p.kind, p.P);
  $('legend').innerHTML = legHTML(s, p.kind, p.P);
  const cks = checks(p, g, buyersOf(p)[buyerIdx()]);
  $('checks').innerHTML = cks.map(c => `<li class="${c[0]}"><span class="ck">${ico(c[0] === 'ok' ? 'check' : c[0] === 'no' ? 'nope' : 'alert')}</span><span>${c[1]}</span></li>`).join('');
  $('go').disabled = cks.some(c => c[0] === 'no') || s.gross <= 0;
  $('goNet').textContent = s.gross > 0 ? cop(s.net) : '';
}
function ticketHTML(t, p, nuevo) {
  const s = t.s;
  return (nuevo ? `<div class="done">${ico('check')}</div><p class="c">Te llegan</p><p class="big c num">${cop(s.net)}</p>` : '') +
    (t.flag ? '<p class="flag">En revisión por volumen</p>' : '') +
    `<dl class="dl"><dt>Lote</dt><dd>${t.code}</dd><dt>Fecha</dt><dd>${fmtDate(t.date)}</dd><dt>Minero</dt><dd>${esc(p.name)}</dd><dt>Comprador</dt><dd>${buyersOf(p)[t.buyer].name}</dd><dt>${MIN[p.min].n}</dt><dd class="num">${qty(t.g, p.min)} a ${cop(t.price)}</dd><dt>Valor bruto</dt><dd class="num">${cop(s.gross)}</dd><dt>Regalías</dt><dd class="num">− ${cop(s.reg)}</dd>${s.fon ? `<dt>Fondo de cierre</dt><dd class="num">− ${cop(s.fon)}</dd>` : ''}${s.cuo ? `<dt>Cuota del crédito</dt><dd class="num">− ${cop(s.cuo)}</dd>` : ''}<dt class="tot">Neto girado</dt><dd class="num tot">${cop(s.net)}</dd></dl>` +
    `<button class="row" type="button" data-contrato="${t.code}">${ico('lock')}<span class="t">Ver el contrato de esta venta</span><svg class="i c"><use href="#i-chev"/></svg></button>` +
    `<p class="note">Código de trazabilidad ${trz(t.n)}. Pago simulado a la llave Bre‑B del minero.</p>`;
}

/* ---------- Contratos blindados ---------- */
// El contrato de ejemplo está firmado y sellado de verdad (contratos/ejemplos.py y contratos/bitcoin.py). Aquí se recalcula su
// huella con cada cambio: si no es la que quedó en el acta, el sello se parte. Las cuentas las hace contratos.js en el celular.
const SELLO_DIA = '2027-01-02';
const MESL = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const fechaL = iso => { const [a, m, d] = iso.split('-').map(Number); return d + ' de ' + MESL[m - 1] + ' de ' + a; };
const fechaC = iso => { const [a, m, d] = iso.split('-').map(Number); return d + ' ' + MES[m - 1] + ' ' + a; };
const grupos = h => h.replace(/(.{4})(?=.)/g, '$1 ');
const CT = {dia: null, raiz: '', i: 0, v: null, turno: 0};
async function abrirContratos() {
  if (!CT.dia) {
    try {
      const [d, a] = await Promise.all(['.json', '.txt'].map(x => fetch('sellos/' + SELLO_DIA + x, {cache: 'no-cache'}).then(r => { if (!r.ok) throw new Error(r.status); return r.text(); })));
      CT.raiz = (a.match(/^Raíz: ([0-9a-f]{64})$/m) || [])[1] || '';
      CT.dia = JSON.parse(d);
    } catch (e) { $('ct').innerHTML = '<p class="note">No se pudo cargar el contrato de ejemplo. Revisa tu conexión y vuelve a abrir esta pantalla.</p>'; return; }
    elegirContrato(0);
  }
}
// Lo que se puede alterar: [campo, nombre, ayuda, unidad]. Cada dato viaja en el contrato como texto o número entero.
const camposCT = c => [['cantidad', 'Peso', '', c.unidad], ['calidad', c.calidad.nombre, c.calidad.nombre === 'Ley' ? 'Pureza del oro' : '', c.calidad.unidad], ['precio', 'Precio', '', 'por ' + c.unidad_precio]];
const FIRMARON = {Peso: 'un peso de', Ley: 'una ley de', Precio: 'un precio de', 'Clasificación': 'la clasificación', 'Poder calorífico': 'un poder calorífico de'};
const datoCT = (c, k) => k === 'calidad' ? c.calidad.valor : String(c[k]);
function elegirContrato(i) {
  CT.i = i; CT.v = structuredClone(CT.dia.contratos[i].contrato);
  document.querySelectorAll('#ctSeg button').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.i === i)));
  const c = CT.v, medio = '<span class="sel" aria-hidden="true">' + '<i><svg><use href="#marca-b" width="100%" height="100%"/></svg></i>'.repeat(2) + '</span>';
  // El sello va junto a los datos que se pueden cambiar, para que en el celular se vea partirse con el teclado abierto
  $('ct').innerHTML = `<div class="ct"><div class="ct-h"><span><b>Compraventa de ${esc(c.mineral.toLowerCase())}</b><small>${c.codigo}, ${fechaC(c.fecha)}</small></span><span class="st" id="ctSt"></span></div>
<div class="ct-s">${medio}<div aria-live="polite"><b id="ctMsg"></b><code class="hu" id="ctHu"></code></div></div>
<div class="ct-c">${camposCT(c).map(([k, n, ayuda, u]) => `<label class="field"><span>${esc(n)}${ayuda ? `<small>${ayuda}</small>` : ''}</span><span class="ct-i"><input data-k="${k}" type="text" maxlength="40" autocomplete="off" value="${esc(k === 'precio' ? c.precio.toLocaleString('es-CO') : datoCT(c, k))}"${/^\d+$/.test(datoCT(c, k)) ? ' inputmode="decimal"' : ' class="largo"'}>${u ? `<span>${esc(u)}</span>` : ''}</span></label>`).join('')}
<p class="ct-t"><span>Total</span><b class="num" id="ctTot"></b></p>
<dl class="dl"><dt>Vende</dt><dd>${esc(c.minero.nombre)}</dd><dt>Compra</dt><dd>${esc(c.comprador.nombre)}</dd><dt>Origen</dt><dd>${esc(c.origen)}</dd><dt>Pago</dt><dd>Por Bre‑B, el día de la entrega</dd></dl></div></div>`;
  $('ct').querySelectorAll('input').forEach(x => x.addEventListener('input', () => alterarContrato(x.dataset.k, x.value)));
  comprobarContrato();
}
function alterarContrato(k, escrito) {
  const c = CT.v, o = CT.dia.contratos[CT.i].contrato, t = escrito.trim();
  if (k === 'calidad') c.calidad.valor = t; else if (k === 'precio') c.precio = Math.round(parsePesos(t)); else c.cantidad = t;
  // Quien cambia el peso o el precio cambia también el total y el reparto, en las mismas proporciones
  const ley = c.calidad.nombre === 'Ley' ? parseG(c.calidad.valor) / 1000 : 1, r = o.reparto;
  c.valor = Math.min(Math.round(parseG(c.cantidad) * ley * c.precio), Number.MAX_SAFE_INTEGER);
  if (igualAlFirmado(c, o)) c.valor = o.valor;
  Object.keys(r).forEach(x => { c.reparto[x] = Math.round(c.valor * r[x] / o.valor); });
  comprobarContrato();
}
const igualAlFirmado = (a, b) => camposCT(b).every(([k]) => datoCT(a, k) === datoCT(b, k));
async function comprobarContrato() {
  const turno = ++CT.turno, f = CT.dia.contratos[CT.i], o = f.contrato, c = CT.v, h = Sello.huella(c), bien = h === f.huella;
  const cambios = camposCT(o).filter(([k]) => datoCT(c, k) !== datoCT(o, k));
  $('ct').firstChild.classList.toggle('roto', !bien);
  $('ct').querySelectorAll('input').forEach(x => x.classList.toggle('otro', cambios.some(y => y[0] === x.dataset.k)));
  $('ctTot').textContent = cop(c.valor);
  $('ctSt').className = 'st ' + (bien ? 'a' : 'x'); $('ctSt').textContent = bien ? 'Firmado' : 'Alterado';
  $('ctMsg').textContent = bien ? 'El sello coincide' : 'El sello se rompió';
  $('ctHu').textContent = grupos(h);
  const firmas = await Promise.all(['minero', 'comprador'].map(p => Sello.firmaValida(o[p].clave, f.firmas[p], c)));
  if (turno !== CT.turno) return;
  const enActa = Sello.llegaALaRaiz(h, f.camino, CT.raiz), b = CT.dia.bitcoin, n = CT.dia.contratos.length - 1, out = [];
  if (!bien) out.push(['no', 'Lo que firmaron fue ' + cambios.map(([k, nom]) => (FIRMARON[nom] || 'un dato de') + '\u00a0' + (k === 'precio' ? cop(o.precio) : esc((datoCT(o, k) + '\u00a0' + (k === 'calidad' ? o.calidad.unidad : o.unidad)).trim()))).join(' y ')]);
  out.push(firmas.includes(null) ? ['info', 'Este navegador no permite comprobar las firmas'] : firmas.every(Boolean) ? ['ok', 'Las dos firmas corresponden a este texto'] : ['no', 'Las firmas no corresponden a este texto: cambió después de firmado']);
  out.push(enActa ? ['ok', `Su huella está en el acta del ${fechaL(CT.dia.dia)}, junto con las de otros ${n} contratos`] : ['no', 'Su huella no está en el acta del ' + fechaL(CT.dia.dia)]);
  out.push(b.estado === 'confirmado' ? ['ok', `El acta está en el <a href="https://mempool.space/es/block/${b.id}" target="_blank" rel="noopener">bloque ${b.bloque.toLocaleString('es-CO')} de Bitcoin</a>, del ${new Date(b.hora).toLocaleString('es-CO', {timeZone: 'America/Bogota', day: 'numeric', month: 'long', year: 'numeric', hour: 'numeric', minute: '2-digit'})}. Ya nadie la puede cambiar`]
    : ['warn', b.estado === 'enviado' ? 'El acta ya se envió a Bitcoin. La confirmación tarda unas horas' : 'El acta está lista para enviarse a Bitcoin']);
  $('ctChecks').innerHTML = out.map(x => `<li class="${x[0]}"><span class="ck">${ico(x[0] === 'ok' ? 'check' : x[0] === 'no' ? 'nope' : 'alert')}</span><span>${x[1]}</span></li>`).join('');
  $('ctBtns').innerHTML = (bien ? '' : '<button class="pill pri" type="button" id="ctVuelve">Volver al contrato firmado</button>') + '<button class="pill" type="button" data-sheet="comprobar">Compruébalo sin Quilate</button>';
  if (!bien) $('ctVuelve').addEventListener('click', () => elegirContrato(CT.i));
}
function comprobarHTML() {
  if (!CT.dia) return null;
  const b = CT.dia.bitcoin, a = 'sellos/' + SELLO_DIA + '.txt', h = CT.dia.contratos[CT.i].huella;
  return ['Compruébalo sin Quilate', `<p>Ese es el sentido de usar una blockchain: no tienes que creerle a esta página.</p>
<ol class="steps"><li><b>El contrato</b><span>Descárgalo y pásalo por cualquier programa que calcule SHA‑256. Debe dar esta huella:<code class="hu">${grupos(h)}</code></span></li>
<li><b>El acta del día</b><span>La huella y el acta se unen con un cálculo abierto. El <a href="https://github.com/Jdpachon9/quilate/tree/main/contratos" target="_blank" rel="noopener">código y la explicación</a> son públicos.</span></li>
<li><b>La fecha en Bitcoin</b><span>${b.estado === 'por enviar' ? 'La prueba estará disponible cuando el acta se envíe.' : 'Sube el acta y su prueba a <a href="https://opentimestamps.org/" target="_blank" rel="noopener">opentimestamps.org</a>, y te dirá en qué bloque y en qué fecha quedó.' + (b.estado === 'enviado' ? ' Mientras llega la confirmación, aparece como pendiente.' : '')}</span></li></ol>
<div class="pills"><button class="pill pri" type="button" id="ctBaja">Descargar contrato</button><a class="pill" href="${a}" download>Acta</a>${b.estado === 'por enviar' ? '' : `<a class="pill" href="${a}.ots" download>Prueba</a>`}</div>`,
    () => $('ctBaja').addEventListener('click', () => {
      const c = CT.dia.contratos[CT.i].contrato, u = URL.createObjectURL(new Blob([Sello.texto(c)], {type: 'application/json'})), l = document.createElement('a');
      l.href = u; l.download = c.codigo + '.json'; l.click(); setTimeout(() => URL.revokeObjectURL(u), 4000);
    })];
}
// El contrato de una venta simulada: trae los mismos puntos, pero nadie lo firma ni se envía a ninguna red
function contratoVentaHTML(code) {
  const p = pf(), t = p.sales.find(x => x.code === code);
  if (!t) return null;
  const mi = MIN[p.min], s = t.s, fecha = t.date.toISOString().slice(0, 10);
  const c = {codigo: t.code, fecha, minero: p.name, comprador: buyersOf(p)[t.buyer].name, mineral: mi.n, cantidad: String(t.g), unidad: mi.ul, precio: Math.round(t.price), valor: Math.round(s.gross),
    reparto: {regalias: Math.round(s.reg), fondo_de_cierre: Math.round(s.fon), cuota_del_credito: Math.round(s.cuo), minero: Math.round(s.net)}};
  return ['Contrato de la venta', `<p class="sub">Simulación: nadie lo firma y su huella no se envía a ninguna red.</p>
<dl class="dl"><dt>Vende</dt><dd>${esc(c.minero)}</dd><dt>Compra</dt><dd>${esc(c.comprador)}</dd><dt>${mi.n}</dt><dd class="num">${qty(t.g, p.min)} a ${cop(t.price)}</dd><dt>Total</dt><dd class="num">${cop(s.gross)}</dd><dt class="tot">Recibe el minero</dt><dd class="num tot">${cop(s.net)}</dd></dl>
<h3 style="margin-top:20px">Lo que firman los dos</h3>
<ul class="bul"><li>El lote se pesa delante de ambos, en una balanza verificada.</li><li>Se toman tres muestras. Si hay diferencia en la calidad, decide un laboratorio.</li><li>El pago llega por Bre‑B el mismo día en que se acepta el lote.</li><li>No hay descuentos fuera de los escritos: regalías, ahorro para el cierre y cuota del crédito.</li><li>Si el comprador no paga, debe intereses y el contrato sirve para cobrarle ante un juez.</li></ul>
<p class="sub" style="margin-top:16px">Huella de este contrato<code class="hu">${grupos(Sello.huella(c))}</code></p>
<div class="pills"><a class="pill pri" href="#contratos" data-close>Ver uno firmado y sellado</a><button class="pill" type="button" data-lote="${t.code}">Volver a la liquidación</button></div>`];
}

/* ---------- Expediente ---------- */
function score(p) {
  const mg = p.hist.concat([monthG(p)]);
  const active = mg.filter(x => x > 0).length, prev = mg.slice(0, 5);
  // Quien se registró solo tiene las ventas que simula este mes: su promedio es el de los meses con ventas
  const avg = p.yo ? (active ? mg.reduce((a, b) => a + b, 0) / active : 0) : prev.reduce((a, b) => a + b, 0) / prev.length;
  const over = p.yo && p.kind === 'titular' ? 0 : mg.filter(x => x > p.cap).length, sen = p.yo ? active : p.sen;
  const comp = [
    [(p.kind === 'titular' ? 'Identidad, título y ubicación verificados' : 'Identidad, inscripción y ubicación verificadas') + (p.yo ? ' (simulado)' : ''), 30, 30],
    ['Meses con ventas trazadas: ' + active + ' de 6', Math.round(active / 6 * 25), 25],
    // Sin mineral elegido (la opción «Prefiero no decir») todavía no hay unidad que mostrar
    ['Volumen: ' + (p.min ? qty(avg, p.min) : 0) + ' al mes en promedio', Math.round(Math.min(avg / ((p.cap || 1) * 0.8), 1) * 20), 20],
    [p.kind === 'titular' ? 'Coherencia con la capacidad de la mina' : 'Dentro del tope de subsistencia', Math.max(0, 15 - over * 5), 15],
    ['Antigüedad: ' + sen + ' de 24 meses de historial', Math.round(sen / 24 * 10), 10]
  ];
  return {mg, avg, comp, total: comp.reduce((a, c) => a + c[1], 0)};
}
const cupoOf = p => !p.yo ? score(p).avg * REF[p.min] * 0.5 : score(p).total >= 50 ? p.sales.reduce((a, s) => a + s.s.gross, 0) * 0.5 : 0;
// Aporte al fondo: el historial de ejemplo al porcentaje vigente y lo que de verdad aportó cada venta registrada
const fundOf = p => p.kind !== 'titular' ? 0 : p.hist.reduce((a, g) => a + g * (REF[p.min] || 0), 0) * p.P.fon / 100 + p.sales.reduce((a, s) => a + s.s.fon, 0);
const verdictOf = (p, t) => t >= 75 ? 'Apto para ' + (p.kind === 'titular' ? 'crédito de capital de trabajo' : 'microcrédito') : t >= 50 ? 'Apto con condiciones' : 'Aún le falta historial';
function renderExp() {
  const p = pf(), yo = !!p.yo, vacio = yo && !p.sales.length;
  $('credYo').hidden = !vacio;
  document.querySelectorAll('#s-credito .blk.ej').forEach(b => { b.hidden = vacio; });
  if (vacio) { $('whoE').textContent = 'Expediente de ' + p.first + '. Todavía no hay ventas.'; $('credYo').innerHTML = credYoHTML(p); return; }
  const r = score(p);
  $('whoE').textContent = yo ? 'Expediente de ' + p.name + ', con tus ventas simuladas. La verificación también es simulada.' : 'Expediente de ' + p.name + '. ' + p.ver + '. Simulación con casos de ejemplo.';
  $('sc').textContent = r.total;
  $('scbar').style.width = r.total + '%';
  $('verdict').textContent = verdictOf(p, r.total);
  $('cupo').textContent = cop(cupoOf(p));
  $('cupoN').textContent = yo && !cupoOf(p) ? 'Con ' + r.total + ' puntos todavía no alcanza: se necesitan 50. Simula más ventas o una más grande.' : 'La mitad de lo que ' + (yo ? 'vendes' : 'vende') + ' en un mes promedio, con una cuota del ' + p.P.cuo.toLocaleString('es-CO') + ' % de cada venta.';
  if (p.kind === 'titular') {
    const f = fundOf(p);
    $('subL').textContent = 'Subcuenta para el cierre';
    $('sub').textContent = cop(f * 0.75);
    $('subN').textContent = 'Ahorro propio para cerrar su mina; además aportó ' + cop(f * 0.25) + ' a la bolsa solidaria.';
    $('sub').hidden = false;
  } else {
    $('subL').textContent = 'Ahorro para el cierre';
    $('sub').hidden = true;
    $('subN').textContent = 'No aplica: la minería de subsistencia no tiene título ni obligación de cierre. ' + (yo ? 'Puedes' : 'Puede') + ' ahorrar de forma voluntaria.';
  }
  $('comp').innerHTML = r.comp.map(c => `<li><span>${c[0]}</span><b class="num">${c[1]} de ${c[2]}</b><span class="t"><i style="width:${c[1] / c[2] * 100}%"></i></span></li>`).join('');
  const max = Math.max(p.cap, ...r.mg) || 1;
  $('months').innerHTML = r.mg.map((g, i) => `<li><span>${months[i]}${i === 5 ? ', en curso' : ''}</span><b class="num">${qty(g, p.min)}</b><span class="t"><i class="au" style="width:${g / max * 100}%"></i></span></li>`).join('');
  const tp = MIN[p.min].tope;
  $('capN').textContent = yo && p.kind === 'titular' ? 'Tu historial empieza este mes. Volumen de referencia para el puntaje: ' + qty(p.cap, p.min) + ' al mes.' : p.kind === 'titular' ? 'Capacidad declarada de la mina: ' + qty(p.cap, p.min) + ' al mes. Los meses anteriores son un historial de ejemplo.' : 'Tope de subsistencia: ' + qty(tp[0], p.min) + ' al mes y ' + qty(tp[1], p.min) + ' al año; lleva ' + qty(year12(p), p.min) + ' en los últimos 12 meses. ' + (yo ? 'Tu historial empieza este mes.' : 'Historial de ejemplo.');
}
function expText() {
  const p = pf(), r = score(p);
  return ['Expediente del minero (simulación con datos de ejemplo)', 'Minero: ' + p.name + ', ' + p.role.toLowerCase() + ', ' + p.sub, 'Mineral: ' + MIN[p.min].n.toLowerCase() + ', con regalías del ' + pct(MIN[p.min].reg), p.ver,
    'Puntaje: ' + r.total + ' de 100 (' + verdictOf(p, r.total) + ')',
    'Promedio: ' + qty(r.avg, p.min) + ' al mes; meses con ventas: ' + r.mg.filter(x => x > 0).length + ' de 6',
    'Cupo sugerido: ' + cop(cupoOf(p)),
    p.kind === 'titular' ? 'Subcuenta para el cierre: ' + cop(fundOf(p) * 0.75) : 'Ahorro para el cierre: no aplica'].join('\n');
}
async function copyExp() {
  const txt = expText();
  try {
    await navigator.clipboard.writeText(txt);
    toast('Expediente copiado. Pégalo en un correo o en WhatsApp.');
  } catch (err) {
    openSheet('Expediente para la entidad', `<p class="sub">Este navegador no deja copiar solo. Selecciona el texto y cópialo.</p><pre class="copy">${esc(txt)}</pre>`);
  }
}

/* ---------- Vistas de aliados ---------- */
function renderPanel() {
  document.querySelectorAll('#panSeg button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.p === panel)));
  let h = '';
  if (panel === 'comprador') {
    const m0 = modoYo && YO && BUYERS[YO.m] ? YO.m : pf().min, m = BUYERS[m0] ? m0 : 'oro', B = BUYERS[m][0], rows = [];
    Object.values(PROF).filter(p => p.min === m).forEach(p => p.sales.filter(s => s.buyer === 0).forEach(s => rows.push({who: p.name, g: s.g, date: s.date, v: s.g * s.price, code: s.code})));
    OTHERS[m].forEach((o, i) => rows.push({who: o.who, g: o.g, date: o.date, v: o.g * REF[m], code: 'LOTE-' + String(101 + i).padStart(4, '0')}));
    rows.sort((a, b) => b.date - a.date);
    const tg = rows.reduce((a, x) => a + x.g, 0), tv = rows.reduce((a, x) => a + x.v, 0);
    h = `<p class="sub">${B.name}: compras de ${MIN[m].t} de este mes a mineros verificados. Cambia de minero de ejemplo en el perfil para ver el comprador de otro mineral.</p>
<div class="kpis"><div class="kpi"><b class="num">${rows.length}</b><span>lotes comprados</span></div><div class="kpi"><b class="num">${qty(tg, m)}</b><span>de ${MIN[m].t}</span></div><div class="kpi"><b class="num">${mill(tv)}</b><span>pagados por Bre‑B</span></div><div class="kpi"><b class="num">100 %</b><span>con origen verificado</span></div></div>
<ul class="list">${rows.map(x => `<li><span>${esc(x.who)}<small>${x.code}, ${fmtDate(x.date)}</small></span><span class="r"><b class="num">${qty(x.g, m)}</b><small class="num" style="display:block">${cop(x.v)}</small></span></li>`).join('')}</ul>`;
  } else if (panel === 'banco') {
    const de = p => ({who: p.name, min: MIN[p.min].n, sc: score(p).total, cupo: cupoOf(p)});
    const apps = [
      de(PROF.luis), de(PROF.jorge),
      {who: 'Asociación La Esperanza', min: 'Oro', sc: 84, cupo: 62000000},
      de(PROF.marta), de(PROF.rosa),
      {who: 'María Rojas', min: 'Oro', sc: 71, cupo: 6000000},
      {who: 'Pedro Cuéllar', min: 'Oro', sc: 58, cupo: 0},
      {who: 'Mina El Diamante', min: 'Carbón', sc: 41, cupo: 0}
    ];
    const st = sc => sc >= 75 ? ['a', 'Aprobado'] : sc >= 65 ? ['e', 'Con condiciones'] : sc >= 50 ? ['e', 'En estudio'] : ['x', 'Rechazado'];
    h = `<p class="sub">Cooperativa aliada: expedientes de mineros de oro, esmeraldas y carbón recibidos este trimestre.</p>
<div class="kpis"><div class="kpi"><b class="num">24</b><span>expedientes recibidos</span></div><div class="kpi"><b class="num">17</b><span>aprobados</span></div><div class="kpi"><b class="num">$ 214 M</b><span>en cupos aprobados</span></div><div class="kpi"><b class="num">1 de 17</b><span>con mora de más de 30 días</span></div></div>
<ul class="list">${apps.map(a => { const s = st(a.sc); return `<li><span>${a.who}<small>${a.min}. Puntaje ${a.sc} de 100. ${a.cupo ? 'Cupo ' + cop(a.cupo) : a.sc < 50 ? 'La producción no cuadra con la mina' : 'Falta historial'}</small></span><span class="st ${s[0]}">${s[1]}</span></li>`; }).join('')}</ul>`;
  } else {
    const L = PROF.luis, fon = L.P.fon || 3, tri = 31 * 36e6 * 3 * fon / 100;
    h = `<p class="sub">Un distrito minero de ejemplo: 40 títulos que aportan el ${fon.toLocaleString('es-CO')} % de su producción, liquidado con las regalías.</p>
<div class="kpis"><div class="kpi"><b class="num">31 de 40</b><span>títulos aportando</span></div><div class="kpi"><b class="num">${mill(tri)}</b><span>aportes del trimestre</span></div><div class="kpi"><b class="num">${mill(tri * 0.75)}</b><span>a subcuentas por título</span></div><div class="kpi"><b class="num">${mill(tri * 0.25)}</b><span>a la bolsa solidaria</span></div></div>
<div class="sbar"><span class="c-fon" style="width:75%"></span><span class="c-bol" style="width:25%"></span></div>
<p class="note">Verde oscuro: ahorro de cada minero. Verde claro: bolsa solidaria para abandonos y pasivos huérfanos.</p>
<ul class="list" style="margin-top:8px"><li><span>Con cierre certificado<small>La subcuenta paga el cierre y el excedente vuelve al minero.</small></span><span class="st a">Premio</span></li><li><span>Si hay abandono<small>Subcuenta y bolsa solidaria pagan el cierre; no paga el Estado.</small></span><span class="st e">Cubierto</span></li><li><span>Subcuenta de ${L.name}<small>Crece con cada venta trazada.</small></span><b class="num r">${cop(fundOf(L) * 0.75)}</b></li></ul>
<p class="note">Supuestos: ventas de 36 millones de pesos al mes por título, de cualquier mineral. Sigue la propuesta de fondos de cierre distritales presentada en el congreso de Ibagué.</p>`;
  }
  $('panel').innerHTML = h;
}

/* ---------- Inicio ---------- */
const movHTML = (p, list) => list.map(t => `<li><button type="button" data-lote="${t.code}"><span class="mi">${ico(MIN[p.min].ico)}</span><span><b>Venta ${t.code}</b><small>${esc(buyersOf(p)[t.buyer].name)}, ${qty(t.g, p.min)}</small></span><span class="r"><b class="amt">+ ${cop(t.s.net)}</b><small>${fmtDate(t.date)}</small></span></button></li>`).join('');
function renderHome() {
  const yo = !!(modoYo && YO), p = pf();
  $('yoHome').hidden = !yo;
  $('simtag').textContent = yo ? 'Simulación con tu nombre' : 'Simulación con casos de ejemplo';
  $('saldoN').textContent = yo ? 'Simulado: así se vería tu cuenta en la entidad aliada' : 'Disponible en la cooperativa aliada';
  if (yo) renderYo();
  renderPerfilYo();
  $('avIni').textContent = p.ini;
  $('hVendI').setAttribute('href', '#i-' + (MIN[p.min] || MIN.oro).ico);
  $('hola').textContent = 'Hola, ' + p.first;
  $('saldo').textContent = cop(saldo(p));
  const cupo = cupoOf(p);
  $('hCupo').textContent = cop(cupo);
  $('hCredState').textContent = yo ? (!p.sales.length ? 'Todavía no tienes crédito. Simula una venta para empezar tu historial.' : cupo ? 'Con tus ventas simuladas, tu expediente ya sugiere un cupo.' : 'Tu expediente ya empezó. Sigue simulando ventas para llegar a un cupo.')
    : p.loan ? 'Tienes un crédito activo y vas al día: la cuota sale de cada venta.' : 'Todavía no tienes crédito. Cada venta que registras suma a tu historial.';
  if (p.kind === 'titular') {
    $('hFondoL').hidden = false; $('hFondo').hidden = false;
    $('hFondo').textContent = cop(fundOf(p) * 0.75);
    $('hFondoN').textContent = 'Cada venta aporta el 3 % y tres cuartas partes son tuyas. Con cierre certificado, lo que sobra vuelve a ti.';
  } else {
    $('hFondoL').hidden = true; $('hFondo').hidden = true;
    $('hFondoN').textContent = 'No aplica: la minería de subsistencia no tiene título ni obligación de cierre. Puedes ahorrar por tu cuenta.';
  }
  $('hMov').innerHTML = p.sales.length ? movHTML(p, p.sales.slice(0, 3)) : '<li class="empty"><p class="sub">Aún no tienes ventas.</p><a class="pill pri" href="#vender">Simula la primera</a></li>';
  $('pIni').textContent = p.ini; $('pName').textContent = p.name; $('pSub').textContent = p.role + ', ' + p.sub;
}

function renderAll() {
  renderVenta();
  renderExp();
  renderHome();
  if (!$('s-aliados').hidden) renderPanel();
}

function renderBuyers() {
  $('buyers').innerHTML = buyersOf(pf()).map((b, i) => `<label class="opt"><input type="radio" name="buyer" value="${i}"${i ? '' : ' checked'}><span><b>${b.name}</b><small${b.ok ? '' : ' class="bad"'}>${b.ok ? 'RUCOM vigente' : 'Sin RUCOM: no se le puede vender'}</small></span></label>`).join('');
}
function setProfile(k) {
  if (!PROF[k]) return;
  modoYo = k === 'yo';
  cur = k;
  const p = pf(), mi = MIN[p.min];
  $('minYoG').hidden = !p.yo;
  if (p.yo) $('minYo').innerHTML = minYoOpts(p);
  renderBuyers();
  $('g').value = p.inp.g; $('p').value = p.inp.price; $('loan').checked = p.inp.loan;
  $('pReg').value = p.P.reg; $('pFon').value = p.P.fon; $('pCuo').value = p.P.cuo;
  $('pFon').disabled = p.kind !== 'titular';
  $('vT').textContent = mi ? 'Vender ' + mi.n.toLowerCase() : 'Simula una venta';
  $('gU').textContent = mi ? mi.ul : '';
  $('g').setAttribute('aria-label', 'Cantidad en ' + (mi ? mi.ul : 'unidades'));
  $('pL').textContent = mi ? 'Precio ' + deLa(p.min) : 'Precio';
  $('pN').innerHTML = PNOTE[p.min] || 'Escribe lo que te pagan, en pesos.';
  $('whoV').textContent = p.yo ? 'Simulación para ' + p.first + ': escribe lo que venderías, a quién y a cuánto, y regístralo. Cuando arranque el piloto, aquí registrarás tus ventas de verdad.' : 'Como ' + p.name + ', ' + p.role.toLowerCase() + '. Simulación con casos de ejemplo.';
  renderAll();
}

/* ---------- Quilate se usa en la página y por WhatsApp, sin descargar nada ---------- */
// Las apps instaladas desde la página no se actualizan bien y obligan a borrarlas y volver a bajarlas. La página no
// ofrece instalarla y frena el aviso automático del navegador. Quien la instale a mano, desde el menú del navegador
// (para una demostración, por ejemplo), la abre directo en su inicio.
const enApp = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
addEventListener('beforeinstallprompt', e => e.preventDefault());

/* ---------- Hojas que suben desde abajo ---------- */
const sheet = $('sheet'), sheetBg = $('sheetBg');
let lastFocus = null, toastT = 0;
function openSheet(title, html, after) {
  lastFocus = document.activeElement;
  $('sheetT').textContent = title;
  $('sheetB').innerHTML = html;
  sheet.hidden = false; sheetBg.hidden = false;
  document.body.classList.add('lock');
  sheet.scrollTop = 0;
  grow($('sheetB'));
  if (after) after($('sheetB'));
  try { $('sheetX').focus({preventScroll: true}); } catch (e) {}
}
function closeSheet() {
  if (sheet.hidden) return;
  sheet.hidden = true; sheetBg.hidden = true;
  document.body.classList.remove('lock');
  if (lastFocus && document.contains(lastFocus)) { try { lastFocus.focus({preventScroll: true}); } catch (e) {} }
}
function toast(m) {
  const t = $('toast');
  t.textContent = m; t.classList.add('on');
  clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on'), 3000);
}
const SHEETS = {
  olvidar: olvidarHTML,
  traer: traerHTML,
  reiniciar: reiniciarHTML,
  movimientos: () => !pf().sales.length ? ['Movimientos', '<p class="sub">Todavía no hay ventas. Cuando simules una, aparece aquí.</p><div class="pills"><a class="pill pri" href="#vender" data-close>Simular una venta</a></div>'] : ['Movimientos', `<p class="sub">Ventas de este mes, con montos de ejemplo. Toca una para ver su liquidación.</p><ul class="mov">${movHTML(pf(), pf().sales)}</ul>`],
  lote: code => { const p = pf(), t = p.sales.find(x => x.code === code); return t ? ['Liquidación ' + code, ticketHTML(t, p, false)] : null; },
  contrato: contratoVentaHTML,
  comprobar: comprobarHTML,
  breb: () => { const p = pf(); if (p.yo) return ['Tu llave Bre‑B', '<p>Tu llave se activa cuando abras tu cuenta con la entidad aliada, al arrancar el piloto. Con ella, el comprador te paga al instante desde cualquier banco o billetera, a cualquier hora, y el pago llega ya repartido.</p><p class="note">Bre‑B es el sistema de pagos inmediatos del Banco de la República.</p>']; return ['Tu llave Bre‑B', `<p>Con tu llave, el comprador te paga al instante desde cualquier banco o billetera, a cualquier hora. El pago llega ya repartido: regalías, ${p.kind === 'titular' ? 'fondo de cierre, ' : ''}cuota del crédito y lo tuyo.</p><div class="key">${ico('key')}<span><b>Celular terminado en ${p.tel}</b><small>Llave de ejemplo</small></span></div><p class="note">Bre‑B es el sistema de pagos inmediatos del Banco de la República: más de 36 millones de usuarios y 245 entidades.</p>`]; },
  certificados: () => { const p = pf(); if (!p.sales.length) return ['Certificados de origen', '<p class="sub">Cada venta que simules trae su certificado de origen y su código de trazabilidad. Todavía no hay ventas.</p>']; return ['Certificados de origen', `<p class="sub">Cada lote lleva su certificado de origen y el código de trazabilidad de la ANM. Códigos de ejemplo.</p><ul class="lst">${p.sales.map(t => `<li><span class="mi">${ico('doc')}</span><span><b>${t.code}, ${qty(t.g, p.min)}</b><small>${trz(t.n)}, ${esc(buyersOf(p)[t.buyer].name)}</small></span></li>`).join('')}</ul>`]; },
  reparto: () => ['Cómo se reparte cada venta', `<p>El comprador paga una sola vez y la plataforma reparte el pago antes de girarlo: las regalías del mineral, ahorro para el cierre de la mina, cuota del crédito y lo que le queda al minero.</p><div class="rc">${exampleHTML(pf().min)}</div><p class="note">Ejemplo de un minero con título y crédito activo. En la pestaña Vender puedes cambiar la cantidad y el precio.</p>`],
  fondo: () => { const p = pf(), f = fundOf(p); return ['Fondo de cierre', `<p>Es la propuesta que la APMC llevó al Congreso Nacional de Minería Regenerativa de Ibagué: el 3 % de la producción se liquida con las regalías; el 75 % va a una subcuenta a nombre del título y el 25 % a una bolsa solidaria para minas abandonadas. Si el minero cierra bien su mina, lo que sobra vuelve a él.</p><div class="sbar"><span class="c-fon" style="width:75%"></span><span class="c-bol" style="width:25%"></span></div>${p.kind === 'titular' ? `<dl class="dl"><dt>Tu subcuenta</dt><dd class="num">${cop(f * 0.75)}</dd><dt>Bolsa solidaria</dt><dd class="num">${cop(f * 0.25)}</dd></dl>` : '<p class="note">' + p.first + ' trabaja en minería de subsistencia: no tiene título ni obligación de cierre.</p>'}<p class="note">Todavía es una propuesta, no una norma; mientras tanto puede funcionar como ahorro voluntario.</p>`]; },
  perfiles: () => {
    const ops = (YO ? [{k: 'yo', name: YO.n, role: PERFIL_YO[YO.p], sub: 'tu simulación'}] : []).concat(['luis', 'rosa', 'marta', 'jorge'].map(k => PROF[k]));
    const on = k => k === 'yo' ? modoYo : !modoYo && k === cur;
    return ['Cambiar de perfil', `<p class="sub">${YO ? 'Vuelve a tu inicio o mira' : 'Mira'} la app como uno de los mineros de ejemplo.</p><div class="opts">${ops.map(p => `<label class="opt"><input type="radio" name="perfil" value="${p.k}"${on(p.k) ? ' checked' : ''}><span><b>${esc(p.name)}</b><small>${p.role}, ${p.sub}</small></span></label>`).join('')}</div>`,
      el => el.querySelectorAll('input[name=perfil]').forEach(r => r.addEventListener('change', () => { setProfile(r.value); closeSheet(); toast(r.value === 'yo' ? 'Volviste a tu Quilate, ' + primero(YO.n) + '.' : 'Ahora ves la app como ' + pf().first + '.'); }))];
  },
  controles: () => ['Controles contra el lavado', `<ul class="checks"><li><span class="ck">${ico('check')}</span><span>Solo entra dinero de compradores con RUCOM vigente, el registro de comercializadores de minerales.</span></li><li><span class="ck">${ico('check')}</span><span>Cada pago va atado a un lote con certificado de origen y código de trazabilidad.</span></li><li><span class="ck">${ico('check')}</span><span>Lo vendido tiene que cuadrar con la capacidad de la mina, y la ubicación se cruza con el polígono del título.</span></li><li><span class="ck">${ico('check')}</span><span>La minería de subsistencia tiene topes por mineral (Resolución 40103 de 2017), como 35 g de oro al mes y 420 al año, o 50 quilates de esmeralda al mes y 600 al año: lo que pase del tope del año se bloquea.</span></li><li><span class="ck">${ico('check')}</span><span>Si algo no cuadra, la venta queda en revisión. Los reportes a la UIAF los hace la entidad financiera aliada.</span></li></ul>`]
};
function openNamed(name, arg) {
  if (name === 'fondo' || name === 'reparto') marcar('fondo');
  const f = SHEETS[name], r = f && f(arg);
  if (r) openSheet(r[0], r[1], r[2]);
}
document.addEventListener('click', e => {
  const s = e.target.closest('[data-sheet]');
  if (s) { e.preventDefault(); openNamed(s.dataset.sheet); return; }
  const ir = e.target.closest('[data-ir]');
  if (ir) { const [v, pn] = ir.dataset.ir.split(':'); if (pn) panel = pn; if (ir.dataset.bien && YO) toast('Te damos la bienvenida a tu Quilate, ' + primero(YO.n) + '.'); go(v); return; }
  const wa = e.target.closest('[data-wago]');
  if (wa) { if (!WHATSAPP) { e.preventDefault(); toast('El WhatsApp de Mary todavía está en pruebas. Por ahora seguimos en la app.'); return; } later(() => bot('Te abrí WhatsApp: allá sigo contigo. Cuando quieras, vuelve a tu Quilate.', ['Ir a mi Quilate']), 600); return; }
  if (e.target.closest('[data-ejemplo]')) { closeSheet(); setProfile(ejemploDe()); toast('Ahora ves la app como ' + pf().first + ', con datos de ejemplo.'); return; }
  const ct = e.target.closest('[data-contrato]');
  if (ct) { openNamed('contrato', ct.dataset.contrato); return; }
  const l = e.target.closest('[data-lote]');
  if (l) { openNamed('lote', l.dataset.lote); return; }
  if (e.target.closest('[data-close]')) closeSheet();
});
$('sheetX').addEventListener('click', closeSheet);
sheetBg.addEventListener('click', closeSheet);
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeSheet(); });

/* ---------- Mary, la asistente ---------- */
const log = $('log');
const C = {flow: null, step: null, d: {}, hist: [], busy: false, kind: 'titular', sim: null, timers: [], gen: 0, ctl: null, noTools: false};
const NOS = 'Saber más de nosotros';
const FAQL = {propuestas: '¿Qué negocios proponen?', minerales: '¿Qué minerales atienden?', credito: '¿Cómo funciona el crédito?', contrato: '¿Y el contrato de venta?', lavado: '¿Y el lavado de activos?', fondo: '¿Qué es el fondo de cierre?', banco: '¿Es un banco?', costo: '¿Cuánto cuesta?', datos: '¿Qué pasa con mis datos?', invertir: '¿Por qué invertir?', quien: '¿Quién está detrás?'};
const FAQ = {
  propuestas: 'Cinco, uno encima del otro: pagos trazados por Bre‑B, que cobran una comisión por cada venta; bolsillos de ahorro que rinden en un fondo de inversión; una tarjeta prepagada para pagar sin efectivo; microcrédito con una entidad aliada, que se paga con cada venta, y microseguros de vida, accidentes y equipos. Juntos piden unos 1.920 millones de pesos en tres fases. Cada uno tiene su pantalla en Qué hacemos: cómo funciona, cómo gana dinero, los requisitos legales, el equipo y la inversión.',
  minerales: 'Todos. Atendemos a la pequeña y mediana minería legal de cualquier mineral: oro, plata y platino; esmeraldas y otras piedras preciosas; carbón; cobre, níquel, coltán, tierras raras y demás minerales críticos; y materiales de construcción, como arenas, gravas y arcillas. Cada venta se reparte con las regalías que fija la ley para su mineral, del 1 % en los materiales de construcción al 12 % en el níquel. Empezamos con un piloto en Colombia y queremos llegar a toda América Latina.',
  credito: 'La entidad aliada presta con base en tu expediente: meses con ventas, volumen, coherencia con tu mina y antigüedad. La cuota se descuenta de cada venta antes de girarte, como una libranza, así que no tienes que ir a pagar. En la simulación, el cupo sugerido es la mitad de lo que vendes en un mes promedio.',
  contrato: 'Cada venta queda en un contrato que firman tú y el comprador: peso, pureza, precio, plazo de pago y descuentos, todo por escrito. Su sello es un código que cambia por completo si alguien toca un solo número, y se guarda en una blockchain pública, un registro que tienen miles de computadores y que nadie puede editar, ni nosotros. Ahí no van nombres ni montos, y no necesitas criptomonedas: te pagan por Bre‑B, en pesos. Si el comprador no paga, el contrato sirve para cobrarle. En Nosotros, en Contratos blindados, puedes cambiar un dato y ver cómo se rompe el sello.',
  lavado: 'El dinero solo entra desde compradores con RUCOM vigente, cada pago va atado a un lote con certificado de origen y lo vendido tiene que cuadrar con la capacidad de la mina. A un minero de subsistencia no le pasan ventas por encima de su tope del año, como 420 gramos de oro o 600 quilates de esmeralda. Si algo no cuadra, la venta queda en revisión, y los reportes a la UIAF los hace la entidad financiera aliada, como exige la ley.',
  fondo: 'Es la propuesta que la APMC llevó al congreso de Ibagué: el 3 % de la producción se liquida con las regalías; el 75 % va a una subcuenta a nombre de tu título y el 25 % a una bolsa solidaria para minas abandonadas. Si cierras bien tu mina, lo que sobra vuelve a ti. Todavía es una propuesta, no una norma; mientras tanto puede funcionar como ahorro voluntario.',
  banco: 'No. No recibimos depósitos ni prestamos dinero propio. La cuenta y el crédito los pone una entidad vigilada por la Superfinanciera, como un banco o una cooperativa. Nosotros verificamos al minero, registramos cada venta y armamos el expediente.',
  costo: 'Para el minero, registrarse no cuesta. Pagan el comprador, por cada lote que recibe con el origen probado, y la entidad financiera, por cada cliente que le llega verificado.',
  datos: 'Se piden los datos mínimos, se guardan cifrados y nunca se publican ni se listan por zona. Solo se reporta lo que exige la ley, a través de la entidad aliada, y siempre con tu autorización, como manda la Ley 1581 de 2012.',
  quien: 'Quilate lo lidera Juan David Pachón Moya, ingeniero industrial. Cofundó Tecompro.co, una plataforma de pagos digitales para micronegocios, y PriceX, un comparador de precios. Su LinkedIn y su GitHub están en la pestaña Nosotros.',
  invertir: 'Porque el problema es grande y medible: la minería colombiana exportó 16.060 millones de dólares en 2025, pero solo el 21 % de los mineros de subsistencia tenía algún crédito, y en el oro apenas una cuarta parte de las regalías tiene un origen rastreable. Las piezas ya existen, como Bre‑B y la trazabilidad de la ANM, y el gremio pidió esta solución en Ibagué. Si pasan 2 billones de pesos al año por la plataforma, de cualquier mineral, una comisión de 0,5 % deja unos 10.000 millones de pesos, antes del crédito. Encima del riel de pagos van cuatro negocios más: bolsillos, tarjeta prepagada, microcrédito y microseguros. Los detalles están en Qué hacemos.'
};
const KEYS = [
  ['lavado', /lav|ilegal|ilicit|sucio|uiaf|sarlaft/],
  ['contrato', /contratos?\b|blockchain|cadena de bloques|bitcoin|cripto|\bsello|\bfirm(a|an|ar|o)\b|incumpl|no me pag|estaf/],
  ['propuestas', /propuesta|que hacen|que ofrecen|servicios|bolsillo|tarjeta|prepag|seguro|cinco negocios/],
  ['fondo', /cierre|fondo|apmc|subcuenta/],
  ['credito', /credit|prest|cupo|cuota|financ/],
  ['banco', /banco|deposit|captac|licencia|superfinanc/],
  ['costo', /cuesta|cobran|tarifa|comision|gratis/],
  ['datos', /dato|privacid|habeas|cifrad/],
  ['invertir', /invert|inversi|negocio|mercado|rentab|escala/],
  ['quien', /quien (esta|lo lidera|lidera|es el fundador)|fundador|detras del proyecto|linkedin/],
  ['minerales', /\bminerale?s?\b|esmerald|carbon|platino|cobre|niquel|hierro|coltan|tierras raras|critic|arena|grava|arcilla|solo oro|regalia/]
];
const SOBRE = /quienes son|nosotros|video|pitch|de que se trata|conocer el proyecto|que es esto/;
const asked = new Set();
const SYS = `Eres Mary, la asistente virtual de la página de Quilate, soluciones financieras para mineros: un proyecto fintech colombiano para la industria minera. Es un prototipo funcional y busca aliados para su primer piloto. Atiende a la pequeña y mediana minería legal de cualquier mineral: oro, plata y platino; esmeraldas y otras piedras preciosas; carbón; cobre, níquel, coltán, tierras raras y demás minerales críticos; y materiales de construcción, como arenas, gravas y arcillas. Empieza con un piloto en Colombia y quiere llegar a la minería de toda América Latina. Su logo es una Q con tres barras que crecen, de cobre, plata y oro: la riqueza mineral y el crecimiento financiero. Lo lidera Juan David Pachón Moya, ingeniero industrial, cofundador de Tecompro.co (pagos digitales para micronegocios) y de PriceX. Hablas en primera persona y en femenino. Si te preguntan si eres una persona, dices con claridad que eres una asistente virtual. Eslogan: «Bancarizamos a los mineros para regenerar sus territorios».

Cómo respondes:
- En español de Colombia, cercano y claro, como si le hablaras a un minero o a un posible aliado. Palabras sencillas; si usas un término técnico, lo explicas en la misma frase.
- Entre dos y cinco frases, en texto plano: sin markdown, sin viñetas, sin asteriscos y sin enlaces.
- Solo con los datos de esta ficha. Si algo no está, lo dices y sugieres escribirle al equipo. No inventas cifras, precios, aliados, tasas de interés ni fechas.
- Si preguntan cuánto les llega por una venta de cualquier mineral, usas la herramienta simular_venta y das el neto; no haces la cuenta de memoria. Para el oro, si no dicen el precio, la herramienta usa la referencia de 400.000 pesos el gramo; para los demás minerales, pides el precio antes de usarla.
- La app de la página es una simulación: personas, asociaciones, compradores, títulos y precios son casos de ejemplo, y las validaciones y los pagos están simulados. Lo dices si preguntan si ya funciona o por un caso concreto.
- No das asesoría legal, tributaria ni financiera personalizada: orientas en general y recomiendas un profesional.
- Si piden ayuda para esquivar controles, vender minerales sin origen o lavar dinero, te niegas en una frase y explicas que la plataforma existe para lo contrario.

Ficha:
Qué es: el canal de pagos y trazabilidad entre compradores de minerales verificados y mineros legales o en formalización. Cada venta queda atada a un lote con certificado de origen; el pago llega al instante por Bre‑B y se reparte solo en regalías, aporte al fondo de cierre, cuota del crédito y neto para el minero. Ese historial arma un expediente para que una entidad financiera aliada le abra la cuenta y le preste.
Qué no es: no es un banco, no recibe depósitos ni presta dinero propio. La cuenta y el crédito los pone una entidad vigilada por la Superintendencia Financiera (banco, cooperativa, compañía de financiamiento o SEDPE). Recibir dinero del público sin licencia es captación ilegal.
Ruta: meses 0 a 6 sin licencia financiera (expediente, registro de ventas y pagos por Bre‑B a cuentas que ya existen; cobra al comprador por lote trazado y a la entidad por cliente verificado); meses 6 a 24 con un aliado regulado (cuenta y crédito del aliado dentro de la app, cuota cobrada en cada venta, comisión por pago y parte del margen del crédito); año 3 en adelante, licencia propia solo si el volumen la justifica. Nequi operó años dentro de Bancolombia y se independizó en septiembre de 2026.
Para el minero, registrarse no cuesta.
Regalías por mineral (Ley 141 de 1994, modificada por la Ley 756 de 2002), sobre el valor en boca de mina: oro y plata, 4 % (el oro de aluvión en contratos de concesión, 6 %); platino, 5 %; esmeraldas y demás piedras preciosas, 1,5 %; carbón, 5 % si la mina saca menos de 3 millones de toneladas al año y 10 % si saca más; níquel, 12 %; hierro, cobre y demás metálicos, 5 %; sal, 12 %; minerales radiactivos, 10 %; no metálicos, 3 %; calizas, yesos, arcillas, gravas y demás materiales de construcción, 1 %.
Minería de subsistencia (Resolución 40103 de 2017): sin título, a cielo abierto e inscrita en Génesis; solo cubre metales preciosos, piedras preciosas y semipreciosas, arenas y gravas de río y arcillas. El carbón y los demás minerales siempre van con título. Topes: metales preciosos, 35 gramos al mes y 420 al año; esmeraldas, 50 quilates al mes y 600 al año; morrallas y piedras semipreciosas, 1.000 quilates al mes y 12.000 al año; arenas y gravas de río, 120 metros cúbicos al mes y 1.440 al año; arcillas, 80 toneladas al mes y 960 al año.
Controles contra el lavado: solo entra dinero de compradores con RUCOM vigente, el registro de comercializadores de minerales; cada pago va atado a un lote con certificado de origen y código de trazabilidad; lo vendido debe cuadrar con la capacidad de la mina; los topes de subsistencia se aplican por mineral y el sistema bloquea lo que pase del tope del año; la ubicación se cruza con el polígono del título; hay oficial de cumplimiento y los reportes a la UIAF los hace la entidad aliada.
Contratos blindados: cada venta queda en un contrato de compraventa de doce cláusulas en lenguaje sencillo: peso en balanza verificada, calidad con tres muestras y laboratorio si hay diferencia, precio sin descuentos que no estén escritos, pago por Bre‑B el mismo día, origen, incumplimiento y firma electrónica (Ley 527 de 1999 y Decreto 2364 de 2012). Lo firman el minero y el comprador desde su celular. Al final del día, las huellas de los contratos, unos códigos que cambian por completo si cambia un solo número, se resumen en un acta que se registra en la blockchain de Bitcoin con OpenTimestamps, un servicio abierto y gratuito. Ahí no van nombres, cantidades ni precios. El sello prueba que nadie cambió el contrato y desde cuándo existe, aunque Quilate deje de existir. No prueba que el mineral sea legal, no obliga a pagar por sí solo y no mueve dinero: de eso se encargan el certificado de origen, el contrato firmado y Bre‑B. Nadie necesita criptomonedas, y Quilate no tiene moneda ni token propio. El modelo de contrato es un borrador y debe revisarlo un abogado antes del piloto. Más adelante, cuando varias entidades necesiten ver el mismo estado de cada venta, lo llevará un contrato inteligente en una red pública: está escrito y probado, todavía sin usar, y costaría menos de 100 pesos por venta. En Nosotros, en Contratos blindados, hay un contrato de ejemplo firmado y sellado: si la persona cambia un dato, el sello se rompe.
Crédito: la entidad presta según el expediente (meses con ventas, volumen, coherencia con la mina y antigüedad). La cuota se descuenta de cada venta antes de girar, como una libranza; así lo hacen ENAMI en Chile y Minexx en África. En la simulación, el cupo sugerido es la mitad de lo que vende en un mes promedio.
Fondos de cierre distritales: propuesta de la APMC en el Congreso Nacional de Minería Regenerativa (Ibagué, 3 y 4 de diciembre de 2026). El 3 % de la producción bruta trimestral se liquida con las regalías y entra a un patrimonio del distrito minero administrado por una fiducia: 75 % a una subcuenta por título y 25 % a una bolsa solidaria para abandonos y pasivos huérfanos. Con cierre certificado, el excedente vuelve al minero. En la simulación presentada, un distrito de 40 títulos cubre 7 cierres por abandono en 15 años y le ahorra al Estado 4.900 millones de pesos. Es una propuesta, no una norma; mientras tanto se puede pilotear como ahorro voluntario.
Cifras con fuente:
- Las exportaciones mineras de Colombia sumaron 16.060 millones de dólares en 2025, 5 % menos que en 2024 (Asociación Colombiana de Minería).
- A junio de 2021 había 88.169 mineros de subsistencia inscritos en Génesis, 21 % con algún crédito, y 6.898 titulares, 59 % con algún crédito, sobre todo tarjeta (Banca de las Oportunidades).
- Oro: el 75 % de las 118.410 hectáreas con explotación de oro de aluvión en 2025 no tenía autorización (UNODC y MinEnergía); el oro por canales formales bajó de 68,4 toneladas en 2023 a 57,0 en 2025 (Portafolio); solo se puede rastrear el origen de una cuarta parte de las regalías del oro (Grupo de Diálogo sobre Minería, en El Colombiano).
- Esmeraldas: Colombia exporta cerca del 95 % de las que produce, unos 3,8 millones de quilates al año, y en 2025 vendió afuera unos 116 millones de dólares (Fedesmeraldas).
- Carbón: la producción bajó de unos 68 millones de toneladas en 2022 a unos 51 millones en 2025, y las exportaciones de carbón y coque, de 12.000 millones de dólares a menos de 5.000 millones (Fenalcarbón). La caída pone en riesgo más de 25.000 empleos directos y unos 100.000 indirectos. Cundinamarca, Boyacá, Norte de Santander y Córdoba tienen cerca de 900 títulos de pequeña y mediana minería de carbón.
- Minerales críticos: Colombia tiene 17 grupos de minerales estratégicos y en 2026 la ANM propuso ampliarlos a 28, con el litio, el uranio y algunas tierras raras; el DNP y MinEnergía preparan un CONPES de minerales estratégicos y críticos para 2026 a 2032.
- Bre‑B, los pagos inmediatos del Banco de la República, suma más de 36 millones de usuarios y 245 entidades, más de 172 de ellas cooperativas.
- La ANM habilitó en diciembre de 2025 seis operadores de trazabilidad. Registrar cada compra en su plataforma es obligatorio por etapas (Resolución 3824 de 2025): gran minería desde el 19 de noviembre de 2026; compras a mineros de subsistencia desde el 15 de enero de 2027; mediana minería desde el 18 de febrero de 2027; pequeña minería desde el 18 de febrero de 2028, y áreas de reserva especial, legalización y subcontratos desde el 18 de agosto de 2028.
- Bancóldex y MinEnergía abrieron en 2025 una línea de 30.000 millones para mipymes mineras.
- Por cliente, un pequeño minero con título puede tener entre 60 y 600 veces el saldo de un usuario promedio de Nequi (supuesto: un saldo de la mitad de lo que vende en el mes, de cualquier mineral). Pero son miles de clientes, no millones: el negocio está en el flujo. Si pasan 2 billones de pesos al año por la plataforma, una comisión de 0,5 % deja unos 10.000 millones al año, antes del crédito.
- En Segovia, el 45 % de la producción de Aris Mining viene de asociaciones de pequeña minería.
- En el oro, Fairmined paga un premio de 4 dólares por gramo; el Fairmined Ecológico, sin químicos tóxicos y con restauración, paga 6.
- Minexx registra, traza, paga y presta a pequeños mineros en Ruanda, Congo y Ghana; recibió 20 millones de dólares en 2025 y anunció expansión a América Latina.
- ENAMI, en Chile, compra mineral a pequeños productores y les presta; tiene 990 productores empadronados.
- Perú tiene unos 500.000 mineros informales y su producción representó cerca de 11.000 millones de dólares en exportaciones en 2025; su registro de formalización vence el 31 de diciembre de 2026.
Lo regenerativo se mide en pesos ahorrados para el cierre, hectáreas restauradas verificadas por satélite, ventas con certificado de origen y premios por minería responsable, como Fairmined en el oro.
Piloto de 12 semanas en Colombia: 20 a 50 mineros de una asociación, un comprador que ya les compra y una entidad financiera que evalúe los expedientes. La zona, la mina y la fecha del piloto todavía no están definidas: dependen de los aliados que se sumen. Si preguntan dónde será, lo dices así y no nombras ningún municipio ni departamento. Se mide qué porcentaje de expedientes se aprueba y en cuántos días, las ventas con pago trazable, el ahorro para el cierre y cuántos mineros siguen al segundo y tercer mes.
Qué busca el equipo: asociaciones mineras de cualquier mineral para el piloto, compradores con RUCOM, una entidad financiera o cooperativa aliada, un cofundador de cumplimiento financiero, otro con años de campo minero, e inversión pre-semilla cuando el piloto tenga métricas.
Datos personales: se piden los mínimos, se guardan cifrados y nunca se publican ni se listan por zona; se tratan con autorización del titular, como manda la Ley 1581 de 2012.
Cinco propuestas de negocio (estimados del equipo para conversar, con supuestos a validar en el piloto; no son una oferta de inversión). Total: 1.920 millones de pesos, unos 549.000 dólares, en tres fases:
1) Pagos trazados por Bre‑B (meses 0 a 6): el comprador paga una vez y la plataforma reparte; cobra 0,5 % por pago al comprador y 40.000 pesos por expediente verificado a la entidad; no necesita licencia mientras no reciba ni guarde el dinero; inversión de 480 millones.
2) Bolsillos con rentabilidad (meses 6 a 18): ahorro separado por metas (cierre de la mina, maquinaria, regalías) en la cuenta de una entidad aliada, invertido en un fondo de inversión colectiva a la vista de una fiduciaria, con rentabilidad variable y no garantizada; ingreso por parte de la comisión de administración (0,6 % al año de lo ahorrado) y 25.000 pesos al mes por título en el fondo de cierre; 260 millones.
3) Tarjeta prepagada (meses 18 a 36): Visa o Mastercard emitida por una entidad vigilada o una SEDPE (Ley 1735 de 2014), con Quilate como gestor del programa; para pagar sin efectivo y para que las asociaciones paguen jornales; ingreso por parte de la tasa de intercambio y 1.500 pesos por jornal pagado; 420 millones.
4) Microcrédito minero (meses 6 a 18): presta una entidad vigilada; Quilate origina con el historial de ventas y recauda la cuota en cada venta; cobra 3 % de originación y 1 % de recaudo; modalidades de crédito popular productivo del Decreto 455 de 2023, siempre bajo la usura; incluye una garantía de primera pérdida de 200 millones; 560 millones.
5) Microseguros mineros (meses 18 a 36): vida, accidentes, incapacidad y equipos de una aseguradora vigilada, ofrecidos por uso de red o como corresponsal de seguros, con la prima descontada de cada venta; comisión del 25 % de la prima; 200 millones.
Página: Quilate funciona en esta página, quilate.com.co, desde el navegador del celular o del computador, y por WhatsApp con Mary. No hay que descargar ni instalar nada, y no está en Play Store ni en App Store. Si preguntan por una app para descargar, lo explicas así. Quien se registra con Mary, en esta página o por WhatsApp, entra a la app con su nombre y todo en cero para simular ventas, su expediente de crédito y su ahorro. Los datos y las ventas simuladas se quedan solo en su celular. No hay saldo real, porque la cuenta la abre la entidad aliada cuando arranque el piloto.
La página abre en Nosotros: qué es Quilate, el video de un minuto, la propuesta de valor y lo que ofrece, con dos botones, Regístrate con Mary y Qué hacemos. Qué hacemos presenta las cinco propuestas, cada una con su pantalla: la necesidad que ataca, cómo funcionaría, cómo gana dinero, los requisitos legales, el talento humano y la inversión con su uso. Después del registro aparece la app con cinco pestañas: Inicio (cuenta, crédito, fondo de cierre y ventas), Vender (simulador de una venta con sus controles), Crédito (expediente con puntaje y cupo), Mary (este chat) y Nosotros. Desde el perfil se cambia entre cuatro mineros de ejemplo: Luis Carvajal, minero de oro con título; Rosa Elena Díaz, barequera de oro; Marta Rincón, minera de esmeraldas con título, y Jorge Ruiz, minero de carbón con título. Son casos de ejemplo, sin zona. También se ven las vistas de aliados: comprador, entidad financiera y fondo de cierre.`;

const TOOLS = [{
  name: 'simular_venta',
  description: 'Calcula, con las reglas de reparto del proyecto, cómo se reparte una venta de cualquier mineral: valor bruto, las regalías que fija la ley para ese mineral, aporte al fondo de cierre, cuota del crédito y neto para el minero, con alertas por los topes de subsistencia. Úsala siempre que pregunten cuánto les llega por una venta. Para el oro, si no dicen el precio, usa 400.000 pesos el gramo; para los demás minerales, pide el precio antes de usarla.',
  inputSchema: {type: 'object', properties: {
    mineral: {type: 'string', enum: Object.keys(MIN), description: 'Mineral que se vende: oro, plata, platino, esmeraldas, gemas (otras piedras preciosas y morrallas), carbon, metalicos (cobre, hierro, zinc, coltán, tierras raras y otros), no_metalicos, arenas (arenas y gravas), arcillas o niquel'},
    cantidad: {type: 'number', description: 'Cantidad en la unidad del mineral: gramos para oro, plata y platino; quilates para esmeraldas y gemas; metros cúbicos para arenas y gravas; toneladas para los demás'},
    precio_unidad: {type: 'number', description: 'Precio en pesos colombianos por gramo, quilate, metro cúbico o tonelada'},
    credito_activo: {type: 'boolean', description: 'Si tiene un crédito activo cuya cuota se descuenta de la venta'},
    tipo: {type: 'string', enum: ['titular', 'barequero'], description: 'Minero con título o minero de subsistencia (barequeo, chatarreo, guaqueo)'}
  }, required: ['mineral', 'cantidad']},
  execute: i => {
    const m = i && tiene(MIN, i.mineral) ? i.mineral : 'oro', mi = MIN[m], q = Number(i && i.cantidad);
    if (!(q > 0) || q > mi.max) throw new Error('La cantidad debe estar entre 0 y ' + mi.max.toLocaleString('es-CO') + ' ' + mi.pl);
    const price = Number(i.precio_unidad) > 0 ? Number(i.precio_unidad) : m === 'oro' ? BASE : 0;
    if (!price) throw new Error('Falta el precio por ' + mi.s + ': pídeselo a la persona');
    const sub = i.tipo === 'barequero' && !!mi.tope, P = {reg: mi.reg, fon: sub ? 0 : 3, cuo: sub ? 10 : 12};
    const s = split(q, price, !!i.credito_activo, P), alertas = [];
    if (sub && q > mi.tope[1]) alertas.push(`Pasa el tope de ${qty(mi.tope[1], m)} al año: no se puede registrar`);
    else if (sub && q > mi.tope[0]) alertas.push(`Pasa el tope de ${qty(mi.tope[0], m)} al mes: la venta queda en revisión`);
    if (i.tipo === 'barequero' && !mi.tope) alertas.push('Este mineral no tiene minería de subsistencia: se simuló con título');
    return {mineral: mi.n, tipo: sub ? 'subsistencia' : 'titular', cantidad: qty(q, m), precio: cop(price) + ' ' + mi.el, regalias_porcentaje: pct(mi.reg), bruto: cop(s.gross), regalias: cop(s.reg), fondo_cierre: P.fon ? cop(s.fon) : 'no aplica sin título', cuota_credito: s.cuo ? cop(s.cuo) : 'sin crédito activo', neto: cop(s.net), alertas};
  }
}];

const later = (fn, ms) => { C.timers.push(setTimeout(fn, ms)); };
const scrollLog = () => { log.scrollTop = log.scrollHeight; };
const clean = s => String(s || '').replace(/\*\*|__|`/g, '').replace(/^#{1,6}\s*/gm, '').replace(/^\s*[-*]\s+/gm, '• ').trim();
const first = n => String(n).split(' ')[0];
const setBusy = b => { C.busy = b; $('cs').disabled = b; log.setAttribute('aria-busy', String(b)); };
const clearChips = () => log.querySelectorAll('.chips').forEach(c => c.remove());
function addChips(list) {
  const w = mk('div', 'chips');
  list.forEach(t => { const b = mk('button', 'chipb', t); b.type = 'button'; b.addEventListener('click', () => send(t)); w.appendChild(b); });
  log.appendChild(w); scrollLog();
}
function bot(text, chips) {
  log.appendChild(mk('div', 'msg bot', text));
  C.hist.push({role: 'assistant', content: text});
  if (chips && chips.length) addChips(chips); else scrollLog();
}
function me(text) { log.appendChild(mk('div', 'msg me', text)); C.hist.push({role: 'user', content: text}); scrollLog(); }
const moreChips = () => { const r = Object.keys(FAQL).filter(k => !asked.has(k)).slice(0, 3).map(k => FAQL[k]); return r.length ? r : [YO ? 'Ir a mi Quilate' : 'Registrarme', 'Simular una venta']; };
function faq(k) { asked.add(k); bot(FAQ[k], moreChips()); }
const focusIn = () => { try { $('ci').focus({preventScroll: true}); } catch (e) {} };
const parseG = t => {
  let s = String(t).replace(/(\d{1,3})(\.\d{3})+(?!\d)/g, m => m.replace(/\./g, '')).replace(',', '.');
  const m = s.match(/\d+(\.\d+)?/);
  return m ? parseFloat(m[0]) : 0;
};
const sinTildes = t => String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
// Un valor en pesos: «250000», «250.000», «250,000», «250 mil», «1,5 millones»
const parsePesos = t => {
  const k = sinTildes(t).replace(/(?<![\d.,])\d{1,3}(,\d{3})+(?![\d,])/g, x => x.replace(/,/g, ''));
  const n = parseG(k);
  return /\d\s*(millon|millones|mm\b|m\b)/.test(k) ? n * 1e6 : /\d\s*(mil\b|k\b)/.test(k) ? n * 1e3 : n;
};
// El mineral y la cantidad de una pregunta libre, como en el chat de WhatsApp (bot/reparto.py)
function cantidadEn(t) {
  const k = sinTildes(t), N = '(\\d[\\d.,]*)\\s*';
  let x = k.match(new RegExp(N + '(g|gr|grs|gramos?)\\b'));
  if (x) return {m: /platino/.test(k) ? 'platino' : /\bplata\b/.test(k) ? 'plata' : 'oro', q: parseG(x[1])};
  x = k.match(new RegExp(N + '(quilates?|kilates?|ct|cts)\\b'));
  if (x && !/\boro\b/.test(k)) return {m: /gema|morralla|semiprecios/.test(k) && !/esmerald/.test(k) ? 'gemas' : 'esmeraldas', q: parseG(x[1])};
  x = k.match(new RegExp(N + '(toneladas?|ton|t)\\b'));
  if (x) {
    const m = /carbon/.test(k) ? 'carbon' : /arcilla/.test(k) ? 'arcillas' : /niquel/.test(k) ? 'niquel' : /fosfat|baritina|talco|no metalic/.test(k) ? 'no_metalicos' : /cobre|hierro|zinc|coltan|tierras raras|metalic/.test(k) ? 'metalicos' : '';
    return m ? {m, q: parseG(x[1])} : null;
  }
  x = k.match(new RegExp(N + '(m3|m³|metros? cubicos?)'));
  return x ? {m: 'arenas', q: parseG(x[1])} : null;
}

function welcome() {
  if (YO) return bot(`Hola, ${primero(YO.n)}. Soy Mary, asistente virtual de Quilate. ¿En qué te puedo ayudar?`, ['Ir a mi Quilate', 'Simular una venta', FAQL.propuestas, FAQL.credito]);
  bot('Hola, soy Mary, asistente virtual de Quilate, soluciones financieras para mineros. ¿En qué te puedo ayudar?', ['Registrarme', NOS, FAQL.propuestas, 'Simular una venta', FAQL.minerales]);
}
function aboutUs() {
  bot('Quilate es un proyecto de soluciones financieras para la pequeña y mediana minería de cualquier mineral: oro, plata, esmeraldas, carbón, minerales críticos y materiales de construcción. Nació en el Congreso Nacional de Minería Regenerativa, en Ibagué, en diciembre de 2026. Queremos que cada minero legal cobre lo que vende al instante y con soporte, ahorre para el cierre de su mina y arme el historial que le abre el crédito. Empezamos con un piloto en Colombia y queremos llegar a toda América Latina. Mira Quilate en un minuto:');
  const v = mk('figure', 'vcard');
  v.innerHTML = '<video src="video-1min.mp4" poster="portada.jpg" controls playsinline preload="none"></video>';
  log.appendChild(v);
  C.hist.push({role: 'assistant', content: '[Video de un minuto de Quilate]'});
  bot('Lo lidera Juan David Pachón Moya, ingeniero industrial, cofundador de Tecompro.co y PriceX. Su LinkedIn y su GitHub están en la pestaña Nosotros.', [YO ? 'Ir a mi Quilate' : 'Registrarme', FAQL.propuestas, FAQL.invertir]);
}
// Registro en el chat: nombre, perfil y mineral. Queda solo en este celular y abre la app con todo en cero.
function startReg(desdeVenta) {
  if (YO) return bot(`Ya tienes tu registro, ${primero(YO.n)}. Tu Quilate te espera.`, ['Ir a mi Quilate', 'Simular una venta']);
  C.flow = 'reg'; C.step = 'name'; C.d = {};
  bot((desdeVenta ? '' : 'Hola, soy Mary, asistente virtual de Quilate. ') + 'Te registro en un minuto para que uses la app con tu nombre y simules ventas, crédito y ahorro. Tus datos se quedan solo en este celular. ¿Cómo te llamas?');
  focusIn();
}
function beginReg() {
  if (C.flow === 'reg' || C.busy) return;
  if (YO) { if (!C.regDicho) { C.regDicho = true; bot(`Ya tienes tu registro, ${primero(YO.n)}. Tu Quilate te espera.`, ['Ir a mi Quilate', 'Simular una venta']); } return; }
  if (!C.hist.some(m => m.role === 'user')) { C.gen++; C.timers.forEach(clearTimeout); C.timers = []; log.textContent = ''; C.hist = []; }
  startReg();
}
const PER_CHIPS = ['Minero con título', 'Barequeo o subsistencia', 'En formalización', 'Asociación o cooperativa', 'Compro minerales', 'Entidad financiera', 'Inversionista', 'Otro'];
const perDe = t => { const k = norm(t); return /titul/.test(k) ? 'titular' : /bareq|subsist|chatarr|guaq/.test(k) ? 'barequero' : /formaliz|tramite|legaliz/.test(k) ? 'formalizacion' : /asocia|cooperat/.test(k) ? 'asociacion'
  : /compr|comercializ/.test(k) ? 'comprador' : /financ|banco|entidad/.test(k) ? 'financiera' : /invers|socio/.test(k) ? 'inversionista' : /^otro|gremio|gobierno|estudi|alcald|aliad/.test(k) ? 'otro' : ''; };
function finishReg() {
  const d = C.d;
  YO = {n: d.name.slice(0, 30), p: d.p, m: d.m, v: '', f: new Date().toISOString().slice(0, 10), ventas: [], vio: {}};
  guardarYo(); crearYo(); setProfile('yo');
  document.body.classList.remove('pre');
  C.hist.push({role: 'assistant', content: `[Registro en la app: ${YO.n}, ${PERFIL_YO[YO.p]}, ${MIN[YO.m].n}]`});
  if (MINEROS_YO.includes(d.p)) return verify(contCard);
  contCard();
}
const waLink = () => 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(YO ? `Hola Mary, soy ${YO.n}. Me registré en la app de Quilate como ${PERFIL_YO[YO.p].toLowerCase()}${MIN[YO.m] ? ', con ' + MIN[YO.m].n.toLowerCase() : ''}.` : 'Hola, quiero conocer el proyecto');
function contCard() {
  bot(`Listo, ${primero(YO.n)}. Ya tienes tu Quilate de prueba: todo empieza en cero para que simules ventas, tu expediente de crédito y tu ahorro con tus propios números. ¿Cómo quieres seguir?`);
  const w = mk('div', 'cont'), fl = '<svg class="i c"><use href="#i-chev"/></svg>';
  const wa = `${ico('chat')}<span class="t"><b>Seguir por WhatsApp</b><small>Tendrás mi chat en tu WhatsApp personal</small></span>${fl}`;
  w.innerHTML = (WHATSAPP ? `<a class="row row2 pri" href="${waLink()}" target="_blank" rel="noopener" data-wago>${wa}</a>` : `<button class="row row2 pri" type="button" data-wago>${wa}</button>`)
    + `<button class="row row2" type="button" data-ir="inicio" data-bien="1">${ico('home')}<span class="t"><b>Seguir en la app</b><small>Todo el proceso desde aquí, sin salir</small></span>${fl}</button>`;
  log.appendChild(w); scrollLog();
  C.hist.push({role: 'assistant', content: '[Botones: seguir por WhatsApp o seguir en la app]'});
}
const KIND_CHIPS = ['Con título minero', 'Barequeo o subsistencia', 'En formalización'];
const SIM_MIN = ['Oro', 'Plata', 'Esmeraldas', 'Carbón', 'Otro mineral'];
const MAS_MIN = ['Platino', 'Otras gemas', 'Metálicos y críticos', 'Otros no metálicos', 'Arenas y gravas', 'Arcillas', 'Níquel'];
const SUB_MIN = ['Oro', 'Plata', 'Esmeraldas', 'Arenas y gravas', 'Otro mineral'];
const SUB_MAS = ['Platino', 'Otras gemas', 'Arcillas'];
const PERS = {esmeraldas: 'marta', carbon: 'jorge'};
const cuantos = m => MIN[m].el.startsWith('la ') ? '¿Cuántas' : '¿Cuántos';
const nomMin = m => m === 'esmeraldas' ? 'esmeraldas' : MIN[m].t;
function minDe(t) {
  const k = norm(t), m = Object.keys(MIN).find(x => norm(MIN[x].n) === k);
  if (m) return m;
  return /esmerald/.test(k) ? 'esmeraldas' : /gema|morralla/.test(k) ? 'gemas' : /carbon/.test(k) ? 'carbon' : /platino/.test(k) ? 'platino'
    : /plata/.test(k) ? 'plata' : /\boro\b/.test(k) ? 'oro' : /niquel/.test(k) ? 'niquel' : /no metalic|fosfat|baritina|talco/.test(k) ? 'no_metalicos'
    : /cobre|hierro|zinc|coltan|tierras raras|critic|metalic/.test(k) ? 'metalicos' : /arena|grava/.test(k) ? 'arenas' : /arcilla/.test(k) ? 'arcillas' : '';
}
function startSim(m) {
  C.flow = 'sim'; C.d = {};
  if (typeof m === 'string' && MIN[m]) { C.d.m = m; return askQty(); }
  C.step = 'm';
  bot('¿Qué mineral vas a vender?', SIM_MIN);
}
function askQty() {
  const m = C.d.m, mi = MIN[m];
  C.step = 'q';
  bot(`${cuantos(m)} ${mi.pl} de ${mi.t} vas a vender?`, [mi.ej / 2, mi.ej, mi.ej * 2].map(x => qty(x, m)));
}
function askLoan() { C.step = 'loan'; bot('¿Tienes un crédito activo?', ['Sí', 'No']); }

const FLOW = {
  reg(t) {
    if (C.step === 'name') {
      const n = t.replace(/[^\p{L}\s'-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 40);
      if (n.length < 2) return bot('Escríbeme tu nombre, por ejemplo María Rojas.');
      C.d.name = n.split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
      C.step = 'per';
      return bot(`Mucho gusto, ${first(C.d.name)}. ¿Cómo te relacionas con la minería?`, PER_CHIPS);
    }
    if (C.step === 'per') {
      const p = perDe(t);
      if (!p) return bot('Elige una de estas opciones:', PER_CHIPS);
      C.d.p = p; C.step = 'min';
      return bot(MINEROS_YO.includes(p) ? '¿Qué mineral explotas?' : 'Para que pruebes la app como la vería un minero, ¿con qué mineral quieres simular?', p === 'barequero' ? SUB_MIN : SIM_MIN);
    }
    if (C.step === 'min') {
      const sub = C.d.p === 'barequero', m = minDe(t);
      if (!m) return /^otro/.test(norm(t)) ? bot('¿Cuál?', sub ? SUB_MAS : MAS_MIN) : bot('Elige uno de estos:', sub ? SUB_MIN : SIM_MIN);
      if (sub && !MIN[m].tope) return bot('La minería de subsistencia no cubre ese mineral: necesita título. Elige uno de estos:', SUB_MIN);
      C.d.m = m; C.flow = null;
      return finishReg();
    }
  },
  sim(t) {
    if (C.step === 'm') {
      const m = minDe(t);
      if (!m) return /^otro/.test(norm(t)) ? bot('¿Cuál?', MAS_MIN) : bot('Elige uno de estos:', SIM_MIN);
      C.d.m = m;
      return askQty();
    }
    if (C.step === 'q') {
      const m = C.d.m, mi = MIN[m], q = parseG(t);
      if (!(q > 0)) return bot(`Escríbeme solo el número de ${mi.pl}, por ejemplo ${mi.ej}.`);
      if (q > mi.max) return bot(`En esta simulación llego hasta ${mi.max.toLocaleString('es-CO')} ${mi.pl}. Escríbeme una cantidad menor.`);
      C.d.q = q;
      if (m === 'oro') { C.d.p = BASE; return askLoan(); }
      C.step = 'p';
      return bot(`¿A cuánto te pagan ${mi.el} de ${mi.t}? Escríbeme el valor en pesos.`);
    }
    if (C.step === 'p') {
      const pr = parsePesos(t);
      if (!(pr >= 1)) return bot('Escríbeme el valor en pesos con números, por ejemplo 250000 o 250 mil.');
      if (pr > 1e9) return bot(`Ese valor parece el total de la venta. Escríbeme lo que te pagan por ${unaU(C.d.m)}, en pesos.`);
      C.d.p = pr;
      return askLoan();
    }
    if (C.step === 'loan') {
      const k = norm(t), loan = /^s/.test(k) ? true : /^no/.test(k) ? false : null;
      if (loan === null) return bot('Respóndeme sí o no.', ['Sí', 'No']);
      C.flow = null;
      simCard(C.d.m, C.d.q, C.d.p, loan, C.kind);
    }
  }
};

function verify(after) {
  const d = C.d, gen = C.gen, m = d.m, mi = MIN[m];
  const doc = {titular: ['Título minero', 'Vigente en el catastro minero, para explotar ' + nomMin(m), 'ok'], formalizacion: ['Trámite de formalización', 'En curso ante la ANM', 'warn'],
    barequero: ['Inscripción en Génesis', mi.tope ? `Tope de ${nomMin(m)}: ${qty(mi.tope[0], m)} al mes y ${qty(mi.tope[1], m)} al año` : 'Vigente', 'ok'], asociacion: ['Asociación y asociados', 'Registro y títulos de la asociación al día', 'ok']}[d.p];
  const L = [['Identidad y RUT', 'Coinciden con la cédula', 'ok'], doc, ['Ubicación de la mina', 'Dentro del área autorizada', 'ok'], ['Listas restrictivas', 'Sin coincidencias', 'ok']];
  bot('Así se verificará tu registro cuando arranque el piloto. Por ahora es una simulación:');
  const card = mk('div', 'ver'), ul = mk('ul', 'vl');
  const items = L.map(x => { const li = mk('li'), sp = mk('span'); sp.append(mk('b', '', x[0]), document.createTextNode(x[1])); li.append(mk('i', '', '…'), sp); ul.appendChild(li); return li; });
  card.appendChild(ul); log.appendChild(card); scrollLog();
  setBusy(true);
  let n = 0;
  const step = () => {
    if (gen !== C.gen) return;
    if (n < L.length) { items[n].className = L[n][2] === 'warn' ? 'warn' : 'done'; items[n].firstChild.textContent = L[n][2] === 'warn' ? '!' : '✓'; n++; later(step, 350); return; }
    setBusy(false);
    C.hist.push({role: 'assistant', content: '[Verificación simulada de ' + d.name + ', ' + nomMin(m) + ': ' + L.map(x => x[0] + ', ' + x[1]).join('; ') + ']'});
    if (d.p === 'formalizacion') bot('Con el trámite en curso podrás registrar ventas y armar tu historial; el crédito espera a que avance la formalización.');
    after();
  };
  later(step, 450);
}

function simCard(m, q, price, loan, kind, pre) {
  const mi = MIN[m], sub = kind === 'barequero' && !!mi.tope, P = {reg: mi.reg, fon: sub ? 0 : 3, cuo: sub ? 10 : 12}, s = split(q, price, loan, P);
  bot((pre ? pre + ' ' : '') + `Por ${qty(q, m)} de ${mi.t} a ${cop(price)} ${mi.el}, te llegan ${cop(s.net)}. Así se reparte:`);
  const card = mk('div', 'tk'), dl = mk('dl');
  const rows = [['Valor bruto', cop(s.gross)], ['Regalías (' + pct(mi.reg) + ')', '− ' + cop(s.reg)]];
  if (P.fon) rows.push(['Fondo de cierre', '− ' + cop(s.fon)]);
  if (loan) rows.push(['Cuota del crédito', '− ' + cop(s.cuo)]);
  rows.forEach(r => dl.append(mk('dt', '', r[0]), mk('dd', 'num', r[1])));
  dl.append(mk('dt', 'tot', 'Neto por Bre‑B'), mk('dd', 'num tot', cop(s.net)));
  card.appendChild(dl);
  const al = !sub ? (kind === 'barequero' ? 'Este mineral no tiene minería de subsistencia: lo simulé con título.' : '') : q > mi.tope[1] ? `Pasa el tope de ${qty(mi.tope[1], m)} al año: no se podría registrar.` : q > mi.tope[0] ? `Pasa el tope de ${qty(mi.tope[0], m)} al mes: quedaría en revisión.` : '';
  if (al) card.appendChild(mk('p', 'flag', al));
  log.appendChild(card);
  C.hist.push({role: 'assistant', content: `[Simulación: ${qty(q, m)} de ${mi.t} a ${cop(price)} ${mi.el}, ${sub ? 'subsistencia' : 'con título'}, ${loan ? 'con' : 'sin'} crédito; neto ${cop(s.net)}. ${al}]`});
  C.sim = {m, q, price, loan, kind};
  addChips(['Registrar esta venta', 'Otra simulación', FAQL.fondo]);
}

function regSim() {
  const s = C.sim;
  if (!s) return startSim();
  if (!YO) { bot('Para registrar ventas en tu app, primero te registro.'); return startReg(true); }
  setMinYo(s.m); setProfile('yo');
  const p = PROF.yo;
  if (p.min === s.m) {
    const b = document.querySelector('input[name=buyer][value="0"]'); if (b) b.checked = true;
    $('g').value = s.q; $('p').value = s.price; $('loan').checked = s.loan;
    renderAll();
  }
  bot(p.min === s.m ? 'Te llevé a Vender con esos datos. Revisa los controles y toca Registrar venta.' : 'Con tu perfil no se puede vender ese mineral; te llevé a Vender con el tuyo.', ['Otra simulación']);
  go('vender');
}

const CMD = {
  'saber mas de nosotros': aboutUs,
  'nosotros': aboutUs,
  'ver el video': aboutUs,
  'registrarme': () => startReg(true),
  'ver el registro': () => startReg(true),
  'ir a mi quilate': () => go('inicio'),
  'seguir en la app': () => go('inicio'),
  'que hacemos': () => go('que-hacemos'),
  'simular una venta': startSim,
  'otra simulacion': startSim,
  'registrar esta venta': regSim,
  'instalar la app': () => bot('No hace falta descargar nada: Quilate funciona aquí mismo, en el navegador, y por WhatsApp conmigo. Así siempre ves la versión más reciente.', [YO ? 'Ir a mi Quilate' : 'Registrarme', FAQL.propuestas]),
  'ver un expediente de ejemplo': () => { if (!YO) return startReg(); setProfile(C.kind === 'barequero' ? 'rosa' : 'luis'); bot('Te muestro un expediente de ejemplo en la pestaña Crédito.'); go('credito'); }
};
Object.keys(FAQL).forEach(k => { CMD[norm(FAQL[k])] = () => faq(k); });

let aiP = null, aiState = 'wait', aiUntil = 0;
function aiInit() {
  try {
    const c = window.claude;
    aiP = c && typeof c.use === 'function' ? Promise.resolve(c.use('sample')).catch(() => null) : Promise.resolve(null);
  } catch (e) { aiP = Promise.resolve(null); }
  aiP.then(s => { if (aiState === 'wait') aiState = s ? 'on' : 'off'; aiStatus(); });
}
function aiStatus() {
  $('aiSt').textContent = aiState === 'on' ? 'Asistente virtual, responde con IA' : aiState === 'wait' ? 'Conectando…' : 'Asistente virtual';
}
function msgs() {
  const out = [{role: 'user', content: SYS}, {role: 'assistant', content: 'Entendido. Respondo como Mary, con esas reglas y solo con esos datos.'}];
  C.hist.slice(-14).forEach(m => {
    const last = out[out.length - 1];
    if (last.role === m.role) last.content += '\n' + m.content; else out.push({role: m.role, content: m.content});
  });
  return out;
}
function offline(q, quiet) {
  const k = norm(q), c = cantidadEn(q);
  if (c && c.q > 0 && c.q <= MIN[c.m].max) {
    if (c.m === 'oro') return simCard('oro', c.q, BASE, false, C.kind, 'Supuse que no tienes un crédito activo.');
    C.flow = 'sim'; C.d = {m: c.m, q: c.q}; C.step = 'p';
    return bot(`Para simular ${qty(c.q, c.m)} de ${MIN[c.m].t}, ¿a cuánto te pagan ${MIN[c.m].el}? Escríbeme el valor en pesos.`);
  }
  for (const [key, re] of KEYS) if (re.test(k)) return faq(key);
  if (SOBRE.test(k)) return aboutUs();
  if (/registr|inscrib/.test(k)) return startReg();
  if (/vend|venta|gramo|quilate|tonelad/.test(k)) return startSim();
  if (!quiet) bot('Esa no la tengo en las preguntas frecuentes. Prueba con una de estas:', moreChips().concat([NOS]));
  else addChips(moreChips());
}
async function ask(q) {
  const gen = C.gen;
  setBusy(true);
  const s = aiState === 'denied' || Date.now() < aiUntil ? null : await aiP;
  if (gen !== C.gen) return;
  if (!s) { setBusy(false); return offline(q); }
  const b = mk('div', 'msg bot typing', 'Escribiendo…');
  log.appendChild(b); scrollLog();
  const call = async withTools => {
    const ctl = new AbortController(); C.ctl = ctl;
    const opts = {onText: ({text}) => { if (gen !== C.gen) return; b.classList.remove('typing'); b.textContent = text === 'Thinking...' ? 'Pensando…' : clean(text); scrollLog(); }, signal: ctl.signal, modelTier: 'default', cache: false};
    if (withTools) opts.tools = TOOLS;
    return s(msgs(), opts);
  };
  try {
    let r;
    try { r = await call(!C.noTools); }
    catch (e) {
      if (!e || ['not_granted', 'rate_limited'].includes(e.code) || gen !== C.gen || C.noTools) throw e;
      C.noTools = true; r = await call(false);
    }
    if (gen !== C.gen) return;
    const out = clean(r && r.text) + (r && r.truncated ? '…' : '');
    b.classList.remove('typing');
    b.textContent = out || 'No me llegó respuesta. Intenta de nuevo.';
    C.hist.push({role: 'assistant', content: out});
    setBusy(false);
    addChips(moreChips());
  } catch (e) {
    if (gen !== C.gen) return;
    b.classList.remove('typing');
    setBusy(false);
    const code = e && e.code;
    if (code === 'not_granted') { aiState = 'denied'; aiStatus(); b.remove(); return offline(q); }
    if (code === 'rate_limited') { aiUntil = Date.now() + 60000; b.textContent = 'Llegaron muchas preguntas seguidas. Espera un minuto; mientras tanto te respondo con las preguntas frecuentes.'; return offline(q, true); }
    b.textContent = e && e.text ? clean(e.text) + '… (respuesta incompleta)' : 'No pude responder ahora. Intenta de nuevo en un momento.';
    addChips(moreChips());
  }
}
function send(raw) {
  const t = String(raw || '').replace(/\s+/g, ' ').trim().slice(0, 400);
  if (!t || C.busy) return false;
  clearChips(); me(t);
  const k = norm(t);
  if (tiene(CMD, k)) { CMD[k](); return true; }
  if (C.flow && !/[?¿]/.test(t)) { FLOW[C.flow](t); return true; }
  ask(t);
  return true;
}
function resetChat() {
  C.gen++;
  if (C.ctl) { try { C.ctl.abort(); } catch (e) {} }
  C.timers.forEach(clearTimeout);
  Object.assign(C, {flow: null, step: null, d: {}, hist: [], kind: 'titular', sim: null, timers: [], ctl: null, regDicho: true});
  asked.clear(); log.textContent = ''; setBusy(false);
  welcome();
}

/* ---------- Navegación ---------- */
// La página abre en Nosotros. La app (inicio, vender, crédito, perfil y vistas de aliados) se abre después de
// registrarse con Mary; antes, esos enlaces llevan al registro. Instalada como app y con registro, abre en el inicio.
const SCR = ['inicio', 'vender', 'credito', 'mary', 'nosotros', 'que-hacemos', 'propuesta', 'problema', 'minerales', 'funciona', 'contratos', 'negocio', 'cierre', 'regenerar', 'otros-paises', 'ruta', 'buscamos', 'aliados', 'perfil'];
const APP = ['inicio', 'vender', 'credito', 'aliados', 'perfil'];
const TABS = {inicio: 'inicio', vender: 'vender', credito: 'credito', mary: 'mary', aliados: 'inicio', perfil: 'inicio'};
const ALIAS = {chat: 'mary', venta: 'vender', expediente: 'credito', tableros: 'aliados', proyecto: 'nosotros', video: 'nosotros', propuestas: 'que-hacemos', ofrecemos: 'que-hacemos', contrato: 'contratos', blockchain: 'contratos'};
const portada = () => YO && enApp() ? 'inicio' : 'nosotros';
function show(raw) {
  let v = (tiene(ALIAS, raw) ? ALIAS[raw] : raw) || portada(), prop = null;
  if (v.startsWith('p-')) { prop = PROPS.find(x => x.k === v.slice(2)) || null; if (!prop) v = 'que-hacemos'; }
  if (!prop && v !== 'registro' && (!SCR.includes(v) || v === 'propuesta')) v = SCR.includes(v) ? 'que-hacemos' : 'nosotros';
  if (!YO && APP.includes(v)) {
    v = 'registro';
    try { history.replaceState(null, '', '#registro'); } catch (e) {}
    toast('Regístrate con Mary para usar la app con tu nombre: toma un minuto.');
  }
  const scr = v === 'registro' ? 'mary' : prop ? 'propuesta' : v;
  closeSheet();
  SCR.forEach(n => { $('s-' + n).hidden = n !== scr; });
  const tab = TABS[scr] || 'nosotros';
  document.querySelectorAll('.tabbar a').forEach(a => { if (a.dataset.t === tab) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  document.body.dataset.scr = scr;
  document.body.classList.toggle('pre', !YO);
  if (scr === 'inicio') renderHome();
  if (scr === 'credito') { renderExp(); marcar('credito'); }
  if (scr === 'aliados') renderPanel();
  if (scr === 'funciona') renderEx();
  if (scr === 'contratos') abrirContratos();
  if (scr === 'negocio') renderCalc();
  if (scr === 'nosotros') { renderWel(); renderVP(); }
  if (scr === 'que-hacemos') renderQH();
  if (prop) renderProp(prop);
  if (scr === 'mary') { if (v === 'registro') beginReg(); scrollLog(); }
}
function go(v) {
  if (location.hash.slice(1) === v) { show(v); window.scrollTo(0, 0); return; }
  try { location.hash = v; } catch (e) { show(v); }
}
window.addEventListener('hashchange', () => { show(location.hash.slice(1)); window.scrollTo(0, 0); });

/* ---------- Arranque ---------- */
// La foto viene de GitHub: si no llega, queda el logo personal
{ const f = document.querySelector('.fnd .ph'), logo = () => { f.onerror = null; f.src = 'marca/jd-icono-redondo.svg'; f.parentNode.classList.add('sin'); }; f.onerror = logo; if (f.complete && !f.naturalWidth) logo(); }
['g', 'p', 'pReg', 'pFon', 'pCuo'].forEach(id => $(id).addEventListener('input', renderAll));
$('loan').addEventListener('change', renderAll);
$('buyers').addEventListener('change', renderAll);
['cT', 'cC'].forEach(id => $(id).addEventListener('input', renderCalc));
document.querySelectorAll('#panSeg button').forEach(b => b.addEventListener('click', () => { panel = b.dataset.p; renderPanel(); }));
document.querySelectorAll('#ctSeg button').forEach(b => b.addEventListener('click', () => { if (CT.dia) elegirContrato(+b.dataset.i); }));
document.querySelectorAll('#exSeg button').forEach(b => b.addEventListener('click', () => { exM = b.dataset.m; renderEx(); }));
$('hShare').addEventListener('click', copyExp);
$('copy').addEventListener('click', copyExp);
$('minYo').addEventListener('change', e => setMinYo(e.target.value));
document.querySelectorAll('#vpSeg button').forEach(b => b.addEventListener('click', () => { vpV = b.dataset.v; renderVP(); }));
$('eye').addEventListener('click', () => {
  const on = document.body.classList.toggle('oculto');
  $('eye').setAttribute('aria-pressed', String(on));
  $('eye').setAttribute('aria-label', on ? 'Mostrar montos' : 'Ocultar montos');
  $('eyeUse').setAttribute('href', on ? '#i-eyeoff' : '#i-eye');
});
armarPromos();
// En la portada, el botón fijo de registro aparece cuando ya no se ven los botones del encabezado verde
if ('IntersectionObserver' in window) new IntersectionObserver(es => es.forEach(x => document.body.classList.toggle('welv', x.isIntersecting))).observe($('welBtns'));

$('f').addEventListener('submit', e => {
  e.preventDefault();
  if ($('go').disabled) return;
  const p = pf(), g = num($('g'), 1e6), price = num($('p'), 1e9), loan = $('loan').checked, buyer = buyerIdx();
  const cks = checks(p, g, buyersOf(p)[buyer]);
  const n = p.yo ? p.sales.length + 1 : lot++;
  const sale = {code: 'LOTE-' + String(n).padStart(4, '0'), n, date: new Date(), buyer, g, price, loan, flag: cks.some(c => c[0] === 'warn'), s: split(g, price, loan, p.P)};
  p.sales.unshift(sale);
  if (p.yo) guardarVentasYo();
  renderAll();
  openSheet('Venta registrada', ticketHTML(sale, p, true) + '<div class="pills"><a class="pill pri" href="#inicio" data-close>Ver mi cuenta</a><button class="pill" type="button" data-close>Hacer otra venta</button></div>');
});

$('cf').addEventListener('submit', e => { e.preventDefault(); if (send($('ci').value)) $('ci').value = ''; });
$('reset').addEventListener('click', resetChat);

if (WHATSAPP) document.querySelectorAll('[data-wa]').forEach(a => { a.href = 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent('Hola, quiero conocer el proyecto'); a.hidden = false; });
setProfile(PROF.yo ? 'yo' : 'luis');
renderEx();
renderCalc();
welcome();
aiStatus();
aiInit();
show(location.hash.slice(1));
// La copia para abrir sin señal solo se guarda en la app instalada a mano. En el navegador no se guarda nada y se
// borra la que haya quedado de antes: así todos ven siempre la última versión.
if ('serviceWorker' in navigator) addEventListener('load', () => {
  if (enApp()) { navigator.serviceWorker.register('sw.js').catch(() => {}); return; }
  navigator.serviceWorker.getRegistrations().then(rs => rs.forEach(r => r.unregister())).catch(() => {});
  if (window.caches) caches.keys().then(ks => ks.filter(k => k.startsWith('quilate-')).forEach(k => caches.delete(k))).catch(() => {});
});
}
