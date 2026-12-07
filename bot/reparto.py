"""Cómo se reparte una venta de cualquier mineral: las mismas reglas del simulador de la página, con las cifras
puestas por código.

El modelo de IA nunca calcula: si alguien pregunta cuánto le llega, responde esta función.
"""
import re
import unicodedata

from .minerales import MINERALES, porcentaje

PRECIO_GRAMO = 400_000  # oro, pesos por gramo: unos 115 dólares con el dólar a 3.496, a finales de noviembre de 2026
FONDO = 3                  # % de cada venta para el fondo de cierre (propuesta de la APMC); solo con título
CUOTA = {"titular": 12, "barequero": 10}  # % de cada venta para la cuota del crédito, de referencia
SUBCUENTA = 0.75           # del fondo de cierre: 75 % a la subcuenta del título y 25 % a la bolsa solidaria
MAX_GRAMOS = MINERALES["oro"]["maximo"]
# Se mantienen para quien los importe: los topes del oro
TOPE_MES_BAREQUERO, TOPE_ANIO_BAREQUERO = MINERALES["oro"]["tope"]


def pesos(n):
    return "$ " + f"{round(n):,}".replace(",", ".")


def _numero(n):
    n = round(n, 1)
    if n == int(n):
        return f"{int(n):,}".replace(",", ".")
    return f"{n:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".")


def gramos(n):
    return _numero(n) + " g"


def cantidad(n, mineral="oro"):
    """«28 g», «50 quilates», «30 t», «120 m³»."""
    return f"{_numero(n)} {MINERALES[mineral]['unidad']}"


def leer_numero(texto):
    """El número que escribió la persona: «28», «28,5 g», «1.200 gramos», «$ 250.000». Cero si no hay número."""
    t = str(texto or "")
    t = re.sub(r"(?<!\d)(\d{1,3})(\.\d{3})+(?!\d)", lambda m: m.group(0).replace(".", ""), t)
    m = re.search(r"\d+(?:[.,]\d+)?", t)
    return float(m.group(0).replace(",", ".")) if m else 0.0


leer_gramos = leer_numero  # nombre anterior


def leer_pesos(texto):
    """Un valor en pesos: «250000», «250.000», «250,000», «$ 250 mil», «1,5 millones». Cero si no hay número."""
    t = _sin_tildes(texto)
    t = re.sub(r"(?<![\d.,])\d{1,3}(,\d{3})+(?![\d,])", lambda m: m.group(0).replace(",", ""), t)
    n = leer_numero(t)
    if re.search(r"\d\s*(millon|millones|mm\b|m\b)", t):
        n *= 1_000_000
    elif re.search(r"\d\s*(mil\b|k\b)", t):
        n *= 1_000
    return n


