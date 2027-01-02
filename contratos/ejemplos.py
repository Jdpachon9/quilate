"""Cuatro contratos de ejemplo, uno por cada minero de la aplicación, firmados y reunidos en el acta de un día.

Las personas, las empresas y los títulos no existen. Las claves se crean al momento, firman y se descartan: en el
repositorio solo quedan las públicas. El reparto sale de las mismas reglas que usa Mary (bot/reparto.py).

    python3 -m contratos.ejemplos 2027-01-02
"""
import hashlib
import json
import sys
from pathlib import Path

from bot.reparto import repartir

from . import sello

SELLOS = Path(__file__).resolve().parents[1] / "docs" / "sellos"
MODELO = Path(__file__).with_name("modelo.md")
PLAZO = "Por Bre-B, el mismo día en que el comprador recibe y acepta el lote"

EJEMPLOS = [
    {"minero": ("Luis Carvajal", "Titular minero, título HFM-0042"), "comprador": "Comercializadora Oro Andino",
     "origen": "Certificado de origen 0042-001",
     "clave": "oro", "mineral": "Oro", "cantidad": "32", "unidad": "g",
     "calidad": ("Ley", "875", "milésimas"), "tolerancia": "5 milésimas",
     "base": 28, "unidad_precio": "gramo fino", "precio": 400_000, "tipo": "titular", "credito": True},
    {"minero": ("Marta Rincón", "Titular minera, título GLK-0117"), "comprador": "Comercializadora Piedra Verde",
     "origen": "Certificado de origen 0117-001",
     "clave": "esmeraldas", "mineral": "Esmeraldas", "cantidad": "60", "unidad": "quilates",
     "calidad": ("Clasificación", "En bruto, fina", ""), "tolerancia": "Se acepta a la vista, con fotografías del lote",
     "base": 60, "unidad_precio": "quilate", "precio": 100_000, "tipo": "titular", "credito": False},
    {"minero": ("Jorge Ruiz", "Titular minero, título JCT-0386"), "comprador": "Coquizadora del Altiplano",
     "origen": "Certificado de origen 0386-001",
     "clave": "carbon", "mineral": "Carbón", "cantidad": "30", "unidad": "t",
     "calidad": ("Poder calorífico", "12000", "BTU por libra"), "tolerancia": "200 BTU por libra",
     "base": 30, "unidad_precio": "tonelada", "precio": 220_000, "tipo": "titular", "credito": True},
    {"minero": ("Rosa Elena Díaz", "Minera de subsistencia, inscrita en Génesis"),
     "comprador": "Planta de beneficio La Esperanza",
     "origen": "Declaración de producción 0311-001",
     "clave": "oro", "mineral": "Oro", "cantidad": "10", "unidad": "g",
     "calidad": ("Ley", "900", "milésimas"), "tolerancia": "5 milésimas",
     "base": 9, "unidad_precio": "gramo fino", "precio": 400_000, "tipo": "barequero", "credito": False},
]


def huella_del_modelo():
    return hashlib.sha256(MODELO.read_bytes()).hexdigest()


def contrato(e, n, dia, claves):
    r = repartir(e["base"], e["precio"], e["credito"], e["tipo"], e["clave"])
    nombre, unidad = e["calidad"][0], e["calidad"][2]
    return {
        "modelo": sello.MODELO, "modelo_huella": huella_del_modelo(),
        "codigo": f"QLT-{dia[:4]}-{n:04d}", "fecha": dia,
        "minero": {"nombre": e["minero"][0], "calidad": e["minero"][1], "clave": claves["minero"]},
        "comprador": {"nombre": e["comprador"], "calidad": "Comercializador con RUCOM vigente",
                      "clave": claves["comprador"]},
        "mineral": e["mineral"], "origen": e["origen"], "cantidad": e["cantidad"], "unidad": e["unidad"],
        "calidad": {"nombre": nombre, "valor": e["calidad"][1], "unidad": unidad}, "tolerancia": e["tolerancia"],
        "precio": e["precio"], "unidad_precio": e["unidad_precio"], "valor": round(r["bruto"]), "pago": PLAZO,
        "reparto": {"regalias": round(r["regalias"]), "fondo_de_cierre": round(r["fondo"]),
                    "cuota_del_credito": round(r["cuota"]), "minero": round(r["neto"])},
        "sal": sello.nueva_sal(),
    }


def armar(dia):
    fichas = []
    for n, e in enumerate(EJEMPLOS, 1):
        k = {"minero": sello.nueva_clave(), "comprador": sello.nueva_clave()}
        c = contrato(e, n, dia, {p: sello.publica(x) for p, x in k.items()})
        fichas.append({"contrato": c, "huella": sello.huella(c), "firmas": {p: sello.firmar(x, c) for p, x in k.items()}})
    huellas = [f["huella"] for f in fichas]
    for i, f in enumerate(fichas):
        f["camino"] = sello.camino(huellas, i)
    return {"dia": dia, "acta": f"{dia}.txt", "raiz": sello.raiz(huellas), "bitcoin": {"estado": "por enviar"},
            "contratos": fichas}, sello.acta(dia, huellas)


def main(dia):
    SELLOS.mkdir(parents=True, exist_ok=True)
    if (SELLOS / f"{dia}.txt").exists():
        sys.exit(f"Ya hay un acta del {dia}: un acta sellada no se rehace.")
    datos, acta = armar(dia)
    (SELLOS / f"{dia}.txt").write_text(acta, encoding="utf-8")
    (SELLOS / f"{dia}.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(acta)


if __name__ == "__main__":
    main(sys.argv[1])
