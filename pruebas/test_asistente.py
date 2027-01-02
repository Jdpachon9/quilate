"""Pruebas del asistente de WhatsApp: webhook y firma de Meta, inscripción por perfil, simulación de cualquier
mineral, preguntas frecuentes, IA con control de cifras, límites, datos personales, la hoja, el resumen del
administrador y el servidor completo.

No sale nada a internet: el envío a WhatsApp, la hoja y la IA son falsos. Lo que responden no es un resultado del
asistente, solo comprueba que el canal funciona.
Uso: python3 -m unittest discover -s pruebas
"""
import contextlib
import hashlib
import hmac
import io
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from bot import textos as T  # noqa: E402
from bot.flujo import Asistente, campos, elegir, enlace_app, nombre_de, normal  # noqa: E402
from bot.hoja import COLUMNAS, RegistroEnHoja, RegistroEnMemoria, resumen  # noqa: E402
from bot.ia import cifras_ok, limpiar  # noqa: E402
from bot.minerales import DESCRIPCIONES, EN_WHATSAPP, MINERALES  # noqa: E402
from bot.reparto import (cantidad_en_pregunta, gramos_en_pregunta, leer_gramos, leer_pesos, repartir,  # noqa: E402
                         texto_simulacion)
from bot.whatsapp import (Canal, conectar_cuentas, crear_servidor, cuerpo_api, enviar_por_whatsapp,  # noqa: E402
                          firma_valida, mensajes_de)

TEL = "573001112233"
OTRO = "573009998877"
ADMIN = "573005556677"
LUNES_9AM = 1_764_597_600.0  # lunes 1 de diciembre de 2025, 9:00 a. m. en Colombia


class Reloj:
    def __init__(self, segundos=LUNES_9AM):
        self.segundos = segundos

    def __call__(self):
        return self.segundos


def asistente(**kw):
    kw.setdefault("registro", RegistroEnMemoria())
    kw.setdefault("reloj", Reloj())
    kw.setdefault("politica_url", "https://proyecto.example/privacidad")
    kw.setdefault("pitch_url", "https://proyecto.example/video/")
    kw.setdefault("sal", "sal-de-prueba")
    return Asistente(**kw)


def txt(a, texto, tel=TEL, nombre="Ana"):
    return a.atender(tel, {"tipo": "text", "texto": texto, "nombre": nombre})


def toca(a, rid, titulo="", tel=TEL):
    return a.atender(tel, {"tipo": "interactive", "texto": titulo, "id_respuesta": rid})


def textos_de(salidas):
    return " ".join(s.get("texto", "") for s in salidas)


def ultima(salidas):
    return salidas[-1] if salidas else {}


class Textos(unittest.TestCase):
    def test_limites_de_whatsapp(self):
        minerales = [(c, MINERALES[c]["nombre"], DESCRIPCIONES[c]) for c in EN_WHATSAPP]
        listas = [T.MENU, T.PERFILES, T.FAQ_LISTA, minerales]
        listas += [q["lista"] for qs in T.PREGUNTAS.values() for q in qs if q.get("lista")]
        for filas in listas:
            self.assertLessEqual(len(filas), 10)
            for i, titulo, descripcion in filas:
                self.assertLessEqual(len(titulo), 24, titulo)
                self.assertLessEqual(len(descripcion), 72, descripcion)
                self.assertLessEqual(len(i), 200)
        grupos = [T.BOTONES_AUTORIZACION, T.BOTONES_SIM_TIPO, T.BOTONES_SIM_CREDITO, T.BOTONES_NO_SE, T.BOTONES_DESPUES,
                  T.BOTONES_DESPUES_SIM, T.BOTONES_DESPUES_SIM_INSCRITO, T.BOTONES_DESPUES_COMO, T.BOTONES_DESPUES_NOSOTROS,
                  T.BOTONES_FIN_MINERO, T.BOTONES_FIN_ALIADO, T.BOTONES_MENU]
        grupos += [q["botones"] for qs in T.PREGUNTAS.values() for q in qs if q.get("botones")]
        for botones in grupos:
            self.assertLessEqual(len(botones), 3)
            for _, titulo in botones:
                self.assertLessEqual(len(titulo), 20, titulo)
        for boton in [T.MENU_BOTON, T.PERFIL_BOTON, T.FAQ_BOTON, T.SIM_MINERAL_BOTON, "Elegir", T.APP_BOTON,
                      T.APP_BOTON_GENERAL]:
            self.assertLessEqual(len(boton), 20)
        cuerpos = [T.BIENVENIDA, T.OTRA_VEZ, T.NOSOTROS, T.COMO, T.AUTORIZACION.format(politica="https://x.co/privacidad"),
                   T.AUTORIZACION_EQUIPO.format(politica="https://x.co/privacidad"), T.APP_MINERO, T.APP_ALIADO,
                   T.APP_GENERAL] + list(T.FAQ.values())
        for cuerpo in cuerpos:
            self.assertLessEqual(len(cuerpo), 1024)
        for mineral, m in MINERALES.items():
            for c in (True, False):
                for t in ("titular", "barequero"):
                    self.assertLessEqual(len(texto_simulacion(m["maximo"], 999_999_999, c, t, T.SIM_SIN_SUBSISTENCIA,
                                                              mineral)), 1024, mineral)
            for plantilla in (T.SIM_CANTIDAD, T.SIM_CANTIDAD_OTRA_VEZ, T.SIM_CANTIDAD_MUCHO, T.SIM_PRECIO,
                              T.SIM_PRECIO_MUCHO):
                self.assertNotIn("{", plantilla.format(**campos(mineral)))

    def test_preguntas_de_la_simulacion_por_mineral(self):
        self.assertEqual(T.SIM_CANTIDAD.format(**campos("oro")),
                         "¿Cuántos gramos de oro vas a vender? Escribe solo el número, por ejemplo 28.")
        self.assertTrue(T.SIM_CANTIDAD.format(**campos("carbon")).startswith("¿Cuántas toneladas de carbón"))
        self.assertTrue(T.SIM_CANTIDAD.format(**campos("esmeraldas")).startswith("¿Cuántos quilates de esmeralda"))
        self.assertEqual(T.SIM_PRECIO.format(**campos("arenas")),
                         "¿A cuánto te pagan el metro cúbico de arenas y gravas? Escríbeme el valor en pesos.")
        self.assertIn("por una tonelada", T.SIM_PRECIO_MUCHO.format(**campos("carbon")))

    def test_ningun_texto_dice_que_solo_es_oro(self):
        todo = " ".join([T.NOSOTROS, T.COMO, T.FICHA] + list(T.FAQ.values()) + [d for _, _, d in T.MENU])
        for frase in ("minería de oro", "tu oro", "Comprador de oro", "el oro que vendes"):
            self.assertNotIn(frase, todo)

    def test_cada_perfil_tiene_preguntas(self):
        for i, _, _ in T.PERFILES:
            self.assertTrue(T.PREGUNTAS.get(i), i)


