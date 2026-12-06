<p align="center"><img src="docs/marca/quilate-logo.svg" alt="Quilate" width="220"></p>

# Quilate

**Soluciones financieras para mineros.** Bancarizamos a los mineros para regenerar sus territorios.

Proyecto fintech colombiano en etapa de piloto, enfocado en la pequeña minería de oro. Conecta a compradores de oro verificados con mineros legales o en formalización: cada venta se paga al instante por Bre‑B, se reparte sola en regalías, ahorro para el cierre de la mina y cuota del crédito, y deja el historial que una entidad financiera aliada necesita para prestarle al minero.

[La app](https://jdpachon9.github.io/quilate/) · [Quilate en un minuto](https://jdpachon9.github.io/quilate/video/) · [Política de datos](https://jdpachon9.github.io/quilate/privacidad.html)

El logo es una Q con tres barras que crecen, de cobre, plata y oro: los tres metales preciosos más comunes y el crecimiento financiero. Sus versiones están en [`docs/marca/`](docs/marca).

## El problema, en cifras

| Cifra | Qué dice | Fuente |
|---|---|---|
| **75 %** | de las 118.410 hectáreas con explotación de oro de aluvión en 2025 no tenía autorización | [MinEnergía y UNODC](https://minenergia.gov.co/es/sala-de-prensa/noticias-index/colombia-registro-118410-hectareas-con-explotacion-de-oro-de-aluvion-en-2025-segun-el-informe-anual-del-gobierno-nacional-y-unodc/) |
| **−17 %** | cayó el oro que pasa por canales formales: de 68,4 toneladas en 2023 a 57,0 en 2025 | [Portafolio](https://www.portafolio.co/energia/donde-esta-el-oro-la-cantidad-que-pasa-por-los-canales-formales-cayo-17-en-dos-anos-y-el-sector-pide-investigar-504378) |
| **1 de 4** | pesos de regalías del oro tiene un origen que se puede rastrear | [El Colombiano](https://www.elcolombiano.com/negocios/precio-oro-record-historico-colombia-mineria-ilegal-EE29967982) |
| **21 %** | de los 88.169 mineros de subsistencia tenía algún crédito en 2021; entre los titulares, 59 %, sobre todo tarjeta | [Banca de las Oportunidades](https://www.portafolio.co/economia/finanzas/mineros-de-subsistencia-44-con-producto-financiero-activo-566038) |

Por el riesgo de lavado, muchos bancos prefieren no tener clientes mineros o les terminan la cuenta ([estudio de EAFIT](https://repository.eafit.edu.co/server/api/core/bitstreams/d3b33652-d32a-4581-b43c-78b1eeb683a1/content)). El minero legal se queda sin historial y sin crédito productivo, y el oro sin origen probado gana terreno.

## Cómo funciona

```mermaid
flowchart TD
    A["El minero se registra con Mary, por WhatsApp<br/>cédula, título o inscripción en Génesis, ubicación"] --> B["Se verifica contra fuentes públicas<br/>RUCOM, catastro minero, listas restrictivas"]
    B --> C["Vende a un comprador con RUCOM<br/>lote con certificado de origen y código de la ANM"]
    C --> D["Cobra al instante por Bre-B, ya repartido<br/>regalías, fondo de cierre, cuota del crédito y neto"]
    D --> E["Historial y expediente del minero"]
    D --> G["Subcuenta para el cierre de la mina<br/>con cierre certificado, el excedente vuelve al minero"]
    E --> F["La entidad aliada abre la cuenta y presta<br/>la cuota se descuenta de cada venta"]
```

El proyecto no recibe depósitos ni presta plata propia: la cuenta y el crédito los pone una entidad vigilada por la Superintendencia Financiera.

## Qué está construido

| Pieza | Qué hace | Dónde |
|---|---|---|
| Mary, la asistente de WhatsApp | Saluda, cuenta quiénes somos con el enlace al video de un minuto, inscribe al piloto con autorización de datos (Ley 1581 de 2012), hace preguntas de validación según el perfil, simula ventas, responde dudas con IA acotada al proyecto y guarda todo en una hoja de Google | [`bot/`](bot) |
| Tablero de tracción | La hoja de inscritos y el comando «resumen» por WhatsApp para el fundador: inscritos por perfil, cuántos cobran en efectivo y a cuántos les negaron crédito | [`bot/hoja.py`](bot/hoja.py) |
| La app | Arquitectura de app bancaria con un minero de ejemplo: inicio con cuenta, crédito y fondo de cierre; vender oro con sus controles; expediente de crédito; Mary; vistas del comprador, la entidad y el fondo; y Nosotros, con las cifras con fuente, el modelo de negocio y el fundador | [`docs/index.html`](docs/index.html) |
| Video de un minuto | Vertical, para WhatsApp y LinkedIn, con su página para compartir | [`docs/video/`](docs/video/index.html), código en [`video/`](video) |

Lo que cuida Mary:

- **La IA solo habla del proyecto**, como exige Meta en WhatsApp desde 2026, y cada cifra que escribe se compara con la ficha del proyecto. Si una cifra no cuadra, responde la pregunta frecuente. Las cuentas de una venta las hace el código, nunca la IA.
- **Los datos de inscripción nunca van al modelo de IA.**
- **Topes de subsistencia:** a un barequero, más de 35 g al mes deja la venta en revisión y más de 420 g al año la bloquea (Resolución 40103 de 2017).
- **Seguridad del canal:** firma de Meta en cada aviso, mensajes repetidos atendidos una sola vez, límite de mensajes por persona y por día, y registros sin teléfonos ni textos.

## Cómo se mide la tracción

La tracción sale de la hoja, no de supuestos:

- **Inscritos por perfil:** mineros con título, en formalización y barequeros, asociaciones con su número de asociados, compradores, entidades financieras e inversionistas.
- **Entre los mineros:** qué parte cobra en efectivo, a cuántos les negaron una cuenta o un crédito, para qué usarían el crédito y cuánto oro venden al mes, en rangos.
- **En el piloto de 12 semanas:** expedientes aprobados por la entidad aliada y días hasta aprobar, gramos con pago trazable, ahorro para el cierre y mineros activos al tercer mes.

## Por qué ahora

- **Bre‑B** ya tiene más de 36 millones de usuarios y 245 entidades conectadas, más de 172 de ellas cooperativas ([Banco de la República](https://banrep.gov.co/es/noticias/bre-b-cumple-un-anio-en-colombia)). Se le puede pagar al minero en la cuenta que ya tiene.
- **La ANM** habilitó seis operadores de trazabilidad en diciembre de 2025, y la plataforma nacional arrancó su piloto en mayo de 2026 ([El Colombiano](https://www.elcolombiano.com/negocios/anm-habilita-mintrace-trazabilidad-minera-colombia-HM31864298), [MinEnergía](https://www.minenergia.gov.co/es/sala-de-prensa/noticias-index/colombia-activa-plataforma-para-rastrear-el-oro-en-tiempo-real-y-fortalecer-el-control-de-su-comercializacion/)).
- **Hay plata para prestar:** Bancóldex y MinEnergía abrieron en 2025 una línea de 30.000 millones para mipymes mineras ([El Tiempo](https://www.eltiempo.com/economia/sectores/lanzan-linea-de-credito-de-30-000-millones-para-impulsar-mineria-sostenible-y-reconversion-productiva-en-colombia-3472879)). Falta el cliente listo.
- **El gremio lo pidió:** en el Congreso Nacional de Minería Regenerativa (Ibagué, 3 y 4 de diciembre de 2026), la APMC propuso la bancarización minera como línea de acción y fondos de cierre distritales alimentados con el 3 % de la producción, liquidado con las regalías.

## Modelo de negocio y ruta regulatoria

| Etapa | Qué hace el proyecto | Licencia | De qué vive |
|---|---|---|---|
| Meses 0 a 6 | Expediente del minero, registro de ventas y pagos por Bre‑B a cuentas que ya existen | Ninguna financiera | Tarifa al comprador por lote trazado y a la entidad por cliente verificado |
| Meses 6 a 24 | Cuenta y crédito de un aliado dentro de la app; la cuota se cobra en cada venta | La del aliado: banco, cooperativa, compañía de financiamiento o SEDPE | Comisión por pago y parte del margen del crédito |
| Año 3 en adelante | Depósitos y pagos propios | SEDPE o compañía de financiamiento, solo si el volumen lo justifica | Margen financiero |

Con 5 toneladas al año por la plataforma, menos del 10 % del oro formal de 2025, el flujo es de unos 2 billones de pesos, y una comisión de 0,5 % deja unos 10.000 millones al año antes del crédito (supuesto: 400.000 pesos el gramo).

## Ya funciona en otros países

- **Minexx** registra, traza, paga y presta a pequeños mineros en Ruanda, Congo y Ghana; recibió 20 millones de dólares en 2025 ([ImpactAlpha](https://impactalpha.com/minexx-secures-20-million-in-islamic-financing-for-responsible-mining-technology/)).
- **ENAMI**, en Chile, les compra el mineral a 990 productores empadronados y les presta para operar ([Reporte Minero](https://www.reporteminero.cl/noticia/noticias/2026/04/gobierno-cambios-enami-pequena-mineria-chile)).
- **Perú**, el siguiente mercado, tiene unos 500.000 mineros informales, con cerca de 11.000 millones de dólares en exportaciones en 2025 ([La República](https://www.larepublica.co/globoeconomia/votos-de-mineros-informales-podrian-ser-clave-las-elecciones-presidencial-de-peru-4408680)).

## Qué buscamos

- Un **cofundador de cumplimiento financiero**, idealmente con experiencia como oficial de cumplimiento en un banco o una cooperativa.
- Un **cofundador con años de campo minero**: líder de asociación o ingeniero de minas.
- **Aliados para el piloto en Tolima:** una asociación o cooperativa de 20 a 50 mineros, un comprador con RUCOM y una entidad financiera o cooperativa que evalúe los expedientes.
- **Inversión pre‑semilla** cuando el piloto tenga métricas.

## Quién está detrás

**Juan David Pachón Moya**, fundador. Ingeniero industrial; cofundó Tecompro.co (2019–2024), una plataforma de pagos digitales para micronegocios, y antes PriceX, un comparador de precios. Fue ingeniero de la Red Nacional de Protección al Consumidor de la Superintendencia de Industria y Comercio.

[LinkedIn](https://www.linkedin.com/in/juan-david-pachon-moya-00554417b/) · [GitHub](https://github.com/Jdpachon9)

## Estructura del repositorio

```
bot/            Mary, la asistente de WhatsApp (Python, sin frameworks)
  flujo.py      la conversación: inscripción, simulación, preguntas, equipo y datos personales
  textos.py     todo lo que dice el chat y la ficha que usa la IA
  reparto.py    cómo se reparte una venta
  ia.py         Gemini con control de cifras
  hoja.py       hoja de Google: inscritos, mensajes, solicitudes y resumen
  whatsapp.py   servidor para Cloud Run: webhook de Meta y política de datos
pruebas/        pruebas automáticas, sin internet
docs/           la app, la página del video, la política de datos y el video (GitHub Pages)
  marca/        el logo en SVG y PNG: a color, en blanco, ícono y foto de perfil para WhatsApp
video/          código del video (HTML, Playwright y ffmpeg) y su música
```

Pruebas: `python3 -m unittest discover -s pruebas`. El chat corre en Cloud Run con la API de WhatsApp Cloud de Meta; sus variables de entorno están al inicio de [`bot/whatsapp.py`](bot/whatsapp.py).

## Estado

Diciembre de 2026. La idea nace en el Congreso Nacional de Minería Regenerativa (Ibagué). Mary está lista para publicarse en WhatsApp. En la app y el video, las simulaciones usan datos de ejemplo; las cifras del sector vienen de las fuentes enlazadas.
