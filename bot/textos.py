"""Todo lo que dice Mary, la asistente de Quilate en WhatsApp, en un solo lugar para revisarlo y cambiarlo.

Límites de WhatsApp para los mensajes con botones y listas (las pruebas los revisan):
- botón: hasta 20 caracteres, y máximo 3 botones por mensaje;
- lista: el botón que la abre, hasta 20 caracteres; cada opción, hasta 24, y su descripción, hasta 72;
  máximo 10 opciones;
- texto de un mensaje con botones o lista: hasta 1.024 caracteres.
En WhatsApp, *así* se escribe en negrita.
"""

PROYECTO = "Quilate"
LEMA = "Soluciones financieras para mineros"
ASISTENTE = "Mary"
FUNDADOR = "Juan David Pachón Moya"
LINKEDIN = "https://www.linkedin.com/in/juan-david-pachon-moya-00554417b/"
GITHUB = "https://github.com/Jdpachon9"
PAGINA = "https://jdpachon9.github.io/quilate/"
VIDEO_PITCH = PAGINA + "video/"  # la página del video de un minuto; en Cloud Run se cambia con VIDEO_PITCH
SECCION = "Opciones"  # título de la sección en las listas de WhatsApp (hasta 24 caracteres)
ESLOGAN = "Bancarizamos a los mineros para regenerar sus territorios"

# ---------------------------------------------------------------- bienvenida y menú
BIENVENIDA = "Hola, soy Mary, asistente virtual de Quilate, soluciones financieras para mineros. ¿En qué te puedo ayudar?"
OTRA_VEZ = "Hola de nuevo, soy Mary, de Quilate. ¿En qué te puedo ayudar?"
# Va con la primera respuesta de la IA en cada conversación
AVISO_IA = ("Esta respuesta la redactó una IA de Google; lo importante, confírmalo con el equipo. "
            "No escribas datos personales en tus preguntas.")
MENU_TEXTO = "¿Qué quieres hacer?"
MENU_BOTON = "Ver opciones"
MENU = [
    ("nosotros", "Saber más de nosotros", "El video de un minuto y quién está detrás"),
    ("inscribirme", "Inscribirme al piloto", "Te avisamos cuando arranque en tu zona"),
    ("simular", "Simular una venta", "Mira cómo se reparte el pago de tu oro"),
    ("como", "Cómo funciona", "Los cuatro pasos, de la venta al crédito"),
    ("preguntas", "Preguntas frecuentes", "Crédito, lavado, cierre, datos y costos"),
    ("equipo", "Hablar con el equipo", "Déjanos tu mensaje y te escribimos"),
]

# «Saber más de nosotros»: primero el enlace al video (WhatsApp le arma la vista previa) y luego quiénes somos
NOSOTROS_VIDEO = "Mira Quilate en un minuto:\n{url}"
NOSOTROS = (
    "*Quilate* es un proyecto de soluciones financieras para la pequeña minería de oro. Nació en el Congreso "
    "Nacional de Minería Regenerativa, en Ibagué, en diciembre de 2026.\n\n"
    "Queremos que cada minero legal cobre su oro al instante y con soporte, ahorre para el cierre de su mina y "
    "arme el historial que le abre el crédito. Estamos armando el primer piloto en Tolima.\n\n"
    "Lo lidera *Juan David Pachón Moya*, ingeniero industrial, cofundador de Tecompro.co y PriceX.\n"
    "LinkedIn: https://www.linkedin.com/in/juan-david-pachon-moya-00554417b/"
)

COMO = (
    "*Así funciona*\n\n"
    "1. Te registras por este WhatsApp: cédula, título minero o inscripción como barequero, y la ubicación "
    "de la mina.\n"
    "2. Vendes tu oro a un comprador verificado, con certificado de origen.\n"
    "3. Cobras al instante por Bre‑B, con la venta ya repartida: regalías, ahorro para el cierre de la mina "
    "y cuota del crédito.\n"
    "4. Ese historial le muestra a un banco o a una cooperativa aliada que eres buen cliente, y te abre el "
    "crédito.\n\n"
    "No somos un banco: la cuenta y el crédito los pone una entidad vigilada por la Superfinanciera."
)

