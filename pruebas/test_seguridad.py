"""Pruebas de seguridad: la política de cada página (qué puede cargar y ejecutar el navegador) y el servidor de Mary ante
pedidos mal hechos. Si una página nueva usa algo que su política no permite, estas pruebas lo dicen antes de publicarla.

Uso: python3 -m unittest discover -s pruebas
"""
import contextlib
import hashlib
import hmac
import io
import json
import re
import socket
import sys
import threading
import unittest
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from bot.flujo import Asistente  # noqa: E402
from bot.hoja import celda  # noqa: E402
from bot.whatsapp import CABECERAS, Canal, crear_servidor  # noqa: E402

DOCS = RAIZ / "docs"
PAGINAS = ["index.html", "privacidad.html", "video/index.html"]


class Pagina(HTMLParser):
    """Lo que importa de una página: su política, lo que carga y los programas escritos dentro del HTML."""

    def __init__(self, ruta):
        super().__init__()
        self.politica, self.carga, self.dentro, self._script = {}, [], [], False
        self.feed((DOCS / ruta).read_text(encoding="utf-8"))

    def handle_starttag(self, etiqueta, atributos):
        a = dict(atributos)
        if etiqueta == "meta" and (a.get("http-equiv") or "").lower() == "content-security-policy":
            self.politica = {p.split()[0]: p.split()[1:] for p in a["content"].split(";") if p.strip()}
        self.dentro += [f"{etiqueta} {n}" for n, v in atributos
                        if n.startswith("on") or (v or "").strip().lower().startswith("javascript:")]
        self._script = etiqueta == "script" and "src" not in a
        tipo = {"script": "script-src", "img": "img-src", "video": "media-src", "source": "media-src"}.get(etiqueta)
        if tipo and a.get("src"):
            self.carga.append((tipo, a["src"]))
        if a.get("poster"):
            self.carga.append(("img-src", a["poster"]))
        if etiqueta == "link":
            tipo = {"stylesheet": "style-src", "icon": "img-src", "apple-touch-icon": "img-src",
                    "manifest": "manifest-src", "preload": {"script": "script-src", "font": "font-src"}.get(a.get("as"))}
            if tipo.get(a.get("rel")):
                self.carga.append((tipo[a["rel"]], a["href"]))

    def handle_data(self, texto):
        if self._script and texto.strip():
            self.dentro.append("script: " + texto.strip()[:60])


class Paginas(unittest.TestCase):
    def test_cada_pagina_tiene_politica_y_la_cumple(self):
        for ruta in PAGINAS:
            p = Pagina(ruta)
            with self.subTest(pagina=ruta):
                self.assertEqual(p.politica.get("default-src"), ["'none'"])
                self.assertEqual(p.politica.get("base-uri"), ["'none'"])
                self.assertNotIn("'unsafe-inline'", p.politica.get("script-src", []))
                self.assertEqual(p.dentro, [], "los programas van en archivos .js, nunca dentro del HTML")
                for tipo, origen in p.carga:
                    permitido = p.politica.get(tipo, [])
                    sitio = re.match(r"https://[^/]+|data:", origen)
                    self.assertIn(sitio.group(0) if sitio else "'self'", permitido, f"{ruta}: {tipo} {origen[:80]}")

    def test_la_app_instalada_guarda_archivos_que_existen(self):
        sw = (DOCS / "sw.js").read_text(encoding="utf-8")
        for archivo in re.findall(r"^  '([^']+)',?$", sw, flags=re.M):
            self.assertTrue((DOCS / archivo).exists(), archivo)


class Hoja(unittest.TestCase):
    def test_un_texto_no_queda_como_formula(self):
        for malo in ("=1+1", "+1+cmd", "-1+cmd", "@SUM(A1)", "\t=1"):
            self.assertEqual(celda(malo), "'" + malo)
        for bueno in ("Luis", "573001112233", "+57 300 111 2233", "-5", "$ 5.000.000", ""):
            self.assertEqual(celda(bueno), bueno)
        self.assertEqual(celda(None), "")


class Servidor(unittest.TestCase):
    def setUp(self):
        canal = Canal(Asistente(politica_url="https://proyecto.example/privacidad"), enviar=lambda t, s: None)
        self.servidor = crear_servidor(canal, "palabra", "secreto", 0)
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()

    def tearDown(self):
        self.servidor.shutdown()
        self.servidor.server_close()

    def pedir(self, inicio, cabeceras=(), cuerpo=b""):
        with socket.create_connection(("127.0.0.1", self.servidor.server_address[1]), 5) as s:
            s.sendall("\r\n".join([inicio + " HTTP/1.1", "Host: x", *cabeceras, "", ""]).encode("latin-1") + cuerpo)
            s.shutdown(socket.SHUT_WR)
            partes = []
            while parte := s.recv(65536):
                partes.append(parte)
        cabeza, _, resto = b"".join(partes).decode("utf-8", "replace").partition("\r\n\r\n")
        return int(cabeza.split()[1]), cabeza, resto

    def firmado(self, cuerpo):
        firma = "sha256=" + hmac.new(b"secreto", cuerpo, hashlib.sha256).hexdigest()
        return self.pedir("POST /webhook", [f"X-Hub-Signature-256: {firma}", f"Content-Length: {len(cuerpo)}"], cuerpo)

    def test_todas_las_respuestas_llevan_las_cabeceras(self):
        for pedido in ("GET /", "GET /privacidad", "GET /no-existe", "TRACE /", "GET /webhook"):
            _, cabeza, _ = self.pedir(pedido)
            for nombre, valor in CABECERAS.items():
                self.assertIn(f"{nombre}: {valor}", cabeza, pedido)
            self.assertNotIn("Python", cabeza)

    def test_los_pedidos_mal_hechos_se_rechazan(self):
        for largo, codigo in (("-1", 400), ("abc", 400), ("9" * 30, 400), ("2000000", 413)):
            self.assertEqual(self.pedir("POST /webhook", [f"Content-Length: {largo}"])[0], codigo, largo)
        self.assertEqual(self.pedir("POST /webhook", ["X-Hub-Signature-256: sha256=ñ", "Content-Length: 2"], b"{}")[0], 401)
        for cuerpo, codigo in ((b"[]", 400), (b"null", 400), (b"{", 400), (b'{"entry": 5}', 500)):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(self.firmado(cuerpo)[0], codigo, cuerpo)
        self.assertEqual(self.firmado(json.dumps({"entry": []}).encode())[0], 200)


if __name__ == "__main__":
    unittest.main()
