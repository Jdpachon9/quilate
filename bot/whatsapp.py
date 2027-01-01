"""Mary, la asistente de Quilate en WhatsApp: el servidor que recibe los mensajes de Meta y contesta. Listo para Cloud Run.

Cómo funciona
1. Meta llama a este servidor (webhook) cada vez que alguien le escribe al número del proyecto.
2. El servidor comprueba que el aviso viene de Meta (firma), marca el mensaje como leído, muestra «escribiendo…»,
   lo atiende con flujo.Asistente y responde por la API de WhatsApp de Meta (Cloud API).
3. Inscritos, mensajes y solicitudes van a la hoja de Google. En los registros de Cloud Run nunca se escriben
   teléfonos ni textos.

Rutas
- /webhook: lo que llama Meta (GET para verificar, POST con los mensajes).
- /privacidad: la política de datos, que Meta exige para publicar la app y el chat enlaza al pedir autorización.
- /: «El asistente está en línea», para comprobar que el servicio corre.

Variables de entorno (en Cloud Run)
- WHATSAPP_TOKEN, WHATSAPP_PHONE_ID, WHATSAPP_VERIFY_TOKEN y WHATSAPP_APP_SECRET: las de la app de Meta del
  proyecto.
- HOJA_URL y HOJA_CUENTA: la hoja de inscritos y el JSON de la cuenta de servicio. Sin ellas, lo inscrito se pierde
  al reiniciar el servidor.
- GEMINI_API_KEY (opcional): con ella responde preguntas libres con IA. MODELO cambia el modelo.
- ADMIN_TELEFONOS (opcional): números, separados por comas y con indicativo (573001112233), que pueden escribir
  «resumen» para ver la tracción.
- PRECIO_GRAMO (opcional): precio de referencia del gramo de oro en pesos para la simulación (400000 por defecto);
  los demás minerales se simulan con el precio que escribe la persona.
- MAX_MENSAJES_DIA (opcional): respuestas con IA al día entre todas las personas (300 por defecto).
- SAL_TELEFONOS (opcional): una frase al azar para disfrazar los teléfonos en la memoria del servidor.
- VIDEO_PITCH (opcional): el enlace del video de un minuto que manda «Saber más de nosotros». Por defecto, la
  página del video en GitHub Pages (https://quilate.com.co/video/).
- URL_PUBLICA y POLITICA_URL (opcionales): el servidor las deduce de su propia dirección.
- WHATSAPP_WABA_ID (opcional): el identificador de la cuenta de WhatsApp Business. Al arrancar, el servidor
  conecta la app con las cuentas que ve su token, porque sin esa conexión Meta comprueba el webhook y manda
  las pruebas del panel, pero no los mensajes reales. Esta variable solo hace falta si el token no muestra la cuenta.

En Cloud Run va con una sola instancia (--max-instances 1): las conversaciones y los topes diarios viven en la memoria del
servidor. Con varias se mezclarían, y un abuso subiría la cuenta. Las claves van en Secret Manager (--set-secrets).

Uso local: python3 -m bot.whatsapp
"""
import hashlib
import hmac
import json
import os
import re
import threading
import urllib.error
import urllib.request
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from . import textos as T
from .flujo import Asistente, salida_texto
from .hoja import RegistroEnMemoria, conectar
from .reparto import PRECIO_GRAMO

RAIZ = Path(__file__).resolve().parents[1]
API = "https://graph.facebook.com/v25.0"
PRIVACIDAD = RAIZ / "docs" / "privacidad.html"
IGNORADOS = {"reaction", "system"}  # una reacción con emoji no necesita respuesta
MAX_CUERPO = 1_000_000  # lo máximo que se acepta en un aviso, en bytes
ESPERA = 20  # segundos que una conexión puede pasar callada antes de cerrarla

# Van en todas las respuestas: el navegador no adivina el tipo de archivo, no muestra estas páginas dentro de otra,
# entra siempre por HTTPS y no carga nada que no sea de este servidor. La política de datos no usa programas.
CABECERAS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Strict-Transport-Security": "max-age=31536000",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; "
                               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
}