# ---------------------------------------------------------------- autorización de datos (Ley 1581 de 2012)
AUTORIZACION = (
    "Para inscribirte necesito unos datos básicos. Los usamos solo para el piloto y para "
    "contactarte; no los publicamos ni los vendemos, y puedes pedir que los borremos cuando quieras escribiendo "
    "«borrar mis datos».\n\n"
    "Política de datos: {politica}\n\n"
    "¿Autorizas el tratamiento de tus datos personales según la Ley 1581 de 2012?"
)
AUTORIZACION_EQUIPO = (
    "Para pasarle tu mensaje al equipo guardo tu número, tu nombre y lo que escribas, solo para responderte. "
    "Puedes pedir que lo borremos cuando quieras escribiendo «borrar mis datos».\n\n"
    "Política de datos: {politica}\n\n"
    "¿Autorizas el tratamiento de tus datos personales según la Ley 1581 de 2012?"
)
BOTONES_AUTORIZACION = [("autorizo", "Sí, autorizo"), ("no_autorizo", "No autorizo")]
SIN_AUTORIZACION = "Entendido: no guardé nada. Si cambias de opinión, toca *Inscribirme al piloto* en el menú."

# ---------------------------------------------------------------- inscripción
PERFIL_TEXTO = "¿Cuál de estos te describe mejor?"
PERFIL_BOTON = "Elegir perfil"
PERFILES = [
    ("titular", "Minero con título", "Pequeña o mediana minería con título minero"),
    ("formalizacion", "Minero en formalización", "Área de reserva especial, subcontrato o solicitud"),
    ("barequero", "Barequero o subsistencia", "Barequeo o chatarreo inscrito en Génesis"),
    ("asociacion", "Asociación o cooperativa", "De mineros pequeños o de subsistencia"),
    ("comprador", "Comprador de oro", "Comercializadora, planta de beneficio o exportador"),
    ("financiera", "Entidad financiera", "Banco, cooperativa, microfinanciera o fintech"),
    ("inversionista", "Inversionista o socio", "Invertir, cofundar, asesorar o aliarse"),
    ("institucion", "Gremio o entidad pública", "Gremio, gobierno, autoridad ambiental o academia"),
    ("otro", "Otro", "Cuéntanos quién eres"),
]
MINEROS = {"titular", "formalizacion", "barequero", "asociacion"}
NOMBRE = "¿Cómo te llamas? Escríbeme tu nombre y apellido."
NOMBRE_OTRA_VEZ = "Escríbeme tu nombre y apellido, por favor."
MUNICIPIO = {
    "minero": "¿En qué municipio y departamento trabajas?",
    "otro": "¿En qué ciudad estás?",
}
MUNICIPIO_OTRA_VEZ = "Escríbeme el municipio y el departamento, por ejemplo: Ataco, Tolima."
NUMERO_OTRA_VEZ = "Escríbeme solo el número, por ejemplo 35."
LIBRE_OTRA_VEZ = "Cuéntamelo en una línea, por favor."
OPCION_OTRA_VEZ = "Elige una de las opciones, por favor."

_PAGO = {"clave": "pago", "texto": "¿Cómo te pagan hoy el oro que vendes?",
         "botones": [("efectivo", "Efectivo"), ("transferencia", "Transferencia"), ("ambos", "Los dos")]}
_NEGADO = {"clave": "negado",
           "texto": "¿Algún banco te ha negado una cuenta o un crédito, o te cerró la cuenta, por ser minero?",
           "botones": [("si", "Sí"), ("no", "No"), ("no_pedido", "No he pedido")]}
_CREDITO = {"clave": "credito_para", "texto": "Si te prestaran, ¿para qué usarías el crédito?", "boton": "Elegir",
            "lista": [("equipos", "Equipos y maquinaria", ""), ("capital", "Capital de trabajo", ""),
                      ("tramites", "Formalización y trámites", ""), ("cierre", "Cierre y restauración", ""),
                      ("ninguno", "No necesito crédito", "")]}
