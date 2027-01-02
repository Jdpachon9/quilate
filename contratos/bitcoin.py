"""Lleva cada acta a la blockchain de Bitcoin con OpenTimestamps y completa la prueba cuando su bloque ya existe.

OpenTimestamps es un servicio abierto y gratuito: reúne las huellas que recibe de muchas personas y las registra en una
sola transacción. Solo viaja la huella del acta. La confirmación tarda unas horas y la prueba queda en un archivo .ots
que cualquiera comprueba en opentimestamps.org o en su propio nodo, aunque Quilate ya no exista. No hacen falta
criptomonedas ni una billetera.

    python3 -m contratos.bitcoin --falta    dice si hay actas sin sellar o sin confirmar (no instala ni envía nada)
    python3 -m contratos.bitcoin            sella las nuevas, completa las pendientes y anota el bloque de cada una

Lo ejecuta .github/workflows/sellos.yml varias veces al día. Si no hay nada pendiente, termina en segundos.
"""
import hashlib
import json
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from . import sello

SELLOS = Path(__file__).resolve().parents[1] / "docs" / "sellos"
EXPLORADORES = ("https://blockstream.info/api", "https://mempool.space/api")


def actas(carpeta=SELLOS):
    """(acta, prueba, ficha del día) de cada día, en orden."""
    return [(t, t.with_name(t.name + ".ots"), t.with_suffix(".json")) for t in sorted(carpeta.glob("????-??-??.txt"))]


def estado(ficha):
    return json.loads(ficha.read_text(encoding="utf-8"))["bitcoin"]["estado"]


def falta(carpeta=SELLOS):
    return [t.stem for t, prueba, ficha in actas(carpeta) if not prueba.exists() or estado(ficha) != "confirmado"]


def _anotar(ficha, datos):
    d = json.loads(ficha.read_text(encoding="utf-8"))
    d["bitcoin"] = datos
    ficha.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _ots(*orden):
    r = subprocess.run(["ots", *orden], capture_output=True, text=True, timeout=180)
    print((r.stdout + r.stderr).strip())
    return r.returncode == 0


def leer_prueba(prueba):
    """La huella que sella el archivo .ots y los bloques de Bitcoin que la contienen: [(altura, raíz del bloque)]."""
    from opentimestamps.core.notary import BitcoinBlockHeaderAttestation
    from opentimestamps.core.serialize import BytesDeserializationContext
    from opentimestamps.core.timestamp import DetachedTimestampFile
    d = DetachedTimestampFile.deserialize(BytesDeserializationContext(prueba.read_bytes()))
    bloques = [(a.height, m[::-1].hex()) for m, a in d.timestamp.all_attestations()
               if isinstance(a, BitcoinBlockHeaderAttestation)]
    return d.file_digest.hex(), sorted(bloques)


def _pedir(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "quilate-sellos"}), timeout=20) as r:
        return r.read().decode("utf-8")


def bloque(altura, pedir=_pedir):
    """El identificador, la raíz y la hora del bloque según dos exploradores independientes. Si se contradicen, no se acepta
    ninguno."""
    vistos = set()
    for base in EXPLORADORES:
        try:
            cual = pedir(f"{base}/block-height/{altura}").strip()
            b = json.loads(pedir(f"{base}/block/{cual}"))
            vistos.add((cual, b["merkle_root"], int(b["timestamp"])))
        except (OSError, ValueError, KeyError) as e:
            print(f"{base} no respondió: {e}")
    if len(vistos) > 1:
        raise RuntimeError(f"Los exploradores no coinciden en el bloque {altura}: {vistos}")
    return vistos.pop() if vistos else None


def confirmar(acta, prueba, pedir=_pedir):
    """El primer bloque que contiene el acta, o None si todavía no hay. Comprueba la cadena completa: el acta, la prueba
    y el bloque publicado."""
    sellada, bloques = leer_prueba(prueba)
    if sellada != hashlib.sha256(acta.read_bytes()).hexdigest():
        raise RuntimeError(f"{prueba.name} no corresponde a {acta.name}: el acta cambió después de sellarla")
    for altura, raiz in bloques:
        publicado = bloque(altura, pedir)
        if publicado is None:
            return None
        cual, raiz_publicada, segundos = publicado
        if raiz_publicada != raiz:
            raise RuntimeError(f"El bloque {altura} no contiene el acta {acta.name}")
        hora = datetime.fromtimestamp(segundos, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return {"estado": "confirmado", "bloque": altura, "id": cual, "hora": hora}
    return None


def main():
    for acta, prueba, ficha in actas():
        d = json.loads(ficha.read_text(encoding="utf-8"))
        if sello.raiz_del_acta(acta.read_text(encoding="utf-8")) != d["raiz"]:
            sys.exit(f"{acta.name} y {ficha.name} no tienen la misma raíz")
        if not prueba.exists():
            if not _ots("stamp", "--timeout", "30", str(acta)):
                sys.exit(f"No se pudo sellar {acta.name}; se intenta de nuevo en la próxima ejecución")
            _anotar(ficha, {"estado": "enviado", "hora": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
            print(f"{acta.name}: enviada a Bitcoin")
        elif d["bitcoin"]["estado"] != "confirmado":
            _ots("upgrade", "--timeout", "30", str(prueba))  # termina en error mientras el bloque no exista
            Path(str(prueba) + ".bak").unlink(missing_ok=True)
            datos = confirmar(acta, prueba)
            if datos:
                _anotar(ficha, datos)
            print(f"{acta.name}: " + (f"confirmada en el bloque {datos['bloque']}" if datos else "a la espera de su bloque"))


if __name__ == "__main__":
    if "--falta" in sys.argv:
        print("pendientes=" + ("si" if falta() else "no"))
    else:
        main()