class Reparto(unittest.TestCase):
    def test_venta_de_ejemplo_igual_que_la_pagina(self):
        r = repartir(28, 400_000, True, "titular")
        self.assertEqual(round(r["bruto"]), 11_200_000)
        self.assertEqual(round(r["neto"]), 9_072_000)
        self.assertEqual(round(r["fondo"]), 336_000)
        self.assertIn("$ 9.072.000", texto_simulacion(28, 400_000, True, "titular"))

    def test_barequero_sin_fondo_y_con_topes(self):
        r = repartir(10, 400_000, False, "barequero")
        self.assertEqual(r["fondo"], 0)
        self.assertEqual(round(r["neto"]), 3_840_000)
        self.assertIn("en revisión", texto_simulacion(40, tipo="barequero"))
        self.assertIn("no se podría registrar", texto_simulacion(500, tipo="barequero"))
        self.assertNotIn("⚠️", texto_simulacion(30, tipo="barequero"))

    def test_esmeraldas_carbon_y_arenas(self):
        r = repartir(50, 1_000_000, False, "titular", "esmeraldas")
        self.assertEqual(round(r["regalias"]), 750_000)  # 1,5 %
        self.assertEqual(round(r["fondo"]), 1_500_000)
        self.assertEqual(round(r["neto"]), 47_750_000)
        texto = texto_simulacion(50, 1_000_000, False, "titular", mineral="esmeraldas")
        self.assertIn("Por *50 quilates* de esmeralda a $ 1.000.000 el quilate", texto)
        self.assertIn("Regalías (1,5 %)", texto)
        self.assertIn("el precio es el que escribiste", texto)
        carbon = repartir(100, 300_000, True, "barequero", "carbon")  # el carbón no tiene subsistencia
        self.assertEqual(carbon["tasas"], {"regalias": 5, "fondo": 3, "cuota": 12})
        self.assertIn("en revisión", texto_simulacion(51, 1_000_000, tipo="barequero", mineral="esmeraldas"))  # 50 al mes
        self.assertNotIn("⚠️", texto_simulacion(50, 1_000_000, tipo="barequero", mineral="esmeraldas"))
        self.assertIn("no se podría registrar", texto_simulacion(601, 1_000_000, tipo="barequero", mineral="esmeraldas"))
        self.assertIn("120 m³ al mes", texto_simulacion(200, 50_000, tipo="barequero", mineral="arenas"))
        self.assertNotIn("⚠️", texto_simulacion(5_000, 300_000, tipo="titular", mineral="carbon"))

    def test_leer_gramos(self):
        self.assertEqual(leer_gramos("28"), 28)
        self.assertEqual(leer_gramos("28,5 g"), 28.5)
        self.assertEqual(leer_gramos("1.200 gramos"), 1200)
        self.assertEqual(leer_gramos("no sé"), 0)
        self.assertEqual(gramos_en_pregunta("si vendo 50 gramos cuánto me llega"), 50)
        self.assertEqual(gramos_en_pregunta("tengo 3 hijos"), 0)

    def test_leer_pesos(self):
        self.assertEqual(leer_pesos("250000"), 250_000)
        self.assertEqual(leer_pesos("$ 250.000"), 250_000)
        self.assertEqual(leer_pesos("250,000"), 250_000)
        self.assertEqual(leer_pesos("250 mil"), 250_000)
        self.assertEqual(leer_pesos("1,5 millones"), 1_500_000)
        self.assertEqual(leer_pesos("2 millones de pesos"), 2_000_000)
        self.assertEqual(leer_pesos("no sé"), 0)

    def test_cantidad_en_pregunta(self):
        self.assertEqual(cantidad_en_pregunta("si vendo 50 gramos cuánto me llega"), ("oro", 50))
        self.assertEqual(cantidad_en_pregunta("¿y 200 gramos de plata?"), ("plata", 200))
        self.assertEqual(cantidad_en_pregunta("tengo 30 quilates de esmeralda"), ("esmeraldas", 30))
        self.assertEqual(cantidad_en_pregunta("¿cuánto me queda por 40 toneladas de carbón?"), ("carbon", 40))
        self.assertEqual(cantidad_en_pregunta("vendo 100 m3 de arena"), ("arenas", 100))
        self.assertEqual(cantidad_en_pregunta("20 toneladas de no metálicos"), ("no_metalicos", 20))
        self.assertEqual(cantidad_en_pregunta("15 toneladas de cobre"), ("metalicos", 15))
        self.assertEqual(cantidad_en_pregunta("¿el oro de 18 quilates sirve?"), (None, 0))  # la pureza no es cantidad
        self.assertEqual(cantidad_en_pregunta("si vendo 10 toneladas"), (None, 0))  # ¿de qué?
        self.assertEqual(cantidad_en_pregunta("tengo 3 hijos"), (None, 0))


class Utilidades(unittest.TestCase):
    def test_normal_y_elegir(self):
        self.assertEqual(normal("¿Cómo funciona?"), "como funciona")
        ops = [("efectivo", "Efectivo"), ("transferencia", "Transferencia"), ("ambos", "Los dos")]
        self.assertEqual(elegir("2", ops), "transferencia")
        self.assertEqual(elegir("en efectivo", ops), "efectivo")
        self.assertEqual(elegir("los dos", ops), "ambos")
        self.assertIsNone(elegir("9", ops))
        self.assertEqual(elegir("si", T.BOTONES_AUTORIZACION), "autorizo")
        self.assertEqual(elegir("no", T.BOTONES_AUTORIZACION), "no_autorizo")
        self.assertEqual(elegir("no", [("si", "Sí"), ("no", "No"), ("no_pedido", "No he pedido")]), "no")
        self.assertIsNone(elegir("dale", T.BOTONES_AUTORIZACION))  # la autorización tiene que ser expresa
        self.assertIsNone(elegir("si", T.BOTONES_SIM_CREDITO))       # «sí» no es «Sin crédito»
        self.assertEqual(elegir("con credito", T.BOTONES_SIM_CREDITO), "sim_si")

    def test_nombre(self):
        self.assertEqual(nombre_de("maría de los ángeles ruiz"), "María de los Ángeles Ruiz")
        self.assertEqual(nombre_de("  luis   carvajal 123 "), "Luis Carvajal")
        self.assertEqual(nombre_de("1"), "")

    def test_cifras_de_la_ia(self):
        self.assertTrue(cifras_ok("El 75 % de las 118.410 hectáreas no tenía autorización."))
        self.assertTrue(cifras_ok("Son 3 pasos y el piloto dura 12 semanas."))
        self.assertTrue(cifras_ok("Con 50 gramos, toca Simular una venta.", "si vendo 50 gramos"))
        self.assertFalse(cifras_ok("Con 50 gramos te llegan unos 16 millones.", "si vendo 50 gramos"))  # la IA no calcula
        self.assertFalse(cifras_ok("Prestamos hasta 80 millones al 1,2 % mensual."))
        self.assertFalse(cifras_ok("Ya tenemos 350 mineros inscritos."))
        # una cifra de la ficha no sirve con otra clase: «3,8 millones de quilates» no autoriza «3,8 % mensual»
        self.assertTrue(cifras_ok("Las regalías del carbón son del 5 % y las del níquel, del 12 %."))
        self.assertTrue(cifras_ok("Colombia exporta unos 3,8 millones de quilates de esmeralda al año."))
        self.assertFalse(cifras_ok("Te prestamos al 3,8 % mensual."))
        self.assertFalse(cifras_ok("Te llegan 2 millones por la venta."))

    def test_limpiar_formato(self):
        self.assertEqual(limpiar("**Hola**\n- uno\n## Título"), "*Hola*\nuno\nTítulo")


