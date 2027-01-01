"""Dónde quedan los inscritos: una hoja de Google Sheets con tres pestañas.

- inscritos: una fila por persona que se inscribe al piloto, con su autorización de datos.
- mensajes: lo que le dejan al equipo.
- solicitudes: pedidos de borrar datos (Ley 1581 de 2012).

La hoja es el tablero de tracción: se abre en Google Sheets, Excel o Power BI. Con una regla de notificación
(Herramientas > Reglas de notificación) llega un correo cada vez que alguien se inscribe.

Si cambian las columnas de una pestaña (por ejemplo, cuando el formulario pasó de gramos de oro a ventas en pesos
de cualquier mineral), la pestaña vieja se guarda con otro nombre, «inscritos hasta 2026-12-07», y se crea una
nueva con el encabezado nuevo: nada se borra ni queda en la columna equivocada.

Se configura con dos variables de Cloud Run:
- HOJA_URL: el enlace de la hoja.
- HOJA_CUENTA: el contenido del archivo JSON de la cuenta de servicio, que debe tener acceso de editor a la hoja.
"""
import json
import re
import threading
from collections import Counter
from datetime import datetime, timedelta, timezone

COLUMNAS = {
    "inscritos": ["fecha", "telefono", "nombre", "perfil", "mineral", "municipio", "pago", "venta_mes", "negado",
                  "credito_para", "asociados", "compra_mes", "origen_util", "atiende_mineros", "requisitos",
                  "interes", "experiencia", "entidad", "aporte", "autorizacion", "canal"],
    "mensajes": ["fecha", "telefono", "nombre", "mensaje", "autorizacion"],
    "solicitudes": ["fecha", "telefono", "tipo", "estado"],
}
PERFILES_MINEROS = {"Minero con título", "Minero en formalización", "Barequero o subsistencia",
                    "Asociación o cooperativa"}


def celda(valor):
    """El texto de una celda. Si la hoja se descarga y se abre en Excel, lo que empieza por =, +, - o @ se ejecuta como
    fórmula; con un apóstrofo adelante queda como texto. Los números y los teléfonos no cambian."""
    texto = "" if valor is None else str(valor)
    if re.match(r"[=+\-@\t\r]", texto) and not re.fullmatch(r"[+\-]?[\d\s.,()\-]+", texto):
        return "'" + texto
    return texto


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
    """Las tres pestañas de una hoja de Google (gspread). Si falta una pestaña, la crea con su encabezado; si su
    encabezado ya no coincide con las columnas, la guarda con otro nombre y crea una nueva."""

    def __init__(self, libro, hoy=None):
        self.libro = libro
        self.hoy = hoy or datetime.now(timezone(timedelta(hours=-5))).date().isoformat()
        self._candado = threading.Lock()
        self._pestañas = {}
        for nombre, columnas in COLUMNAS.items():
            self._pestañas[nombre] = self._abrir(nombre, columnas)

    def _nueva(self, nombre, columnas):
        hoja = self.libro.add_worksheet(title=nombre, rows=1000, cols=len(columnas))
        hoja.append_row(columnas, value_input_option="RAW")
        return hoja

    def _abrir(self, nombre, columnas):
        try:
            hoja = self.libro.worksheet(nombre)
        except Exception:
            return self._nueva(nombre, columnas)
        encabezado = [str(c).strip() for c in hoja.row_values(1)]
        if not any(encabezado):
            hoja.append_row(columnas, value_input_option="RAW")
            return hoja
        if encabezado[:len(columnas)] != columnas:
            self._guardar_aparte(hoja, nombre)
            print(f"La pestaña «{nombre}» tenía otras columnas: quedó guardada aparte y se creó una nueva.")
            return self._nueva(nombre, columnas)
        return hoja

    def _guardar_aparte(self, hoja, nombre):
        titulo = f"{nombre} hasta {self.hoy}"
        for n in range(2, 12):
            try:
                hoja.update_title(titulo)
                return
            except Exception:
                titulo = f"{nombre} hasta {self.hoy} ({n})"
        raise RuntimeError(f"No se pudo renombrar la pestaña «{nombre}»")

    def agregar(self, pestaña, datos):
        fila = [celda(datos.get(c)) for c in COLUMNAS[pestaña]]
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
    minerales = Counter(str(f.get("mineral")) for f in inscritos if f.get("mineral"))
    if minerales:
        lineas += ["", "Por mineral:"] + [f"• {m}: {n}" for m, n in minerales.most_common()]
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
