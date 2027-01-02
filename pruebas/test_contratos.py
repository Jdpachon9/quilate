"""Pruebas del sello de los contratos: la huella, las firmas, el acta del día, su paso a Bitcoin y que el navegador y el
servidor lleguen al mismo resultado. No usan la red."""
import hashlib
import json
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from contratos import bitcoin, ejemplos, sello  # noqa: E402

try:
    import opentimestamps  # noqa: F401
    HAY_OTS = True
except ImportError:
    HAY_OTS = False

DIA = json.loads((RAIZ / "docs/sellos/2027-01-02.json").read_text(encoding="utf-8"))
ACTA = (RAIZ / "docs/sellos/2027-01-02.txt").read_text(encoding="utf-8")


def copia(x):
    return json.loads(json.dumps(x))


class Huella(unittest.TestCase):
    def test_cambiar_cualquier_dato_cambia_la_huella(self):
        c = DIA["contratos"][0]["contrato"]
        original = sello.huella(c)

        def variar(x):
            """Cada versión del contrato con un solo dato distinto."""
            for k, v in x.items():
                if isinstance(v, dict):
                    for otro in variar(v):
                        yield {**x, k: otro}
                else:
                    yield {**x, k: v + 1 if isinstance(v, int) else v + " "}
        variantes = [sello.huella(v) for v in variar(c)]
        self.assertGreater(len(variantes), 20)
        self.assertNotIn(original, variantes)
        self.assertEqual(len(set(variantes)), len(variantes))

    def test_el_orden_de_los_datos_no_importa(self):
        self.assertEqual(sello.huella({"a": "1", "b": {"c": 2, "d": "x"}}), sello.huella({"b": {"d": "x", "c": 2}, "a": "1"}))

    def test_solo_textos_y_enteros(self):
        for malo in (1.5, True, None, {"con tilde é": "x"}):
            with self.assertRaises((TypeError, ValueError)):
                sello.huella({"dato": malo} if not isinstance(malo, dict) else malo)

    def test_dos_contratos_iguales_tienen_huellas_distintas(self):
        a, b = {"peso": "32", "sal": sello.nueva_sal()}, {"peso": "32", "sal": sello.nueva_sal()}
        self.assertNotEqual(sello.huella(a), sello.huella(b))


class Firmas(unittest.TestCase):
    def test_la_firma_es_de_quien_firma_y_de_ese_texto(self):
        ana, luis, c = sello.nueva_clave(), sello.nueva_clave(), {"peso": "32"}
        f = sello.firmar(ana, c)
        self.assertTrue(sello.firma_valida(sello.publica(ana), f, c))
        self.assertFalse(sello.firma_valida(sello.publica(luis), f, c))
        self.assertFalse(sello.firma_valida(sello.publica(ana), f, {"peso": "30"}))
        for mala in ("", "00", "zz" * 64, "00" * 64):
            self.assertFalse(sello.firma_valida(sello.publica(ana), mala, c))


class Acta(unittest.TestCase):
    def test_cada_contrato_llega_a_la_raiz_y_ninguno_ajeno(self):
        huellas = [sello.huella({"n": n}) for n in range(9)]
        for total in range(1, 10):
            hs, r = huellas[:total], sello.raiz(huellas[:total])
            for i, h in enumerate(hs):
                self.assertTrue(sello.llega_a_la_raiz(h, sello.camino(hs, i), r))
                self.assertFalse(sello.llega_a_la_raiz(sello.huella({"n": 99}), sello.camino(hs, i), r))

    def test_un_nudo_del_arbol_no_pasa_por_contrato(self):
        hs = [sello.huella({"n": n}) for n in range(4)]
        nudo = sello._nudo(sello._hoja(hs[0]), sello._hoja(hs[1])).hex()
        vecino = "d:" + sello._nudo(sello._hoja(hs[2]), sello._hoja(hs[3])).hex()
        self.assertFalse(sello.llega_a_la_raiz(nudo, [vecino], sello.raiz(hs)))

    def test_el_acta_no_lleva_datos_de_nadie(self):
        for f in DIA["contratos"]:
            c = f["contrato"]
            for dato in (c["minero"]["nombre"], c["comprador"]["nombre"], c["codigo"], str(c["valor"]), str(c["precio"]), f["huella"]):
                self.assertNotIn(dato, ACTA)


class Ejemplo(unittest.TestCase):
    """El contrato que se puede comprobar en la página."""

    def test_los_cuatro_contratos_coinciden_con_el_acta(self):
        r = sello.raiz_del_acta(ACTA)
        self.assertEqual(r, DIA["raiz"])
        self.assertEqual(ACTA, sello.acta(DIA["dia"], [f["huella"] for f in DIA["contratos"]]))
        for f in DIA["contratos"]:
            self.assertEqual(sello.revisar(f, r), {"huella": True, "firmas": True, "acta": True})

    def test_bajar_el_peso_rompe_todo(self):
        f = copia(DIA["contratos"][0])
        f["contrato"]["cantidad"] = "30"
        self.assertEqual(sello.revisar(f, DIA["raiz"]), {"huella": False, "firmas": False, "acta": False})

    def test_el_reparto_suma_el_valor(self):
        for f in DIA["contratos"]:
            self.assertEqual(sum(f["contrato"]["reparto"].values()), f["contrato"]["valor"])

    def test_el_modelo_sellado_es_el_publicado(self):
        # Si falla, alguien editó las cláusulas de la versión 1: un cambio se publica como versión 2
        for f in DIA["contratos"]:
            self.assertEqual(f["contrato"]["modelo_huella"], ejemplos.huella_del_modelo())