_NO_DECIR = ("nd", "Prefiero no decir", "")
PREGUNTAS = {
    "titular": [
        _PAGO,
        {"clave": "gramos_mes", "texto": "¿Cuántos gramos de oro vendes al mes, más o menos?", "boton": "Elegir",
         "lista": [("g1", "Menos de 35 g", ""), ("g2", "De 35 a 100 g", ""), ("g3", "De 100 a 500 g", ""),
                   ("g4", "Más de 500 g", ""), _NO_DECIR]},
        _NEGADO, _CREDITO,
    ],
    "barequero": [
        _PAGO,
        {"clave": "gramos_mes", "texto": "¿Cuántos gramos de oro vendes al mes, más o menos?", "boton": "Elegir",
         "lista": [("g1", "Menos de 10 g", ""), ("g2", "De 10 a 20 g", ""), ("g3", "De 20 a 35 g", ""),
                   ("g4", "Más de 35 g", ""), _NO_DECIR]},
        _NEGADO, _CREDITO,
    ],
    "asociacion": [
        {"clave": "asociados", "texto": "¿Cuántos mineros tiene la asociación o cooperativa?", "numero": True},
        _PAGO,
        {"clave": "gramos_mes", "texto": "¿Cuánto oro venden entre todos al mes, más o menos?", "boton": "Elegir",
         "lista": [("g1", "Menos de 100 g", ""), ("g2", "De 100 a 500 g", ""), ("g3", "De 500 g a 2 kg", ""),
                   ("g4", "Más de 2 kg", ""), _NO_DECIR]},
        {**_NEGADO, "texto": "¿A la asociación o a sus asociados les han negado cuentas o créditos por ser mineros?"},
        _CREDITO,
    ],
    "comprador": [
        {"clave": "compra_mes", "texto": "¿Cuánto oro compras al mes a pequeños mineros?", "boton": "Elegir",
         "lista": [("c1", "Menos de 500 g", ""), ("c2", "De 500 g a 2 kg", ""), ("c3", "De 2 a 10 kg", ""),
                   ("c4", "Más de 10 kg", ""), _NO_DECIR]},
        {"clave": "origen_util", "texto": "¿Te sirve recibir cada lote con el origen ya verificado y el pago trazable?",
         "botones": [("si", "Sí, me sirve"), ("depende", "Depende del costo"), ("no", "No lo necesito")]},
    ],
    "financiera": [
        {"clave": "atiende_mineros", "texto": "¿Tu entidad atiende hoy a mineros?",
         "botones": [("si", "Sí"), ("algunos", "Solo algunos"), ("no", "No")]},
        {"clave": "requisitos", "texto": "¿Qué necesitarían ver para abrirle una cuenta o prestarle a un minero? "
                                         "Escríbelo en una línea.", "libre": True},
    ],
    "inversionista": [
        {"clave": "interes", "texto": "¿Qué te interesa?", "boton": "Elegir",
         "lista": [("invertir", "Invertir", ""), ("cofundar", "Ser cofundador", ""), ("asesorar", "Asesorar", ""),
                   ("aliado", "Ser aliado comercial", "")]},
        {"clave": "experiencia", "texto": "Cuéntame en una línea tu experiencia o lo que podrías aportar.", "libre": True},
    ],
    "institucion": [
        {"clave": "entidad", "texto": "¿De qué entidad o gremio eres?", "libre": True},
        {"clave": "aporte", "texto": "¿Cómo te gustaría participar en el piloto?", "libre": True},
    ],
}
PREGUNTAS["formalizacion"] = PREGUNTAS["titular"]
PREGUNTAS["otro"] = [{"clave": "aporte", "texto": "¿Qué te interesa del proyecto o cómo te gustaría participar?",
                      "libre": True}]

FIN_MINERO = ("Listo, {nombre}: quedaste inscrito en el piloto. El equipo te escribe a este número "
              "cuando arranque en tu zona. Mientras tanto, puedes simular cuánto te llegaría por una venta.")
