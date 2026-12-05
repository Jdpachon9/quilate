"""Cómo se reparte una venta de oro: las mismas reglas del simulador de la página, con las cifras puestas por código.

El modelo de IA nunca calcula: si alguien pregunta cuánto le llega, responde esta función.
"""
import re

PRECIO_GRAMO = 400_000  # pesos por gramo: unos 115 dólares con el dólar a 3.496, a finales de noviembre de 2026
TASAS = {
    "titular": {"regalias": 4, "fondo": 3, "cuota": 12},    # porcentajes de referencia
    "barequero": {"regalias": 4, "fondo": 0, "cuota": 10},  # el barequeo no tiene título ni fondo de cierre
}
TOPE_MES_BAREQUERO = 35    # Resolución 40103 de 2017
TOPE_ANIO_BAREQUERO = 420
MAX_GRAMOS = 5000
SUBCUENTA = 0.75           # del fondo de cierre: 75 % a la subcuenta del título y 25 % a la bolsa solidaria


def pesos(n):
    return "$ " + f"{round(n):,}".replace(",", ".")


def gramos(n):
    n = round(n, 1)
    texto = f"{int(n):,}".replace(",", ".") if n == int(n) else f"{n:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return texto + " g"


def leer_gramos(texto):
    """El número de gramos que escribió la persona: «28», «28,5 g», «1.200 gramos». Cero si no hay número."""
    t = str(texto or "")
    t = re.sub(r"(?<!\d)(\d{1,3})(\.\d{3})+(?!\d)", lambda m: m.group(0).replace(".", ""), t)
    m = re.search(r"\d+(?:[.,]\d+)?", t)
    return float(m.group(0).replace(",", ".")) if m else 0.0


def gramos_en_pregunta(texto):
    """Gramos mencionados en una pregunta libre («si vendo 50 gramos…»); cero si no menciona gramos."""
    t = str(texto or "").lower()
    m = re.search(r"(\d[\d.,]*)\s*(g|gr|grs|gramos?)\b", t)
    return leer_gramos(m.group(1)) if m else 0.0


def repartir(g, precio=PRECIO_GRAMO, credito=False, tipo="titular"):
    tasas = TASAS["barequero" if tipo == "barequero" else "titular"]
    bruto = g * precio
    regalias = bruto * tasas["regalias"] / 100
    fondo = bruto * tasas["fondo"] / 100
    cuota = bruto * tasas["cuota"] / 100 if credito else 0
    return {"bruto": bruto, "regalias": regalias, "fondo": fondo, "cuota": cuota,
            "neto": bruto - regalias - fondo - cuota, "tasas": tasas}


def alertas(g, tipo):
    if tipo != "barequero":
        return []
    if g > TOPE_ANIO_BAREQUERO:
        return [f"Pasa el tope de {TOPE_ANIO_BAREQUERO} g al año del barequero: esa venta no se podría registrar."]
    if g > TOPE_MES_BAREQUERO:
        return [f"Pasa el tope de {TOPE_MES_BAREQUERO} g al mes del barequero: la venta quedaría en revisión."]
    return []


def texto_simulacion(g, precio=PRECIO_GRAMO, credito=False, tipo="titular", nota=""):
    r = repartir(g, precio, credito, tipo)
    t = r["tasas"]
    lineas = [f"Por *{gramos(g)}* a {pesos(precio)} el gramo:", "",
              f"Valor bruto: {pesos(r['bruto'])}",
              f"Regalías ({t['regalias']} %): − {pesos(r['regalias'])}"]
    if r["fondo"]:
        lineas.append(f"Fondo de cierre ({t['fondo']} %): − {pesos(r['fondo'])}")
    if r["cuota"]:
        lineas.append(f"Cuota del crédito ({t['cuota']} %): − {pesos(r['cuota'])}")
    lineas += ["", f"*Te llegan {pesos(r['neto'])}* por Bre‑B, al instante."]
    if r["fondo"]:
        lineas.append(f"Del fondo de cierre, {pesos(r['fondo'] * SUBCUENTA)} quedan en tu subcuenta para cerrar tu mina.")
    for a in alertas(g, tipo):
        lineas += ["", "⚠️ " + a]
    lineas += ["", nota + (" " if nota else "") + "Es una simulación: el precio es una referencia de finales de "
               "noviembre de 2026 y los porcentajes son de referencia."]
    return "\n".join(lineas)