class Inscripcion(unittest.TestCase):
    def test_mary_saluda_con_el_menu(self):
        a = asistente()
        s = txt(a, "Hola, quiero conocer el proyecto")
        self.assertEqual([x["tipo"] for x in s], ["lista"])
        self.assertEqual(s[0]["texto"],
                         "Hola, soy Mary, asistente virtual de Quilate, soluciones financieras para mineros. ¿En qué te puedo ayudar?")
        self.assertEqual(s[0]["filas"][0][:2], ("nosotros", "Saber más de nosotros"))
        otra = txt(a, "hola")
        self.assertEqual([x["tipo"] for x in otra], ["lista"])
        self.assertEqual(otra[0]["texto"], T.OTRA_VEZ)

    def test_saber_mas_de_nosotros_manda_el_enlace_del_video(self):
        a = asistente()
        txt(a, "hola")
        s = toca(a, "nosotros", "Saber más de nosotros")
        self.assertEqual([x["tipo"] for x in s], ["texto", "botones"])
        self.assertIn("https://proyecto.example/video/", s[0]["texto"])
        self.assertIn("Juan David Pachón Moya", s[1]["texto"])
        self.assertIn(T.LINKEDIN, s[1]["texto"])
        self.assertEqual(s[1]["botones"], T.BOTONES_DESPUES_NOSOTROS)
        self.assertIn("/video/", txt(a, "ver el video")[0]["texto"])
        self.assertIn("/video/", txt(a, "¿Quiénes son ustedes?")[0]["texto"])  # sin IA, igual lo encuentra
        toca(a, "menu")
        self.assertIn("/video/", txt(a, "1")[0]["texto"])  # «1» es la primera opción del menú

    def test_el_enlace_del_video_por_defecto_es_github_pages(self):
        a = Asistente(registro=RegistroEnMemoria(), reloj=Reloj(), sal="s")
        a.atender(TEL, {"tipo": "text", "texto": "hola"})
        self.assertIn("https://quilate.com.co/video/",
                      a.atender(TEL, {"tipo": "interactive", "id_respuesta": "nosotros"})[0]["texto"])

    def test_minero_con_titulo_completo_con_botones(self):
        reg = RegistroEnMemoria()
        a = asistente(registro=reg)
        txt(a, "hola")
        s = toca(a, "inscribirme")
        self.assertIn("Ley 1581 de 2012", ultima(s)["texto"])
        self.assertIn("https://proyecto.example/privacidad", ultima(s)["texto"])
        self.assertEqual(ultima(toca(a, "autorizo"))["tipo"], "lista")
        self.assertEqual(ultima(toca(a, "titular"))["texto"], T.NOMBRE)
        self.assertIn("municipio", ultima(txt(a, "luis carvajal"))["texto"])
        mineral = ultima(txt(a, "Ataco, Tolima"))
        self.assertEqual(mineral["texto"], "¿Qué mineral explotas?")
        self.assertEqual([f[1] for f in mineral["filas"][:4]], ["Oro", "Plata o platino", "Esmeraldas u otras gemas", "Carbón"])
        self.assertEqual(ultima(toca(a, "oro"))["botones"][0][1], "Efectivo")
        toca(a, "efectivo")
        toca(a, "v2")
        toca(a, "si")
        fin = toca(a, "capital")
        self.assertIn("Luis", fin[0]["texto"])
        self.assertIn("quedaste inscrito", fin[0]["texto"])
        self.assertEqual(fin[0]["botones"], T.BOTONES_FIN_MINERO)
        app = ultima(fin)
        self.assertEqual((app["tipo"], app["boton"]), ("enlace", T.APP_BOTON))
        self.assertEqual(app["url"], T.PAGINA + "#hola?n=Luis&p=titular&m=oro&v=De%20%245%20a%2020%20millones")
        self.assertNotIn(TEL, app["url"])
        self.assertNotIn("Ataco", app["url"])  # ni el teléfono ni el municipio salen del chat
        fila = reg.leer("inscritos")[0]
        self.assertEqual((fila["nombre"], fila["perfil"], fila["municipio"]), ("Luis Carvajal", "Minero con título", "Ataco, Tolima"))
        self.assertEqual((fila["mineral"], fila["pago"], fila["venta_mes"], fila["negado"], fila["credito_para"]),
                         ("Oro", "Efectivo", "De $5 a 20 millones", "Sí", "Capital de trabajo"))
        self.assertEqual(fila["telefono"], TEL)
        self.assertEqual(fila["autorizacion"], "2025-12-01 09:00")
        self.assertEqual(fila["canal"], "WhatsApp")

    def test_inscripcion_escribiendo_en_vez_de_tocar(self):
        reg = RegistroEnMemoria()
        a = asistente(registro=reg)
        txt(a, "hola")
        txt(a, "2")                 # Inscribirme al piloto, segunda opción del menú
        txt(a, "sí")                # autorizo
        txt(a, "barequero o subsistencia")
        txt(a, "Rosa Elena Díaz")
        lista = txt(a, "Ataco Tolima")
        self.assertNotIn("Carbón", [f[1] for f in ultima(lista)["filas"]])  # el carbón no tiene subsistencia
        txt(a, "esmeraldas")
        txt(a, "transferencia")
        txt(a, "3")                 # De $5 a 15 millones
        txt(a, "no he pedido")
        fin = txt(a, "equipos y maquinaria")
        self.assertIn("Rosa", fin[0]["texto"])
        self.assertEqual(ultima(fin)["url"], T.PAGINA + "#hola?n=Rosa&p=barequero&m=esmeraldas&v=De%20%245%20a%2015%20millones")
        fila = reg.leer("inscritos")[0]
        self.assertEqual((fila["perfil"], fila["mineral"], fila["pago"], fila["venta_mes"], fila["negado"],
                          fila["credito_para"]),
                         ("Barequero o subsistencia", "Esmeraldas u otras gemas", "Transferencia", "De $5 a 15 millones",
                          "No he pedido", "Equipos y maquinaria"))

    def test_asociacion_pide_numero_de_asociados(self):
        reg = RegistroEnMemoria()
        a = asistente(registro=reg)
        txt(a, "hola")
        toca(a, "inscribirme"); toca(a, "autorizo"); toca(a, "asociacion")
        txt(a, "Pedro Cuéllar"); txt(a, "Chaparral, Tolima")
        self.assertEqual(ultima(txt(a, "muchos"))["texto"], T.NUMERO_OTRA_VEZ)
        self.assertEqual(ultima(txt(a, "45 asociados"))["texto"], "¿Qué mineral explotan?")
        toca(a, "carbon"); toca(a, "ambos"); toca(a, "v3"); toca(a, "si"); toca(a, "tramites")
        fila = reg.leer("inscritos")[0]
        self.assertEqual((fila["asociados"], fila["mineral"], fila["venta_mes"]), ("45", "Carbón", "De $100 a 500 millones"))

    def test_aliados_terminan_con_su_propio_mensaje(self):
        for perfil, respuestas in [("comprador", ["esmeraldas", "c2", "si"]),
                                   ("financiera", ["algunos", "Historial de ventas y RUT"]),
                                   ("inversionista", ["cofundar", "Fui oficial de cumplimiento 8 años"]),
                                   ("institucion", ["APMC", "Con datos del distrito"]), ("otro", ["Soy periodista"])]:
            reg = RegistroEnMemoria()
            a = asistente(registro=reg)
            txt(a, "hola"); toca(a, "inscribirme"); toca(a, "autorizo"); toca(a, perfil)
            txt(a, "Ana Lozano"); s = txt(a, "Ibagué")
            for r in respuestas:
                s = toca(a, r) if r.islower() and " " not in r else txt(a, r)
            self.assertIn("Quedaste registrado", s[0]["texto"], perfil)
            self.assertEqual((ultima(s)["tipo"], ultima(s)["texto"]), ("enlace", T.APP_ALIADO), perfil)
            self.assertIn("#hola?n=Ana&p=" + perfil, ultima(s)["url"], perfil)
            self.assertEqual(len(reg.leer("inscritos")), 1, perfil)
            if perfil == "comprador":
                self.assertTrue(ultima(s)["url"].endswith("&m=esmeraldas"))

    def test_enlace_de_la_app(self):
        self.assertEqual(enlace_app("María de los Ángeles Ruiz", "barequero", "oro", "De $2 a 5 millones"),
                         T.PAGINA + "#hola?n=Mar%C3%ADa&p=barequero&m=oro&v=De%20%242%20a%205%20millones")
        self.assertEqual(enlace_app("Ana Lozano", "financiera"), T.PAGINA + "#hola?n=Ana&p=financiera")
        self.assertEqual(enlace_app(), T.PAGINA)
        self.assertEqual(enlace_app("", "titular"), T.PAGINA)

    def test_minero_que_prefiere_no_decir_cuanto_vende(self):
        a = asistente()
        txt(a, "hola"); toca(a, "inscribirme"); toca(a, "autorizo"); toca(a, "titular")
        txt(a, "Jorge Ruiz"); txt(a, "Sogamoso, Boyacá")
        toca(a, "construccion"); toca(a, "efectivo"); toca(a, "nd"); toca(a, "no")
        self.assertEqual(ultima(toca(a, "equipos"))["url"], T.PAGINA + "#hola?n=Jorge&p=titular&m=arenas")

    def test_instalar_la_app_desde_el_menu(self):
        a = asistente()
        txt(a, "hola")
        general = ultima(toca(a, "app"))
        self.assertEqual((general["tipo"], general["boton"], general["url"]),
                         ("enlace", T.APP_BOTON_GENERAL, T.PAGINA))
        self.assertEqual(ultima(txt(a, "Instalar la app"))["tipo"], "enlace")  # escrito, no tocado
        toca(a, "inscribirme"); toca(a, "autorizo"); toca(a, "otro"); txt(a, "Ana Lozano"); txt(a, "Neiva")
        txt(a, "Soy periodista")
        propia = ultima(toca(a, "app"))
        self.assertEqual((propia["boton"], propia["url"]), (T.APP_BOTON, T.PAGINA + "#hola?n=Ana&p=otro"))

    def test_sin_autorizacion_no_guarda_nada(self):
        reg = RegistroEnMemoria()
        a = asistente(registro=reg)
        txt(a, "hola"); toca(a, "inscribirme")
        s = toca(a, "no_autorizo")
        self.assertEqual(s[0]["texto"], T.SIN_AUTORIZACION)
        self.assertEqual(reg.leer("inscritos"), [])

    def test_la_autorizacion_no_acepta_respuestas_ambiguas(self):
        a = asistente()
        txt(a, "hola"); toca(a, "inscribirme")
        s = txt(a, "dale")
        self.assertEqual(s[0]["texto"], T.OPCION_OTRA_VEZ)
        self.assertIn("Ley 1581", ultima(s)["texto"])

    def test_pregunta_en_medio_de_la_inscripcion_y_sigue(self):
        a = asistente()
        txt(a, "hola"); toca(a, "inscribirme"); toca(a, "autorizo"); toca(a, "titular"); txt(a, "Luis Carvajal")
        txt(a, "Ataco, Tolima")
        s = txt(a, "¿y eso del lavado cómo lo controlan?")
        self.assertEqual(s[0]["texto"], T.FAQ["faq_lavado"])
        self.assertEqual(ultima(s)["texto"], "¿Qué mineral explotas?")  # vuelve a la pregunta en curso

    def test_el_contrato_y_la_blockchain_tienen_respuesta(self):
        for pregunta in ("¿y si el comprador no me paga?", "¿usan blockchain?", "¿quién firma el contrato?",
                         "¿necesito bitcoin?"):
            a = asistente()
            txt(a, "hola")
            self.assertEqual(txt(a, pregunta)[0]["texto"], T.FAQ["faq_contrato"], pregunta)

    def test_quien_esta_detras_da_el_fundador(self):
        a = asistente()
        txt(a, "hola")
        s = txt(a, "¿Quién está detrás del proyecto?")
        self.assertEqual(s[0]["texto"], T.FAQ["faq_quien"])
        self.assertIn(T.LINKEDIN, s[0]["texto"])

    def test_menu_y_cancelar_salen_del_flujo(self):
        a = asistente()
        txt(a, "hola"); toca(a, "inscribirme"); toca(a, "autorizo")
        self.assertEqual(ultima(txt(a, "menú"))["texto"], T.MENU_TEXTO)
        toca(a, "inscribirme")  # ya autorizó: va directo al perfil
        s = txt(a, "cancelar")
        self.assertEqual(s[0]["texto"], T.CANCELADO)

    def test_si_la_hoja_falla_lo_dice(self):
        class HojaRota(RegistroEnMemoria):
            def agregar(self, pestaña, datos):
                raise ConnectionError("sin internet")
        a = asistente(registro=HojaRota())
        txt(a, "hola"); toca(a, "inscribirme"); toca(a, "autorizo"); toca(a, "otro"); txt(a, "Ana Lozano")
        txt(a, "Ibagué")
        self.assertEqual(ultima(txt(a, "Quiero ayudar"))["texto"], T.NO_GUARDADO)


