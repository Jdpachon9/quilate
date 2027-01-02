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
PAGINA = "https://quilate.com.co/"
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
    ("simular", "Simular una venta", "Oro, esmeraldas, carbón u otro mineral: cómo se reparte el pago"),
    ("como", "Cómo funciona", "Los cuatro pasos, de la venta al crédito"),
    ("preguntas", "Preguntas frecuentes", "Minerales, crédito, lavado, cierre, datos y costos"),
    ("app", "Abrir Quilate en la web", "Simula ventas y crédito con tu nombre, sin descargar nada"),
    ("equipo", "Hablar con el equipo", "Déjanos tu mensaje y te escribimos"),
]

# «Saber más de nosotros»: primero el enlace al video (WhatsApp le arma la vista previa) y luego quiénes somos
NOSOTROS_VIDEO = "Mira Quilate en un minuto:\n{url}"
NOSOTROS = (
    "*Quilate* es un proyecto de soluciones financieras para la pequeña y mediana minería de cualquier mineral: "
    "oro, plata, esmeraldas, carbón, minerales críticos, materiales de construcción y los demás. Nació en el "
    "Congreso Nacional de Minería Regenerativa, en Ibagué, en diciembre de 2026.\n\n"
    "Queremos que cada minero legal cobre lo que vende al instante y con soporte, ahorre para el cierre de su mina "
    "y arme el historial que le abre el crédito. Empezamos con un piloto en Colombia y queremos llegar a toda "
    "América Latina.\n\n"
    "Lo lidera *Juan David Pachón Moya*, ingeniero industrial, cofundador de Tecompro.co y PriceX.\n"
    "LinkedIn: https://www.linkedin.com/in/juan-david-pachon-moya-00554417b/"
)

