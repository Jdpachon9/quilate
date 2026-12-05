"""Dónde quedan los inscritos: una hoja de Google Sheets con tres pestañas.

- inscritos: una fila por persona que se inscribe al piloto, con su autorización de datos.
- mensajes: lo que le dejan al equipo.
- solicitudes: pedidos de borrar datos (Ley 1581 de 2012).

La hoja es el tablero de tracción: se abre en Google Sheets, Excel o Power BI. Con una regla de notificación
(Herramientas > Reglas de notificación) llega un correo cada vez que alguien se inscribe.

Se configura con dos variables de Cloud Run:
- HOJA_URL: el enlace de la hoja.
- HOJA_CUENTA: el contenido del archivo JSON de la cuenta de servicio, que debe tener acceso de editor a la hoja.
"""
import json
import threading
from collections import Counter

COLUMNAS = {
    "inscritos": ["fecha", "telefono", "nombre", "perfil", "municipio", "pago", "gramos_mes", "negado",
                  "credito_para", "asociados", "compra_mes", "origen_util", "atiende_mineros", "requisitos",
                  "interes", "experiencia", "entidad", "aporte", "autorizacion", "canal"],
    "mensajes": ["fecha", "telefono", "nombre", "mensaje", "autorizacion"],
    "solicitudes": ["fecha", "telefono", "tipo", "estado"],
}
PERFILES_MINEROS = {"Minero con título", "Minero en formalización", "Barequero o subsistencia",
                    "Asociación o cooperativa"}


class RegistroEnMemoria:
    """Para las pruebas y para correr en el computador. En Cloud Run sin hoja, lo inscrito se pierde al reiniciar."""

    def __init__(self):
        self.filas = {pestaña: [] for pestaña in COLUMNAS}
        self._candado = threading.Lock()

    def agregar(self, pestaña, datos):
        with self._candado:
            self.filas[pestaña].append({c: datos.get(c, "") for c in COLUMNAS[pestaña]})

    def leer(self, pestaña):
        with self._candado:
            return list(self.filas[pestaña])


class RegistroEnHoja:
    """Las tres pestañas de una hoja de Google (gspread). Si falta una pestaña, la crea con su encabezado."""

    def __init__(self, libro):
        self.libro = libro
        self._candado = threading.Lock()
        self._pestañas = {}
        for nombre, columnas in COLUMNAS.items():
            self._pestañas[nombre] = self._abrir(nombre, columnas)

    def _abrir(self, nombre, columnas):
        try:
            hoja = self.libro.worksheet(nombre)
        except Exception:
            hoja = self.libro.add_worksheet(title=nombre, rows=1000, cols=len(columnas))
        if not any(hoja.row_values(1)):
            hoja.append_row(columnas, value_input_option="RAW")
        return hoja

    def agregar(self, pestaña, datos):
        fila = [str(datos.get(c, "") if datos.get(c) is not None else "") for c in COLUMNAS[pestaña]]
        with self._candado:
            self._pestañas[pestaña].append_row(fila, value_input_option="RAW")

    def leer(self, pestaña):
        with self._candado:
            return self._pestañas[pestaña].get_all_records()


def conectar(url, cuenta):
    """Abre la hoja con la cuenta de servicio. 'cuenta' es el JSON como texto."""
    import gspread  # solo hace falta en Cloud Run con la hoja configurada

    datos = json.loads(cuenta) if isinstance(cuenta, str) else dict(cuenta)
    return RegistroEnHoja(gspread.service_account_from_dict(datos).open_by_url(url))


def _porcentaje(parte, total):
    return f"{round(100 * parte / total)} %" if total else "0 %"


def resumen(inscritos, mensajes=()):
    """El mensaje de tracción que recibe el administrador al escribir «resumen»."""
    total = len(inscritos)
    if not total:
        return "*Resumen del piloto*\nTodavía no hay inscritos."
    perfiles = Counter(str(f.get("perfil") or "Sin perfil") for f in inscritos)
    lineas = ["*Resumen del piloto*", f"Inscritos: *{total}*"]
    lineas += [f"• {p}: {n}" for p, n in perfiles.most_common()]
    mineros = [f for f in inscritos if f.get("perfil") in PERFILES_MINEROS]
    if mineros:
        efectivo = sum(1 for f in mineros if f.get("pago") in ("Efectivo", "Los dos"))
        negado = sum(1 for f in mineros if f.get("negado") == "Sí")
        respondieron_pago = sum(1 for f in mineros if f.get("pago"))
        respondieron_negado = sum(1 for f in mineros if f.get("negado"))
        lineas += ["", f"Entre los {len(mineros)} mineros y asociaciones:"]
        if respondieron_pago:
            lineas.append(f"• Cobran en efectivo, todo o parte: {efectivo} de {respondieron_pago} "
                          f"({_porcentaje(efectivo, respondieron_pago)})")
        if respondieron_negado:
            lineas.append(f"• Les han negado cuenta o crédito: {negado} de {respondieron_negado} "
                          f"({_porcentaje(negado, respondieron_negado)})")
        usos = Counter(f.get("credito_para") for f in mineros if f.get("credito_para"))
        if usos:
            lineas.append("• Usarían el crédito en: " + ", ".join(f"{u.lower()} ({n})" for u, n in usos.most_common()))
        asociados = sum(int(f.get("asociados") or 0) for f in mineros if str(f.get("asociados") or "").isdigit())
        if asociados:
            lineas.append(f"• Mineros que representan las asociaciones inscritas: {asociados}")
    if mensajes:
        lineas += ["", f"Mensajes para el equipo: {len(mensajes)}"]
    return "\n".join(lineas)
