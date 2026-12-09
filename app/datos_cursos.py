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
        "convocatoria": "permanente", "duracion": "2 modulos, nivel principiante",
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
]