COMO = (
    "*Así funciona*\n\n"
    "1. Te registras por este WhatsApp: cédula, título minero o inscripción en Génesis como minero de "
    "subsistencia, y la ubicación de la mina.\n"
    "2. Vendes lo que sacas, sea oro, esmeraldas, carbón u otro mineral, a un comprador verificado, con "
    "certificado de origen.\n"
    "3. Cobras al instante por Bre‑B, con la venta ya repartida: las regalías de tu mineral, ahorro para el "
    "cierre de la mina y cuota del crédito.\n"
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
    ("barequero", "Barequero o subsistencia", "Barequeo, chatarreo o guaqueo inscrito en Génesis"),
    ("asociacion", "Asociación o cooperativa", "De mineros pequeños o de subsistencia"),
    ("comprador", "Comprador de minerales", "Comercializadora, planta de beneficio o exportador"),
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
MUNICIPIO_OTRA_VEZ = "Escríbeme el municipio y el departamento, separados por una coma."
NUMERO_OTRA_VEZ = "Escríbeme solo el número, por ejemplo 35."
LIBRE_OTRA_VEZ = "Cuéntamelo en una línea, por favor."
OPCION_OTRA_VEZ = "Elige una de las opciones, por favor."

_MINERAL = {"clave": "mineral", "texto": "¿Qué mineral explotas?", "boton": "Elegir",
            "lista": [("oro", "Oro", ""), ("plata", "Plata o platino", ""),
                      ("esmeraldas", "Esmeraldas u otras gemas", ""), ("carbon", "Carbón", ""),
                      ("metalicos", "Metálicos y críticos", "Cobre, hierro, zinc, níquel, coltán, tierras raras"),
                      ("construccion", "Arenas, gravas, arcillas", "Materiales de construcción"),
                      ("no_metalicos", "Otros no metálicos", "Calizas, fosfatos, yeso, sal y otros"),
                      ("varios", "Varios minerales", ""), ("otro", "Otro mineral", "")]}
# La minería de subsistencia solo cubre metales y piedras preciosas, arenas y gravas de río y arcillas
_MINERAL_SUBSISTENCIA = {**_MINERAL, "texto": "¿Qué mineral sacas?",
                         "lista": [("oro", "Oro", ""), ("plata", "Plata o platino", ""),
                                   ("esmeraldas", "Esmeraldas u otras gemas", ""),
                                   ("construccion", "Arenas, gravas, arcillas", ""),
                                   ("varios", "Varios minerales", ""), ("otro", "Otro mineral", "")]}
_PAGO = {"clave": "pago", "texto": "¿Cómo te pagan hoy lo que vendes?",
         "botones": [("efectivo", "Efectivo"), ("transferencia", "Transferencia"), ("ambos", "Los dos")]}
_NEGADO = {"clave": "negado",
           "texto": "¿Algún banco te ha negado una cuenta o un crédito, o te cerró la cuenta, por ser minero?",
           "botones": [("si", "Sí"), ("no", "No"), ("no_pedido", "No he pedido")]}
_CREDITO = {"clave": "credito_para", "texto": "Si te prestaran, ¿para qué usarías el crédito?", "boton": "Elegir",
            "lista": [("equipos", "Equipos y maquinaria", ""), ("capital", "Capital de trabajo", ""),
                      ("tramites", "Formalización y trámites", ""), ("cierre", "Cierre y restauración", ""),
                      ("ninguno", "No necesito crédito", "")]}
_NO_DECIR = ("nd", "Prefiero no decir", "")
# Las ventas se preguntan en pesos: sirven igual para gramos de oro, quilates de esmeralda o toneladas de carbón
PREGUNTAS = {
    "titular": [
        _MINERAL, _PAGO,
        {"clave": "venta_mes", "texto": "¿Cuánto vendes al mes, más o menos?", "boton": "Elegir",
         "lista": [("v1", "Menos de $5 millones", ""), ("v2", "De $5 a 20 millones", ""),
                   ("v3", "De $20 a 100 millones", ""), ("v4", "Más de $100 millones", ""), _NO_DECIR]},
        _NEGADO, _CREDITO,
    ],
    "barequero": [
        _MINERAL_SUBSISTENCIA, _PAGO,
        {"clave": "venta_mes", "texto": "¿Cuánto vendes al mes, más o menos?", "boton": "Elegir",
         "lista": [("v1", "Menos de $2 millones", ""), ("v2", "De $2 a 5 millones", ""),
                   ("v3", "De $5 a 15 millones", ""), ("v4", "Más de $15 millones", ""), _NO_DECIR]},
        _NEGADO, _CREDITO,
    ],
    "asociacion": [
        {"clave": "asociados", "texto": "¿Cuántos mineros tiene la asociación o cooperativa?", "numero": True},
        {**_MINERAL, "texto": "¿Qué mineral explotan?"},
        _PAGO,
        {"clave": "venta_mes", "texto": "¿Cuánto venden entre todos al mes, más o menos?", "boton": "Elegir",
         "lista": [("v1", "Menos de $20 millones", ""), ("v2", "De $20 a 100 millones", ""),
                   ("v3", "De $100 a 500 millones", ""), ("v4", "Más de $500 millones", ""), _NO_DECIR]},
        {**_NEGADO, "texto": "¿A la asociación o a sus asociados les han negado cuentas o créditos por ser mineros?"},
        _CREDITO,
    ],
    "comprador": [
        {**_MINERAL, "texto": "¿Qué mineral compras?"},
        {"clave": "compra_mes", "texto": "¿Cuánto les compras al mes a pequeños mineros?", "boton": "Elegir",
         "lista": [("c1", "Menos de $50 millones", ""), ("c2", "De $50 a 200 millones", ""),
                   ("c3", "De $200 a 1.000 millones", ""), ("c4", "Más de $1.000 millones", ""), _NO_DECIR]},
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
              "cuando arranque en tu zona.")
FIN_ALIADO = "Gracias, {nombre}. Quedaste registrado y el equipo te escribe pronto a este número."
# ---------------------------------------------------------------- la app en la página
# Quilate se usa en su página, desde el navegador, sin descargar nada: una app instalada no recibe bien las
# actualizaciones y obliga a borrarla y volver a bajarla. Al terminar la inscripción, Mary manda un botón con la
# dirección de la app y, después del #, el primer nombre, el perfil, el mineral y el rango de ventas. Esa parte de la
# dirección no viaja a ningún servidor: la app la lee y la guarda solo en el celular de la persona. La app no muestra
# saldo real: arranca en cero para simular, y la cuenta la abre una entidad aliada cuando arranque el piloto.
APP_BOTON = "Abrir mi Quilate"
APP_BOTON_GENERAL = "Abrir Quilate"
APP_MINERO = ("Te armé tu Quilate con tu nombre: arranca en cero para que simules tus ventas, tu expediente de "
              "crédito y tu ahorro. Se abre en el navegador, sin descargar nada.")
APP_ALIADO = ("Te armé tu Quilate con tu nombre: arranca en cero para que veas, con tus propios números, cómo "
              "funciona la plataforma. Se abre en el navegador, sin descargar nada.")
APP_GENERAL = ("Quilate funciona en su página, desde el navegador de tu celular o tu computador, sin descargar nada. "
               "Ahí ves qué hacemos, te registras y simulas ventas, crédito y ahorro.")
# Los minerales de la inscripción con el nombre que usa la app (arenas, gravas y arcillas van como arenas)
APP_MINERAL = {"oro": "oro", "plata": "plata", "esmeraldas": "esmeraldas", "carbon": "carbon",
               "metalicos": "metalicos", "construccion": "arenas", "no_metalicos": "no_metalicos"}
NO_DECIR = _NO_DECIR[1]
NO_GUARDADO = ("Tuve un problema para guardar tu inscripción. Escríbeme *inscribirme* en un rato y lo "
               "intentamos de nuevo.")

# ---------------------------------------------------------------- simulación de una venta
# Las plantillas con {llaves} se llenan con los datos de cada mineral (bot/minerales.py)
SIM_MINERAL = "¿Qué mineral vas a vender?"
SIM_MINERAL_BOTON = "Elegir mineral"
SIM_TIPO = "¿Cómo trabajas? *Subsistencia* es la minería sin título inscrita en Génesis, como el barequeo."
BOTONES_SIM_TIPO = [("sim_titular", "Con título"), ("sim_barequero", "Subsistencia"), ("sim_otro", "Otro")]
SIM_CANTIDAD = "¿{cuantos} {plural} de {texto} vas a vender? Escribe solo el número, por ejemplo {ejemplo}."
SIM_CANTIDAD_OTRA_VEZ = "Escríbeme solo el número de {plural}, por ejemplo {ejemplo}."
SIM_CANTIDAD_MUCHO = "En esta simulación llego hasta {maximo} {plural}. Escríbeme una cantidad menor."
SIM_PRECIO = "¿A cuánto te pagan {el} de {texto}? Escríbeme el valor en pesos."
SIM_PRECIO_OTRA_VEZ = "Escríbeme el valor en pesos con números, por ejemplo 250000 o 250 mil."
SIM_PRECIO_MUCHO = "Ese valor parece el total de la venta. Escríbeme lo que te pagan por {un}, en pesos."
SIM_SIN_SUBSISTENCIA = "Este mineral no tiene minería de subsistencia, así que lo simulé con título minero."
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
    ("faq_minerales", "¿Qué minerales atienden?", "Oro, esmeraldas, carbón, críticos y los demás"),
    ("faq_lavado", "¿Y el lavado de activos?", "Cómo se evita que entren minerales ilegales"),
    ("faq_cierre", "Fondo de cierre", "La propuesta de la APMC en el congreso de Ibagué"),
    ("faq_banco", "¿Es un banco?", "Quién pone la cuenta y el crédito"),
    ("faq_costo", "¿Cuánto cuesta?", "Para el minero, nada"),
    ("faq_datos", "¿Qué pasa con mis datos?", "Qué guardamos y cómo pedir que lo borremos"),
    ("faq_piloto", "¿Cuándo empieza?", "El piloto en Colombia"),
    ("faq_invertir", "Invertir o ser socio", "Qué buscamos"),
    ("faq_quien", "¿Quién está detrás?", "El fundador y cómo contactarlo"),
]
FAQ = {
    "faq_credito": ("El crédito lo pone una entidad aliada, como un banco o una cooperativa, con base en tu "
                    "expediente: meses con ventas, volumen, coherencia con tu mina y antigüedad. La cuota se "
                    "descuenta de cada venta antes de girarte, como una libranza, así que no tienes que ir a pagar."),
    "faq_minerales": ("Todos. Atendemos a la pequeña y mediana minería legal de cualquier mineral: oro, plata y "
                      "platino; esmeraldas y otras piedras preciosas; carbón; cobre, níquel, coltán, tierras raras y "
                      "demás minerales críticos; y materiales de construcción, como arenas, gravas y arcillas. Cada "
                      "venta se reparte con las regalías que fija la ley para su mineral, del 1 % en los materiales "
                      "de construcción al 12 % en el níquel. Empezamos con un piloto en Colombia y "
                      "queremos llegar a toda América Latina."),
    "faq_contrato": ("Cada venta queda en un contrato que firman tú y el comprador: peso, pureza, precio, plazo de pago y "
                     "descuentos, todo por escrito. Su *sello* es un código que cambia por completo si alguien toca un "
                     "solo número, y se guarda en una blockchain pública, un registro que tienen miles de computadores "
                     "y que nadie puede editar, ni nosotros. Ahí no van nombres ni montos, y no necesitas "
                     "criptomonedas: te pagan por Bre‑B, en pesos. Si el comprador no paga, el contrato sirve para "
                     "cobrarle.\n\nCambia un dato de un contrato firmado y mira cómo se rompe el sello: "
                     "https://quilate.com.co/#contratos"),
    "faq_lavado": ("El dinero solo entra desde compradores con RUCOM vigente, cada pago va atado a un lote con "
                   "certificado de origen y lo vendido tiene que cuadrar con la capacidad de la mina. A un minero de "
                   "subsistencia no le pasan ventas por encima de su tope del año, como 420 gramos de oro o 600 "
                   "quilates de esmeralda. Si algo no cuadra, la venta queda en revisión, y los reportes a la UIAF "
                   "los hace la entidad financiera aliada, como exige la ley."),
    "faq_cierre": ("Es la propuesta que la APMC llevó al congreso de Ibagué: el 3 % de la producción se liquida con "
                   "las regalías; el 75 % va a una subcuenta a nombre de tu título y el 25 % a una bolsa solidaria "
                   "para minas abandonadas. Si cierras bien tu mina, lo que sobra vuelve a ti. Todavía es una "
                   "propuesta, no una norma; mientras tanto puede funcionar como ahorro voluntario."),
    "faq_banco": ("No. No recibimos depósitos ni prestamos dinero propio. La cuenta y el crédito los pone una "
                  "entidad vigilada por la Superfinanciera, como un banco o una cooperativa. Nosotros verificamos "
                  "al minero, registramos cada venta y armamos el expediente."),
    "faq_costo": ("Para el minero, registrarse no cuesta. Pagan el comprador, por cada lote que recibe con el "
                  "origen probado, y la entidad financiera, por cada cliente que le llega verificado."),
    "faq_datos": ("Pedimos los datos mínimos, solo con tu autorización. No los publicamos, no los vendemos y no "
                  "los listamos por zona; solo se reporta lo que exige la ley, a través de la entidad aliada. "
                  "Escribe «borrar mis datos» cuando quieras que los borremos."),
    "faq_piloto": ("Estamos armando el primer piloto en Colombia: de 20 a 50 mineros de una asociación, un "
                   "comprador que ya les compra y una entidad financiera que evalúe los expedientes. La zona y "
                   "la fecha dependen de los aliados que se sumen. Si te inscribes, te avisamos por aquí cuando "
                   "arranque."),
    "faq_invertir": ("Quilate es un prototipo funcional y prepara su primer piloto. Buscamos un cofundador de cumplimiento financiero, otro "
                     "con años de campo minero, aliados para el piloto y, cuando el piloto tenga métricas, "
                     "inversión pre‑semilla. Si te interesa, inscríbete como *Inversionista o socio* y el equipo "
                     "te escribe."),
    "faq_quien": ("Quilate lo lidera *Juan David Pachón Moya*, ingeniero industrial. Cofundó Tecompro.co, "
                  "una plataforma de pagos digitales para micronegocios, y PriceX, un comparador de precios. "
                  "LinkedIn: https://www.linkedin.com/in/juan-david-pachon-moya-00554417b/"),
}
# Palabras para encontrar la pregunta frecuente cuando no hay IA o la IA no sirve; se revisan en este orden
CLAVES_FAQ = [
    ("faq_lavado", r"lav|ilegal|ilicit|sucio|uiaf|sarlaft|criminal"),
    ("faq_contrato", r"contratos?\b|blockchain|cadena de bloques|bitcoin|cripto|\bsello|\bfirm(a|an|ar|o)\b|incumpl|"
                     r"no me pag|estaf"),
    ("faq_cierre", r"cierre|fondo|apmc|subcuenta|restaur"),
    ("faq_credito", r"credit|prest|cupo|cuota|financ|plata para"),
    ("faq_banco", r"banco|deposit|captac|licencia|superfinanc"),
    ("faq_costo", r"cuesta|cobran|tarifa|comision|gratis|cuanto vale"),
    ("faq_datos", r"dato|privacid|habeas|cifrad|informacion personal"),
    ("faq_piloto", r"cuando (empieza|arranca|inicia)|piloto|fecha"),
    ("faq_invertir", r"invert|inversi|socio|cofund|aliad|trabajar con ustedes"),
    ("faq_quien", r"quien (esta|lo lidera|lidera|es el fundador|hay detras)|fundador|detras del proyecto|linkedin"),
    ("faq_minerales", r"\bminerale?s?\b|esmerald|carbon|platino|\bplata y|y plata\b|de plata\b|cobre|niquel|hierro|"
                      r"coltan|tierras raras|critic|arena|grava|arcilla|caliza|solo oro|otros metales|regalia"),
]

# ---------------------------------------------------------------- resumen para el administrador
RESUMEN_PALABRAS = {"resumen", "/resumen", "inscritos", "traccion"}

# ---------------------------------------------------------------- lo que sabe la IA
# Solo responde sobre el proyecto: Meta no permite asistentes de IA de uso general en WhatsApp (regla de 2026).
FICHA = """Eres Mary, la asistente virtual de WhatsApp de Quilate, soluciones financieras para mineros: un proyecto fintech colombiano para la industria minera. Es un prototipo funcional y busca aliados para su primer piloto. Atiende a la pequeña y mediana minería legal de cualquier mineral: oro, plata y platino; esmeraldas y otras piedras preciosas; carbón; cobre, níquel, coltán, tierras raras y demás minerales críticos; y materiales de construcción, como arenas, gravas y arcillas. Empieza con un piloto en Colombia y quiere llegar a la minería de toda América Latina. Su logo es una Q con tres barras que crecen, de cobre, plata y oro: la riqueza mineral y el crecimiento financiero. Hablas en primera persona y en femenino («estoy lista», «soy la asistente»). Si te preguntan si eres una persona, dices con claridad que eres una asistente virtual y que, para hablar con una persona, pueden tocar «Hablar con el equipo». Eslogan: «Bancarizamos a los mineros para regenerar sus territorios».

Cómo respondes:
- En español de Colombia, cercano y claro, como si le hablaras a un minero o a un posible aliado. Palabras sencillas; si usas un término técnico, lo explicas en la misma frase.
- Entre dos y cinco frases, en texto plano. Puedes resaltar una idea con *asteriscos sencillos*. Sin viñetas, sin títulos y sin enlaces.
- Solo hablas del proyecto, de la minería, de la bancarización minera y de los temas de esta ficha. Si te preguntan otra cosa, dices con amabilidad que solo ayudas con el proyecto.
- Solo usas los datos de esta ficha. Si algo no está, lo dices y sugieres tocar «Hablar con el equipo». No inventas cifras, precios, aliados, tasas de interés, fechas ni nombres.
- No haces cuentas: si preguntan cuánto les llega por una venta, les dices que toquen «Simular una venta» en el menú.
- No pides datos personales: para inscribirse, la persona toca «Inscribirme al piloto» en el menú.
- No das asesoría legal, tributaria ni financiera personalizada: orientas en general y recomiendas un profesional.
- Si piden ayuda para esquivar controles, vender minerales sin origen o lavar dinero, te niegas en una frase y explicas que el proyecto existe para lo contrario.

Ficha:
Quién lo lidera: Juan David Pachón Moya, ingeniero industrial. Cofundó Tecompro.co, una plataforma de pagos digitales para micronegocios, y PriceX, un comparador de precios. Su LinkedIn y su GitHub están en la página de Quilate.
Qué es: el canal de pagos y trazabilidad entre compradores de minerales verificados y mineros legales o en formalización. Cada venta queda atada a un lote con certificado de origen; el pago llega al instante por Bre-B y se reparte solo en regalías, aporte al fondo de cierre, cuota del crédito y neto para el minero. Ese historial arma un expediente para que una entidad financiera aliada le abra la cuenta y le preste.
Qué no es: no es un banco, no recibe depósitos ni presta dinero propio. La cuenta y el crédito los pone una entidad vigilada por la Superintendencia Financiera (banco, cooperativa, compañía de financiamiento o SEDPE).
Ruta: meses 0 a 6 sin licencia financiera (expediente, registro de ventas y pagos por Bre-B a cuentas que ya existen; cobra al comprador por lote trazado y a la entidad por cliente verificado); meses 6 a 24 con un aliado regulado (cuenta y crédito del aliado, cuota cobrada en cada venta); año 3 en adelante, licencia propia solo si el volumen la justifica.
Para el minero, registrarse no cuesta.
Regalías por mineral (artículo 16 de la Ley 141 de 1994, modificado por la Ley 756 de 2002), sobre el valor en boca de mina: oro y plata, 4 % (el oro de aluvión en contratos de concesión, 6 %); platino, 5 %; esmeraldas y demás piedras preciosas, 1,5 %; carbón, 5 % si la mina saca menos de 3 millones de toneladas al año y 10 % si saca más; níquel, 12 %; hierro, cobre y demás metálicos, 5 %; sal, 12 %; minerales radiactivos, 10 %; no metálicos, 3 %; calizas, yesos, arcillas, gravas y demás materiales de construcción, 1 %. El precio base lo fija la autoridad minera; en el oro, la plata y el platino es el 80 % del precio internacional promedio del mes anterior.
Minería de subsistencia (Resolución 40103 de 2017): sin título, a cielo abierto e inscrita en Génesis; solo cubre metales preciosos, piedras preciosas y semipreciosas, arenas y gravas de río y arcillas. El carbón y los demás minerales siempre van con título. Topes: metales preciosos, 35 gramos al mes y 420 al año; esmeraldas, 50 quilates al mes y 600 al año; morrallas y piedras semipreciosas, 1.000 quilates al mes y 12.000 al año; arenas y gravas de río, 120 metros cúbicos al mes y 1.440 al año; arcillas, 80 toneladas al mes y 960 al año. El sistema deja en revisión lo que pase del tope del mes y bloquea lo que pase del tope del año.
Controles contra el lavado: solo entra dinero de compradores con RUCOM vigente, el registro de comercializadores de minerales; cada pago va atado a un lote con certificado de origen y, donde exista, código de trazabilidad de la ANM; lo vendido debe cuadrar con la capacidad de la mina; la ubicación se cruza con el polígono del título; los reportes a la UIAF los hace la entidad aliada.
Contratos blindados: cada venta queda en un contrato de compraventa de doce cláusulas en lenguaje sencillo: peso en balanza verificada, calidad con tres muestras y laboratorio si hay diferencia, precio sin descuentos que no estén escritos, pago por Bre-B el mismo día, origen, incumplimiento y firma electrónica (Ley 527 de 1999 y Decreto 2364 de 2012). Lo firman el minero y el comprador desde su celular. Al final del día, las huellas de los contratos, unos códigos que cambian por completo si cambia un solo número, se resumen en un acta que se registra en la blockchain de Bitcoin con OpenTimestamps, un servicio abierto y gratuito. Ahí no van nombres, cantidades ni precios. El sello prueba que nadie cambió el contrato y desde cuándo existe, aunque Quilate deje de existir. No prueba que el mineral sea legal, no obliga a pagar por sí solo y no mueve dinero: de eso se encargan el certificado de origen, el contrato firmado y Bre-B. Nadie necesita criptomonedas, y Quilate no tiene moneda ni token propio. El modelo de contrato es un borrador y debe revisarlo un abogado antes del piloto. Más adelante, cuando varias entidades necesiten ver el mismo estado de cada venta, lo llevará un contrato inteligente en una red pública: está escrito y probado, todavía sin usar, y costaría menos de 100 pesos por venta. En la página, en Contratos blindados, hay un contrato de ejemplo firmado y sellado: si la persona cambia un dato, el sello se rompe.
Crédito: la entidad presta según el expediente (meses con ventas, volumen, coherencia con la mina y antigüedad). La cuota se descuenta de cada venta antes de girar, como una libranza; así lo hacen ENAMI en Chile y Minexx en África.
Fondos de cierre distritales: propuesta de la APMC en el Congreso Nacional de Minería Regenerativa (Ibagué, 3 y 4 de diciembre de 2026). El 3 % de la producción se liquida con las regalías y va a una fiducia del distrito minero: 75 % a una subcuenta por título y 25 % a una bolsa solidaria para abandonos y pasivos huérfanos. Con cierre certificado, el excedente vuelve al minero. En la simulación presentada, un distrito de 40 títulos cubre 7 cierres por abandono en 15 años y le ahorra al Estado 4.900 millones de pesos. Es una propuesta, no una norma.
Cifras con fuente:
- Las exportaciones mineras de Colombia sumaron 16.060 millones de dólares en 2025, 5 % menos que en 2024 (Asociación Colombiana de Minería, con datos del DANE).
- Esmeraldas: Colombia exporta cerca del 95 % de las que produce, unos 3,8 millones de quilates al año, y en 2025 vendió afuera unos 116 millones de dólares (Fedesmeraldas).
- Carbón: la producción bajó de unos 68 millones de toneladas en 2022 a unos 51 millones en 2025, y las exportaciones de carbón y coque, de 12.000 millones de dólares a menos de 5.000 millones (Fenalcarbón). La caída pone en riesgo más de 25.000 empleos directos y unos 100.000 indirectos. Cundinamarca, Boyacá, Norte de Santander y Córdoba tienen cerca de 900 títulos de pequeña y mediana minería de carbón.
- Minerales críticos: Colombia tiene 17 grupos de minerales estratégicos y en 2026 la ANM propuso ampliarlos a 28, con el litio, el uranio y algunas tierras raras; el DNP y MinEnergía preparan un CONPES de minerales estratégicos y críticos para 2026 a 2032. El cobre, el níquel y el coltán son claves para la transición energética.
- Oro: el 75 % de las 118.410 hectáreas con explotación de oro de aluvión en 2025 no tenía autorización (UNODC y MinEnergía); el oro por canales formales bajó de 68,4 toneladas en 2023 a 57,0 en 2025 (Portafolio); y solo se puede rastrear el origen de una cuarta parte de las regalías del oro (Grupo de Diálogo sobre Minería, en El Colombiano).
- A junio de 2021 había 88.169 mineros de subsistencia inscritos en Génesis, 21 % con algún crédito, y 6.898 titulares, 59 % con algún crédito, sobre todo tarjeta (Banca de las Oportunidades).
- Bre-B, los pagos inmediatos del Banco de la República, suma más de 36 millones de usuarios y 245 entidades, más de 172 de ellas cooperativas.
- La ANM habilitó en diciembre de 2025 seis operadores de trazabilidad. Registrar cada compra en su plataforma es obligatorio por etapas (Resolución 3824 de 2025): gran minería desde el 19 de noviembre de 2026; compras a mineros de subsistencia desde el 15 de enero de 2027; mediana minería desde el 18 de febrero de 2027; pequeña minería desde el 18 de febrero de 2028, y áreas de reserva especial, legalización y subcontratos desde el 18 de agosto de 2028.
- Bancóldex y MinEnergía abrieron en 2025 una línea de 30.000 millones de pesos para mipymes mineras.
- En Segovia, el 45 % de la producción de Aris Mining viene de asociaciones de pequeña minería.
- Fairmined paga un premio de 4 dólares por gramo de oro; el Fairmined Ecológico, sin químicos tóxicos y con restauración, paga 6.
- Minexx registra, traza, paga y presta a pequeños mineros en Ruanda, Congo y Ghana; recibió 20 millones de dólares en 2025.
- Perú tiene unos 500.000 mineros informales.
Lo regenerativo se mide en pesos ahorrados para el cierre, hectáreas restauradas verificadas por satélite, ventas con certificado de origen y premios por minería responsable, como Fairmined en el oro.
Piloto: en Colombia, con 20 a 50 mineros de una asociación, un comprador que ya les compra y una entidad financiera que evalúe los expedientes, durante 12 semanas. La zona, la mina y la fecha del piloto todavía no están definidas: dependen de los aliados que se sumen. Si preguntan dónde será, lo dices así y no nombras ningún municipio ni departamento.
Qué busca el equipo: asociaciones mineras de cualquier mineral para el piloto, un comprador con RUCOM, una entidad financiera o cooperativa aliada, un cofundador de cumplimiento financiero, otro con años de campo minero e inversión pre-semilla cuando el piloto tenga métricas.
Página: Quilate funciona en su página, quilate.com.co, desde el navegador del celular o del computador, y por este chat. No hay que descargar ni instalar nada, y no está en Play Store ni en App Store; si preguntan por una app para descargar, lo explicas así. Quien se inscribe recibe un botón para abrir su Quilate con su nombre: arranca en cero para simular ventas, crédito y ahorro. No hay saldo real, porque la cuenta la abre la entidad aliada cuando arranque el piloto.
En el menú del chat hay: Saber más de nosotros (con el video de un minuto), Inscribirme al piloto, Simular una venta (de cualquier mineral), Cómo funciona, Preguntas frecuentes (con «¿Qué minerales atienden?» y «¿Quién está detrás?»), Abrir Quilate en la web y Hablar con el equipo."""