class Simulacion(unittest.TestCase):
    def test_simulacion_completa(self):
        a = asistente()
        txt(a, "hola")
        lista = ultima(toca(a, "simular"))
        self.assertEqual((lista["tipo"], lista["texto"], lista["boton"]), ("lista", T.SIM_MINERAL, T.SIM_MINERAL_BOTON))
        self.assertEqual([f[0] for f in lista["filas"]], EN_WHATSAPP)
        self.assertEqual(ultima(toca(a, "oro"))["texto"], T.SIM_TIPO)
        self.assertEqual(ultima(toca(a, "sim_titular"))["texto"], T.SIM_CANTIDAD.format(**campos("oro")))
        self.assertEqual(ultima(txt(a, "muchos"))["texto"], T.SIM_CANTIDAD_OTRA_VEZ.format(**campos("oro")))
        toca_credito = txt(a, "28")  # el oro usa el precio de referencia: no lo pregunta
        self.assertEqual(ultima(toca_credito)["texto"], T.SIM_CREDITO)
        r = ultima(toca(a, "sim_si"))
        self.assertIn("$ 9.072.000", r["texto"])
        self.assertIn("subcuenta", r["texto"])
        self.assertEqual(r["botones"], T.BOTONES_DESPUES_SIM)

    def test_simulacion_de_esmeraldas_pregunta_el_precio(self):
        a = asistente()
        txt(a, "hola")
        toca(a, "simular")
        txt(a, "esmeralda")               # escrita en vez de tocada
        toca(a, "sim_titular")
        self.assertEqual(ultima(txt(a, "50"))["texto"], T.SIM_PRECIO.format(**campos("esmeraldas")))
        self.assertEqual(ultima(txt(a, "no sé"))["texto"], T.SIM_PRECIO_OTRA_VEZ)
        self.assertIn("por un quilate", ultima(txt(a, "5000 millones"))["texto"])
        self.assertEqual(ultima(txt(a, "1 millón"))["texto"], T.SIM_CREDITO)
        r = ultima(toca(a, "sim_no"))["texto"]
        self.assertIn("Por *50 quilates* de esmeralda a $ 1.000.000 el quilate", r)
        self.assertIn("Regalías (1,5 %): − $ 750.000", r)
        self.assertIn("*Te llegan $ 47.750.000*", r)

    def test_carbon_no_pregunta_como_trabaja(self):
        a = asistente()
        txt(a, "hola")
        toca(a, "simular")
        self.assertEqual(ultima(toca(a, "carbon"))["texto"], T.SIM_CANTIDAD.format(**campos("carbon")))
        self.assertIn("en esta simulación llego hasta 100.000 toneladas", ultima(txt(a, "200000"))["texto"].lower())
        txt(a, "30"); txt(a, "300 mil")
        r = ultima(toca(a, "sim_no"))["texto"]
        self.assertIn("Regalías (5 %)", r)
        self.assertIn("Fondo de cierre (3 %)", r)

    def test_pregunta_con_gramos_arranca_la_simulacion(self):
        a = asistente()
        txt(a, "hola")
        s = txt(a, "si vendo 40 gramos cuánto me llega?")
        self.assertEqual(ultima(s)["texto"], T.SIM_TIPO)
        self.assertEqual(ultima(toca(a, "sim_barequero"))["texto"], T.SIM_CREDITO)
        r = ultima(toca(a, "sim_no"))
        self.assertIn("en revisión", r["texto"])
        self.assertNotIn("Fondo de cierre (", r["texto"])

    def test_pregunta_con_quilates_o_toneladas_arranca_la_simulacion(self):
        a = asistente()
        txt(a, "hola")
        self.assertEqual(ultima(txt(a, "¿cuánto me llega por 30 quilates de esmeralda?"))["texto"], T.SIM_TIPO)
        self.assertEqual(ultima(toca(a, "sim_titular"))["texto"], T.SIM_PRECIO.format(**campos("esmeraldas")))
        b = asistente()
        txt(b, "hola")
        self.assertEqual(ultima(txt(b, "si vendo 40 toneladas de carbón?"))["texto"],
                         T.SIM_PRECIO.format(**campos("carbon")))

    def test_inscrito_como_barequero_no_le_preguntan_el_tipo(self):
        a = asistente()
        txt(a, "hola"); toca(a, "inscribirme"); toca(a, "autorizo"); toca(a, "barequero")
        txt(a, "Rosa Díaz"); txt(a, "Ataco"); toca(a, "oro"); toca(a, "efectivo"); toca(a, "v1"); toca(a, "no")
        toca(a, "capital")
        self.assertEqual(ultima(toca(a, "simular"))["texto"], T.SIM_MINERAL)
        self.assertEqual(ultima(toca(a, "oro"))["texto"], T.SIM_CANTIDAD.format(**campos("oro")))
        txt(a, "20")
        r = ultima(toca(a, "sim_no"))
        self.assertEqual(r["botones"], T.BOTONES_DESPUES_SIM_INSCRITO)
        self.assertNotIn("Fondo de cierre (", r["texto"])
        # si simula un mineral sin minería de subsistencia, se simula con título y se lo dice
        toca(a, "simular"); toca(a, "carbon"); txt(a, "10"); txt(a, "300000")
        r = ultima(toca(a, "sim_no"))["texto"]
        self.assertIn(T.SIM_SIN_SUBSISTENCIA, r)
        self.assertIn("Fondo de cierre (3 %)", r)


