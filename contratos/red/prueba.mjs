/* Pruebas del registro en una máquina virtual de Ethereum local: no usan ninguna red ni criptomonedas.
   npm ci && npm test */
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import solc from 'solc';
import { createVM, runTx } from '@ethereumjs/vm';
import { Common, Hardfork, Mainnet } from '@ethereumjs/common';
import { createLegacyTx } from '@ethereumjs/tx';
import { createBlock } from '@ethereumjs/block';
import { createAccount, createAddressFromString, createAddressFromPrivateKey, hexToBytes, bytesToHex } from '@ethereumjs/util';
import { Interface, Wallet, id, ZeroHash } from 'ethers';

const fuente = readFileSync(new URL('RegistroQuilate.sol', import.meta.url), 'utf8');
const salida = JSON.parse(solc.compile(JSON.stringify({
  language: 'Solidity', sources: { 'RegistroQuilate.sol': { content: fuente } },
  settings: { evmVersion: 'shanghai', optimizer: { enabled: true, runs: 1000 }, outputSelection: { '*': { '*': ['abi', 'evm.bytecode.object'] } } }
})));
const avisos = (salida.errors || []).map(e => e.formattedMessage);
assert.deepEqual(avisos, [], 'El contrato compila sin errores ni advertencias');
const { abi, evm } = salida.contracts['RegistroQuilate.sol'].RegistroQuilate;
const abiR = new Interface(abi);
const E = { SinRegistro: 0, Pactado: 1, Entregado: 2, Pagado: 3, EnDisputa: 4 };
const common = new Common({ chain: Mainnet, hardfork: Hardfork.Shanghai });
const clave = hexToBytes('0x' + '11'.repeat(32)), remitente = createAddressFromPrivateKey(clave);

/* Un registro recién desplegado, una venta con sus dos partes y lo necesario para firmar y enviar */
async function montar() {
  const vm = await createVM({ common });
  await vm.stateManager.putAccount(remitente, createAccount({ balance: 10n ** 20n }));
  let nonce = 0n;
  const enviar = async (to, data, value = 0n) => {
    const tx = createLegacyTx({ nonce, gasPrice: 10n, gasLimit: 2_000_000n, to, data, value }, { common }).sign(clave);
    const block = createBlock({ header: { timestamp: 1798920000n, gasLimit: 30_000_000n, baseFeePerGas: 7n } }, { common });
    const r = await runTx(vm, { tx, block });
    nonce += 1n;
    return r;
  };
  const d = await enviar(undefined, hexToBytes('0x' + evm.bytecode.object)), direccion = d.createdAddress;
  const minero = Wallet.createRandom(), comprador = Wallet.createRandom(), contrato = id('contrato ' + Math.random());
  const dominio = { name: 'Quilate', version: '1', chainId: 1, verifyingContract: direccion.toString() };
  const tipos = { Paso: [{ name: 'contrato', type: 'bytes32' }, { name: 'numero', type: 'uint16' }, { name: 'estado', type: 'uint8' }, { name: 'soporte', type: 'bytes32' }] };
  const firmar = (quien, numero, estado, soporte = ZeroHash, dom = dominio) => quien.signTypedData(dom, tipos, { contrato, numero, estado, soporte });
  const llamar = async (f, ...args) => {
    const r = await enviar(direccion, hexToBytes(abiR.encodeFunctionData(f, args))), e = r.execResult;
    if (e.exceptionError) return { error: e.returnValue.length ? abiR.parseError(bytesToHex(e.returnValue))?.name : 'rechazado' };
    return { gas: Number(r.totalGasSpent), paso: abiR.parseLog({ topics: e.logs[0][1].map(bytesToHex), data: bytesToHex(e.logs[0][2]) }).args };
  };
  const pactar = async () => llamar('pactar', contrato, minero.address, comprador.address, await firmar(minero, 1, E.Pactado), await firmar(comprador, 1, E.Pactado));
  return { direccion, minero, comprador, contrato, dominio, firmar, llamar, pactar, enviar };
}

test('una venta completa: pactada, entregada y pagada', async t => {
  const v = await montar(), acta = id('acta de entrega'), pago = id('comprobante de Bre-B');
  const a = await v.pactar();
  const b = await v.llamar('entregar', v.contrato, acta, await v.firmar(v.minero, 2, E.Entregado, acta), await v.firmar(v.comprador, 2, E.Entregado, acta));
  const c = await v.llamar('pagar', v.contrato, pago, await v.firmar(v.minero, 3, E.Pagado, pago));
  assert.deepEqual([a, b, c].map(x => Number(x.paso.estado)), [E.Pactado, E.Entregado, E.Pagado]);
  assert.equal(c.paso.soporte, pago);
  t.diagnostic(`gas: pactar ${a.gas}, entregar ${b.gas}, pagar ${c.gas}; total ${a.gas + b.gas + c.gas}`);
});