# ---------------------------------------------------------------- lo que llega de Meta
def firma_valida(cuerpo, firma, secreto):
    """Meta firma cada aviso con la clave secreta de la app (encabezado X-Hub-Signature-256)."""
    if not secreto or not firma or not firma.startswith("sha256="):
        return False
    esperada = hmac.new(secreto.encode(), cuerpo, hashlib.sha256).hexdigest()
    # En bytes: una firma inventada con tildes u otros símbolos se rechaza en vez de causar un error
    return hmac.compare_digest(esperada.encode(), firma[len("sha256="):].encode("utf-8", "replace"))


def mensajes_de(payload):
    """Los mensajes que trae un aviso de Meta, con el botón u opción que tocó la persona si fue eso.
    Los avisos de estado (enviado, entregado, leído) no traen mensajes."""
    salida = []
    for entrada in payload.get("entry") or []:
        for cambio in entrada.get("changes") or []:
            valor = cambio.get("value") or {}
            nombres = {c.get("wa_id"): ((c.get("profile") or {}).get("name") or "") for c in valor.get("contacts") or []}
            for m in valor.get("messages") or []:
                tipo, texto, rid = m.get("type"), "", ""
                if tipo == "text":
                    texto = (m.get("text") or {}).get("body", "")
                elif tipo == "interactive":
                    i = m.get("interactive") or {}
                    r = i.get("button_reply") or i.get("list_reply") or {}
                    rid, texto = r.get("id", ""), r.get("title", "")
                elif tipo == "button":
                    b = m.get("button") or {}
                    rid, texto = b.get("payload", ""), b.get("text", "")
                salida.append({"id": m.get("id"), "de": m.get("from"), "tipo": tipo, "texto": texto,
                               "id_respuesta": rid, "nombre": nombres.get(m.get("from"), "")})
    return [m for m in salida if m["id"] and m["de"]]


# ---------------------------------------------------------------- lo que sale hacia la persona
def cuerpo_api(telefono, s):
    """Una salida del asistente convertida en el cuerpo que pide la API de WhatsApp."""
    base = {"messaging_product": "whatsapp", "recipient_type": "individual", "to": telefono}
    if s["tipo"] == "botones":
        return {**base, "type": "interactive", "interactive": {
            "type": "button", "body": {"text": s["texto"][:1024]},
            "action": {"buttons": [{"type": "reply", "reply": {"id": i, "title": titulo[:20]}}
                                   for i, titulo in s["botones"][:3]]}}}
    if s["tipo"] == "lista":
        filas = []
        for i, titulo, descripcion in s["filas"][:10]:
            fila = {"id": i, "title": titulo[:24]}
            if descripcion:
                fila["description"] = descripcion[:72]
            filas.append(fila)
        return {**base, "type": "interactive", "interactive": {
            "type": "list", "body": {"text": s["texto"][:1024]},
            "action": {"button": s["boton"][:20], "sections": [{"title": s.get("seccion", T.SECCION)[:24], "rows": filas}]}}}
    if s["tipo"] == "enlace":
        # Un botón que abre la dirección, sin mostrarla en el texto
        return {**base, "type": "interactive", "interactive": {
            "type": "cta_url", "body": {"text": s["texto"][:1024]},
            "action": {"name": "cta_url", "parameters": {"display_text": s["boton"][:20], "url": s["url"]}}}}
    # Con un enlace, WhatsApp muestra la vista previa de la página (imagen y título)
    return {**base, "type": "text", "text": {"body": s["texto"][:4096], "preview_url": "https://" in s["texto"]}}


def _publicar(cuerpo, token, phone_id, api=API, tiempo=15):
    pedido = urllib.request.Request(f"{api}/{phone_id}/messages", data=json.dumps(cuerpo).encode(), method="POST",
                                    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=tiempo) as r:
        return r.status


def enviar_por_whatsapp(telefono, salida, token, phone_id, api=API, publicar=None):
    """Manda una salida. Si Meta rechaza el botón con enlace, la manda como texto con la dirección al final."""
    publicar = publicar or _publicar
    try:
        return publicar(cuerpo_api(telefono, salida), token, phone_id, api)
    except urllib.error.HTTPError as error:
        if salida.get("tipo") != "enlace":
            raise
        print(f"El botón con enlace no salió ({motivo(error)}); lo mando como texto.")
        texto = {"tipo": "texto", "texto": f"{salida['texto']}\n{salida['url']}"}
        return publicar(cuerpo_api(telefono, texto), token, phone_id, api)


