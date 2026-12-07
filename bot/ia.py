"""Respuestas con IA (Gemini) para las preguntas libres, con dos controles.

1. La ficha: el modelo solo sabe lo que dice textos.FICHA y solo habla del proyecto.
2. Las cifras: cada número de la respuesta tiene que estar en la ficha o en la pregunta, y con la misma clase: un
   porcentaje solo vale si la ficha lo trae como porcentaje, y una cifra en miles o millones, solo si la trae así
   («1,2 millones de quilates» no autoriza un «1,2 % mensual»). Si el modelo pone una cifra que no está, la
   respuesta se descarta y responde la pregunta frecuente que corresponda.
   El modelo pone el tono; las cifras las ponen las reglas.

A la IA solo van la pregunta y las últimas preguntas y respuestas libres de la conversación. Los datos de la
inscripción (nombre, municipio, respuestas) nunca salen hacia el modelo.
"""
import re
import time

from .textos import FICHA

MODELO = "gemini-3.5-flash-lite"
MAX_CARACTERES_RESPUESTA = 900


def crear_ia(clave, modelo=MODELO):
    """Devuelve responder(pregunta, historial) -> texto. historial: [(«persona»|«asistente», texto), ...]."""
    from google import genai
    from google.genai import types
    cliente = genai.Client(api_key=clave)

    def responder(pregunta, historial=()):
        partes = []
        if historial:
            partes.append("Conversación reciente:")
            partes += [("Persona: " if quien == "persona" else "Asistente: ") + texto for quien, texto in historial]
            partes.append("")
        partes.append("Pregunta nueva de la persona: " + pregunta)
        inicio = time.time()
        r = cliente.models.generate_content(
            model=modelo, contents="\n".join(partes),
            config=types.GenerateContentConfig(system_instruction=FICHA, temperature=0.3, max_output_tokens=500))
        print(f"IA respondió en {time.time() - inicio:.1f} s")
        return r.text or ""
    return responder


def limpiar(texto):
    """Del formato de Markdown al de WhatsApp: **negrita** -> *negrita*, sin títulos, viñetas ni enlaces."""
    t = str(texto or "").strip()
    t = re.sub(r"\*\*(.+?)\*\*", r"*\1*", t)
    t = re.sub(r"__(.+?)__", r"*\1*", t)
    t = re.sub(r"^#{1,6}\s*", "", t, flags=re.M)
    t = re.sub(r"^\s*[-•]\s+", "", t, flags=re.M)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    if len(t) > MAX_CARACTERES_RESPUESTA:
        corte = t[:MAX_CARACTERES_RESPUESTA]
        t = corte[:max(corte.rfind(". "), corte.rfind("\n"), 200) + 1].strip()
    return t


def _normal(numero):
    """«118.410» -> «118410»; «68,4» -> «68.4»; «4 900» -> «4900»."""
    n = numero.strip().replace(" ", "").replace(" ", "")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", n):
        n = n.replace(".", "")
    elif re.fullmatch(r"\d{1,3}(,\d{3})+", n):
        n = n.replace(",", "")
    n = n.replace(",", ".")
    if "." in n:
        n = n.rstrip("0").rstrip(".")
    return n.lstrip("0") or "0"


def cifras_de(texto):
    """Cada cifra con su clase: «%» si es un porcentaje, «M» si va en miles o millones y «» si no."""
    t = str(texto or "")
    cifras = set()
    for m in re.finditer(r"\d+(?:[.,  ]\d+)*", t):
        despues = t[m.end():m.end() + 12].lower()
        if re.match(r"\W{0,2}(%|por ciento)", despues):
            clase = "%"
        elif re.match(r"\W{0,2}(mil\b|millon|millón|billon|billón)", despues):
            clase = "M"
        else:
            clase = ""
        cifras.add((_normal(m.group(0)), clase))
    return cifras


CIFRAS_FICHA = cifras_de(FICHA)


def cifras_ok(respuesta, pregunta=""):
    """True si cada cifra de la respuesta está en la ficha o en la pregunta, con la misma clase. Una cifra sin clase
    vale si el número aparece en la ficha de cualquier forma, y los números del 0 al 12 sin clase se aceptan siempre:
    se usan para contar pasos, meses o semanas."""
    permitidas = CIFRAS_FICHA | cifras_de(pregunta)
    numeros = {n for n, _ in permitidas}
    for n, clase in cifras_de(respuesta):
        if (n, clase) in permitidas or (not clase and n in numeros):
            continue
        if not clase and re.fullmatch(r"\d+", n) and int(n) <= 12:
            continue
        return False
    return True