FIN_ALIADO = "Gracias, {nombre}. Quedaste registrado y el equipo te escribe pronto a este número."
NO_GUARDADO = ("Tuve un problema para guardar tu inscripción. Escríbeme *inscribirme* en un rato y lo "
               "intentamos de nuevo.")

# ---------------------------------------------------------------- simulación de una venta
SIM_TIPO = "¿Cómo trabajas?"
BOTONES_SIM_TIPO = [("sim_titular", "Con título"), ("sim_barequero", "Barequeo"), ("sim_otro", "Otro")]
SIM_GRAMOS = "¿Cuántos gramos de oro fino vas a vender? Escribe solo el número, por ejemplo 28."
SIM_GRAMOS_OTRA_VEZ = "Escríbeme solo el número de gramos, por ejemplo 28."
SIM_GRAMOS_MUCHO = "Eso ya es mediana minería; en esta simulación llego hasta 5.000 gramos."
SIM_CREDITO = "¿Incluyo la cuota de un crédito, como si ya tuvieras uno con una entidad aliada?"
BOTONES_SIM_CREDITO = [("sim_si", "Con crédito"), ("sim_no", "Sin crédito")]

# ---------------------------------------------------------------- equipo, datos y otros
EQUIPO_PEDIR = "Escríbeme en un solo mensaje lo que le quieres decir al equipo y se lo paso."
EQUIPO_OK = "Recibido. El equipo te escribe pronto a este número."
EQUIPO_OTRA_VEZ = "Escríbeme el mensaje para el equipo, por favor."
BORRADO = ("Listo: registré tu solicitud y borraremos tus datos dentro de los plazos de la Ley 1581 de 2012."
           " Te avisamos a este número cuando esté hecho.")
MIS_DATOS = ("Puedes pedir que te mostremos, corrijamos o borremos tus datos. Para borrarlos, escribe «borrar mis "
             "datos». Para lo demás, toca *Hablar con el equipo* en el menú.")
SOLO_TEXTO = ("Por ahora leo mensajes escritos y los botones; todavía no escucho audios ni veo fotos. Escríbeme o "
              "toca *Ver opciones*.")
LIMITE = "Por hoy llegaste al límite de mensajes. Mañana sigo atendiéndote."
ERROR = "Tuve un problema para responderte. ¿Me lo escribes de nuevo?"
CANCELADO = "Listo, lo dejamos ahí."
DE_NADA = "Con gusto. Aquí estoy cuando quieras."
NO_SE = ("Esa pregunta no la tengo resuelta. Revisa las preguntas frecuentes o déjale un mensaje al equipo y te "
         "responde una persona.")
BOTONES_NO_SE = [("preguntas", "Preguntas frecuentes"), ("equipo", "Hablar con el equipo")]
BOTONES_DESPUES = [("inscribirme", "Inscribirme"), ("preguntas", "Más preguntas"), ("menu", "Menú")]
BOTONES_DESPUES_SIM = [("inscribirme", "Inscribirme"), ("simular", "Otra simulación"), ("menu", "Menú")]
BOTONES_DESPUES_SIM_INSCRITO = [("equipo", "Hablar con el equipo"), ("simular", "Otra simulación"), ("menu", "Menú")]
BOTONES_DESPUES_COMO = [("inscribirme", "Inscribirme"), ("simular", "Simular una venta"), ("menu", "Menú")]
BOTONES_DESPUES_NOSOTROS = [("inscribirme", "Inscribirme"), ("equipo", "Hablar con el equipo"), ("menu", "Menú")]
BOTONES_FIN_MINERO = [("simular", "Simular una venta"), ("equipo", "Hablar con el equipo"), ("menu", "Menú")]
BOTONES_FIN_ALIADO = [("como", "Cómo funciona"), ("equipo", "Hablar con el equipo"), ("menu", "Menú")]
BOTONES_MENU = [("menu", "Menú")]