class PreguntasEIA(unittest.TestCase):
    def test_pregunta_frecuente_desde_la_lista(self):
        a = asistente()
        txt(a, "hola")
        self.assertEqual(ultima(toca(a, "preguntas"))["tipo"], "lista")
        s = toca(a, "faq_banco")
        self.assertEqual(s[0]["texto"], T.FAQ["faq_banco"])

    def test_ia_responde_y_recuerda_la_conversacion(self):
        vistos = []

        def ia(pregunta, historial):
            vistos.append((pregunta, list(historial)))
            return "**Sí**: el proyecto no presta plata propia; el crédito lo pone una entidad vigilada."
        a = asistente(ia=ia)
        bienvenida = txt(a, "hola")
        self.assertNotIn(T.AVISO_IA, bienvenida[-1]["texto"])
        s = txt(a, "¿ustedes prestan?")
        self.assertTrue(s[0]["texto"].startswith("*Sí*"))
        self.assertTrue(s[0]["texto"].endswith(T.AVISO_IA))  # la primera respuesta de la IA lo avisa
        self.assertEqual(s[0]["botones"], T.BOTONES_DESPUES)
        segunda = txt(a, "¿y quién?")
        self.assertNotIn(T.AVISO_IA, segunda[0]["texto"])  # una sola vez por conversación
        self.assertEqual(vistos[1][1][0], ("persona", "¿ustedes prestan?"))

    def test_ia_con_cifra_inventada_cae_en_la_pregunta_frecuente(self):
        a = asistente(ia=lambda p, h: "Te prestamos hasta 80 millones al 1,9 % mensual.")
        txt(a, "hola")
        s = txt(a, "¿cuánto prestan con el crédito?")
        self.assertEqual(s[0]["texto"], T.FAQ["faq_credito"])

    def test_sin_ia_y_sin_coincidencia(self):
        a = asistente()
        txt(a, "hola")
        s = txt(a, "¿cuál es la capital de Francia?")
        self.assertEqual(s[0]["texto"], T.NO_SE)

    def test_cuota_de_ia_agotada_sigue_sin_ia_el_resto_del_dia(self):
        llamadas = []

        def ia(p, h):
            llamadas.append(p)
            raise RuntimeError("429 RESOURCE_EXHAUSTED")
        reloj = Reloj()
        a = asistente(ia=ia, reloj=reloj)
        txt(a, "hola")
        txt(a, "¿qué es el proyecto?")
        txt(a, "¿y el piloto?")
        self.assertEqual(len(llamadas), 1)
        reloj.segundos += 86400
        txt(a, "¿y cuándo empieza el piloto?")
        self.assertEqual(len(llamadas), 2)

    def test_los_datos_de_la_inscripcion_no_van_a_la_ia(self):
        vistos = []
        a = asistente(ia=lambda p, h: vistos.append((p, h)) or "Claro, con gusto.")
        txt(a, "hola"); toca(a, "inscribirme"); toca(a, "autorizo"); toca(a, "titular")
        txt(a, "Luis Carvajal"); txt(a, "Ataco, Tolima")
        txt(a, "¿por qué preguntan cómo me pagan?")
        enviado = json.dumps(vistos, ensure_ascii=False)
        self.assertNotIn("Carvajal", enviado)
        self.assertNotIn("Ataco", enviado)