def _sin_tildes(texto):
    t = unicodedata.normalize("NFD", str(texto or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def gramos_en_pregunta(texto):
    """Gramos mencionados en una pregunta libre («si vendo 50 gramos…»); cero si no menciona gramos."""
    t = str(texto or "").lower()
    m = re.search(r"(\d[\d.,]*)\s*(g|gr|grs|gramos?)\b", t)
    return leer_numero(m.group(1)) if m else 0.0


# Para reconocer el mineral cuando la cantidad viene en toneladas
_EN_TONELADAS = [("carbon", r"carbon"), ("arcillas", r"arcilla"), ("niquel", r"niquel"),
                 ("no_metalicos", r"fosfat|baritina|talco|no metalic"),  # antes que «metalic»
                 ("metalicos", r"cobre|hierro|zinc|coltan|tierras raras|metalic")]


def cantidad_en_pregunta(texto):
    """El mineral y la cantidad de una pregunta libre: «si vendo 50 gramos…» → ("oro", 50); «30 quilates de
    esmeralda» → ("esmeraldas", 30); «40 toneladas de carbón» → ("carbon", 40). (None, 0) si no queda claro."""
    t = _sin_tildes(texto)
    numero = r"(\d[\d.,]*)\s*"
    m = re.search(numero + r"(g|gr|grs|gramos?)\b", t)
    if m:
        mineral = "platino" if "platino" in t else "plata" if re.search(r"\bplata\b", t) else "oro"
        return mineral, leer_numero(m.group(1))
    m = re.search(numero + r"(quilates?|kilates?|ct|cts)\b", t)
    if m and not re.search(r"\boro\b", t):  # «oro de 18 quilates» es la pureza, no una cantidad
        gemas = re.search(r"gema|morralla|semiprecios", t) and not re.search(r"esmerald", t)
        return ("gemas" if gemas else "esmeraldas"), leer_numero(m.group(1))
    m = re.search(numero + r"(toneladas?|ton|t)\b", t)
    if m:
        for mineral, patron in _EN_TONELADAS:
            if re.search(patron, t):
                return mineral, leer_numero(m.group(1))
        return None, 0.0
    m = re.search(numero + r"(m3|m³|metros? cubicos?)", t)
    if m:
        return "arenas", leer_numero(m.group(1))
    return None, 0.0


def tasas(tipo="titular", mineral="oro"):
    sub = tipo == "barequero" and bool(MINERALES[mineral]["tope"])
    return {"regalias": MINERALES[mineral]["regalias"], "fondo": 0 if sub else FONDO,
            "cuota": CUOTA["barequero" if sub else "titular"]}


def repartir(cant, precio=PRECIO_GRAMO, credito=False, tipo="titular", mineral="oro"):
    t = tasas(tipo, mineral)
    bruto = cant * precio
    regalias = bruto * t["regalias"] / 100
    fondo = bruto * t["fondo"] / 100
    cuota = bruto * t["cuota"] / 100 if credito else 0
    return {"bruto": bruto, "regalias": regalias, "fondo": fondo, "cuota": cuota,
            "neto": bruto - regalias - fondo - cuota, "tasas": t}


def alertas(cant, tipo, mineral="oro"):
    tope = MINERALES[mineral]["tope"]
    if tipo != "barequero" or not tope:
        return []
    mes, anio = tope
    unidad = MINERALES[mineral]["unidad"]
    if cant > anio:
        return [f"Pasa el tope de {_numero(anio)} {unidad} al año de la minería de subsistencia: esa venta no se "
                f"podría registrar."]
    if cant > mes:
        return [f"Pasa el tope de {_numero(mes)} {unidad} al mes de la minería de subsistencia: la venta quedaría "
                f"en revisión."]
    return []


def texto_simulacion(cant, precio=PRECIO_GRAMO, credito=False, tipo="titular", nota="", mineral="oro"):
    m = MINERALES[mineral]
    r = repartir(cant, precio, credito, tipo, mineral)
    t = r["tasas"]
    lineas = [f"Por *{cantidad(cant, mineral)}* de {m['texto']} a {pesos(precio)} {m['el']}:", "",
              f"Valor bruto: {pesos(r['bruto'])}",
              f"Regalías ({porcentaje(t['regalias'])} %): − {pesos(r['regalias'])}"]
    if r["fondo"]:
        lineas.append(f"Fondo de cierre ({t['fondo']} %): − {pesos(r['fondo'])}")
    if r["cuota"]:
        lineas.append(f"Cuota del crédito ({t['cuota']} %): − {pesos(r['cuota'])}")
    lineas += ["", f"*Te llegan {pesos(r['neto'])}* por Bre‑B, al instante."]
    if r["fondo"]:
        lineas.append(f"Del fondo de cierre, {pesos(r['fondo'] * SUBCUENTA)} quedan en tu subcuenta para cerrar tu mina.")
    for a in alertas(cant, tipo, mineral):
        lineas += ["", "⚠️ " + a]
    precio_ref = ("el precio del oro es una referencia de finales de noviembre de 2026, "
                  if mineral == "oro" else "el precio es el que escribiste, ")
    lineas += ["", nota + (" " if nota else "") + "Es una simulación: " + precio_ref +
               "las regalías salen de la ley y los demás porcentajes son de referencia."]
    return "\n".join(lineas)
