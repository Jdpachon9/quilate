<p align="center"><img src="docs/marca/quilate-logo.svg" alt="Quilate" width="220"></p>

<p align="center"><a href="https://juandavidpachonmoya.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/marca/jd-linea-claro.svg"><img src="docs/marca/jd-linea.svg" alt="Juan David Pachón Moya" height="28"></picture></a></p>

# Quilate

Soluciones financieras para mineros. Es el prototipo funcional de una fintech colombiana para la pequeña y mediana minería, de oro, esmeraldas, carbón y cualquier otro mineral, en búsqueda de aliados para su primer piloto. Bancarizamos a los mineros para regenerar sus territorios.

[La app](https://quilate.com.co/) · [Un contrato sellado](https://quilate.com.co/#contratos) · [Video de un minuto](https://quilate.com.co/video/) · [Política de datos](https://quilate.com.co/privacidad.html)

## El problema, en cifras

Por el riesgo de lavado de activos, muchos bancos prefieren no tener clientes mineros ([estudio de EAFIT](https://repository.eafit.edu.co/server/api/core/bitstreams/d3b33652-d32a-4581-b43c-78b1eeb683a1/content)). En consecuencia, incluso el minero que opera en la legalidad queda sin historial financiero y sin acceso a crédito.

- En 2021 solo el 21 % de los 88.169 mineros de subsistencia tenía algún crédito ([Banca de las Oportunidades](https://www.portafolio.co/economia/finanzas/mineros-de-subsistencia-44-con-producto-financiero-activo-566038)).
- El oro que pasa por canales formales cayó 17 %, de 68,4 toneladas en 2023 a 57,0 en 2025 ([Portafolio](https://www.portafolio.co/energia/donde-esta-el-oro-la-cantidad-que-pasa-por-los-canales-formales-cayo-17-en-dos-anos-y-el-sector-pide-investigar-504378)).
- El 75 % de las 118.410 hectáreas con oro de aluvión en 2025 no tenía autorización ([MinEnergía y UNODC](https://minenergia.gov.co/es/sala-de-prensa/noticias-index/colombia-registro-118410-hectareas-con-explotacion-de-oro-de-aluvion-en-2025-segun-el-informe-anual-del-gobierno-nacional-y-unodc/)).
- La minería colombiana exportó US$ 16.060 millones en 2025 ([ACM](https://acmineria.com.co/wp-content/uploads/2026/07/ACM_mineriacifras_2026.pdf)).

## Cómo funciona

1. El minero se registra por WhatsApp con Mary, la asistente.
2. Se verifica contra fuentes públicas (RUCOM, catastro minero, listas restrictivas).
3. Le vende a un comprador con RUCOM, con certificado de origen y un contrato que firman los dos.
4. Recibe el pago al instante por Bre-B, ya distribuido: regalías, ahorro para el cierre de la mina, cuota del crédito y saldo disponible.
5. Con ese historial, una entidad aliada le abre cuenta y le presta.

Quilate no recibe depósitos ni presta dinero propio. La cuenta y el crédito los pone una entidad vigilada por la Superintendencia Financiera.

Las regalías y los topes de subsistencia varían según el mineral y están definidos en [`bot/minerales.py`](bot/minerales.py).

## Contratos con sello en blockchain

El peso, la pureza, el precio y el plazo de cada venta quedan en un contrato con firma electrónica. Su huella se registra en Bitcoin, sin nombres ni cifras, de modo que nadie puede modificarlo después, ni siquiera Quilate. La blockchain actúa como notario: el pago sigue en pesos por Bre-B y nadie necesita criptomonedas.

En [la página](https://quilate.com.co/#contratos) hay contratos de ejemplo de oro, esmeraldas y carbón, ya firmados y sellados: al cambiar un dato, el sello se rompe. Para cuando varias entidades deban ver el mismo estado de cada venta hay un contrato inteligente, escrito y probado, que costaría menos de 100 pesos por venta. El diseño, su validez en Colombia y lo que se descartó están en [`contratos/`](contratos/).

## Qué está construido

- Mary, el chat de WhatsApp. Inscribe al piloto con autorización de datos, hace preguntas según el perfil, simula ventas y responde dudas. Por ahora opera con el número de prueba de Meta.
- La aplicación web, con cuatro mineros de ejemplo; funciona desde el navegador, sin instalación.
- Los contratos de compraventa: modelo de cláusulas, firma, sello en Bitcoin y comprobación en el navegador, con datos de ejemplo.
- Un video vertical de un minuto.
- Una hoja de Google donde quedan los inscritos.

En Mary, los cálculos de cada venta los realiza el código, no la IA, y los datos de inscripción nunca llegan al modelo. Si la IA genera una cifra que no está en la ficha del proyecto, el sistema responde con la pregunta frecuente correspondiente.

## Cómo se mide la tracción

Con la hoja de inscritos: quiénes se registran, qué mineral explotan, cuántos cobran en efectivo y a cuántos les han negado una cuenta o un crédito. En el piloto de 12 semanas, los indicadores serán los expedientes aprobados por el aliado, su tiempo de aprobación, las ventas con pago trazable, el ahorro para el cierre y los mineros activos al tercer mes.

## Por qué ahora

- Bre-B ya tiene más de 36 millones de usuarios y 245 entidades conectadas ([Banco de la República](https://banrep.gov.co/es/noticias/bre-b-cumple-un-anio-en-colombia)).
- La ANM habilitó seis operadores de trazabilidad en diciembre de 2025 ([El Colombiano](https://www.elcolombiano.com/negocios/anm-habilita-mintrace-trazabilidad-minera-colombia-HM31864298)). Registrar cada compra ya es obligatorio en la gran minería; desde el 15 de enero de 2027 lo será al comprarles a mineros de subsistencia, y desde el 18 de febrero, a la mediana minería ([Resolución 3824 de 2025](https://saportalanm.blob.core.windows.net/public-files/file_resoluciones/2025-12-30-Resolucion-3824-29-12-2025.pdf)).
- Bancóldex y MinEnergía abrieron en 2025 una línea de 30.000 millones para mipymes mineras ([El Tiempo](https://www.eltiempo.com/economia/sectores/lanzan-linea-de-credito-de-30-000-millones-para-impulsar-mineria-sostenible-y-reconversion-productiva-en-colombia-3472879)).
- En el Congreso Nacional de Minería Regenerativa (Ibagué, diciembre de 2026), donde nació la idea, la APMC propuso la bancarización minera como línea de acción.

## Modelo de negocio y ruta regulatoria

| Cuándo | Qué se hace | Licencia | Fuente de ingresos |
|---|---|---|---|
| Meses 0 a 6 | Expediente, registro de ventas y pagos por Bre-B a cuentas que ya existen | Ninguna financiera | Tarifa al comprador por lote y a la entidad por cliente verificado |
| Meses 6 a 24 | Cuenta y crédito de un aliado dentro de la app | La del aliado | Comisión por pago y parte del margen del crédito |
| Año 3 en adelante | Depósitos y pagos propios, solo si el volumen lo justifica | SEDPE o compañía de financiamiento | Margen financiero |

Como supuesto: con 2 billones de pesos anuales en ventas a través de la plataforma, una comisión del 0,5 % generaría cerca de 10.000 millones antes de los ingresos por crédito.

## Referentes internacionales

Minexx traza, paga y presta a pequeños mineros en Ruanda, Congo y Ghana ([ImpactAlpha](https://impactalpha.com/minexx-secures-20-million-in-islamic-financing-for-responsible-mining-technology/)). En Chile, ENAMI les compra el mineral a 990 productores y les presta para operar ([Reporte Minero](https://www.reporteminero.cl/noticia/noticias/2026/04/gobierno-cambios-enami-pequena-mineria-chile)).

## Qué buscamos

Para iniciar el piloto busco:

- Un cofundador con experiencia en cumplimiento financiero.
- Un cofundador con trayectoria en la operación minera.
- Una asociación o cooperativa de 20 a 50 mineros, un comprador con RUCOM y una entidad que evalúe los expedientes.

La ronda presemilla se buscará cuando el piloto arroje resultados.

## Quién está detrás

Soy Juan David Pachón Moya, ingeniero industrial. Cofundé Tecompro.co (2019–2024), una plataforma de pagos digitales para micronegocios, y antes PriceX, un comparador de precios. En 2023 trabajé en la Red Nacional de Protección al Consumidor de la Superintendencia de Industria y Comercio.

[LinkedIn](https://www.linkedin.com/in/juan-david-pachon-moya-00554417b/)

## El código

`bot/` es Mary (Python, sin frameworks), `contratos/` la firma y el sello de las compraventas, `docs/` la app y las páginas, `video/` el video. Pruebas: `python3 -m unittest discover -s pruebas`, y las del contrato inteligente con `npm test` en `contratos/red`. Las variables para desplegar el chat están al inicio de [`bot/whatsapp.py`](bot/whatsapp.py).
