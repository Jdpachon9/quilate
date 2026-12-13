"""La conversación del asistente, sin importar el canal: recibe un mensaje y devuelve lo que hay que contestar.

Qué puede hacer la persona
- Inscribirse al piloto: autorización de datos, perfil, nombre, municipio y unas preguntas cortas según el perfil.
  Esas respuestas son la tracción del proyecto: cuántos cobran en efectivo, a cuántos les negaron crédito, etc.
- Simular una venta de oro, plata, esmeraldas, carbón u otro mineral: cuánto le llega, con las regalías de ese
  mineral y las cifras puestas por código.
- Saber más del proyecto: el enlace al video de un minuto y quién está detrás.
- Ver cómo funciona, leer las preguntas frecuentes o dejarle un mensaje al equipo.
- Preguntar lo que quiera sobre el proyecto: responde la IA con la ficha del proyecto o, si no hay IA o la respuesta
  trae una cifra que no está en la ficha, la pregunta frecuente que corresponda.
- Escribir «borrar mis datos» en cualquier momento.

La asistente se llama Mary. Cada salida es un diccionario: {"tipo": "texto"|"botones"|"lista"|"enlace", ...}. El
canal (whatsapp.py) las convierte en mensajes de la API de Meta; «enlace» es un botón que abre una dirección.
"""
import hashlib
import os
import re
import threading
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlencode

from . import textos as T
from .hoja import RegistroEnMemoria, resumen
from .ia import cifras_ok, limpiar
from .minerales import DESCRIPCIONES, EN_WHATSAPP, MINERALES, con_subsistencia, cuantos, un
from .reparto import PRECIO_GRAMO, cantidad_en_pregunta, leer_numero, leer_pesos, texto_simulacion

COLOMBIA = timezone(timedelta(hours=-5))
MINUTOS_DE_CONVERSACION = 30
DIAS_DE_RECUERDO = 7
MAX_POR_PERSONA = 60
MAX_IA_AL_DIA = 300
MAX_CARACTERES = 500
MAX_CUERPO = 1024
MAX_PRECIO = 1_000_000_000  # pesos por unidad: más que eso parece el total de la venta
TIPOS_LEIDOS = {"text", "interactive", "button"}

SALUDOS = {"hola", "holi", "ola", "buenas", "buenos dias", "buenas tardes", "buenas noches", "buen dia", "hey",
           "que tal", "hola buenas", "hola buenos dias", "hola buenas tardes", "hola buenas noches", "saludos"}
GRACIAS = {"gracias", "muchas gracias", "mil gracias", "ok gracias", "listo gracias", "dale gracias", "perfecto",
           "perfecto gracias", "ok", "listo", "dale", "entendido", "bueno"}
PALABRAS_MENU = {"menu", "inicio", "0", "opciones", "ver opciones", "volver", "empezar", "comenzar"}
CANCELAR = {"cancelar", "salir", "parar", "detener", "ya no", "no quiero"}
FAQ_DESPUES = {"faq_invertir": [("inscribirme", "Inscribirme"), ("equipo", "Hablar con el equipo"), ("menu", "Menú")]}


