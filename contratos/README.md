# Contratos con sello

Cómo se firman y se protegen las compraventas entre mineros y compradores en Quilate, y qué papel cumple la blockchain. [Probarlo en la página](https://quilate.com.co/#contratos).

## La decisión

La blockchain se usa como notario, no como medio de pago. El contrato es un documento electrónico corriente, que firman las dos partes y que vale por la ley colombiana. Lo que se registra en la cadena es su huella: un código de 64 caracteres que cambia por completo si cambia una sola cifra.

| Qué protege el sello | Qué no hace, y quién lo hace |
|---|---|
| Nadie puede modificar el peso, la pureza, el precio o el plazo después de la firma, ni siquiera Quilate | No prueba que el mineral sea legal: lo acreditan el certificado de origen y el registro ante la ANM |
| Queda constancia de la fecha en que el contrato ya existía | No obliga a pagar: lo exige el contrato firmado, ante un juez si es necesario |
| Cada parte puede demostrarlo aunque Quilate desaparezca | No mueve dinero: el pago va por Bre-B, en pesos |

El límite más importante es el primero de la derecha. Un estudio de la ETH de Zúrich sobre oro artesanal lo resume así: el obstáculo no es la cadena, sino unir el mineral físico con su registro digital ([Van der Merwe, 2020](https://research-collection.ethz.ch/handle/20.500.11850/445988)). Por eso el contrato exige pesaje ante las dos partes, tres muestras y el código de la ANM.

## Cómo se sella

```mermaid
flowchart TD
    A[Contrato firmado por el minero y el comprador] --> B[Huella SHA-256]
    B --> C[Acta del día: una sola raíz resume todas las huellas]
    C --> D[Bitcoin, por medio de OpenTimestamps]
    D --> E[Cada parte guarda su contrato, su camino a la raíz y la prueba]
```

1. El contrato se arma con el [modelo de doce cláusulas](modelo.md) y los datos de la venta.
2. Cada parte lo firma con una clave nueva, que solo sirve para ese contrato. Así nadie puede seguir las ventas de una persona.
3. Las huellas del día se reúnen en un árbol de Merkle y queda una sola, la raíz. Un acta cuesta lo mismo con cuatro contratos que con cuatro mil.
4. El acta va a Bitcoin con [OpenTimestamps](https://opentimestamps.org/), un servicio abierto y gratuito. No se necesitan criptomonedas ni una billetera.

El acta publicada solo dice cuántos contratos hubo ese día y cuál es la raíz. Los nombres, las cantidades y los precios quedan con las partes. Cada contrato incluye además un número al azar, la sal, para que nadie pueda adivinarlo por ensayo; si se borra el contrato, la huella que queda no permite reconstruirlo. Es la regla que recomienda el Comité Europeo de Protección de Datos: no guardar datos personales en la cadena ([Directrices 02/2025](https://www.edpb.europa.eu/system/files/2026-07/edpb_guidelines_202502_blockchain_v2_en.pdf)). En Colombia facilita atender una solicitud de supresión según la Ley 1581 de 2012.

## Comprobar un contrato

El acta del [2 de enero de 2027](../docs/sellos/2027-01-02.txt) reúne cuatro contratos de ejemplo, de oro, esmeraldas y carbón. Las personas y las empresas no existen; las firmas y el sello son reales.

```
python3 -m contratos.sello docs/sellos/2027-01-02.json
```

La página hace la misma comprobación en el navegador, con [contratos.js](../docs/contratos.js). La fecha se verifica por fuera de Quilate: en [opentimestamps.org](https://opentimestamps.org/) se sube el acta y su archivo `.ots`.

## Validez en Colombia

| Norma | Qué aporta |
|---|---|
| [Ley 527 de 1999](https://www.cancilleria.gov.co/sites/default/files/Normograma/docs/pdf/ley_0527_1999.pdf) | Un contrato no pierde validez por ser electrónico (art. 14), la firma electrónica equivale a la manuscrita si identifica a quien firma (art. 7), un documento es íntegro si no ha cambiado (art. 9) y sirve como prueba (art. 10) |
| [Decreto 2364 de 2012](https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=50583) | Las partes pueden acordar cómo firman; ese mecanismo se presume válido salvo prueba en contrario |
| Código General del Proceso, art. 422 | Una obligación clara, expresa y exigible permite cobrar por la vía ejecutiva |
| [Resolución 3824 de 2025 de la ANM](https://saportalanm.blob.core.windows.net/public-files/file_resoluciones/2025-12-30-Resolucion-3824-29-12-2025.pdf) | Registro obligatorio de cada compra: subsistencia desde el 15 de enero de 2027, mediana minería desde el 18 de febrero de 2027 y pequeña desde el 18 de febrero de 2028. El contrato guarda el código que entrega ese registro |

Colombia no tiene una ley de activos virtuales. El proyecto 510 de 2025 se archivó ([Colombia Fintech](https://www.colombiafintech.co/wp-content/uploads/2026/10/Fintech-Snapshot-Cripto-y-Blockchain-2026.pdf)) y el 545 de 2026 se radicó el 10 de diciembre ([El Tiempo](https://www.eltiempo.com/economia/sectores/gremio-de-las-apps-apoya-iniciativa-para-regular-el-mercado-de-criptoactivos-proyecto-de-ley-plantea-reglas-para-plataformas-y-usuarios-3609627)). Registrar huellas no exige custodiar ni intercambiar criptoactivos, de modo que Quilate no presta ese tipo de servicio.

## Dos fases

| | Fase 1, el piloto | Fase 2, con varias entidades |
|---|---|---|
| Qué se usa | Acta diaria en Bitcoin ([bitcoin.py](bitcoin.py)) | Contrato inteligente en una red pública ([RegistroQuilate.sol](red/RegistroQuilate.sol)) |
| Qué agrega | Prueba de que nada cambió y desde cuándo existe | Un estado común de cada venta: pactada, entregada, pagada o en disputa, que solo avanza con las firmas de las partes |
| Cuándo conviene | Desde el primer contrato | Cuando un comprador, una entidad financiera y un tercero deban ver el mismo estado sin depender de Quilate |
| Costo | Ninguno | Entre 12 y 100 pesos por venta |
| Estado | En funcionamiento, con contratos de ejemplo | Escrito y probado en una máquina virtual local; sin desplegar |

En la fase 2, la entidad aliada lee el paso «entregada» y gira en pesos por Bre-B. El contrato inteligente no recibe dinero, no tiene dueño y exige que sea el minero quien confirme el pago.

El costo sale de medir las tres operaciones de una venta: unas 170.000 unidades de gas. Con los valores de la red Polygon consultados el 2 de enero de 2027 ([269,9 gwei y 0,072 dólares por POL](https://polygonscan.com/chart/avg-txfee-usd)) son unos 12 pesos; con la tarifa promedio de noviembre y diciembre, [0,0094 dólares por operación](https://poltrack.io/polygon/chain), unos 98. En febrero de 2026, con la red más congestionada, habrían sido unos [234](https://www.poltrack.tech/report). Dólar a 3.496 pesos.

```
cd contratos/red && npm ci && npm test
```

## Lo que se descartó

- **Pagar con criptomonedas o emitir un token.** Agrega un riesgo legal y de precio que el minero no necesita y dificulta la alianza con una entidad vigilada.
- **Una blockchain privada.** Su valor depende de que el operador siga existiendo. Everledger construyó el registro de gemas que se probó con [esmeraldas de Coscuez](https://www.mining.com/fura-promotes-transparency-coloured-gem-industry/) y [quebró en 2023](https://www.ledgerinsights.com/everledger-bankruptcy-esg-blockchain-traceability/). TradeLens, de IBM y Maersk, [cerró](https://www.theregister.com/2022/11/30/ibm_and_maersk_tradelens_shutdown) porque el sector no se sumó.
- **Reemplazar la trazabilidad oficial.** La ANM ya tiene su plataforma y seis operadores. Quilate guarda el código que ellos entregan; no compite con ellos.

## Antes del piloto

- Revisión del modelo de contrato por un abogado minero.
- Las claves deben crearse en el celular de cada parte, para que Quilate no pueda firmar por nadie. Las firmas usan la curva P-256, la misma de las llaves de acceso (*passkeys*).
- En ventas de monto alto, sumar la estampa cronológica de una entidad de certificación acreditada por el ONAC, que un juez reconoce con más facilidad que una prueba en Bitcoin.
- Elegir con el comprador el laboratorio que decide cuando los análisis no coinciden.
- Actualizar la política de datos con el tratamiento de los contratos.
