"""El sello de un contrato de compraventa de mineral.

1. El contrato se escribe siempre de la misma forma, para que el mismo contenido dé la misma huella.
2. La huella es el SHA-256 de ese texto: 64 caracteres que cambian por completo si cambia una sola cifra.
3. El minero y el comprador firman ese mismo texto, cada uno con su clave.
4. Las huellas del día se reúnen en un árbol de Merkle, que las resume en una sola: la raíz. Queda en el acta del día,
   y el acta es lo único que se lleva a la blockchain (bitcoin.py). Cada parte recibe el camino que une su contrato con
   la raíz y lo comprueba sin ver los contratos de los demás.

A la blockchain no llegan nombres, cantidades ni precios. Cada contrato lleva además una «sal», un número al azar: sin
ella, alguien podría adivinar un contrato probando combinaciones de peso y precio hasta dar con su huella. Si las partes
borran el contrato, la huella que queda no permite reconstruir nada.

La página hace las mismas cuentas en el navegador (docs/contratos.js) y las pruebas comparan los dos resultados.

    python3 -m contratos.sello docs/sellos/2027-01-02.json    comprueba los contratos de un día
"""
import hashlib
import json
import re
import secrets
import sys
from pathlib import Path

MODELO = "Compraventa de mineral, versión 1"


def nueva_sal():
    return secrets.token_hex(16)


def _revisar(x, donde="contrato"):
    """Solo textos, enteros, listas y fichas: un decimal se escribe distinto en Python y en el navegador."""
    if isinstance(x, dict):
        for k, v in x.items():
            if not isinstance(k, str) or not re.fullmatch(r"[a-z_]+", k):
                raise ValueError(f"{donde}: la clave {k!r} debe ir en minúsculas y sin tildes")
            _revisar(v, f"{donde}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            _revisar(v, f"{donde}[{i}]")
    elif isinstance(x, bool) or not isinstance(x, (str, int)):
        raise TypeError(f"{donde}: {x!r} debe ser un texto o un número entero")


def texto(contrato):
    """El contrato como se firma y se sella: las claves en orden alfabético y sin espacios entre ellas."""
    _revisar(contrato)
    return json.dumps(contrato, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def huella(contrato):
    return hashlib.sha256(texto(contrato)).hexdigest()


# ---------------------------------------------------------------- firmas
def nueva_clave():
    """Una clave por contrato y por persona: así nadie puede seguir las ventas de un minero por su firma."""
    from cryptography.hazmat.primitives.asymmetric import ec
    return ec.generate_private_key(ec.SECP256R1())


def publica(clave):
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    return clave.public_key().public_bytes(Encoding.X962, PublicFormat.UncompressedPoint).hex()


def firmar(clave, contrato):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec, utils
    r, s = utils.decode_dss_signature(clave.sign(texto(contrato), ec.ECDSA(hashes.SHA256())))
    return (r.to_bytes(32, "big") + s.to_bytes(32, "big")).hex()


def firma_valida(clave_publica, firma, contrato):
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec, utils
    try:
        b = bytes.fromhex(firma)
        if len(b) != 64:
            return False
        der = utils.encode_dss_signature(int.from_bytes(b[:32], "big"), int.from_bytes(b[32:], "big"))
        k = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), bytes.fromhex(clave_publica))
        k.verify(der, texto(contrato), ec.ECDSA(hashes.SHA256()))
        return True
    except (InvalidSignature, ValueError):
        return False


# ---------------------------------------------------------------- el acta del día
# Las hojas y los nudos llevan una marca distinta (00 y 01), como en el estándar RFC 6962: así nadie puede presentar
# un nudo intermedio del árbol como si fuera la huella de un contrato.
def _hoja(h):
    return hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest()


def _nudo(a, b):
    return hashlib.sha256(b"\x01" + a + b).digest()


def _subir(fila):
    """La fila de arriba. Si queda uno sin pareja, sube igual."""
    return [_nudo(fila[i], fila[i + 1]) if i + 1 < len(fila) else fila[i] for i in range(0, len(fila), 2)]


def raiz(huellas):
    if not huellas:
        raise ValueError("No hay contratos para sellar")
    fila = [_hoja(h) for h in huellas]
    while len(fila) > 1:
        fila = _subir(fila)
    return fila[0].hex()


def camino(huellas, i):
    """Lo que necesita la parte i para llegar a la raíz: «i:» si el vecino va a la izquierda y «d:» si va a la derecha."""
    fila, pasos = [_hoja(h) for h in huellas], []
    while len(fila) > 1:
        vecino = i ^ 1
        if vecino < len(fila):
            pasos.append(("i:" if vecino < i else "d:") + fila[vecino].hex())
        fila, i = _subir(fila), i // 2
    return pasos


def llega_a_la_raiz(h, pasos, r):
    nudo = _hoja(h)
    for p in pasos:
        lado, vecino = p[:2], bytes.fromhex(p[2:])
        nudo = _nudo(vecino, nudo) if lado == "i:" else _nudo(nudo, vecino)
    return nudo.hex() == r


def acta(dia, huellas):
    """El texto que se lleva a la blockchain: el día, cuántos contratos son y la raíz que los resume."""
    return (f"Quilate. Acta de sellos del {dia}\n"
            f"Contratos sellados: {len(huellas)}\n"
            f"Raíz: {raiz(huellas)}\n"
            "Cómo comprobarla: https://github.com/Jdpachon9/quilate/tree/main/contratos\n")


def raiz_del_acta(t):
    m = re.search(r"^Raíz: ([0-9a-f]{64})$", t, flags=re.M)
    return m.group(1) if m else ""


def revisar(ficha, r):
    """Las tres comprobaciones de un contrato sellado. ficha: {contrato, firmas, huella, camino}."""
    c, f = ficha["contrato"], ficha["firmas"]
    return {"huella": huella(c) == ficha["huella"],
            "firmas": all(firma_valida(c[p]["clave"], f[p], c) for p in ("minero", "comprador")),
            "acta": llega_a_la_raiz(huella(c), ficha["camino"], r)}


def main(ruta):
    dia = json.loads(Path(ruta).read_text(encoding="utf-8"))
    r = raiz_del_acta(Path(ruta).with_suffix(".txt").read_text(encoding="utf-8"))
    bien = True
    for f in dia["contratos"]:
        x = revisar(f, r)
        bien &= all(x.values())
        print(f["contrato"]["codigo"], *(f"{k}: {'bien' if v else 'NO COINCIDE'}" for k, v in x.items()), sep="  ")
    return 0 if bien else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