def normal(texto):
    """minúsculas, sin tildes ni signos: «¿Cómo funciona?» -> «como funciona»."""
    t = unicodedata.normalize("NFD", str(texto or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[¿?¡!.,;:*\"'«»()]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


ATAJOS = {normal(titulo): i for i, titulo, _ in T.MENU}
ATAJOS[normal("Instalar la app")] = "app"  # el nombre que tenía antes la opción
ATAJOS.update({normal(titulo): i for i, titulo, _ in T.FAQ_LISTA})
ATAJOS.update({"inscribirme": "inscribirme", "inscribir": "inscribirme", "registrarme": "inscribirme",
               "registro": "inscribirme", "inscripcion": "inscribirme", "quiero inscribirme": "inscribirme",
               "simular": "simular", "simulacion": "simular", "simular venta": "simular",
               "como funciona": "como", "preguntas": "preguntas", "equipo": "equipo",
               "hablar con alguien": "equipo", "hablar con una persona": "equipo", "asesor": "equipo",
               "nosotros": "nosotros", "saber mas": "nosotros", "saber mas de ustedes": "nosotros",
               "quienes son": "nosotros", "quienes son ustedes": "nosotros", "video": "nosotros",
               "el video": "nosotros", "ver video": "nosotros", "ver el video": "nosotros", "pitch": "nosotros",
               "video pitch": "nosotros", "conocer el proyecto": "nosotros", "quiero conocer el proyecto": "nosotros"})
GLOBALES = {"menu", "nosotros", "inscribirme", "simular", "como", "preguntas", "equipo", "app"} | set(T.FAQ)
# Sin IA, estas preguntas libres reciben «Saber más de nosotros»
SOBRE_NOSOTROS = r"quienes son|saber mas de (ustedes|ti|este proyecto|el proyecto)|de que se trata|que es esto|video|pitch"
CONECTORES = {"de", "del", "la", "las", "los", "y", "e"}


def salida_texto(t):
    return {"tipo": "texto", "texto": t}


def salida_botones(t, botones):
    return {"tipo": "botones", "texto": t[:MAX_CUERPO], "botones": list(botones)[:3]}


def salida_lista(t, boton, filas, seccion=T.SECCION):
    return {"tipo": "lista", "texto": t[:MAX_CUERPO], "boton": boton, "filas": list(filas)[:10], "seccion": seccion}


def salida_enlace(t, boton, url):
    return {"tipo": "enlace", "texto": t[:MAX_CUERPO], "boton": boton, "url": url}


def opciones_de(salida):
    if salida["tipo"] == "botones":
        return [(i, titulo) for i, titulo in salida["botones"]]
    if salida["tipo"] == "lista":
        return [(i, titulo) for i, titulo, _ in salida["filas"]]
    return None


def elegir(texto, opciones):
    """La opción que escribió la persona en vez de tocarla: el número, el título o una parte que no deje dudas."""
    t = normal(texto)
    if not t or not opciones:
        return None
    if t.isdigit():
        i = int(t)
        return opciones[i - 1][0] if 1 <= i <= len(opciones) else None
    for oid, titulo in opciones:
        if normal(titulo) == t:
            return oid
    if t in ("si", "sii", "claro", "de una", "si senor", "si senora", "autorizo", "acepto"):
        candidatas = [o for o in opciones if normal(o[1]) == "si" or normal(o[1]).startswith("si ")]
        if len(candidatas) == 1:
            return candidatas[0][0]
    if t in ("no", "nop", "no senor", "no senora"):
        candidatas = [o for o in opciones if normal(o[1]) == "no" or normal(o[1]).startswith("no ")]
        if len(candidatas) == 1:
            return candidatas[0][0]
    if len(t) <= 40:
        candidatas = [o for o in opciones if len(normal(o[1])) >= 4 and normal(o[1]) in t]
        if len(t) >= 4:
            candidatas += [o for o in opciones if t in normal(o[1]) and o not in candidatas]
        if len(candidatas) == 1:
            return candidatas[0][0]
    return None


def nombre_de(texto):
    t = re.sub(r"[^\w\s'’-]|\d|_", " ", str(texto or ""))
    t = re.sub(r"\s+", " ", t).strip()
    if len(re.sub(r"[^\w]", "", t)) < 2 or len(t) > 60:
        return ""
    palabras = t.lower().split(" ")
    return " ".join(p if (i and p in CONECTORES) else p[:1].upper() + p[1:] for i, p in enumerate(palabras))


def campos(mineral):
    """Lo que llena las plantillas de la simulación: «¿Cuántos gramos de oro…?», «¿A cuánto te pagan la tonelada
    de carbón?»."""
    m = MINERALES[mineral]
    return {"cuantos": cuantos(mineral), "plural": m["plural"], "texto": m["texto"], "ejemplo": m["ejemplo"],
            "el": m["el"], "un": un(mineral), "maximo": f"{m['maximo']:,}".replace(",", ".")}


def primer_nombre(nombre):
    return (str(nombre or "").split(" ") or [""])[0]


def enlace_app(nombre="", perfil="", mineral="", ventas="", pagina=T.PAGINA):
    """La dirección de la app. Con nombre y perfil, lleva después del # el primer nombre, el perfil, el mineral y el
    rango de ventas, para que la app salude a la persona. Esa parte no viaja a ningún servidor: la app la lee y la
    guarda solo en el celular. Nunca lleva el teléfono, el municipio ni las respuestas libres."""
    primero = primer_nombre(nombre)
    if not (primero and perfil):
        return pagina
    datos = [(k, v) for k, v in (("n", primero), ("p", perfil), ("m", mineral), ("v", ventas)) if v]
    return pagina + "#hola?" + urlencode(datos, quote_via=quote)


def codigo_de(preguntas, clave, titulo):
    """El identificador de una opción a partir del título que quedó guardado, por ejemplo «Carbón» -> carbon."""
    for q in preguntas:
        if q.get("clave") == clave:
            return next((i for i, t, *_ in (q.get("lista") or q.get("botones") or []) if t == titulo), "")
    return ""


def es_pregunta(texto):
    return "?" in texto or "¿" in texto


class Asistente:
    """Atiende a cada persona por su número. Lo que recuerda vive en la memoria del servidor:
    la conversación en curso (30 minutos sin mensajes) y, por 7 días, si ya la saludó, si autorizó sus datos y
    su perfil. Lo que debe durar (inscritos, mensajes, solicitudes) va al registro: la hoja de Google."""

    def __init__(self, registro=None, ia=None, reloj=time.time, politica_url="", pitch_url=T.VIDEO_PITCH,
                 precio=PRECIO_GRAMO, admins=(), sal=None, max_por_persona=MAX_POR_PERSONA,
                 max_ia_al_dia=MAX_IA_AL_DIA):
        self.registro = registro or RegistroEnMemoria()
        self.ia, self.reloj = ia, reloj
        self.politica_url, self.pitch_url, self.precio = politica_url, pitch_url or T.VIDEO_PITCH, precio
        self.admins = {re.sub(r"\D", "", a) for a in admins if re.sub(r"\D", "", a)}
        self.max_por_persona, self.max_ia_al_dia = max_por_persona, max_ia_al_dia
        self.sal = sal or os.urandom(16).hex()
        self._candado = threading.Lock()
        self._estados = {}       # clave -> conversación en curso
        self._conocidos = {}     # clave -> último mensaje
        self._autorizados = {}   # clave -> (momento, fecha en texto)
        self._perfiles = {}      # clave -> (momento, perfil)
        self._nombres = {}       # clave -> nombre que dio al inscribirse
        self._por_dia = {}       # clave -> (día, mensajes)
        self._ia_hoy = (None, 0)
        self._sin_ia_el = None

    # ------------------------------------------------ utilidades
    def clave(self, telefono):
        return hashlib.sha256((self.sal + str(telefono)).encode()).hexdigest()[:16]

    def _dia(self):
        return datetime.fromtimestamp(self.reloj(), COLOMBIA).date().isoformat()

    def _ahora_texto(self):
        return datetime.fromtimestamp(self.reloj(), COLOMBIA).strftime("%Y-%m-%d %H:%M")

    def _contar(self, clave):
        hoy = self._dia()
        with self._candado:
            dia, n = self._por_dia.get(clave, (hoy, 0))
            n = n + 1 if dia == hoy else 1
            self._por_dia[clave] = (hoy, n)
            if len(self._por_dia) > 20000:
                self._por_dia = {k: v for k, v in self._por_dia.items() if v[0] == hoy}
            return n

    def _vigente(self, diccionario, clave, ahora):
        valor = diccionario.get(clave)
        if valor and ahora - valor[0] <= DIAS_DE_RECUERDO * 86400:
            return valor
        diccionario.pop(clave, None)
        return None

    def _recordar(self, clave, ahora):
        """True si la persona no escribía hace más de 7 días (o nunca): toca saludarla."""
        with self._candado:
            nuevo = clave not in self._conocidos or ahora - self._conocidos[clave] > DIAS_DE_RECUERDO * 86400
            self._conocidos[clave] = ahora
            if len(self._conocidos) > 50000:
                limite = ahora - DIAS_DE_RECUERDO * 86400
                self._conocidos = {k: t for k, t in self._conocidos.items() if t >= limite}
            return nuevo

    def _estado(self, clave, ahora):
        with self._candado:
            for vieja in [k for k, e in self._estados.items() if ahora - e["ultimo"] > 60 * MINUTOS_DE_CONVERSACION]:
                del self._estados[vieja]
            if clave not in self._estados:
                self._estados[clave] = {"flujo": None, "paso": None, "datos": {}, "preguntas": [], "i": 0,
                                        "opciones": [], "perfil": None, "hist": [], "ultimo": ahora}
            self._estados[clave]["ultimo"] = ahora
            return self._estados[clave]

    def _autorizacion(self, clave):
        with self._candado:
            valor = self._vigente(self._autorizados, clave, self.reloj())
        return valor[1] if valor else ""

    def _perfil(self, clave):
        with self._candado:
            valor = self._vigente(self._perfiles, clave, self.reloj())
        return valor[1] if valor else None

    @staticmethod
    def _reiniciar(est):
        est.update(flujo=None, paso=None, datos={}, preguntas=[], i=0, opciones=[], perfil=None)

    @staticmethod
    def _fijar(est, salidas):
        """Recuerda las opciones del último mensaje con botones o lista, para entender si la persona las escribe."""
        for s in reversed(salidas):
            opciones = opciones_de(s)
            if opciones is not None:
                est["opciones"] = opciones
                break
        return salidas

    # ------------------------------------------------ entrada
    def atender(self, telefono, entrada):
        """entrada: {"tipo": tipo de mensaje de WhatsApp, "texto": ..., "id_respuesta": id del botón o la opción,
        "nombre": nombre de perfil de WhatsApp}. Devuelve la lista de salidas."""
        telefono = re.sub(r"\D", "", str(telefono))
        ahora = self.reloj()
        clave = self.clave(telefono)
        n = self._contar(clave)
        if n > self.max_por_persona:
            return [salida_texto(T.LIMITE)] if n == self.max_por_persona + 1 else []
        nuevo = self._recordar(clave, ahora)
        est = self._estado(clave, ahora)
        if entrada.get("nombre") and not est.get("nombre_perfil"):
            est["nombre_perfil"] = str(entrada["nombre"])[:60]
        salidas = self._bienvenida() if nuevo else []
        tipo = entrada.get("tipo") or "text"
        rid = str(entrada.get("id_respuesta") or "")
        crudo = str(entrada.get("texto") or "").strip()[:MAX_CARACTERES]
        if tipo not in TIPOS_LEIDOS or not (crudo or rid):
            return self._fijar(est, salidas + [salida_texto(T.SOLO_TEXTO)])
        corto = normal(crudo)
        if not rid and est["opciones"]:
            rid = elegir(crudo, est["opciones"]) or ""
        if not rid and corto in T.RESUMEN_PALABRAS and telefono in self.admins:
            return salidas + [salida_texto(self._resumen())]
        if nuevo and not rid and not est["flujo"] and not es_pregunta(crudo) and self._es_saludo(corto):
            return self._fijar(est, salidas)
        return self._fijar(est, salidas + self._procesar(est, clave, telefono, crudo, corto, rid))

    @staticmethod
    def _es_saludo(corto):
        """El primer mensaje es solo un saludo (o el texto que trae el enlace de WhatsApp): basta con la bienvenida."""
        palabras = corto.split()
        if re.search(r"inscrib|registr|simul|credit|prest|invert|socio|vend|gramo|quilate|tonelad|mineral|esmerald|"
                     r"carbon|borrar|equipo", corto):
            return False
        return (corto in SALUDOS or not palabras
                or (len(palabras) <= 8 and ("hola" in palabras or "informacion" in palabras or "proyecto" in palabras)))

    def _procesar(self, est, clave, telefono, crudo, corto, rid):
        if re.search(r"\b(borrar|borren|borra|eliminar|eliminen|elimina|suprimir)\b.*\bdatos\b", corto):
            return self._borrar(est, clave, telefono)
        if corto in ("mis datos", "datos personales", "mis datos personales"):
            return [salida_botones(T.MIS_DATOS, T.BOTONES_MENU)]
        if not rid and corto in CANCELAR:
            self._reiniciar(est)
            return [salida_texto(T.CANCELADO)] + self._menu()
        if not rid and corto in PALABRAS_MENU:
            self._reiniciar(est)
            return self._menu()
        if not rid and corto in SALUDOS:
            self._reiniciar(est)
            return [salida_lista(T.OTRA_VEZ, T.MENU_BOTON, T.MENU)]
        if not rid and corto in GRACIAS and not est["flujo"]:
            return [salida_texto(T.DE_NADA)]
        if not rid:
            rid = ATAJOS.get(corto, "")
        if rid in GLOBALES:
            return self._accion(est, clave, rid)
        if est["flujo"]:
            if not rid and es_pregunta(crudo) and est["paso"] not in ("mensaje",) and not self._paso_libre(est):
                return self._pregunta_libre(est, crudo, en_flujo=True) + self._repetir(est, aviso=False)
            return self._paso(est, clave, telefono, crudo, rid)
        if rid:  # un botón viejo de una conversación que ya se cerró
            return self._menu()
        mineral, cant = cantidad_en_pregunta(crudo)
        if mineral and 0 < cant <= MINERALES[mineral]["maximo"]:
            return self._iniciar_simulacion(est, clave, mineral, cant)
        return self._pregunta_libre(est, crudo)

    def _paso_libre(self, est):
        if est["flujo"] == "inscripcion" and est["paso"] == "pregunta":
            q = est["preguntas"][est["i"]]
            return bool(q.get("libre"))
        return False

    # ------------------------------------------------ menú, acciones y preguntas frecuentes
    @staticmethod
    def _bienvenida():
        return [salida_lista(T.BIENVENIDA, T.MENU_BOTON, T.MENU)]

    @staticmethod
    def _menu():
        return [salida_lista(T.MENU_TEXTO, T.MENU_BOTON, T.MENU)]

    def _accion(self, est, clave, rid):
        self._reiniciar(est)
        if rid == "nosotros":
            return self._nosotros()
        if rid == "inscribirme":
            return self._iniciar_inscripcion(est, clave)
        if rid == "simular":
            return self._iniciar_simulacion(est, clave)
        if rid == "como":
            return [salida_botones(T.COMO, T.BOTONES_DESPUES_COMO)]
        if rid == "preguntas":
            return [salida_lista(T.FAQ_TEXTO, T.FAQ_BOTON, T.FAQ_LISTA, "Preguntas")]
        if rid == "equipo":
            return self._iniciar_equipo(est, clave)
        if rid == "app":
            return [self._enlace_app(clave)]
        if rid in T.FAQ:
            return self._faq(rid)
        return self._menu()

    def _enlace_app(self, clave):
        """«Abrir Quilate en la web»: con su nombre si se inscribió en los últimos días (Mary lo recuerda una semana); si
        no, la página, donde se registra."""
        perfil = self._perfil(clave)
        with self._candado:
            nombre = self._nombres.get(clave, "") if perfil else ""
        if perfil and nombre:
            texto = T.APP_MINERO if perfil in T.MINEROS else T.APP_ALIADO
            return salida_enlace(texto, T.APP_BOTON, enlace_app(nombre, perfil))
        return salida_enlace(T.APP_GENERAL, T.APP_BOTON_GENERAL, enlace_app())

    def _nosotros(self):
        """El enlace al video de un minuto (con vista previa) y luego quiénes somos, con botones para seguir."""
        return [salida_texto(T.NOSOTROS_VIDEO.format(url=self.pitch_url)),
                salida_botones(T.NOSOTROS, T.BOTONES_DESPUES_NOSOTROS)]

    @staticmethod
    def _faq(rid):
        return [salida_botones(T.FAQ[rid], FAQ_DESPUES.get(rid, T.BOTONES_DESPUES))]

    def _repetir(self, est, aviso=True):
        """Vuelve a hacer la pregunta en curso."""
        paso, salidas = est["paso"], []
        if paso == "autorizacion":
            plantilla = T.AUTORIZACION_EQUIPO if est["flujo"] == "equipo" else T.AUTORIZACION
            salidas = [salida_botones(plantilla.format(politica=self.politica_url), T.BOTONES_AUTORIZACION)]
        elif paso == "perfil":
            salidas = [salida_lista(T.PERFIL_TEXTO, T.PERFIL_BOTON, T.PERFILES, "Perfiles")]
        elif paso == "nombre":
            return [salida_texto(T.NOMBRE_OTRA_VEZ if aviso else T.NOMBRE)]
        elif paso == "municipio":
            return [salida_texto(T.MUNICIPIO_OTRA_VEZ)]
        elif paso == "pregunta":
            q = est["preguntas"][est["i"]]
            if q.get("numero") or q.get("libre"):
                otra = T.NUMERO_OTRA_VEZ if q.get("numero") else T.LIBRE_OTRA_VEZ
                return [salida_texto(otra if aviso else q["texto"])]
            salidas = self._preguntar(est, q)
        elif paso == "sim_mineral":
            salidas = [self._lista_minerales()]
        elif paso == "sim_tipo":
            salidas = [salida_botones(T.SIM_TIPO, T.BOTONES_SIM_TIPO)]
        elif paso == "sim_cantidad":
            plantilla = T.SIM_CANTIDAD_OTRA_VEZ if aviso else T.SIM_CANTIDAD
            return [salida_texto(plantilla.format(**campos(est["datos"]["mineral"])))]
        elif paso == "sim_precio":
            return [salida_texto(T.SIM_PRECIO_OTRA_VEZ if aviso else T.SIM_PRECIO.format(**campos(est["datos"]["mineral"])))]
        elif paso == "sim_credito":
            salidas = [salida_botones(T.SIM_CREDITO, T.BOTONES_SIM_CREDITO)]
        elif paso == "mensaje":
            return [salida_texto(T.EQUIPO_OTRA_VEZ)]
        else:
            self._reiniciar(est)
            return self._menu()
        return ([salida_texto(T.OPCION_OTRA_VEZ)] if aviso else []) + salidas

    def _paso(self, est, clave, telefono, crudo, rid):
        if est["paso"] == "autorizacion":
            if rid == "autorizo":
                fecha = self._ahora_texto()
                with self._candado:
                    self._autorizados[clave] = (self.reloj(), fecha)
                est["datos"]["autorizacion"] = fecha
                return self._pedir_mensaje(est) if est["flujo"] == "equipo" else self._pedir_perfil(est)
            if rid == "no_autorizo":
                self._reiniciar(est)
                return [salida_texto(T.SIN_AUTORIZACION)] + self._menu()
            return self._repetir(est)
        if est["flujo"] == "inscripcion":
            return self._paso_inscripcion(est, clave, telefono, crudo, rid)
        if est["flujo"] == "simulacion":
            return self._paso_simulacion(est, clave, crudo, rid)
        if est["flujo"] == "equipo":
            return self._paso_equipo(est, clave, telefono, crudo)
        self._reiniciar(est)
        return self._menu()

    # ------------------------------------------------ inscripción al piloto
    def _iniciar_inscripcion(self, est, clave):
        est.update(flujo="inscripcion", datos={})
        fecha = self._autorizacion(clave)
        if fecha:
            est["datos"]["autorizacion"] = fecha
            return self._pedir_perfil(est)
        est["paso"] = "autorizacion"
        return [salida_botones(T.AUTORIZACION.format(politica=self.politica_url), T.BOTONES_AUTORIZACION)]

    @staticmethod
    def _pedir_perfil(est):
        est["paso"] = "perfil"
        return [salida_lista(T.PERFIL_TEXTO, T.PERFIL_BOTON, T.PERFILES, "Perfiles")]

    @staticmethod
    def _preguntar(est, q):
        est["paso"] = "pregunta"
        if q.get("botones"):
            return [salida_botones(q["texto"], q["botones"])]
        if q.get("lista"):
            return [salida_lista(q["texto"], q.get("boton", "Elegir"), q["lista"], "Opciones")]
        est["opciones"] = []
        return [salida_texto(q["texto"])]

    def _paso_inscripcion(self, est, clave, telefono, crudo, rid):
        d, paso = est["datos"], est["paso"]
        if paso == "perfil":
            perfil = next((p for p in T.PERFILES if p[0] == rid), None)
            if not perfil:
                return self._repetir(est)
            est["perfil"], d["perfil"] = perfil[0], perfil[1]
            est["preguntas"], est["i"] = T.PREGUNTAS[perfil[0]], 0
            est["paso"], est["opciones"] = "nombre", []
            return [salida_texto(T.NOMBRE)]
        if paso == "nombre":
            nombre = nombre_de(crudo)
            if not nombre:
                return self._repetir(est)
            d["nombre"] = nombre
            est["paso"] = "municipio"
            return [salida_texto(T.MUNICIPIO["minero" if est["perfil"] in T.MINEROS else "otro"])]
        if paso == "municipio":
            lugar = re.sub(r"\s+", " ", crudo).strip()
            if len(lugar) < 3 or not re.search(r"[^\W\d_]", lugar):
                return self._repetir(est)
            d["municipio"] = lugar[:80]
            est["i"] = 0
            return self._siguiente(est, clave, telefono)
        if paso == "pregunta":
            q = est["preguntas"][est["i"]]
            valor = self._valor(q, crudo, rid)
            if valor is None:
                return self._repetir(est)
            d[q["clave"]] = valor
            est["i"] += 1
            return self._siguiente(est, clave, telefono)
        return self._repetir(est)

    @staticmethod
    def _valor(q, crudo, rid):
        if q.get("botones"):
            return next((titulo for i, titulo in q["botones"] if i == rid), None)
        if q.get("lista"):
            return next((titulo for i, titulo, _ in q["lista"] if i == rid), None)
        if q.get("numero"):
            n = leer_numero(crudo)
            return str(int(n)) if 1 <= n <= 100000 else None
        texto = re.sub(r"\s+", " ", crudo).strip()
        return texto[:300] if len(texto) >= 2 else None

    def _siguiente(self, est, clave, telefono):
        if est["i"] < len(est["preguntas"]):
            return self._preguntar(est, est["preguntas"][est["i"]])
        return self._terminar_inscripcion(est, clave, telefono)

    def _terminar_inscripcion(self, est, clave, telefono):
        d = est["datos"]
        fila = dict(d, fecha=self._ahora_texto(), telefono=telefono, canal="WhatsApp")
        try:
            self.registro.agregar("inscritos", fila)
        except Exception as error:
            print(f"No se pudo guardar una inscripción: {type(error).__name__}")
            self._reiniciar(est)
            return [salida_botones(T.NO_GUARDADO, T.BOTONES_MENU)]
        perfil, nombre = est["perfil"], d.get("nombre", "")
        with self._candado:
            self._perfiles[clave] = (self.reloj(), perfil)
            self._nombres[clave] = nombre
        self._reiniciar(est)
        # El botón para abrir su Quilate: con su nombre, su perfil, su mineral y su rango de ventas
        mineral = T.APP_MINERAL.get(codigo_de(T.PREGUNTAS[perfil], "mineral", d.get("mineral", "")), "")
        ventas = "" if d.get("venta_mes") == T.NO_DECIR else d.get("venta_mes", "")
        url = enlace_app(nombre, perfil, mineral, ventas)
        if perfil in T.MINEROS:
            return [salida_botones(T.FIN_MINERO.format(nombre=primer_nombre(nombre)), T.BOTONES_FIN_MINERO),
                    salida_enlace(T.APP_MINERO, T.APP_BOTON, url)]
        return [salida_botones(T.FIN_ALIADO.format(nombre=primer_nombre(nombre)), T.BOTONES_FIN_ALIADO),
                salida_enlace(T.APP_ALIADO, T.APP_BOTON, url)]

    # ------------------------------------------------ simulación de una venta
    # Pasos: mineral → cómo trabaja (solo si el mineral tiene minería de subsistencia y no se sabe por su perfil) →
    # cantidad → precio (el oro usa el de referencia) → crédito → resultado.
    def _iniciar_simulacion(self, est, clave, mineral=None, cant=0.0):
        self._reiniciar(est)
        est.update(flujo="simulacion", datos={})
        if mineral:
            est["datos"]["mineral"] = mineral
            if cant:
                est["datos"]["cantidad"] = cant
        return self._sim_siguiente(est, clave)

    @staticmethod
    def _lista_minerales():
        filas = [(c, MINERALES[c]["nombre"], DESCRIPCIONES[c]) for c in EN_WHATSAPP]
        return salida_lista(T.SIM_MINERAL, T.SIM_MINERAL_BOTON, filas, "Minerales")

    def _sim_siguiente(self, est, clave):
        d = est["datos"]
        if not d.get("mineral"):
            est["paso"] = "sim_mineral"
            return [self._lista_minerales()]
        if not d.get("tipo"):
            perfil = self._perfil(clave)
            if not con_subsistencia(d["mineral"]):
                d["tipo"] = "titular"
                if perfil == "barequero":
                    d["nota"] = T.SIM_SIN_SUBSISTENCIA
            elif perfil == "barequero":
                d["tipo"] = "barequero"
            elif perfil in ("titular", "formalizacion", "asociacion"):
                d["tipo"] = "titular"
            else:
                est["paso"] = "sim_tipo"
                return [salida_botones(T.SIM_TIPO, T.BOTONES_SIM_TIPO)]
        if not d.get("cantidad"):
            est["paso"], est["opciones"] = "sim_cantidad", []
            return [salida_texto(T.SIM_CANTIDAD.format(**campos(d["mineral"])))]
        if not d.get("precio"):
            if d["mineral"] == "oro":
                d["precio"] = self.precio
            else:
                est["paso"], est["opciones"] = "sim_precio", []
                return [salida_texto(T.SIM_PRECIO.format(**campos(d["mineral"])))]
        est["paso"] = "sim_credito"
        return [salida_botones(T.SIM_CREDITO, T.BOTONES_SIM_CREDITO)]

    def _paso_simulacion(self, est, clave, crudo, rid):
        d, paso = est["datos"], est["paso"]
        if paso == "sim_mineral":
            if rid not in MINERALES:
                return self._repetir(est)
            d["mineral"] = rid
            return self._sim_siguiente(est, clave)
        if paso == "sim_tipo":
            if rid not in ("sim_titular", "sim_barequero", "sim_otro"):
                return self._repetir(est)
            d["tipo"] = "barequero" if rid == "sim_barequero" else "titular"
            return self._sim_siguiente(est, clave)
        if paso == "sim_cantidad":
            cant = leer_numero(crudo)
            if cant <= 0:
                return self._repetir(est)
            if cant > MINERALES[d["mineral"]]["maximo"]:
                return [salida_texto(T.SIM_CANTIDAD_MUCHO.format(**campos(d["mineral"])))]
            d["cantidad"] = cant
            return self._sim_siguiente(est, clave)
        if paso == "sim_precio":
            precio = leer_pesos(crudo)
            if precio < 1:
                return self._repetir(est)
            if precio > MAX_PRECIO:
                return [salida_texto(T.SIM_PRECIO_MUCHO.format(**campos(d["mineral"])))]
            d["precio"] = precio
            return self._sim_siguiente(est, clave)
        if paso == "sim_credito":
            if rid not in ("sim_si", "sim_no"):
                return self._repetir(est)
            texto = texto_simulacion(d["cantidad"], d["precio"], rid == "sim_si", d["tipo"], d.get("nota", ""),
                                     d["mineral"])
            self._reiniciar(est)
            despues = T.BOTONES_DESPUES_SIM_INSCRITO if self._perfil(clave) else T.BOTONES_DESPUES_SIM
            return [salida_botones(texto, despues)]
        return self._repetir(est)

    # ------------------------------------------------ mensaje para el equipo
    def _iniciar_equipo(self, est, clave):
        est.update(flujo="equipo", datos={})
        fecha = self._autorizacion(clave)
        if fecha:
            est["datos"]["autorizacion"] = fecha
            return self._pedir_mensaje(est)
        est["paso"] = "autorizacion"
        return [salida_botones(T.AUTORIZACION_EQUIPO.format(politica=self.politica_url), T.BOTONES_AUTORIZACION)]

    @staticmethod
    def _pedir_mensaje(est):
        est["paso"], est["opciones"] = "mensaje", []
        return [salida_texto(T.EQUIPO_PEDIR)]

    def _paso_equipo(self, est, clave, telefono, crudo):
        if len(crudo.strip()) < 2:
            return self._repetir(est)
        with self._candado:
            nombre = self._nombres.get(clave) or est.get("nombre_perfil", "")
        fila = {"fecha": self._ahora_texto(), "telefono": telefono, "nombre": nombre, "mensaje": crudo,
                "autorizacion": est["datos"].get("autorizacion", "")}
        try:
            self.registro.agregar("mensajes", fila)
        except Exception as error:
            print(f"No se pudo guardar un mensaje para el equipo: {type(error).__name__}")
            return [salida_botones(T.ERROR, T.BOTONES_MENU)]
        self._reiniciar(est)
        return [salida_botones(T.EQUIPO_OK, T.BOTONES_MENU)]

    # ------------------------------------------------ datos personales
    def _borrar(self, est, clave, telefono):
        try:
            self.registro.agregar("solicitudes", {"fecha": self._ahora_texto(), "telefono": telefono,
                                                  "tipo": "Borrar datos", "estado": "Pendiente"})
        except Exception as error:
            print(f"No se pudo guardar una solicitud de borrado: {type(error).__name__}")
            return [salida_botones(T.ERROR, T.BOTONES_MENU)]
        with self._candado:
            for d in (self._autorizados, self._perfiles, self._nombres):
                d.pop(clave, None)
        self._reiniciar(est)
        est["hist"] = []
        return [salida_botones(T.BORRADO, T.BOTONES_MENU)]

    # ------------------------------------------------ preguntas libres
    def _usar_ia(self):
        hoy = self._dia()
        if not self.ia or self._sin_ia_el == hoy:
            return False
        with self._candado:
            dia, n = self._ia_hoy
            n = n if dia == hoy else 0
            if n >= self.max_ia_al_dia:
                return False
            self._ia_hoy = (hoy, n + 1)
            return True

    def _con_ia(self, pregunta, est):
        if not self._usar_ia():
            return ""
        try:
            respuesta = limpiar(self.ia(pregunta, list(est["hist"][-6:])))
        except Exception as error:
            if "429" in str(error) or "RESOURCE_EXHAUSTED" in str(error):
                self._sin_ia_el = self._dia()  # el resto del día responde sin IA
            print(f"La IA no respondió: {type(error).__name__}")
            return ""
        if not respuesta:
            return ""
        if not cifras_ok(respuesta, pregunta):
            print("La IA puso una cifra que no está en la ficha; respondió la versión sin IA.")
            return ""
        est["hist"] = (est["hist"] + [("persona", pregunta), ("asistente", respuesta)])[-8:]
        return respuesta

    @staticmethod
    def _con_aviso(est, respuesta, espacio=MAX_CUERPO):
        """La primera respuesta de la IA en cada conversación lleva el aviso de que la redactó una IA."""
        if est.get("aviso_ia"):
            return respuesta
        est["aviso_ia"] = True
        return respuesta[:espacio - len(T.AVISO_IA) - 2] + "\n\n" + T.AVISO_IA

    def _pregunta_libre(self, est, crudo, en_flujo=False):
        respuesta = self._con_ia(crudo, est)
        if respuesta:
            if en_flujo:
                return [salida_texto(self._con_aviso(est, respuesta, 4096))]
            return [salida_botones(self._con_aviso(est, respuesta), T.BOTONES_DESPUES)]
        corto = normal(crudo)
        for rid, patron in T.CLAVES_FAQ:
            if re.search(patron, corto):
                return [salida_texto(T.FAQ[rid])] if en_flujo else self._faq(rid)
        if en_flujo:
            return []
        if re.search(SOBRE_NOSOTROS, corto):
            return self._nosotros()
        return [salida_botones(T.NO_SE, T.BOTONES_NO_SE)]

    # ------------------------------------------------ administrador
    def _resumen(self):
        try:
            return resumen(self.registro.leer("inscritos"), self.registro.leer("mensajes"))
        except Exception as error:
            return f"No pude leer la hoja ({type(error).__name__})."