def marcar_leido(id_mensaje, token, phone_id, api=API):
    """Los dos chulos azules y el «escribiendo…», que se quita al responder o a los 25 segundos."""
    return _publicar({"messaging_product": "whatsapp", "status": "read", "message_id": id_mensaje,
                      "typing_indicator": {"type": "text"}}, token, phone_id, api)


def motivo(error):
    """Qué falló, sin teléfonos ni textos: el código HTTP y el mensaje de error de Meta."""
    if isinstance(error, urllib.error.HTTPError):
        try:
            detalle = json.loads(error.read() or b"{}").get("error") or {}
            return f"HTTP {error.code}: {detalle.get('message', '')} (código {detalle.get('code', '?')})"[:200]
        except Exception:
            return f"HTTP {error.code}"
    return type(error).__name__


# ---------------------------------------------------------------- la conexión con la cuenta de WhatsApp
def _graph(ruta, token=None, api=API, metodo="GET", tiempo=15):
    """Una llamada a la Graph API de Meta. Devuelve el JSON de la respuesta."""
    cabeceras = {"Authorization": f"Bearer {token}"} if token else {}
    pedido = urllib.request.Request(f"{api}/{ruta}", data=b"" if metodo == "POST" else None, method=metodo,
                                    headers=cabeceras)
    with urllib.request.urlopen(pedido, timeout=tiempo) as r:
        return json.loads(r.read() or b"{}")


def conectar_cuentas(token, app_secret, extra=(), graph=None, api=API):
    """Suscribe la app a las cuentas de WhatsApp Business que ve el token (POST /{cuenta}/subscribed_apps).

    Sin esa suscripción, Meta comprueba el webhook y manda las pruebas del panel, pero no le pasa a la app los
    mensajes reales que llegan al número. Las cuentas salen de debug_token (granular_scopes) y de 'extra'.
    Nunca lanza errores: escribe en los registros qué hizo, sin claves. Devuelve las cuentas conectadas."""
    graph = graph or _graph
    cuentas, app_id = {str(c).strip() for c in extra if str(c).strip()}, None
    try:
        app_id = str(graph("app", token=token, api=api)["id"])
        datos = graph("debug_token?" + urlencode({"input_token": token, "access_token": f"{app_id}|{app_secret}"}),
                      api=api).get("data", {})
        for permiso in datos.get("granular_scopes", []):
            if str(permiso.get("scope", "")).startswith("whatsapp_business"):
                cuentas.update(str(c) for c in permiso.get("target_ids", []))
    except Exception as error:
        print(f"No se pudo revisar qué cuentas de WhatsApp ve el token: {motivo(error)}")
    if not cuentas:
        print("El token no muestra ninguna cuenta de WhatsApp. Revisa que quilate-servidor tenga asignada la cuenta "
              "o pon su identificador en WHATSAPP_WABA_ID.")
        return []
    conectadas = []
    for cuenta in sorted(cuentas):
        try:
            ya = graph(f"{cuenta}/subscribed_apps", token=token, api=api).get("data", [])
            if app_id and any(str((a.get("whatsapp_business_api_data") or {}).get("id")) == app_id for a in ya):
                print(f"La cuenta de WhatsApp …{cuenta[-4:]} ya estaba conectada con la app.")
                conectadas.append(cuenta)
                continue
        except Exception as error:
            print(f"No se pudo consultar la cuenta de WhatsApp …{cuenta[-4:]}: {motivo(error)}")
        try:
            graph(f"{cuenta}/subscribed_apps", token=token, api=api, metodo="POST")
            print(f"Conecté la app con la cuenta de WhatsApp …{cuenta[-4:]}: desde ahora le llegan los mensajes.")
            conectadas.append(cuenta)
        except Exception as error:
            print(f"No se pudo conectar la cuenta de WhatsApp …{cuenta[-4:]}: {motivo(error)}")
    return conectadas


