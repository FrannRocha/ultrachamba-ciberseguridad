"""
Catalogo de formacion gratuita, con cada URL comprobada con una peticion real.

Este archivo es la fuente escrita a mano; `cursos.py` la puntua y la verifica.
Se escribe a mano a proposito: los cursos no tienen APIs ni bolsas que
rastrear, y una lista corta y comprobada vale mas que un rastreador que
devuelve ruido.

Como se lleno. Un agente verifico las 26 entradas una por una con peticiones
reales el 18-20 de agosto de 2026, distinguiendo lo gratis de verdad de lo que
solo lo parece. Lo que no se pudo confirmar quedo fuera o marcado.

Ampliado el 9-dic-2026 con 13 entradas mas, cada una abierta con una peticion
real ese dia y con lo que la pagina CONFIRMA (gratis, horas, credencial). Lo que
la pagina no confirmo no se escribio: donde las horas no constan, `duracion` lo
dice y el planificador de los ULTRAGENTES asume 20 horas, y lo avisa. Salieron
de un hueco medido: el ULTRAGENTE de Carrera solo encontraba UN paso gratuito
para el rol de GRC, porque el catalogo no tenia nada gratis de ISO 27001, de
SOC practico ni de seguridad de IA.

Ampliado otra vez el 9-dic-2026 (noche) con 4 entradas para el ULTRAGENTE del
10%: EF SET (certificado de ingles gratis), CyberDefenders y Blue Team Labs
Online (laboratorios SOC gratis) y Networking Basics de Cisco. Y con 3 mas para
el hueco que el plan de SOC decia que el catalogo no cubria (sistemas
operativos y EDR): Linux Unhatched, Introduction to Linux (LFS101) y la ruta
SC-200 de Microsoft Learn en espanol (Defender XDR y para punto de conexion).

Campos que no son del curso sino de COMO se usa:
  practicas      las practicas del 10% (`ultragentes/conocimiento.PRACTICAS_10`)
                 donde este recurso sirve de "donde": los habitos que reserva el
                 plan de Carrera lo citan con su URL.
  roles          si solo sirve a ciertos roles (claves de ROLES); sin el, a todos.
  solo_certifica certifica lo que ya sabes y no ensena (EF SET): el plan de
                 estudio no lo cuenta como curso.
  requiere_cursos  nombres de entradas de este catalogo que el proveedor pide
                 antes: el plan de Carrera no propone este curso antes que ellas.

Cambios del mundo que este catalogo ya refleja (comprobados el 9-dic-2026):
  - ISC2 Certified in Cybersecurity (CC): el programa "One Million" con curso
    y examen GRATIS cerro inscripciones nuevas el 20 de mayo de 2026.
  - picoCTF ahora se llama CyLab Security Academy (cylabacademy.org), la
    plataforma gratuita de Carnegie Mellon; mismas cuentas y progreso.
  - LetsDefend firmo su adquisicion por Hack The Box.
  - Lakera Gandalf redirige ahora a "Agent Breaker" (play.lakera.ai).

Descartados con evidencia, para que nadie los vuelva a proponer:
  - SANS Cyber Aces: RETIRADO por la propia SANS el 1 de junio de 2023.
  - Mexico X: caido, 522 de Cloudflare tambien en navegador real.
  - Jovenes Construyendo el Futuro: exige NO estudiar. El usuario estudia.
  - "Talento Tierra": no existe con ese nombre.
  - Microsoft Virtual Training Days: ya NO regala el examen, solo 50% de
    descuento. Cualquier guia que diga "AZ-900 gratis con MVTD" esta vieja.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# El hallazgo que reordena la lista: ORACLE regala curso Y examen.
#
# Comparado el 18-ago-2026:
#     AWS Cloud Practitioner ...... 100 USD el examen
#     Microsoft AZ-900 ............  99 USD el examen
#     Cisco CCST Cybersecurity .... 125 USD el examen
#     Oracle OCI Foundations ......   0 USD, curso y examen
#
# Para alguien con presupuesto limitado, esa diferencia decide. Y desde el 10 de
# agosto de 2026 Oracle amplio la gratuidad al nivel Associate, que en un CV
# junior pesa mucho mas que un curso de introduccion.
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# NIVEL de cada curso (9-dic-2026). Tres valores, con un criterio que se puede
# discutir pero no adivinar:
#
#   entry     sin requisitos previos: se empieza de cero.
#   medium    pide bases: programar, redes, o haber hecho un "entry" del area.
#   advanced  pide experiencia profesional o un "medium" del area.
#
# Donde el proveedor DICE el nivel en su pagina, `nivel_fuente` lo cita; en el
# resto es una clasificacion propia por el temario. El planificador de los
# ULTRAGENTES lo usa: no propone un "medium" de un area de la que aun no tienes
# ninguna base.
# ---------------------------------------------------------------------------
NIVELES_CURSO = ("entry", "medium", "advanced")

CATALOGO = [
    {
        "nombre": "OCI Foundations Associate",
        "nivel": "entry",
        "institucion": "Oracle University",
        "url": "https://mylearn.oracle.com/ou/learning-path/become-an-oci-foundations-associate-2026/",
        "area": "nube", "modalidad": "linea", "gratis": "total",
        "credencial": "Oracle Cloud Infrastructure Foundations Associate (vigencia 24 meses)",
        "convocatoria": "permanente", "duracion": "10-15 horas", "idioma": "ingles",
        "descripcion": "Ruta oficial de Oracle sobre nube: computo, almacenamiento, "
                       "redes e identidad. Curso y examen de certificacion sin costo.",
        "por_que": "Unica certificacion de nube de fabricante con examen gratis: "
                   "ataca de frente el 21,6% de vacantes que piden nube.",
    },
    {
        "nombre": "OCI Architect Associate",
        "nivel": "medium",
        "institucion": "Oracle University",
        "url": "https://mylearn.oracle.com/ou/learning-path/become-an-oci-architect-associate-2026/",
        "area": "nube", "modalidad": "linea", "gratis": "total",
        "credencial": "Oracle Cloud Infrastructure Architect Associate",
        "convocatoria": "permanente", "duracion": "30-40 horas", "idioma": "ingles",
        "descripcion": "Nivel associate de Oracle Cloud: identidad, redes, computo y "
                       "almacenamiento. Gratis desde el 10 de agosto de 2026.",
        "por_que": "Un associate pesa mucho mas en un CV junior que un curso de "
                   "introduccion, y sigue costando cero.",
    },
    {
        "nombre": "Samsung Innovation Campus 2026 — sede Nuevo Leon",
        "nivel": "entry",
        "institucion": "Samsung Innovation Campus (sede universitaria)",
        "url": "https://samsunginnovationcampus.udem.edu.mx/",
        "area": "ia", "modalidad": "presencial-mty", "gratis": "beca",
        "credencial": "Constancia UDEM, contenido avalado por CENEVAL",
        "convocatoria": "abierta", "cierra": "2026-09-18",
        "duracion": "168 horas en 14 semanas (5 oct 2026 - 23 ene 2027)",
        "idioma": "espanol",
        "descripcion": "Programa de inteligencia artificial con 60 horas en linea y 8 "
                       "sesiones presenciales en Nuevo Leon, de 17:00 a 20:00. Examen de "
                       "seleccion del 25 de agosto al 22 de septiembre y entrevista.",
        "por_que": "Presencial en Monterrey, marca fuerte y red local. OJO: las bases "
                   "exigen estudiar en INSTITUCION PUBLICA; verificar antes de invertir "
                   "tiempo en la postulacion.",
    },
    {
        "nombre": "Junior Cybersecurity Analyst Career Path",
        "nivel": "entry",
        "institucion": "Cisco Networking Academy",
        "url": "https://www.netacad.com/career-paths/cybersecurity",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "examen-pago",
        "costo_examen": "unos 125 USD el CCST, opcional",
        "credencial": "Insignia digital de Cisco al terminar la ruta",
        "convocatoria": "permanente", "duracion": "120 horas", "idioma": "espanol",
        "descripcion": "Seis cursos en espanol que forman el perfil de analista de "
                       "seguridad de primer nivel. El material es gratis; el examen CCST "
                       "es opcional y de pago.",
        "por_que": "Es exactamente el perfil Tier 1 que piden las practicas de "
                   "ciberseguridad, y la insignia de la ruta no cuesta nada.",
    },
    {
        "nombre": "AWS Educate",
        "nivel": "entry",
        "institucion": "Amazon Web Services",
        "url": "https://aws.amazon.com/education/awseducate/",
        "area": "nube", "modalidad": "linea", "gratis": "total",
        "credencial": "Insignias digitales compartibles de AWS",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Laboratorios reales de S3, EC2 y VPC sin tarjeta de credito, "
                       "con insignias digitales. Incluye bolsa de empleo y practicas "
                       "para mayores de 18.",
        "por_que": "Practica de nube sin pagar nada y con bolsa de practicas propia.",
    },
    {
        "nombre": "Fortinet Certified Fundamentals (FCF)",
        "nivel": "entry",
        "institucion": "Fortinet Training Institute",
        "url": "https://training.fortinet.com/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "Certificacion Fortinet Certified Fundamentals",
        "convocatoria": "permanente", "duracion": "8-10 horas", "idioma": "ingles",
        "descripcion": "Certificacion de fundamentos de un fabricante de seguridad, "
                       "sin examen de pago: se obtiene al completar los cursos.",
        "por_que": "Certificacion de fabricante a coste cero que se saca en un fin de "
                   "semana. Relacion esfuerzo-credencial imbatible.",
    },
    {
        "nombre": "Hola IA: Mundial Inteligente",
        "nivel": "entry",
        "institucion": "CSOFTMTY + IBM SkillsBuild + Gobierno de Nuevo Leon",
        "url": "https://csoftmty.org/hola-ia-mundial-inteligente/",
        "area": "ia", "modalidad": "linea", "gratis": "total",
        "credencial": "IBM SkillsBuild (el FAQ del sitio esta roto y no se pudo confirmar)",
        "convocatoria": "abierta", "duracion": "20 minutos + 4 horas + 10 horas",
        "idioma": "espanol",
        "descripcion": "Programa de IA del cluster de tecnologia de Nuevo Leon con IBM "
                       "SkillsBuild y el gobierno del estado.",
        "por_que": "CSOFTMTY agrupa a las empresas de TI que contratan en Monterrey: "
                   "el valor real es la puerta local, no el contenido.",
    },
    {
        "nombre": "IBM SkillsBuild",
        "nivel": "entry",
        "institucion": "IBM",
        "url": "https://skillsbuild.org/es",
        "area": "ia", "modalidad": "linea", "gratis": "total",
        "credencial": "Credenciales digitales de IBM",
        "convocatoria": "permanente", "duracion": "variable", "idioma": "espanol",
        "descripcion": "Catalogo gratuito en espanol de IA, ciberseguridad y datos, con "
                       "insignias digitales de IBM. No hace falta universidad aliada.",
        "por_que": "Credenciales de una marca conocida, en espanol y sin coste.",
    },
    {
        "nombre": "Escuela Publica de Codigo / CPF-IA",
        "nivel": "entry",
        "institucion": "INFOTEC - ATDT (gobierno federal), plataforma Saberes",
        "url": "https://saberes.gob.mx/cms/index.php/cfia",
        "area": "ia", "modalidad": "linea", "gratis": "total",
        "credencial": "Constancia (el propio sitio avisa de que NO es certificacion profesional)",
        "convocatoria": "abierta", "duracion": "30 horas, 4 modulos por curso",
        "idioma": "espanol",
        "descripcion": "Cursos de IA y programacion del gobierno federal con "
                       "autoinscripcion abierta ahora mismo.",
        "por_que": "Es lo unico del gobierno federal en lo que puede inscribirse HOY, "
                   "mientras espera la proxima convocatoria de MEXIA.",
    },
    {
        "nombre": "Azure for Students",
        "nivel": "entry",
        "institucion": "Microsoft",
        "url": "https://azure.microsoft.com/es-mx/free/students/",
        "area": "nube", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "12 meses renovables",
        "idioma": "espanol",
        "descripcion": "Cien dolares de credito en Azure sin tarjeta de credito, "
                       "renovable cada ano mientras sea estudiante.",
        "por_que": "Practicar en Azure de verdad sin riesgo de que le cobren, y lo que "
                   "construya llena la seccion de proyectos del CV.",
    },
    {
        "nombre": "MEXIA / CPFIA — vigilar la proxima convocatoria",
        "nivel": "medium",
        "institucion": "ATDT-INFOTEC, SEP, SECIHTI, IPN, TecNM, AMITI",
        "url": "https://www.mexia.gob.mx/convocatoria/",
        "area": "nube", "modalidad": "linea", "gratis": "total",
        "credencial": "Google Cloud Engineer, Cisco Cybersecurity Essentials, OCI AI Foundations",
        "convocatoria": "cerrada", "cierra": "2026-07-05",
        "duracion": "5 meses, con ingles en paralelo", "idioma": "espanol",
        "descripcion": "El programa federal mas completo: certificaciones de fabricante "
                       "gratuitas con miles de lugares. Registro del 26 de mayo al 5 de "
                       "julio de 2026. La web anuncia mas convocatorias proximamente.",
        "por_que": "Es el mejor programa de toda la lista y se cerro hace seis semanas. "
                   "Hay que vigilar la tercera convocatoria cada semana.",
    },
    {
        "nombre": "Kaggle Learn",
        "nivel": "entry",
        "institucion": "Kaggle (Google)",
        "url": "https://www.kaggle.com/learn",
        "area": "ia", "modalidad": "linea", "gratis": "total",
        "credencial": "Certificados de finalizacion gratuitos",
        "convocatoria": "permanente", "duracion": "3-7 horas por curso",
        "idioma": "ingles",
        "descripcion": "Cursos cortos y practicos de datos y aprendizaje automatico, "
                       "con cuadernos publicos.",
        "por_que": "Certificados gratis y, sobre todo, cuadernos publicos que funcionan "
                   "como portafolio demostrable.",
    },
    {
        "nombre": "Agents Course",
        "nivel": "medium",
        "institucion": "Hugging Face",
        "url": "https://huggingface.co/learn/agents-course",
        "area": "ia", "modalidad": "linea", "gratis": "total",
        "credencial": "Certificado del curso",
        "convocatoria": "permanente", "duracion": "unas 20 horas", "idioma": "ingles",
        "descripcion": "Curso practico sobre agentes de IA, con certificado gratuito.",
        "por_que": "Los agentes de IA son lo que mas se pide ahora, y encaja con su "
                   "diferenciador de IA mas seguridad.",
    },
    {
        "nombre": "Microsoft Learn — AZ-900 y SC-900",
        "nivel": "entry",
        "institucion": "Microsoft",
        "url": "https://learn.microsoft.com/es-mx/credentials/certifications/azure-fundamentals/",
        "area": "nube", "modalidad": "linea", "gratis": "examen-pago",
        "costo_examen": "unos 99 USD",
        "credencial": "Microsoft Certified: Azure Fundamentals (solo pagando el examen)",
        "convocatoria": "permanente", "duracion": "10-20 horas", "idioma": "espanol",
        "descripcion": "Temario oficial en espanol de fundamentos de Azure y de "
                       "seguridad. El material es gratis; el examen no.",
        "por_que": "Buen temario en espanol, pero la credencial queda fuera de su "
                   "presupuesto mientras Oracle regale la suya.",
    },
    {
        "nombre": "Google Cloud Skills Boost",
        "nivel": "entry",
        "institucion": "Google Cloud",
        "url": "https://www.skills.google/",
        "area": "nube", "modalidad": "linea", "gratis": "examen-pago",
        "costo_examen": "los laboratorios con insignia exigen creditos",
        "credencial": "Insignias de finalizacion (gratis) e insignias de habilidad (con creditos)",
        "convocatoria": "permanente", "duracion": "30+ horas la ruta de fundamentos",
        "idioma": "espanol",
        "descripcion": "Cursos e insignias de finalizacion gratuitos; los laboratorios "
                       "practicos requieren creditos. Los estudiantes pueden pedirlos.",
        "por_que": "Tercera nube del CV. Sin creditos se queda a medias, asi que va "
                   "detras de Oracle y AWS Educate.",
    },
    {
        "nombre": "AWS Skill Builder — Cloud Practitioner",
        "nivel": "entry",
        "institucion": "Amazon Web Services",
        "url": "https://skillbuilder.aws/",
        "area": "nube", "modalidad": "linea", "gratis": "examen-pago",
        "costo_examen": "100 USD",
        "credencial": "AWS Certified Cloud Practitioner (solo pagando)",
        "convocatoria": "permanente", "duracion": "unas 20 horas", "idioma": "espanol",
        "descripcion": "Preparacion oficial para la certificacion de fundamentos de AWS.",
        "por_que": "Prepararlo gratis tiene sentido; presentarlo no, mientras Oracle "
                   "regale el suyo.",
    },
    {
        "nombre": "TryHackMe — plan gratuito",
        "practicas": ["practicar"],
        "nivel": "entry",
        "institucion": "TryHackMe",
        "url": "https://tryhackme.com/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "examen-pago",
        "costo_examen": "el certificado de ruta exige suscripcion, unos 10,50 EUR al mes",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Salas gratuitas de practica ofensiva, con una hora diaria de "
                       "maquina de ataque. El certificado de ruta es solo de pago.",
        "por_que": "Practica real que se nota en la entrevista tecnica, pero NO deja "
                   "papel: sirve para defenderse hablando, no para el CV.",
    },
    {
        "nombre": "Elements of AI",
        "nivel": "entry",
        "institucion": "Universidad de Helsinki + MinnaLearn",
        "url": "https://www.elementsofai.com/",
        "area": "ia", "modalidad": "linea", "gratis": "total",
        "credencial": "Certificado gratuito",
        "convocatoria": "permanente", "duracion": "unas 30 horas", "idioma": "espanol",
        "descripcion": "Introduccion solida a la inteligencia artificial, en espanol, "
                       "con certificado sin coste.",
        "por_que": "Buena entrada en espanol con certificado gratis, aunque su peso de "
                   "marca es moderado.",
    },
    {
        "nombre": "OWASP Juice Shop",
        "practicas": ["practicar", "hallazgos"], "roles": ["pentest"],
        "nivel": "medium",
        "institucion": "OWASP Foundation",
        "url": "https://owasp.org/www-project-juice-shop/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Aplicacion deliberadamente vulnerable para practicar seguridad "
                       "de aplicaciones en local.",
        "por_que": "Material para escribir reportes tecnicos propios y demostrar "
                   "practica real, que es lo que mira un reclutador tecnico.",
    },
    {
        "nombre": "Capacitate para el Empleo",
        "nivel": "entry",
        "institucion": "Fundacion Carlos Slim",
        "url": "https://capacitatecarso.com/",
        "area": "general", "modalidad": "linea", "gratis": "total",
        "credencial": "Certificado por curso",
        "convocatoria": "permanente", "duracion": "variable", "idioma": "espanol",
        "descripcion": "Catalogo gratuito con certificado, de nivel basico en tecnologia.",
        "por_que": "Certificados gratis, pero contenido basico: sirve de relleno, no "
                   "de diferenciador.",
    },

    # -----------------------------------------------------------------------
    # AMPLIACION DEL 9-dic-2026. Cada URL abierta ese dia; `comprobado` lo
    # registra. Ordenadas por rol: SOC, AppSec/ofensiva, GRC, IA.
    # -----------------------------------------------------------------------
    {
        "nombre": "LetsDefend — SOC Fundamentals y Phishing Email Analysis",
        "practicas": ["practicar"], "roles": ["soc"],
        "nivel": "entry",
        "institucion": "LetsDefend (en proceso de adquisicion por Hack The Box)",
        "url": "https://letsdefend.io/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "SOC simulado: investigacion de alertas en un SIEM, analisis de "
                       "correos de phishing y respuesta a incidentes. Los cursos 'SOC "
                       "Fundamentals' y 'Phishing Email Analysis' estan marcados como "
                       "gratuitos en la portada.",
        "por_que": "Es lo mas parecido al dia uno de un analista SOC Tier 1 sin "
                   "pagar: practica que se cuenta en la entrevista tecnica.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Network Defense",
        "nivel": "medium",
        "institucion": "Cisco Networking Academy",
        "url": "https://www.netacad.com/courses/network-defense",
        "area": "redes", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "ver la pagina del curso",
        "idioma": "ingles",
        "descripcion": "Curso gratuito de defensa de red: firewalls, seguridad de redes, "
                       "control de acceso y monitoreo de seguridad.",
        "por_que": "Redes es parte del nucleo de SOC y de pentesting, y NetAcad lo "
                   "ensena gratis con la misma cuenta de la ruta de analista.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Introduction to Cybersecurity",
        "nivel": "entry",
        "institucion": "Cisco Networking Academy",
        "url": "https://www.netacad.com/courses/introduction-to-cybersecurity",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "introductorio, ver la pagina",
        "idioma": "ingles",
        "descripcion": "Curso gratuito de entrada: amenazas, phishing, ingenieria "
                       "social y proteccion de datos personales.",
        "por_que": "Puerta de entrada si empiezas de cero; si ya estudias "
                   "ciberseguridad, salta directo a la ruta de analista.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Web Security Academy",
        "practicas": ["practicar", "hallazgos"], "roles": ["pentest"],
        "nivel": "medium",
        "institucion": "PortSwigger",
        "url": "https://portswigger.net/web-security",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Formacion gratuita de seguridad de aplicaciones web con "
                       "laboratorios: OWASP, inyecciones (SQLi), XSS, autenticacion, APIs; "
                       "pruebas de penetracion web con Burp Suite. La certificacion "
                       "(Burp Suite Certified Practitioner) es aparte y de pago.",
        "por_que": "El estandar de facto para aprender AppSec: los laboratorios "
                   "resueltos son portafolio que un reclutador tecnico reconoce.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "OverTheWire: Bandit",
        "practicas": ["practicar"],
        "nivel": "entry",
        "nivel_fuente": "la pagina dice 'aimed at absolute beginners'",
        "institucion": "OverTheWire",
        "url": "https://overthewire.org/wargames/bandit/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Juego por niveles 'para principiantes absolutos' que ensena "
                       "la terminal de Linux y bash por SSH.",
        "por_que": "Linux por linea de comandos es requisito silencioso de SOC y de "
                   "pentesting; aqui se aprende jugando y sin instalar nada.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "CyLab Security Academy (antes picoCTF)",
        "practicas": ["competir", "practicar"],
        "nivel": "entry",
        "institucion": "Carnegie Mellon University",
        "url": "https://cylabacademy.org",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Plataforma gratuita de Carnegie Mellon con retos tipo CTF: "
                       "criptografia, forense, exploits web e ingenieria inversa, "
                       "hasta seguridad de IA. Conserva las cuentas de picoCTF.",
        "por_que": "Marca universitaria fuerte, gratis, y las competencias anuales "
                   "dan algo concreto que poner en el CV.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Developing Secure Software (LFD121)",
        "nivel": "medium",
        "institucion": "Linux Foundation / OpenSSF",
        "url": "https://training.linuxfoundation.org/training/developing-secure-software-lfd121/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "Insignia digital de la Linux Foundation",
        "convocatoria": "permanente", "duracion": "16-20 horas", "idioma": "ingles",
        "descripcion": "Desarrollo de software seguro: secure coding, validacion de "
                       "entradas, vulnerabilidades comunes y seguridad de la cadena "
                       "de suministro. Gratuito, con insignia digital.",
        "por_que": "Credencial gratuita de una fundacion seria para el perfil AppSec "
                   "y DevSecOps, donde casi todo lo demas cuesta.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "ISO 27001 Foundations Course & Certification",
        "nivel": "entry",
        "institucion": "Advisera",
        "url": "https://advisera.com/training/iso-27001-foundations-course/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "Certificado ISO 27001 Foundations e insignia para LinkedIn (al aprobar el examen)",
        "convocatoria": "permanente", "duracion": "8 horas", "idioma": "ingles",
        "descripcion": "Curso gratuito de ISO 27001 y del SGSI (ISMS): requisitos de "
                       "la norma, gestion de riesgos y Anexo A, con examen y "
                       "certificado sin costo. 10 CPE.",
        "por_que": "La unica credencial gratuita de ISO 27001 encontrada: cierra el "
                   "hueco del rol GRC sin pagar un 'Foundation' de 200 USD.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Introduccion a los conceptos de seguridad, cumplimiento e identidad",
        "nivel": "entry",
        "nivel_fuente": "Microsoft Learn: 'Nivel Principiante'",
        "institucion": "Microsoft Learn",
        "url": "https://learn.microsoft.com/es-mx/training/paths/describe-concepts-of-security-compliance-identity/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        # Las horas, de la API publica del catalogo de Microsoft Learn
        # (duration_in_minutes: 97); con "2 modulos" el plan suponia 20 h.
        "convocatoria": "permanente",
        "duracion": "97 minutos (2 modulos) segun el catalogo de Microsoft Learn",
        "idioma": "espanol",
        "descripcion": "Ruta gratuita en espanol: conceptos de seguridad y "
                       "cumplimiento, y gestion de identidades y accesos (Entra ID). "
                       "Es la primera parte del temario de SC-900, sin pagar el examen.",
        "por_que": "En espanol y gratis; adelanta el temario de una certificacion "
                   "que luego puedes presentar cuando haya presupuesto.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Red Teaming LLM Applications",
        "nivel": "entry",
        "nivel_fuente": "DeepLearning.AI: 'Beginner'",
        "institucion": "DeepLearning.AI (con Giskard)",
        "url": "https://www.deeplearning.ai/courses/red-teaming-llm-applications",
        "area": "ia", "modalidad": "linea", "gratis": "examen-pago",
        "costo_examen": "el curso es gratis; la constancia exige la suscripcion PRO",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "1h39m, 7 lecciones",
        "idioma": "ingles",
        "descripcion": "Curso corto de red teaming de aplicaciones LLM: prompt "
                       "injection, fugas de datos y evaluacion de vulnerabilidades de "
                       "modelos.",
        "por_que": "Hora y media para entrar al vocabulario de seguridad de IA, el "
                   "diferenciador mas raro de un perfil junior.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Agent Breaker (antes Gandalf)",
        "practicas": ["practicar", "hallazgos"], "roles": ["ia_seguridad"],
        "nivel": "medium",
        "institucion": "Lakera",
        "url": "https://play.lakera.ai/agent-breaker",
        "area": "ia", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Juego para probar tus habilidades de ataque a IA: prompt "
                       "injection y jailbreaks contra agentes, por niveles.",
        "por_que": "Practica de red teaming de IA con resultado medible, util para "
                   "un post o un repositorio de portafolio.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "OWASP Top 10 para LLM y Top 10 Agentico 2026",
        "nivel": "medium",
        "institucion": "OWASP Gen AI Security Project",
        "url": "https://genai.owasp.org/",
        "area": "ia", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "lectura, a tu ritmo",
        "idioma": "ingles",
        "descripcion": "Las listas de referencia de riesgos de seguridad de LLM y de "
                       "agentes (edicion 2026), con hojas de trucos y guias de gobierno "
                       "de seguridad de IA.",
        "por_que": "Es el vocabulario que usan los anuncios de AI security: citarlo "
                   "bien en una entrevista dice que sabes de que hablas.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "LLM Course",
        "nivel": "medium",
        "institucion": "Hugging Face",
        "url": "https://huggingface.co/learn/llm-course",
        "area": "ia", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Curso gratuito de modelos de lenguaje grandes (LLM) y NLP: "
                       "transformers, ajuste fino y modelos de razonamiento.",
        "por_que": "Base tecnica de IA para entender lo que luego se ataca o se "
                   "defiende en seguridad de IA.",
        "comprobado": "2026-12-09",
    },
    # ------------------------------------------------------------------
    # Ampliado el 9-dic-2026 (noche) para el ULTRAGENTE del 10%: cada habito
    # que te reserva el plan necesita un DONDE gratis. Cada pagina se abrio
    # con una peticion real ese dia; lo que dice entre comillas es literal.
    # ------------------------------------------------------------------
    {
        "nombre": "EF SET — examen de ingles con certificado",
        "practicas": ["ingles"],
        # Certifica lo que ya sabes; no ensena. El plan de estudio de Carrera
        # no lo cuenta como curso (ver `carrera.candidatos`).
        "solo_certifica": True,
        "nivel": "entry",
        "institucion": "EF Education First",
        "url": "https://www.efset.org/",
        "area": "general", "modalidad": "linea", "gratis": "total",
        "credencial": "EF SET Certificate con tu nivel del MCER (A1-C2) y una URL "
                      "personal para LinkedIn",
        "convocatoria": "permanente",
        "duracion": "1 hora: 50 minutos (lectura y comprension auditiva) o 90 "
                    "(las cuatro habilidades)",
        "idioma": "ingles",
        "descripcion": "Examen estandarizado de ingles calibrado al MCER (CEFR). El de "
                       "50 minutos mide lectura y comprension auditiva; el de 90, las "
                       "cuatro habilidades. Los dos dan un certificado personal con URL. "
                       "La pagina: 'Like all our tests, this one is 100% free'.",
        "por_que": "El ingles lo pide el 28% de tus vacantes y el 41% de los puestos de "
                   "arriba (medido el 9-dic-2026). Declararlo no cuenta: el certificado "
                   "con URL es la prueba que tiene el 10%.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "CyberDefenders — laboratorios Blue Team (plan Free)",
        "practicas": ["practicar"], "roles": ["soc"],
        "nivel": "medium",
        "institucion": "CyberDefenders",
        "url": "https://cyberdefenders.org/blueteam-ctf-challenges/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "costo_examen": "su certificacion CCD cuesta 600 USD; no hace falta para practicar",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Laboratorios Blue Team con escenarios reales de incidente para "
                       "analistas SOC. Plan individual 'Free forever', 0 USD y 'No credit "
                       "card required': un conjunto limitado de laboratorios y 10 horas de "
                       "laboratorio al mes. El Pro cuesta 25 USD al mes.",
        "por_que": "Cada laboratorio resuelto es un writeup posible y una respuesta para "
                   "la entrevista de SOC: practica que se puede ensenar.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Blue Team Labs Online — retos gratuitos",
        "practicas": ["practicar"], "roles": ["soc"],
        "nivel": "medium",
        "institucion": "Blue Team Labs Online",
        "url": "https://blueteamlabs.online/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente", "duracion": "a tu ritmo", "idioma": "ingles",
        "descripcion": "Retos de respuesta a incidentes, forense digital, operaciones de "
                       "seguridad e ingenieria inversa: volcados de memoria, correos de "
                       "phishing, capturas de trafico y registros. La pagina: 'Free players "
                       "currently have access to all of our security challenges'; los "
                       "laboratorios de investigacion son de pago.",
        "por_que": "Clasificacion global y por pais, insignias y rangos: un perfil publico "
                   "que demuestra practica constante, que es lo que hace el 10%.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Networking Basics",
        "nivel": "entry",
        "institucion": "Cisco Networking Academy",
        "url": "https://www.netacad.com/courses/networking-basics",
        "area": "redes", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente",
        "duracion": "no consta: la pagina carga el temario con JavaScript",
        "idioma": "ingles",
        "descripcion": "Curso gratuito de fundamentos de redes de Cisco Networking Academy "
                       "('Free online course to learn about Networking Basics'). El "
                       "temario, las horas y la insignia no se pudieron leer sin navegador: "
                       "comprobarlos al inscribirse.",
        "por_que": "Redes es la base para leer trafico y alertas en un SOC, y es el paso "
                   "previo a 'Network Defense', que ya esta en el catalogo.",
        "comprobado": "2026-12-09",
    },
    # ------------------------------------------------------------------
    # El hueco de SOC que el plan de Carrera decia en voz alta (9-dic-2026):
    # "Del nucleo del rol aun te faltara: Sistemas operativos y hardening,
    # EDR / XDR y seguridad de endpoints. El catalogo gratuito no lo cubre".
    # Endpoint Security de NetAcad quedo fuera: su pagina no deja leer sin
    # navegador ni el nivel ni el temario, y aqui no se adivina.
    # ------------------------------------------------------------------
    {
        "nombre": "Linux Unhatched",
        "nivel": "entry",
        "nivel_fuente": "el titulo de la pagina: 'A Free 8-Hour Course Covering the Basics'",
        "institucion": "Cisco Networking Academy",
        "url": "https://www.netacad.com/courses/linux-unhatched",
        "area": "general", "modalidad": "linea", "gratis": "total",
        "credencial": "",
        "convocatoria": "permanente",
        "duracion": "8 horas (lo dice el titulo de la pagina)",
        "idioma": "ingles",
        "descripcion": "Introduccion paso a paso a Linux, el sistema operativo de codigo "
                       "abierto. Titulo de la pagina: 'Linux Unhatched: A Free 8-Hour Course "
                       "Covering the Basics'. El temario y la insignia no se pudieron leer "
                       "sin navegador: comprobarlos al inscribirse.",
        "por_que": "La entrada mas corta a Linux: ocho horas y con la misma cuenta de "
                   "NetAcad que Networking Basics y Network Defense.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Introduction to Linux (LFS101)",
        "nivel": "entry",
        "nivel_fuente": "la pagina dice 'Experience Level: Beginner'",
        "institucion": "Linux Foundation",
        "url": "https://training.linuxfoundation.org/training/introduction-to-linux/",
        "area": "general", "modalidad": "linea", "gratis": "total",
        "credencial": "Insignia digital de la Linux Foundation (la pagina: 'Digital Badge')",
        "convocatoria": "permanente",
        "duracion": "60 horas de material, a tu ritmo; 90 dias de acceso",
        "idioma": "ingles",
        "descripcion": "Linux con interfaz grafica y linea de comandos en las principales "
                       "familias de distribuciones: navegacion, configuracion del sistema, "
                       "comandos basicos y aplicaciones comunes, las herramientas del dia a "
                       "dia de un administrador de sistemas Linux. La pagina: '$0', "
                       "'Hands-on Labs & Assignments', '90 Days of Access to Online Course'. "
                       "Hay version en espanol (Introduccion a Linux, LF-UPV-101x): gratis en "
                       "modo auditoria 14 semanas, pero su certificado es de pago.",
        "por_que": "Sistemas operativos es nucleo de SOC y el plan de Carrera decia que el "
                   "catalogo gratis no lo cubria. Este lo cubre, con insignia incluida.",
        "comprobado": "2026-12-09",
    },
    {
        "nombre": "Microsoft Learn — SC-200: Defender XDR y Defender para punto de conexion",
        # La ruta de XDR pide "conocimientos basicos de los productos de
        # identidad, cumplimiento normativo y seguridad de Microsoft": es la
        # ruta de SC-900 de este catalogo, y el plan la pone antes.
        "requiere_cursos": ["Introduccion a los conceptos de seguridad, cumplimiento e "
                            "identidad"],
        "nivel": "medium",
        "nivel_fuente": "Microsoft Learn: 'Nivel Intermedio' en las dos rutas",
        "institucion": "Microsoft Learn",
        "url": "https://learn.microsoft.com/es-mx/training/paths/"
               "sc-200-mitigate-threats-using-microsoft-365-defender/",
        "area": "ciberseguridad", "modalidad": "linea", "gratis": "total",
        "costo_examen": "el examen SC-200 es de pago; aprender no",
        "credencial": "",
        "convocatoria": "permanente",
        # Las horas, de la API publica del catalogo de Microsoft Learn
        # (duration_in_minutes: 366 y 349); la pagina las calcula con JavaScript.
        "duracion": "12 horas: 366 + 349 minutos segun el catalogo de Microsoft Learn; "
                    "15 modulos",
        "idioma": "espanol",
        "descripcion": "Dos rutas oficiales en espanol, en este orden. 1) Mitigacion de "
                       "amenazas mediante Microsoft Defender XDR (6 modulos): incidentes en el "
                       "portal de Microsoft Defender, correccion de amenazas y phishing con "
                       "Defender para Office 365, Entra ID Protection, Defender for Identity y "
                       "Defender for Cloud Apps (CASB). 2) Mitigacion de amenazas mediante "
                       "Microsoft Defender para punto de conexion (EDR, 9 modulos, "
                       "https://learn.microsoft.com/es-mx/training/paths/sc-200-mitigate-"
                       "threats-using-microsoft-defender-for-endpoint/): incorporar "
                       "dispositivos, mejoras de seguridad de Windows con reduccion de la "
                       "superficie expuesta a ataques (hardening), investigaciones de "
                       "dispositivos con analisis forense, contencion, respuestas automaticas, "
                       "alertas y detecciones. Pide bases de identidad, cumplimiento y "
                       "seguridad de Microsoft (la ruta SC-900 de este catalogo), de Microsoft "
                       "365 y de Windows 10/11. Las dos se alinean con el examen SC-200. "
                       "Preguntas frecuentes de Microsoft Learn: 'El aprendizaje en Microsoft "
                       "Learn es totalmente gratuito'.",
        "por_que": "EDR es nucleo de SOC y el catalogo gratis no lo cubria. En espanol, y "
                   "con el mismo temario del examen de analista SOC de Microsoft, sin pagarlo.",
        "comprobado": "2026-12-09",
    },
]