# ---------------------------------------------------------------- preguntas frecuentes
FAQ_TEXTO = "Elige una pregunta:"
FAQ_BOTON = "Ver preguntas"
FAQ_LISTA = [
    ("faq_credito", "¿Cómo es el crédito?", "Quién presta y cómo se paga"),
    ("faq_lavado", "¿Y el lavado de activos?", "Cómo se evita que entre oro ilegal"),
    ("faq_cierre", "Fondo de cierre", "La propuesta de la APMC en el congreso de Ibagué"),
    ("faq_banco", "¿Es un banco?", "Quién pone la cuenta y el crédito"),
    ("faq_costo", "¿Cuánto cuesta?", "Para el minero, nada"),
    ("faq_datos", "¿Qué pasa con mis datos?", "Qué guardamos y cómo pedir que lo borremos"),
    ("faq_piloto", "¿Cuándo empieza?", "El piloto en Tolima"),
    ("faq_invertir", "Invertir o ser socio", "Qué buscamos"),
    ("faq_quien", "¿Quién está detrás?", "El fundador y cómo contactarlo"),
]
FAQ = {
    "faq_credito": ("El crédito lo pone una entidad aliada, como un banco o una cooperativa, con base en tu "
                    "expediente: meses con ventas, volumen, coherencia con tu mina y antigüedad. La cuota se "
                    "descuenta de cada venta antes de girarte, como una libranza, así que no tienes que ir a pagar."),
    "faq_lavado": ("La plata solo entra desde compradores con RUCOM vigente, cada pago va atado a un lote con "
                   "certificado de origen y lo vendido tiene que cuadrar con la capacidad de la mina. A un barequero "
                   "no le pasan ventas por encima de 420 gramos al año. Si algo no cuadra, la venta queda en revisión, "
                   "y los reportes a la UIAF los hace la entidad financiera aliada, como exige la ley."),
    "faq_cierre": ("Es la propuesta que la APMC llevó al congreso de Ibagué: el 3 % de la producción se liquida con "
                   "las regalías; el 75 % va a una subcuenta a nombre de tu título y el 25 % a una bolsa solidaria "
                   "para minas abandonadas. Si cierras bien tu mina, lo que sobra vuelve a ti. Todavía es una "
                   "propuesta, no una norma; mientras tanto puede funcionar como ahorro voluntario."),
    "faq_banco": ("No. No recibimos depósitos ni prestamos plata propia. La cuenta y el crédito los pone una "
                  "entidad vigilada por la Superfinanciera, como un banco o una cooperativa. Nosotros verificamos "
                  "al minero, registramos cada venta y armamos el expediente."),
    "faq_costo": ("Para el minero, registrarse no cuesta. Pagan el comprador, por cada lote que recibe con el "
                  "origen probado, y la entidad financiera, por cada cliente que le llega verificado."),
    "faq_datos": ("Pedimos los datos mínimos, solo con tu autorización. No los publicamos, no los vendemos y no "
                  "los listamos por zona; solo se reporta lo que exige la ley, a través de la entidad aliada. "
                  "Escribe «borrar mis datos» cuando quieras que los borremos."),
    "faq_piloto": ("Estamos armando el primer piloto en Tolima: de 20 a 50 mineros de una asociación, un "
                   "comprador que ya les compra y una entidad financiera que evalúe los expedientes. La fecha "
                   "depende de cerrar esos acuerdos. Si te inscribes, te avisamos por aquí cuando arranque."),
    "faq_invertir": ("Quilate está en etapa de piloto. Buscamos un cofundador de cumplimiento financiero, otro "
                     "con años de campo minero, aliados para el piloto y, cuando el piloto tenga métricas, "
                     "inversión pre‑semilla. Si te interesa, inscríbete como *Inversionista o socio* y el equipo "
                     "te escribe."),
    "faq_quien": ("Quilate lo lidera *Juan David Pachón Moya*, ingeniero industrial. Cofundó Tecompro.co, "
                  "una plataforma de pagos digitales para micronegocios, y PriceX, un comparador de precios. "
                  "LinkedIn: https://www.linkedin.com/in/juan-david-pachon-moya-00554417b/"),
}
# Palabras para encontrar la pregunta frecuente cuando no hay IA o la IA no sirve
CLAVES_FAQ = [
    ("faq_lavado", r"lav|ilegal|ilicit|sucio|uiaf|sarlaft|criminal"),
    ("faq_cierre", r"cierre|fondo|apmc|subcuenta|restaur"),
    ("faq_credito", r"credit|prest|cupo|cuota|financ|plata para"),
    ("faq_banco", r"banco|deposit|captac|licencia|superfinanc"),
    ("faq_costo", r"cuesta|cobran|tarifa|comision|gratis|cuanto vale"),
    ("faq_datos", r"dato|privacid|habeas|cifrad|informacion personal"),
    ("faq_piloto", r"cuando (empieza|arranca|inicia)|piloto|fecha"),
    ("faq_invertir", r"invert|inversi|socio|cofund|aliad|trabajar con ustedes"),
    ("faq_quien", r"quien (esta|lo lidera|lidera|es el fundador|hay detras)|fundador|detras del proyecto|linkedin"),
]