@unittest.skipUnless(shutil.which("node"), "necesita Node")
class Navegador(unittest.TestCase):
    """docs/contratos.js debe dar lo mismo que contratos/sello.py."""

    def correr(self, codigo, datos):
        r = subprocess.run(["node", "-e", f"const S=require({json.dumps(str(RAIZ / 'docs/contratos.js'))});"
                            "const d=JSON.parse(require('fs').readFileSync(0,'utf8'));(async()=>{" + codigo + "})()"],
                           input=json.dumps(datos), capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_la_misma_huella(self):
        azar = random.Random(7)
        letras = "aZ ñÑáéü€😀\"\\/\n\t\u2028‑«»0"
        casos = [{"texto": "".join(azar.choice(letras) for _ in range(azar.randint(0, 200))), "n": azar.randint(-10**12, 10**12),
                  "lista": ["x", azar.randint(0, 9)], "ficha": {"b": "", "a": "ñ"}} for _ in range(200)]
        casos += [f["contrato"] for f in DIA["contratos"]]
        self.assertEqual(self.correr("console.log(JSON.stringify(d.map(S.huella)))", casos), [sello.huella(c) for c in casos])

    def test_las_mismas_comprobaciones(self):
        alterado = copia(DIA["contratos"][0])
        alterado["contrato"]["precio"] -= 1
        r = self.correr("""const o=[];for(const f of d.fichas){const c=f.contrato,h=S.huella(c);o.push([h===f.huella,
            (await Promise.all(['minero','comprador'].map(p=>S.firmaValida(c[p].clave,f.firmas[p],c)))).every(Boolean),
            S.llegaALaRaiz(h,f.camino,d.raiz)])}console.log(JSON.stringify(o))""", {"fichas": DIA["contratos"] + [alterado], "raiz": DIA["raiz"]})
        self.assertEqual(r, [[True] * 3] * 4 + [[False] * 3])


@unittest.skipUnless(HAY_OTS, "necesita contratos/requirements.txt")
class Bitcoin(unittest.TestCase):
    def setUp(self):
        from opentimestamps.core.op import OpAppend, OpSHA256
        from opentimestamps.core.timestamp import DetachedTimestampFile
        self.carpeta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.carpeta)
        datos, acta = ejemplos.armar("2030-05-06")
        self.acta, self.ficha = self.carpeta / "2030-05-06.txt", self.carpeta / "2030-05-06.json"
        self.acta.write_text(acta, encoding="utf-8")
        self.ficha.write_text(json.dumps(datos), encoding="utf-8")
        self.prueba = self.carpeta / "2030-05-06.txt.ots"
        with open(self.acta, "rb") as f:
            self.sello = DetachedTimestampFile.from_fd(OpSHA256(), f)
        self.nudo = self.sello.timestamp.ops.add(OpAppend(b"azar")).ops.add(OpSHA256())

    def guardar(self, *constancias):
        from opentimestamps.core.serialize import BytesSerializationContext
        self.nudo.attestations.update(constancias)
        c = BytesSerializationContext()
        self.sello.serialize(c)
        self.prueba.write_bytes(c.getbytes())

    def explorador(self, raiz=None, hora=1_893_456_000):
        raiz = raiz or self.nudo.msg[::-1].hex()
        return lambda url: "ab" * 32 if "block-height" in url else json.dumps({"merkle_root": raiz, "timestamp": hora})

    def test_pendiente_y_confirmada(self):
        from opentimestamps.core.notary import BitcoinBlockHeaderAttestation, PendingAttestation
        self.assertEqual(bitcoin.falta(self.carpeta), ["2030-05-06"])
        self.guardar(PendingAttestation("https://a.pool.opentimestamps.org"))
        self.assertIsNone(bitcoin.confirmar(self.acta, self.prueba, self.explorador()))
        self.guardar(BitcoinBlockHeaderAttestation(1_000_000))
        r = bitcoin.confirmar(self.acta, self.prueba, self.explorador())
        self.assertEqual(r, {"estado": "confirmado", "bloque": 1_000_000, "id": "ab" * 32, "hora": "2030-01-01T00:00:00Z"})
        bitcoin._anotar(self.ficha, r)
        self.assertEqual(bitcoin.falta(self.carpeta), [])

    def test_no_se_confirma_lo_que_no_coincide(self):
        from opentimestamps.core.notary import BitcoinBlockHeaderAttestation
        self.guardar(BitcoinBlockHeaderAttestation(1_000_000))
        with self.assertRaises(RuntimeError):  # el bloque publicado tiene otra raíz
            bitcoin.confirmar(self.acta, self.prueba, self.explorador(raiz="00" * 32))

        def enfrentados(url):  # los dos exploradores se contradicen
            return self.explorador(hora=1 if "mempool" in url else 2)(url)
        with self.assertRaises(RuntimeError):
            bitcoin.confirmar(self.acta, self.prueba, enfrentados)

        def caidos(url):
            raise OSError("sin conexión")
        self.assertIsNone(bitcoin.confirmar(self.acta, self.prueba, caidos))
        self.acta.write_text(self.acta.read_text(encoding="utf-8").replace("sellados: 4", "sellados: 5"), encoding="utf-8")
        with self.assertRaises(RuntimeError):  # el acta cambió después de sellarla
            bitcoin.confirmar(self.acta, self.prueba, self.explorador())

    def test_la_prueba_publicada_corresponde_al_acta(self):
        for acta, prueba, _ in bitcoin.actas():
            if prueba.exists():
                self.assertEqual(bitcoin.leer_prueba(prueba)[0], hashlib.sha256(acta.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