class LimitesYDatos(unittest.TestCase):
    def test_limite_diario_avisa_una_vez(self):
        a = asistente(max_por_persona=3)
        for texto in ("hola", "menú", "menú"):
            self.assertTrue(txt(a, texto))
        self.assertEqual(txt(a, "menú")[0]["texto"], T.LIMITE)
        self.assertEqual(txt(a, "menú"), [])
        self.assertTrue(txt(a, "hola", tel=OTRO))

    def test_audios_y_fotos(self):
        a = asistente()
        s = a.atender(TEL, {"tipo": "audio"})
        self.assertEqual(s[-1]["texto"], T.SOLO_TEXTO)
        self.assertEqual(s[0]["texto"], T.BIENVENIDA)  # primera vez: igual la saluda

    def test_borrar_mis_datos(self):
        reg = RegistroEnMemoria()
        a = asistente(registro=reg)
        txt(a, "hola")
        s = txt(a, "Quiero que borren mis datos")
        self.assertEqual(s[0]["texto"], T.BORRADO)
        self.assertEqual(reg.leer("solicitudes")[0]["tipo"], "Borrar datos")
        self.assertEqual(reg.leer("solicitudes")[0]["telefono"], TEL)

    def test_mensaje_para_el_equipo(self):
        reg = RegistroEnMemoria()
        a = asistente(registro=reg)
        txt(a, "hola", nombre="Ana Lozano")
        self.assertIn("Ley 1581", ultima(toca(a, "equipo"))["texto"])
        self.assertEqual(ultima(toca(a, "autorizo"))["texto"], T.EQUIPO_PEDIR)
        self.assertEqual(ultima(txt(a, "Somos 40 mineros en Ataco y queremos entrar"))["texto"], T.EQUIPO_OK)
        fila = reg.leer("mensajes")[0]
        self.assertEqual((fila["nombre"], fila["telefono"]), ("Ana Lozano", TEL))

    def test_resumen_solo_para_el_administrador(self):
        reg = RegistroEnMemoria()
        for perfil, mineral, pago, negado in [("Minero con título", "Carbón", "Efectivo", "Sí"),
                                              ("Barequero o subsistencia", "Oro", "Los dos", "No"),
                                              ("Asociación o cooperativa", "Esmeraldas u otras gemas", "Transferencia", "Sí"),
                                              ("Comprador de minerales", "Oro", "", "")]:
            reg.agregar("inscritos", {"perfil": perfil, "mineral": mineral, "pago": pago, "negado": negado,
                                      "credito_para": "Capital de trabajo"})
        a = asistente(registro=reg, admins=["+57 300 555 6677"])
        txt(a, "hola", tel=ADMIN)
        r = txt(a, "resumen", tel=ADMIN)[0]["texto"]
        self.assertIn("Inscritos: *4*", r)
        self.assertIn("2 de 3 (67 %)", r)  # cobran en efectivo, todo o parte
        self.assertIn("Por mineral:\n• Oro: 2", r)
        txt(a, "hola")
        self.assertNotIn("Inscritos", textos_de(txt(a, "resumen")))

    def test_resumen_sin_inscritos(self):
        self.assertIn("Todavía no hay inscritos", resumen([]))