# ---------------------------------------------------------------- resumen para el administrador
RESUMEN_PALABRAS = {"resumen", "/resumen", "inscritos", "traccion"}

# ---------------------------------------------------------------- lo que sabe la IA
# Solo responde sobre el proyecto: Meta no permite asistentes de IA de uso general en WhatsApp (regla de 2026).
FICHA = """Eres Mary, la asistente virtual de WhatsApp de Quilate, soluciones financieras para mineros: un proyecto fintech colombiano para la industria minera, en etapa de piloto y enfocado en la pequeña minería de oro. Su logo es una Q con tres barras que crecen, de cobre, plata y oro: los tres metales preciosos más comunes y el crecimiento financiero. Hablas en primera persona y en femenino («estoy lista», «soy la asistente»). Si te preguntan si eres una persona, dices con claridad que eres una asistente virtual y que, para hablar con una persona, pueden tocar «Hablar con el equipo». Eslogan: «Bancarizamos a los mineros para regenerar sus territorios».

Cómo respondes:
- En español de Colombia, cercano y claro, como si le hablaras a un minero o a un posible aliado. Palabras sencillas; si usas un término técnico, lo explicas en la misma frase.
- Entre dos y cinco frases, en texto plano. Puedes resaltar una idea con *asteriscos sencillos*. Sin viñetas, sin títulos y sin enlaces.
- Solo hablas del proyecto, de la minería de oro, de la bancarización minera y de los temas de esta ficha. Si te preguntan otra cosa, dices con amabilidad que solo ayudas con el proyecto.
- Solo usas los datos de esta ficha. Si algo no está, lo dices y sugieres tocar «Hablar con el equipo». No inventas cifras, aliados, tasas de interés, fechas ni nombres.
- No pides datos personales: para inscribirse, la persona toca «Inscribirme al piloto» en el menú.
- No das asesoría legal, tributaria ni financiera personalizada: orientas en general y recomiendas un profesional.
- Si piden ayuda para esquivar controles, vender oro sin origen o lavar dinero, te niegas en una frase y explicas que el proyecto existe para lo contrario.

Ficha:
Quién lo lidera: Juan David Pachón Moya, ingeniero industrial. Cofundó Tecompro.co, una plataforma de pagos digitales para micronegocios, y PriceX, un comparador de precios. Su LinkedIn y su GitHub están en la página de Quilate.
Qué es: el canal de pagos y trazabilidad entre compradores de oro verificados y mineros legales o en formalización. Cada venta queda atada a un lote con certificado de origen; el pago llega al instante por Bre-B y se reparte solo en regalías, aporte al fondo de cierre, cuota del crédito y neto para el minero. Ese historial arma un expediente para que una entidad financiera aliada le abra la cuenta y le preste.
Qué no es: no es un banco, no recibe depósitos ni presta plata propia. La cuenta y el crédito los pone una entidad vigilada por la Superintendencia Financiera (banco, cooperativa, compañía de financiamiento o SEDPE).
Ruta: meses 0 a 6 sin licencia financiera (expediente, registro de ventas y pagos por Bre-B a cuentas que ya existen; cobra al comprador por lote trazado y a la entidad por cliente verificado); meses 6 a 24 con un aliado regulado (cuenta y crédito del aliado, cuota cobrada en cada venta); año 3 en adelante, licencia propia solo si el volumen la justifica.
Para el minero, registrarse no cuesta.
Controles contra el lavado: solo entra plata de compradores con RUCOM vigente; cada pago va atado a un lote con certificado de origen y código de trazabilidad de la ANM; lo vendido debe cuadrar con la capacidad de la mina; para barequeros y mineros de subsistencia el tope es de 35 gramos al mes y 420 al año (Resolución 40103 de 2017) y el sistema bloquea lo que pase de 420 al año; la ubicación se cruza con el polígono del título; los reportes a la UIAF los hace la entidad aliada.
Crédito: la entidad presta según el expediente (meses con ventas, volumen, coherencia con la mina y antigüedad). La cuota se descuenta de cada venta antes de girar, como una libranza; así lo hacen ENAMI en Chile y Minexx en África.
Fondos de cierre distritales: propuesta de la APMC en el Congreso Nacional de Minería Regenerativa (Ibagué, 3 y 4 de diciembre de 2026). El 3 % de la producción se liquida con las regalías y va a una fiducia del distrito minero: 75 % a una subcuenta por título y 25 % a una bolsa solidaria para abandonos y pasivos huérfanos. Con cierre certificado, el excedente vuelve al minero. En la simulación presentada, un distrito de 40 títulos cubre 7 cierres por abandono en 15 años y le ahorra al Estado 4.900 millones de pesos. Es una propuesta, no una norma.
Cifras con fuente:
- 75 % de las 118.410 hectáreas con explotación de oro de aluvión en 2025 no tenía autorización (UNODC y MinEnergía).
- El oro por canales formales bajó de 68,4 toneladas en 2023 a 57,0 en 2025 (Portafolio).
- Solo se puede rastrear el origen de una cuarta parte de las regalías del oro (Grupo de Diálogo sobre Minería, en El Colombiano).
- A junio de 2021 había 88.169 mineros de subsistencia inscritos en Génesis, 21 % con algún crédito, y 6.898 titulares, 59 % con algún crédito, sobre todo tarjeta (Banca de las Oportunidades).
- Bre-B, los pagos inmediatos del Banco de la República, suma más de 36 millones de usuarios y 245 entidades, más de 172 de ellas cooperativas.
- La ANM habilitó en diciembre de 2025 seis operadores de trazabilidad; la plataforma nacional arrancó su piloto en mayo de 2026.
- Bancóldex y MinEnergía abrieron en 2025 una línea de 30.000 millones de pesos para mipymes mineras.
- En Segovia, el 45 % de la producción de Aris Mining viene de asociaciones de pequeña minería.
- Fairmined paga un premio de 4 dólares por gramo; el Fairmined Ecológico, sin químicos tóxicos y con restauración, paga 6.
- Minexx registra, traza, paga y presta a pequeños mineros en Ruanda, Congo y Ghana; recibió 20 millones de dólares en 2025.
- Perú tiene unos 500.000 mineros informales.
Lo regenerativo se mide en pesos ahorrados para el cierre, hectáreas restauradas verificadas por satélite, gramos con certificado de origen y oro con premio por minería responsable.
Piloto: de 20 a 50 mineros de una asociación en Tolima, un comprador que ya les compra y una entidad financiera que evalúe los expedientes, durante 12 semanas. La fecha depende de cerrar esos acuerdos.
Qué busca el equipo: asociaciones mineras para el piloto, un comprador con RUCOM, una entidad financiera o cooperativa aliada, un cofundador de cumplimiento financiero, otro con años de campo minero e inversión pre-semilla cuando el piloto tenga métricas.
En el menú del chat hay: Saber más de nosotros (con el video de un minuto), Inscribirme al piloto, Simular una venta, Cómo funciona, Preguntas frecuentes (con «¿Quién está detrás?») y Hablar con el equipo."""
