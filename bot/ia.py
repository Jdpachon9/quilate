"""Respuestas con IA (Gemini) para las preguntas libres, con dos controles.

1. La ficha: el modelo solo sabe lo que dice textos.FICHA y solo habla del proyecto.
2. Las cifras: cada número de la respuesta tiene que estar en la ficha o en la pregunta. Si el modelo pone una
   cifra que no está, la respuesta se descarta y responde la pregunta frecuente que corresponda.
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
    return {_normal(m) for m in re.findall(r"\d+(?:[.,  ]\d+)*", str(texto or ""))}


CIFRAS_FICHA = cifras_de(FICHA)


def cifras_ok(respuesta, pregunta=""):
    """True si cada cifra de la respuesta está en la ficha o en la pregunta. Los números del 0 al 12 se aceptan
    siempre: se usan para contar pasos, meses o semanas."""
    permitidas = CIFRAS_FICHA | cifras_de(pregunta)
    for c in cifras_de(respuesta):
        if c in permitidas:
            continue
        if re.fullmatch(r"\d+", c) and int(c) <= 12:
            continue
        return False
    return True