class PestañaFalsa:
    def __init__(self, libro, titulo, filas=()):
        self.libro, self.title, self.filas = libro, titulo, [list(f) for f in filas]

    def row_values(self, n):
        return self.filas[n - 1] if len(self.filas) >= n else []

    def append_row(self, fila, value_input_option=None):
        self.filas.append(list(fila))

    def update_title(self, titulo):
        if any(p.title == titulo for p in self.libro.pestañas):
            raise ValueError("ya existe")
        self.title = titulo

    def get_all_records(self):
        return [dict(zip(self.filas[0], f)) for f in self.filas[1:]]


class LibroFalso:
    """Un libro de Google Sheets, falso: solo lo que usa RegistroEnHoja."""

    def __init__(self):
        self.pestañas = []

    def worksheet(self, titulo):
        return next(p for p in self.pestañas if p.title == titulo)

    def add_worksheet(self, title, rows, cols):
        self.pestañas.append(PestañaFalsa(self, title))
        return self.pestañas[-1]


class Hoja(unittest.TestCase):
    def test_crea_las_pestañas_con_su_encabezado(self):
        libro = LibroFalso()
        reg = RegistroEnHoja(libro, hoy="2026-12-07")
        self.assertEqual([p.title for p in libro.pestañas], ["inscritos", "mensajes", "solicitudes"])
        reg.agregar("inscritos", {"nombre": "Luis", "mineral": "Carbón"})
        self.assertEqual(reg.leer("inscritos")[0]["mineral"], "Carbón")

    def test_si_cambiaron_las_columnas_guarda_la_pestaña_vieja_aparte(self):
        libro = LibroFalso()
        vieja = ["fecha", "telefono", "nombre", "perfil", "municipio", "pago", "gramos_mes"]
        libro.pestañas.append(PestañaFalsa(libro, "inscritos", [vieja, ["2026-12-06", "57300", "Ana", "Otro"]]))
        libro.pestañas.append(PestañaFalsa(libro, "mensajes", [COLUMNAS["mensajes"], ["x", "y", "z", "w", "v"]]))
        with contextlib.redirect_stdout(io.StringIO()):
            reg = RegistroEnHoja(libro, hoy="2026-12-07")
        titulos = [p.title for p in libro.pestañas]
        self.assertIn("inscritos hasta 2026-12-07", titulos)
        self.assertEqual(libro.worksheet("inscritos hasta 2026-12-07").filas[1][2], "Ana")  # nada se borra
        self.assertEqual(libro.worksheet("inscritos").filas, [COLUMNAS["inscritos"]])
        self.assertEqual(len(reg.leer("mensajes")), 1)  # la pestaña que no cambió sigue igual
        self.assertNotIn("mensajes hasta 2026-12-07", titulos)


# ---------------------------------------------------------------- canal y servidor
def aviso(id_mensaje, texto=None, de=TEL, tipo="text", rid=None):
    m = {"from": de, "id": id_mensaje, "timestamp": "1764597600", "type": tipo}
    if tipo == "text":
        m["text"] = {"body": texto}
    elif tipo == "interactive":
        m["interactive"] = {"type": "button_reply", "button_reply": {"id": rid, "title": texto or ""}}
    return {"object": "whatsapp_business_account",
            "entry": [{"id": "WABA", "changes": [{"field": "messages", "value": {
                "messaging_product": "whatsapp", "metadata": {"phone_number_id": "123"},
                "contacts": [{"profile": {"name": "Ana"}, "wa_id": de}], "messages": [m]}}]}]}


class CanalYServidor(unittest.TestCase):
    def test_mensajes_de_meta(self):
        m = mensajes_de(aviso("w1", "hola"))[0]
        self.assertEqual((m["de"], m["tipo"], m["texto"], m["nombre"]), (TEL, "text", "hola", "Ana"))
        b = mensajes_de(aviso("w2", "Sí, autorizo", tipo="interactive", rid="autorizo"))[0]
        self.assertEqual((b["tipo"], b["id_respuesta"]), ("interactive", "autorizo"))
        estado = {"entry": [{"changes": [{"value": {"statuses": [{"id": "x", "status": "read"}]}}]}]}
        self.assertEqual(mensajes_de(estado), [])

    def test_cuerpos_para_la_api(self):
        lista = cuerpo_api(TEL, {"tipo": "lista", "texto": "¿Qué quieres hacer?", "boton": "Ver opciones",
                                 "filas": T.MENU, "seccion": "Opciones"})
        self.assertEqual(lista["interactive"]["type"], "list")
        self.assertEqual(len(lista["interactive"]["action"]["sections"][0]["rows"]), len(T.MENU))
        botones = cuerpo_api(TEL, {"tipo": "botones", "texto": "x", "botones": T.BOTONES_AUTORIZACION})
        self.assertEqual(botones["interactive"]["action"]["buttons"][0]["reply"], {"id": "autorizo", "title": "Sí, autorizo"})
        enlace = cuerpo_api(TEL, {"tipo": "texto", "texto": "Mira el proyecto en un minuto:\nhttps://x.co/video/"})
        self.assertTrue(enlace["text"]["preview_url"])  # WhatsApp arma la vista previa del enlace
        sencillo = cuerpo_api(TEL, {"tipo": "texto", "texto": "hola"})
        self.assertEqual((sencillo["text"]["body"], sencillo["text"]["preview_url"]), ("hola", False))
        url = T.PAGINA + "#hola?n=Luis&p=titular"
        boton = cuerpo_api(TEL, {"tipo": "enlace", "texto": T.APP_MINERO, "boton": T.APP_BOTON, "url": url})
        self.assertEqual(boton["interactive"]["type"], "cta_url")
        self.assertEqual(boton["interactive"]["action"],
                         {"name": "cta_url", "parameters": {"display_text": "Abrir mi Quilate", "url": url}})

    def test_si_meta_rechaza_el_boton_con_enlace_va_como_texto(self):
        enviados = []

        def publicar(cuerpo, token, phone_id, api):
            enviados.append(cuerpo)
            if cuerpo["type"] == "interactive":
                raise urllib.error.HTTPError("https://graph.example", 400, "Bad Request", {}, io.BytesIO(b"{}"))
            return 200

        salida = {"tipo": "enlace", "texto": T.APP_GENERAL, "boton": T.APP_BOTON_GENERAL, "url": T.PAGINA}
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(enviar_por_whatsapp(TEL, salida, "token", "123", publicar=publicar), 200)
        self.assertEqual([c["type"] for c in enviados], ["interactive", "text"])
        self.assertTrue(enviados[1]["text"]["body"].endswith("\n" + T.PAGINA))
        with self.assertRaises(urllib.error.HTTPError):  # los demás errores no se esconden
            enviar_por_whatsapp(TEL, {"tipo": "botones", "texto": "x", "botones": T.BOTONES_MENU}, "t", "1",
                                publicar=publicar)

    def test_firma(self):
        cuerpo = b'{"a":1}'
        firma = "sha256=" + hmac.new(b"secreto", cuerpo, hashlib.sha256).hexdigest()
        self.assertTrue(firma_valida(cuerpo, firma, "secreto"))
        self.assertFalse(firma_valida(cuerpo, firma, "otro"))
        self.assertFalse(firma_valida(cuerpo, "", "secreto"))

    def test_canal_no_repite_mensajes(self):
        enviados, leidos = [], []
        canal = Canal(asistente(), enviar=lambda t, s: enviados.append((t, s)), leer=leidos.append)
        canal.recibir(aviso("wamid.1", "hola"))
        canal.recibir(aviso("wamid.1", "hola"))
        self.assertEqual(leidos, ["wamid.1"])
        self.assertEqual([s["tipo"] for _, s in enviados], ["lista"])

    def test_servidor_completo(self):
        enviados = []
        with tempfile.TemporaryDirectory() as carpeta:
            politica = Path(carpeta) / "p.html"
            politica.write_text("<h1>Política</h1>", encoding="utf-8")
            a = asistente(politica_url="")
            canal = Canal(a, enviar=lambda t, s: enviados.append(s))
            servidor = crear_servidor(canal, "palabra", "secreto", 0, privacidad=politica)
            puerto = servidor.server_address[1]
            hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
            hilo.start()
            base = f"http://127.0.0.1:{puerto}"
            try:
                with urllib.request.urlopen(base + "/webhook?hub.mode=subscribe&hub.verify_token=palabra&hub.challenge=123") as r:
                    self.assertEqual(r.read(), b"123")
                with self.assertRaises(urllib.error.HTTPError) as e:
                    urllib.request.urlopen(base + "/webhook?hub.mode=subscribe&hub.verify_token=otra&hub.challenge=1")
                self.assertEqual(e.exception.code, 403)
                cuerpo = json.dumps(aviso("wamid.9", "hola")).encode()
                malo = urllib.request.Request(base + "/webhook", data=cuerpo, method="POST",
                                              headers={"X-Hub-Signature-256": "sha256=000"})
                with self.assertRaises(urllib.error.HTTPError) as e:
                    urllib.request.urlopen(malo)
                self.assertEqual(e.exception.code, 401)
                firma = "sha256=" + hmac.new(b"secreto", cuerpo, hashlib.sha256).hexdigest()
                bueno = urllib.request.Request(base + "/webhook", data=cuerpo, method="POST",
                                               headers={"X-Hub-Signature-256": firma, "Content-Type": "application/json"})
                with urllib.request.urlopen(bueno) as r:
                    self.assertEqual(r.status, 200)
                self.assertEqual(a.politica_url, f"https://127.0.0.1:{puerto}/privacidad")
                with urllib.request.urlopen(base + "/privacidad") as r:
                    self.assertIn("text/html", r.headers["Content-Type"])
                with self.assertRaises(urllib.error.HTTPError) as e:
                    urllib.request.urlopen(base + "/video.mp4")  # el video vive en GitHub Pages
                self.assertEqual(e.exception.code, 404)
                with urllib.request.urlopen(base + "/") as r:
                    self.assertEqual(r.read().decode(), "Mary está en línea")
            finally:
                servidor.shutdown()
                servidor.server_close()
        self.assertEqual(enviados[-1]["tipo"], "lista")


