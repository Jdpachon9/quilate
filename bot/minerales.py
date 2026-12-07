"""Los minerales que atiende Quilate: regalías, unidad de venta y topes de la minería de subsistencia.

Regalías: artículo 16 de la Ley 141 de 1994, modificado por el artículo 16 de la Ley 756 de 2002. Son porcentajes
sobre el valor en boca de mina, cuyo precio base fija la autoridad minera: en una simulación son una referencia.
Topes de subsistencia: Resolución 40103 de 2017 del Ministerio de Minas. La minería de subsistencia solo cubre
metales preciosos, piedras preciosas y semipreciosas, arenas y gravas de río y arcillas, a cielo abierto: el
carbón y los demás minerales siempre van con título.
"""

# clave: nombre, cómo se nombra dentro de una frase, regalías en %, unidad corta, unidad en singular y plural con
# su artículo, ejemplo de cantidad, máximo para simular y tope de subsistencia (al mes, al año), o None si ese
# mineral no tiene minería de subsistencia
MINERALES = {
    "oro": {"nombre": "Oro", "texto": "oro", "regalias": 4, "unidad": "g", "singular": "gramo",
            "plural": "gramos", "el": "el gramo", "ejemplo": "28", "maximo": 5_000, "tope": (35, 420)},
    "plata": {"nombre": "Plata", "texto": "plata", "regalias": 4, "unidad": "g", "singular": "gramo",
              "plural": "gramos", "el": "el gramo", "ejemplo": "100", "maximo": 50_000, "tope": (35, 420)},
    "platino": {"nombre": "Platino", "texto": "platino", "regalias": 5, "unidad": "g", "singular": "gramo",
                "plural": "gramos", "el": "el gramo", "ejemplo": "10", "maximo": 5_000, "tope": (35, 420)},
    "esmeraldas": {"nombre": "Esmeraldas", "texto": "esmeralda", "regalias": 1.5, "unidad": "quilates",
                   "singular": "quilate", "plural": "quilates", "el": "el quilate", "ejemplo": "20",
                   "maximo": 100_000, "tope": (50, 600)},
    "gemas": {"nombre": "Otras gemas", "texto": "gemas", "regalias": 1.5, "unidad": "quilates",
              "singular": "quilate", "plural": "quilates", "el": "el quilate", "ejemplo": "200",
              "maximo": 1_000_000, "tope": (1_000, 12_000)},
    "carbon": {"nombre": "Carbón", "texto": "carbón", "regalias": 5, "unidad": "t", "singular": "tonelada",
               "plural": "toneladas", "el": "la tonelada", "ejemplo": "30", "maximo": 100_000, "tope": None},
    "metalicos": {"nombre": "Metálicos y críticos", "texto": "mineral metálico", "regalias": 5, "unidad": "t",
                  "singular": "tonelada", "plural": "toneladas", "el": "la tonelada", "ejemplo": "10",
                  "maximo": 100_000, "tope": None},
    "no_metalicos": {"nombre": "Otros no metálicos", "texto": "mineral no metálico", "regalias": 3, "unidad": "t",
                     "singular": "tonelada", "plural": "toneladas", "el": "la tonelada", "ejemplo": "20",
                     "maximo": 100_000, "tope": None},
    "arenas": {"nombre": "Arenas y gravas", "texto": "arenas y gravas", "regalias": 1, "unidad": "m³",
               "singular": "metro cúbico", "plural": "metros cúbicos", "el": "el metro cúbico", "ejemplo": "100",
               "maximo": 100_000, "tope": (120, 1_440)},
    "arcillas": {"nombre": "Arcillas", "texto": "arcilla", "regalias": 1, "unidad": "t", "singular": "tonelada",
                 "plural": "toneladas", "el": "la tonelada", "ejemplo": "50", "maximo": 100_000, "tope": (80, 960)},
    "niquel": {"nombre": "Níquel", "texto": "níquel", "regalias": 12, "unidad": "t", "singular": "tonelada",
               "plural": "toneladas", "el": "la tonelada", "ejemplo": "10", "maximo": 100_000, "tope": None},
}

# Los diez de la lista de WhatsApp, que admite diez opciones: el níquel queda por fuera porque en Colombia lo
# extrae la gran minería
EN_WHATSAPP = ["oro", "plata", "platino", "esmeraldas", "gemas", "carbon", "metalicos", "no_metalicos", "arenas",
               "arcillas"]

# Lo que dice cada opción de la lista (título hasta 24 caracteres, descripción hasta 72)
DESCRIPCIONES = {
    "oro": "Regalías del 4 %",
    "plata": "Regalías del 4 %",
    "platino": "Regalías del 5 %",
    "esmeraldas": "Regalías del 1,5 %",
    "gemas": "Morrallas y demás piedras preciosas: 1,5 %",
    "carbon": "Menos de 3 millones de toneladas al año: 5 %",
    "metalicos": "Cobre, hierro, zinc, coltán, tierras raras y otros: 5 %",
    "no_metalicos": "Fosfatos, baritina, talco y otros: 3 %",
    "arenas": "Materiales de construcción: 1 %",
    "arcillas": "Materiales de construcción: 1 %",
    "niquel": "Regalías del 12 %",
}


def porcentaje(n):
    """4 → «4», 1.5 → «1,5»."""
    return f"{n:g}".replace(".", ",")


def con_subsistencia(clave):
    return bool(MINERALES[clave]["tope"])


def cuantos(clave):
    """«Cuántos» o «Cuántas», según la unidad: cuántos gramos, cuántas toneladas."""
    return "Cuántas" if MINERALES[clave]["el"].startswith("la ") else "Cuántos"


def un(clave):
    """«un gramo», «una tonelada»."""
    m = MINERALES[clave]
    return ("una " if m["el"].startswith("la ") else "un ") + m["singular"]