test('sin las dos firmas no hay contrato ni entrega', async () => {
  const v = await montar(), otro = Wallet.createRandom(), acta = id('acta');
  const fm = await v.firmar(v.minero, 1, E.Pactado);
  assert.equal((await v.llamar('pactar', v.contrato, v.minero.address, v.comprador.address, fm, fm)).error, 'FirmaInvalida');
  assert.equal((await v.llamar('pactar', v.contrato, v.minero.address, v.comprador.address, fm, await v.firmar(otro, 1, E.Pactado))).error, 'FirmaInvalida');
  assert.equal((await v.llamar('pactar', v.contrato, v.minero.address, v.minero.address, fm, fm)).error, 'FirmaInvalida');
  await v.pactar();
  const fc = await v.firmar(v.comprador, 2, E.Entregado, acta);
  assert.equal((await v.llamar('entregar', v.contrato, acta, fc, fc)).error, 'FirmaInvalida');
});

test('no se pueden saltar ni repetir pasos', async () => {
  const v = await montar(), s = id('soporte');
  assert.equal((await v.llamar('pagar', v.contrato, s, await v.firmar(v.minero, 1, E.Pagado, s))).error, 'PasoInvalido');
  await v.pactar();
  assert.equal((await v.pactar()).error, 'PasoInvalido');
  assert.equal((await v.llamar('pagar', v.contrato, s, await v.firmar(v.minero, 2, E.Pagado, s))).error, 'PasoInvalido');
});

test('el comprador no puede declarar el pago: lo confirma el minero', async () => {
  const v = await montar(), s = id('acta');
  await v.pactar();
  await v.llamar('entregar', v.contrato, s, await v.firmar(v.minero, 2, E.Entregado, s), await v.firmar(v.comprador, 2, E.Entregado, s));
  assert.equal((await v.llamar('pagar', v.contrato, s, await v.firmar(v.comprador, 3, E.Pagado, s))).error, 'FirmaInvalida');
});

test('una disputa la abre cualquiera de los dos, la cierran ambos y ninguna firma se reutiliza', async () => {
  const v = await montar(), acta = id('acta'), reclamo = id('la ley no coincide'), acuerdo = id('laboratorio'), otro = Wallet.createRandom();
  await v.pactar();
  const fm = await v.firmar(v.minero, 2, E.Entregado, acta), fc = await v.firmar(v.comprador, 2, E.Entregado, acta);
  await v.llamar('entregar', v.contrato, acta, fm, fc);
  assert.equal((await v.llamar('disputar', v.contrato, reclamo, await v.firmar(otro, 3, E.EnDisputa, reclamo))).error, 'FirmaInvalida');
  const fr = await v.firmar(v.minero, 3, E.EnDisputa, reclamo);
  assert.equal(Number((await v.llamar('disputar', v.contrato, reclamo, fr)).paso.estado), E.EnDisputa);
  assert.equal((await v.llamar('pagar', v.contrato, acta, await v.firmar(v.minero, 4, E.Pagado, acta))).error, 'PasoInvalido');
  assert.equal((await v.llamar('resolver', v.contrato, acta, fm, fc)).error, 'FirmaInvalida', 'las firmas de la entrega no cierran la disputa');
  const r = await v.llamar('resolver', v.contrato, acuerdo, await v.firmar(v.minero, 4, E.Entregado, acuerdo), await v.firmar(v.comprador, 4, E.Entregado, acuerdo));
  assert.equal(Number(r.paso.estado), E.Entregado);
  assert.equal((await v.llamar('disputar', v.contrato, reclamo, fr)).error, 'FirmaInvalida', 'el primer reclamo no se puede volver a usar');
});

test('una firma hecha para otra red no sirve', async () => {
  const v = await montar(), d = { ...v.dominio, chainId: 137 };
  assert.equal((await v.llamar('pactar', v.contrato, v.minero.address, v.comprador.address, await v.firmar(v.minero, 1, E.Pactado, ZeroHash, d), await v.firmar(v.comprador, 1, E.Pactado, ZeroHash, d))).error, 'FirmaInvalida');
});

test('el registro no recibe dinero', async () => {
  const v = await montar();
  assert.ok((await v.enviar(v.direccion, new Uint8Array(), 1n)).execResult.exceptionError);
});