# ---------------------------------------------------------------- el canal
class Canal:
    """Recibe los avisos de Meta, atiende cada mensaje una sola vez y en orden por persona, y manda las salidas.
    'enviar(telefono, salida)' y 'leer(id)' son falsos en las pruebas: no sale nada a internet."""

    def __init__(self, asistente, enviar, leer=None, politica_url=""):
        self.asistente, self.enviar, self.leer = asistente, enviar, leer
        self._politica_fija = politica_url
        self._candado = threading.Lock()
        self._candados = {}
        self._vistos = OrderedDict()  # Meta puede repetir un aviso: cada mensaje se atiende una vez

    def fijar_direccion(self, host):
        """Con la dirección pública del servidor arma el enlace de la política de datos."""
        if not host or not re.fullmatch(r"[A-Za-z0-9.\-:]+", host):
            return
        if not self.asistente.politica_url:
            self.asistente.politica_url = self._politica_fija or "https://" + host + "/privacidad"

    def recibir(self, payload):
        atendidos = 0
        for m in mensajes_de(payload):
            with self._candado:
                if m["id"] in self._vistos:
                    continue
                self._vistos[m["id"]] = True
                while len(self._vistos) > 5000:
                    self._vistos.popitem(last=False)
            self.atender_mensaje(m)
            atendidos += 1
        return atendidos

    def atender_mensaje(self, m):
        if m["tipo"] in IGNORADOS:
            return
        clave = self.asistente.clave(m["de"])
        with self._candado:
            candado = self._candados.setdefault(clave, threading.Lock())
        with candado:
            self._leer(m["id"])
            try:
                salidas = self.asistente.atender(m["de"], m)
            except Exception as error:
                print(f"No se pudo atender un mensaje: {type(error).__name__}")
                salidas = [salida_texto(T.ERROR)]
            for s in salidas:
                self._mandar(m["de"], s)

    def _mandar(self, telefono, salida):
        try:
            self.enviar(telefono, salida)
        except Exception as error:
            print(f"No se pudo enviar un mensaje ({salida['tipo']}): {motivo(error)}")

    def _leer(self, id_mensaje):
        if not self.leer:
            return
        try:
            self.leer(id_mensaje)
        except Exception as error:
            print(f"No se pudo marcar como leído: {motivo(error)}")


# ---------------------------------------------------------------- el servidor
def crear_servidor(canal, verify_token, app_secret, puerto, privacidad=PRIVACIDAD):
    class Manejador(BaseHTTPRequestHandler):
        timeout = ESPERA

        def version_string(self):  # sin decir qué programa ni qué versión corre
            return "Quilate"

        def end_headers(self):
            for nombre, valor in CABECERAS.items():
                self.send_header(nombre, valor)
            super().end_headers()

        def do_HEAD(self):
            self.do_GET(cuerpo=False)

        def do_GET(self, cuerpo=True):
            url = urlparse(self.path)
            if url.path == "/webhook":
                q = parse_qs(url.query)
                token = q.get("hub.verify_token", [""])[0]
                if (q.get("hub.mode", [""])[0] == "subscribe" and verify_token
                        and hmac.compare_digest(token.encode(), verify_token.encode())):
                    return self._responder(200, q.get("hub.challenge", [""])[0], cuerpo=cuerpo)
                return self._responder(403, "token incorrecto", cuerpo=cuerpo)
            if url.path == "/privacidad" and Path(privacidad).exists():
                return self._archivo(Path(privacidad), "text/html; charset=utf-8", cuerpo)
            if url.path in ("/", "/salud"):
                return self._responder(200, "Mary está en línea", cuerpo=cuerpo)
            return self._responder(404, "", cuerpo=cuerpo)

        def do_POST(self):
            if urlparse(self.path).path != "/webhook":
                return self._responder(404, "")
            largo = self.headers.get("Content-Length") or "0"
            if not re.fullmatch(r"[0-9]{1,15}", largo):  # un tamaño negativo haría leer sin límite
                return self._responder(400, "")
            if int(largo) > MAX_CUERPO:
                return self._responder(413, "")
            datos = self.rfile.read(int(largo))
            if not firma_valida(datos, self.headers.get("X-Hub-Signature-256", ""), app_secret):
                return self._responder(401, "firma inválida")
            try:
                payload = json.loads(datos)
            except (ValueError, RecursionError):
                return self._responder(400, "")
            if not isinstance(payload, dict):
                return self._responder(400, "")
            canal.fijar_direccion(self.headers.get("Host", ""))
            # Se atiende antes de contestar a Meta: así Cloud Run no frena el trabajo. Si Meta repite el aviso,
            # el mensaje repetido se reconoce y no se responde dos veces.
            try:
                canal.recibir(payload)
            except Exception as error:
                print(f"No se pudo leer un aviso de Meta: {type(error).__name__}")
                return self._responder(500, "")
            self._responder(200, "ok")

        def _archivo(self, ruta, tipo, cuerpo=True):
            datos = ruta.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(datos)))
            self.send_header("Cache-Control", "public, max-age=3600")
            self.end_headers()
            if cuerpo:
                self.wfile.write(datos)

        def _responder(self, codigo, texto, cuerpo=True):
            datos = texto.encode()
            self.send_response(codigo)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(datos)))
            self.end_headers()
            if cuerpo:
                self.wfile.write(datos)

        def log_message(self, *args):  # no se guardan rutas ni parámetros
            pass

    return ThreadingHTTPServer(("", puerto), Manejador)