class GraphFalso:
    """La Graph API de Meta, falsa: anota cada llamada y responde como Meta."""

    def __init__(self, cuentas=("1234567890",), ya=False, falla=None):
        self.cuentas, self.ya, self.falla, self.llamadas = list(cuentas), ya, falla, []

    def __call__(self, ruta, token=None, api=None, metodo="GET", tiempo=15):
        self.llamadas.append((metodo, ruta))
        if self.falla and ruta.startswith(self.falla):
            raise urllib.error.URLError("sin red")
        if ruta == "app":
            return {"id": "777"}
        if ruta.startswith("debug_token"):
            return {"data": {"granular_scopes": [
                {"scope": "whatsapp_business_management", "target_ids": self.cuentas},
                {"scope": "whatsapp_business_messaging", "target_ids": self.cuentas},
                {"scope": "public_profile"}]}}
        if metodo == "GET":
            return {"data": [{"whatsapp_business_api_data": {"id": "777", "name": "Quilate"}}] if self.ya else []}
        return {"success": True}


class ConexionConLaCuenta(unittest.TestCase):
    """Al arrancar, el servidor suscribe la app a la cuenta de WhatsApp para que Meta le pase los mensajes reales."""

    def conectar(self, graph, extra=()):
        with contextlib.redirect_stdout(io.StringIO()) as salida:
            conectadas = conectar_cuentas("EAAfalso123", "secreto", extra, graph=graph)
        return conectadas, salida.getvalue()

    def test_suscribe_la_cuenta_que_ve_el_token(self):
        g = GraphFalso()
        conectadas, registro = self.conectar(g)
        self.assertEqual(conectadas, ["1234567890"])
        self.assertIn(("POST", "1234567890/subscribed_apps"), g.llamadas)
        self.assertIn("access_token=777%7Csecreto", [r for _, r in g.llamadas if r.startswith("debug_token")][0])
        self.assertIn("…7890", registro)
        self.assertNotIn("EAAfalso123", registro)
        self.assertNotIn("secreto", registro)

    def test_no_repite_si_ya_esta_conectada(self):
        g = GraphFalso(ya=True)
        conectadas, registro = self.conectar(g)
        self.assertEqual(conectadas, ["1234567890"])
        self.assertNotIn("POST", [m for m, _ in g.llamadas])
        self.assertIn("ya estaba conectada", registro)

    def test_sin_respuesta_de_meta_no_rompe_y_usa_la_variable(self):
        g = GraphFalso(falla="app")
        self.assertEqual(self.conectar(g)[0], [])
        g = GraphFalso(falla="app")
        conectadas, registro = self.conectar(g, extra=("5550001", ""))
        self.assertEqual(conectadas, ["5550001"])
        self.assertIn("No se pudo revisar", registro)

    def test_sin_cuentas_lo_dice(self):
        conectadas, registro = self.conectar(GraphFalso(cuentas=()))
        self.assertEqual(conectadas, [])
        self.assertIn("WHATSAPP_WABA_ID", registro)

    def test_si_falla_la_suscripcion_lo_dice(self):
        g = GraphFalso(falla="1234567890/subscribed_apps")
        conectadas, registro = self.conectar(g)
        self.assertEqual(conectadas, [])
        self.assertIn("No se pudo conectar la cuenta de WhatsApp …7890", registro)


if __name__ == "__main__":
    unittest.main()