def main():
    requeridas = ["WHATSAPP_TOKEN", "WHATSAPP_PHONE_ID", "WHATSAPP_VERIFY_TOKEN", "WHATSAPP_APP_SECRET"]
    faltan = [v for v in requeridas if not os.environ.get(v)]
    if faltan:
        print("Faltan estas variables: " + ", ".join(faltan))
        return 2
    token, phone_id = os.environ["WHATSAPP_TOKEN"], os.environ["WHATSAPP_PHONE_ID"]
    # En segundo plano, para que el servidor arranque sin esperar a Meta
    threading.Thread(target=conectar_cuentas, daemon=True,
                     args=(token, os.environ["WHATSAPP_APP_SECRET"], (os.environ.get("WHATSAPP_WABA_ID") or "").split(","))).start()

    ia = None
    clave = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if clave:
        from .ia import MODELO, crear_ia
        ia = crear_ia(clave, os.environ.get("MODELO") or MODELO)

    registro = None
    if os.environ.get("HOJA_URL") and os.environ.get("HOJA_CUENTA"):
        try:
            registro = conectar(os.environ["HOJA_URL"], os.environ["HOJA_CUENTA"])
        except Exception as error:
            print(f"No se pudo abrir la hoja de inscritos: {type(error).__name__}")
    if registro is None:
        print("ATENCIÓN: sin hoja de inscritos. Lo que se inscriba se pierde al reiniciar el servidor.")
        registro = RegistroEnMemoria()

    asistente = Asistente(registro, ia, pitch_url=os.environ.get("VIDEO_PITCH") or T.VIDEO_PITCH,
                          precio=int(os.environ.get("PRECIO_GRAMO") or PRECIO_GRAMO),
                          admins=(os.environ.get("ADMIN_TELEFONOS") or "").split(","),
                          sal=os.environ.get("SAL_TELEFONOS"),
                          max_ia_al_dia=int(os.environ.get("MAX_MENSAJES_DIA") or 300))
    canal = Canal(asistente,
                  enviar=lambda telefono, salida: enviar_por_whatsapp(telefono, salida, token, phone_id),
                  leer=lambda id_mensaje: marcar_leido(id_mensaje, token, phone_id),
                  politica_url=os.environ.get("POLITICA_URL", ""))
    publica = (os.environ.get("URL_PUBLICA") or "").replace("https://", "").strip("/")
    if publica:
        canal.fijar_direccion(publica)
    puerto = int(os.environ.get("PORT") or 8080)
    print(f"Mary escucha en el puerto {puerto} ({'con IA' if ia else 'sin IA'}, "
          f"{'sin hoja' if isinstance(registro, RegistroEnMemoria) else 'con hoja'}).")
    crear_servidor(canal, os.environ["WHATSAPP_VERIFY_TOKEN"], os.environ["WHATSAPP_APP_SECRET"], puerto).serve_forever()


if __name__ == "__main__":
    raise SystemExit(main())
