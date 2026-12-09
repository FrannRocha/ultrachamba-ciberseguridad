"""
Lo que los ULTRAGENTES saben ANTES de mirar la base: vocabulario, roles y
certificaciones.

Por que esto va escrito a mano y aparte. Los agentes CUENTAN sobre las vacantes
de tu base; lo que no pueden contar --cuanto cuesta un examen, que temario
cubre, cuantas horas lleva-- lo tienen que saber. Y lo que se sabe se escribe
con su fuente y su fecha, porque los precios cambian y un plan de carrera
construido sobre un precio viejo es un plan que miente.

Regla de este archivo:

  - `comprobado` lleva la fecha en que se miro la fuente oficial. Si es None,
    el dato es una aproximacion conocida y el agente lo DICE al usarlo.
  - Un dato que no se pudo confirmar no se inventa: se deja en None.

Caso que justifica la regla, medido el 9-dic-2026: durante cuatro anos el ISC2
Certified in Cybersecurity (CC) tuvo curso y examen GRATIS ("One Million
Certified in Cybersecurity"). ISC2 cerro las inscripciones nuevas el 20 de mayo
de 2026. Cualquier guia escrita antes de esa fecha sigue diciendo "CC gratis";
este archivo dice lo que dice la pagina de ISC2 hoy.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# FAMILIAS DE HABILIDADES
#
# La unidad con la que los agentes miden la demanda. No se cuenta "splunk" y
# "qradar" por separado para decidir que aprender: se cuenta SIEM, porque quien
# sabe uno aprende el otro en una semana y el reclutador lo sabe.
#
# Los terminos van normalizados (minusculas, sin acentos) y se buscan con
# `nucleo.tiene_termino`, es decir, como palabra entera: "soc" no casa con
# "social". El asterisco final marca prefijo ("forense*" casa con "forenses").
#
# Lo que NO esta aqui a proposito: "seguridad", "ciberseguridad", "security".
# Tampoco "go" (el lenguaje): como palabra entera casa con "go-to-market" y
# "go live" en cualquier anuncio en ingles; se cuenta solo "golang". Ni "ids"
# o "ips" sueltos, que en ingles son plurales de "ID" y de "IP".
# Aparecen en el 100% de las vacantes de la base por construccion -- contarlas
# daria una "probabilidad de demanda" del 100% que no ensena nada.
# ---------------------------------------------------------------------------
FAMILIAS: dict[str, dict] = {
    "siem": {
        "nombre": "SIEM y monitoreo de seguridad",
        "terminos": ["siem", "splunk", "qradar", "microsoft sentinel", "sentinel",
                     "elastic siem", "wazuh", "logrhythm", "arcsight",
                     "monitoreo de seguridad", "security monitoring",
                     "log analysis", "analisis de logs", "correlacion de eventos",
                     "kql"],
    },
    "edr": {
        "nombre": "EDR / XDR y seguridad de endpoints",
        "terminos": ["edr", "xdr", "crowdstrike", "sentinelone", "carbon black",
                     "cortex xdr", "defender for endpoint", "microsoft defender",
                     "endpoint security", "seguridad de endpoints", "antimalware",
                     "antivirus"],
    },
    "incidentes": {
        "nombre": "Respuesta a incidentes y forense",
        "terminos": ["incident response", "respuesta a incidentes",
                     "gestion de incidentes", "incident handling", "triage",
                     "dfir", "forense*", "forensic*", "threat hunting",
                     "playbook*", "runbook*"],
    },
    "amenazas": {
        "nombre": "Inteligencia de amenazas y MITRE ATT&CK",
        "terminos": ["threat intelligence", "inteligencia de amenazas", "cti",
                     "mitre att&ck", "att&ck", "mitre", "ioc", "iocs",
                     "indicadores de compromiso", "malware analysis",
                     "analisis de malware"],
    },
    "redes": {
        "nombre": "Redes y seguridad perimetral",
        "terminos": ["tcp/ip", "networking", "redes", "firewall*", "vpn", "dns",
                     "routing", "switching", "ccna", "palo alto", "fortinet",
                     "fortigate", "ids/ips", "intrusion detection", "deteccion de intrusos",
                     "wireshark", "network security",
                     "seguridad de redes", "segmentacion"],
    },
    "sistemas": {
        "nombre": "Sistemas operativos y hardening",
        "terminos": ["linux", "windows server", "hardening", "bastionado",
                     "sistemas operativos", "unix", "endurecimiento",
                     "cis benchmark*", "gpo", "group policy"],
    },
    "scripting": {
        "nombre": "Programacion y automatizacion",
        "terminos": ["python", "powershell", "bash", "scripting", "script*",
                     "automatizacion", "automation", "javascript", "golang",
                     "java", "c#", "regex"],
    },
    "nube": {
        "nombre": "Nube (AWS, Azure, GCP, OCI)",
        "terminos": ["aws", "amazon web services", "azure", "gcp", "google cloud",
                     "cloud", "nube", "oci", "oracle cloud", "cloud security",
                     "seguridad en la nube"],
    },
    "devsecops": {
        "nombre": "Contenedores, IaC y DevSecOps",
        "terminos": ["docker", "kubernetes", "k8s", "devsecops", "ci/cd",
                     "terraform", "infrastructure as code", "ansible",
                     "contenedores", "containers", "github actions", "gitlab"],
    },
    "iam": {
        "nombre": "Identidad y accesos (IAM/PAM)",
        "terminos": ["iam", "identity and access", "gestion de identidades",
                     "gestion de accesos", "active directory", "entra id",
                     "azure ad", "okta", "cyberark", "sailpoint", "saviynt",
                     "pam", "privileged access", "mfa", "sso", "least privilege",
                     "minimo privilegio"],
    },
    "vulnerabilidades": {
        "nombre": "Gestion de vulnerabilidades",
        "terminos": ["vulnerability management", "gestion de vulnerabilidades",
                     "nessus", "qualys", "rapid7", "insightvm", "openvas",
                     "escaneo de vulnerabilidades", "vulnerability scanning",
                     "cve", "cvss", "parcheo", "patch management"],
    },
    "appsec": {
        "nombre": "Seguridad de aplicaciones (AppSec / web)",
        "terminos": ["owasp", "application security", "appsec",
                     "seguridad de aplicaciones", "burp suite", "burp", "sast",
                     "dast", "secure code", "codigo seguro", "secure coding",
                     "api security", "sonarqube", "checkmarx", "snyk", "veracode"],
    },
    "ofensiva": {
        "nombre": "Pentesting y seguridad ofensiva",
        "terminos": ["pentest*", "penetration test*", "pruebas de penetracion",
                     "ethical hacking", "hacking etico", "red team", "metasploit",
                     "kali", "exploit*", "bug bounty", "offensive security"],
    },
    "grc": {
        "nombre": "Marcos y normas (ISO 27001, NIST, CIS, PCI)",
        "terminos": ["iso 27001", "iso/iec 27001", "27001", "nist csf",
                     "nist", "cis controls", "cobit", "itil", "sgsi", "isms",
                     "pci dss", "pci", "soc 2", "grc", "iso 22301", "hipaa"],
    },
    "riesgos": {
        "nombre": "Riesgos, auditoria y control interno",
        "terminos": ["risk management", "gestion de riesgos", "analisis de riesgos",
                     "risk assessment", "matriz de riesgos", "auditoria*",
                     "audit*", "control interno", "internal control*", "sox",
                     "itgc", "compliance", "cumplimiento"],
    },
    "privacidad": {
        "nombre": "Privacidad y proteccion de datos",
        "terminos": ["privacidad", "privacy", "gdpr", "lfpdppp",
                     "proteccion de datos", "data protection", "dlp",
                     "data loss prevention", "datos personales"],
    },
    "seguridad_ia": {
        "nombre": "Seguridad de IA (LLM, prompt injection, red teaming)",
        "terminos": ["ai security", "ai safety", "llm security", "prompt injection",
                     "inyeccion de prompts", "jailbreak*", "guardrails",
                     "adversarial", "model evaluation", "evals", "ai red team*",
                     "red teaming", "trust and safety", "owasp llm"],
    },
    "ia_ml": {
        "nombre": "IA y aprendizaje automatico",
        "terminos": ["machine learning", "aprendizaje automatico", "deep learning",
                     "llm", "llms", "large language model*", "nlp", "pytorch",
                     "tensorflow", "scikit-learn", "data science",
                     "ciencia de datos", "rag", "langchain", "generative ai",
                     "ia generativa", "inteligencia artificial", "hugging face"],
    },
    "gobierno_ia": {
        "nombre": "Gobierno y riesgo de IA",
        "terminos": ["ai governance", "gobierno de ia", "responsible ai",
                     "ia responsable", "iso 42001", "nist ai rmf", "eu ai act",
                     "ai risk", "riesgo de ia", "ai policy"],
    },
    "datos": {
        "nombre": "Datos y consultas (SQL, BI)",
        "terminos": ["sql", "bases de datos", "database*", "power bi", "tableau",
                     "excel avanzado", "pandas"],
    },
    "ingles": {
        "nombre": "Ingles profesional",
        "terminos": ["ingles", "english", "bilingue", "bilingual",
                     "advanced english", "ingles avanzado", "ingles intermedio"],
    },
    "concientizacion": {
        "nombre": "Concientizacion y phishing",
        "terminos": ["security awareness", "concientizacion", "phishing",
                     "simulacion de phishing", "ingenieria social",
                     "social engineering"],
    },
}


# ---------------------------------------------------------------------------
# ROLES DE ENTRADA
#
# Los puestos a los que se llega desde practicas o junior. `titulos` sirve para
# medir cuanta demanda tiene el rol en TU base (por el titulo del anuncio, que
# es donde la empresa dice lo que busca); `nucleo` son las familias sin las que
# no pasas la entrevista tecnica, y `complemento` las que te diferencian.
# ---------------------------------------------------------------------------
ROLES: dict[str, dict] = {
    "soc": {
        "nombre": "Analista SOC / Blue Team (Tier 1)",
        "titulos": ["soc", "blue team", "security operations", "analista de monitoreo",
                    "monitoreo de seguridad", "incident response", "respuesta a incidentes",
                    "threat detection", "siem", "cyber defense", "ciberdefensa",
                    "security analyst", "analista de seguridad",
                    "analista de ciberseguridad"],
        "nucleo": ["siem", "incidentes", "redes", "sistemas", "edr"],
        "complemento": ["amenazas", "scripting", "nube", "concientizacion"],
        "proyecto": ("Monta un mini-SOC en casa: Wazuh o Elastic en una VM, un "
                     "Windows con Sysmon, y documenta en GitHub tres detecciones "
                     "mapeadas a MITRE ATT&CK con su consulta y su falso positivo."),
    },
    "grc": {
        "nombre": "Analista GRC / Cumplimiento / Riesgo de TI",
        "titulos": ["grc", "compliance", "cumplimiento", "riesgo", "riesgos", "risk",
                    "auditoria de ti", "it audit", "control interno",
                    "iso 27001", "governance", "gobierno de ti", "security governance"],
        "nucleo": ["grc", "riesgos", "privacidad"],
        "complemento": ["nube", "iam", "gobierno_ia", "datos", "ingles"],
        "proyecto": ("Haz un analisis de brechas ISO 27001 (Anexo A) de una PyME "
                     "ficticia: inventario de activos, matriz de riesgos, "
                     "declaracion de aplicabilidad y plan de tratamiento, publicado "
                     "como PDF en tu portafolio."),
    },
    "pentest": {
        "nombre": "Pentester / AppSec junior",
        "titulos": ["pentest", "penetration", "ethical hacker", "hacking etico",
                    "red team", "appsec", "application security", "offensive",
                    "ofensiva", "vulnerability", "vulnerabilidades", "bug bounty"],
        "nucleo": ["ofensiva", "appsec", "redes", "sistemas", "scripting"],
        "complemento": ["vulnerabilidades", "nube", "ingles"],
        "proyecto": ("Resuelve los laboratorios de PortSwigger Web Security Academy "
                     "de nivel aprendiz y escribe tres reportes de vulnerabilidad "
                     "con el formato de un informe real (impacto, reproduccion, "
                     "mitigacion)."),
    },
    "nube": {
        "nombre": "Seguridad en la nube / DevSecOps junior",
        "titulos": ["cloud security", "seguridad en la nube", "devsecops",
                    "cloud engineer", "cloud", "nube", "platform security"],
        "nucleo": ["nube", "iam", "devsecops", "scripting"],
        "complemento": ["redes", "vulnerabilidades", "grc", "sistemas"],
        "proyecto": ("Despliega una app pequena en una capa gratuita (OCI, AWS o "
                     "Azure) con Terraform, aplica minimo privilegio en IAM y pasa "
                     "un escaneo de configuracion (Prowler o ScoutSuite); publica "
                     "antes y despues."),
    },
    "iam": {
        "nombre": "Analista de identidad y accesos (IAM)",
        "titulos": ["iam", "identity", "identidad", "accesos", "access management",
                    "active directory", "pam", "privileged access"],
        "nucleo": ["iam", "sistemas", "nube"],
        "complemento": ["scripting", "grc", "riesgos"],
        "proyecto": ("Laboratorio de Active Directory con revision de accesos: "
                     "crea usuarios y grupos, aplica minimo privilegio y escribe un "
                     "script de PowerShell que detecte cuentas inactivas y "
                     "privilegios excesivos."),
    },
    "ia_seguridad": {
        "nombre": "Seguridad de IA / AI Red Team junior",
        "titulos": ["ai safety", "ai security", "llm", "ai red team", "red teaming",
                    "trust and safety", "ai governance", "responsible ai",
                    "machine learning security", "inteligencia artificial"],
        "nucleo": ["seguridad_ia", "ia_ml", "scripting"],
        "complemento": ["gobierno_ia", "appsec", "grc", "ingles"],
        "proyecto": ("Evalua un modelo abierto contra el OWASP Top 10 para LLM: "
                     "prueba inyeccion de prompts y fuga de datos con un juego de "
                     "casos reproducible, mide la tasa de exito antes y despues de "
                     "un guardrail y publica el cuaderno."),
    },
}


# ---------------------------------------------------------------------------
# CERTIFICACIONES
#
# `nivel` usa los mismos codigos que los cursos (`datos_cursos.NIVELES_CURSO`):
# entry (sin requisitos), medium (pide bases del area), advanced.
#
# `menciones`: como aparece en un anuncio (para medir si el mercado la pide POR
# NOMBRE). `cubre`: las familias cuyo temario cubre de verdad. `costo_usd`: el
# examen, que es lo que separa una credencial de un curso; el material casi
# siempre es gratis o barato. `horas`: estudio tipico para alguien que empieza.
#
# `ruta_gratis` responde la pregunta que mas importa con presupuesto cero:
# ¿puedo aprender ESTO sin pagar, aunque la credencial cueste?
# ---------------------------------------------------------------------------
CERTIFICACIONES: dict[str, dict] = {
    "fortinet_fcf": {
        "nombre": "Fortinet Certified Fundamentals (FCF) en Ciberseguridad",
        "emisor": "Fortinet",
        "nivel": "entry",
        "menciones": ["fortinet certified fundamentals", "fcf", "nse 1", "nse 2",
                      "nse 3", "fortinet nse"],
        "cubre": ["redes", "amenazas", "concientizacion"],
        "costo_usd": 0, "horas": 10,
        "costo_nota": "curso y certificacion sin costo",
        "ruta_gratis": "https://training.fortinet.com/",
        "fuente": "datos_cursos.py (comprobado a mano)",
        "comprobado": "2026-08-20",
    },
    "oci_foundations": {
        "nombre": "Oracle Cloud Infrastructure Foundations Associate",
        "emisor": "Oracle",
        "nivel": "entry",
        "menciones": ["oci foundations", "oracle cloud infrastructure foundations",
                      "oci", "oracle cloud"],
        "cubre": ["nube", "iam", "redes"],
        "costo_usd": 0, "horas": 15,
        "costo_nota": "curso y examen sin costo",
        "ruta_gratis": "https://mylearn.oracle.com/ou/learning-path/become-an-oci-foundations-associate-2026/",
        "fuente": "datos_cursos.py (comprobado a mano)",
        "comprobado": "2026-08-18",
    },
    "oci_architect": {
        "nombre": "Oracle Cloud Infrastructure Architect Associate",
        "emisor": "Oracle",
        "nivel": "medium",
        "menciones": ["oci architect", "oracle cloud infrastructure architect"],
        "cubre": ["nube", "iam", "redes", "devsecops"],
        "costo_usd": 0, "horas": 40,
        "costo_nota": "gratis desde el 10-ago-2026 segun Oracle",
        "ruta_gratis": "https://mylearn.oracle.com/ou/learning-path/become-an-oci-architect-associate-2026/",
        "fuente": "datos_cursos.py (comprobado a mano)",
        "comprobado": "2026-08-18",
        "requiere": ["oci_foundations"],
    },
    "cisco_ccst": {
        "nombre": "Cisco Certified Support Technician (CCST) Cybersecurity",
        "emisor": "Cisco",
        "nivel": "entry",
        "menciones": ["ccst", "cisco certified support technician",
                      "cybersecurity essentials", "cyberops"],
        "cubre": ["redes", "sistemas", "incidentes", "vulnerabilidades",
                  "amenazas"],
        "costo_usd": 125, "horas": 120,
        "costo_nota": "la ruta de NetAcad y su insignia son gratis; el examen CCST cuesta",
        "ruta_gratis": "https://www.netacad.com/career-paths/cybersecurity",
        "fuente": "datos_cursos.py (comprobado a mano)",
        "comprobado": "2026-08-20",
    },
    "isc2_cc": {
        "nombre": "ISC2 Certified in Cybersecurity (CC)",
        "emisor": "ISC2",
        "nivel": "entry",
        "menciones": ["isc2 cc", "certified in cybersecurity", "isc2"],
        "cubre": ["grc", "riesgos", "redes", "incidentes", "iam"],
        "costo_usd": None, "horas": 30,
        "costo_nota": ("YA NO es gratis: ISC2 cerro las inscripciones nuevas al "
                       "programa gratuito el 20-may-2026. Consulta el precio "
                       "vigente del examen en isc2.org"),
        "ruta_gratis": None,
        "fuente": "https://www.isc2.org/landing/1mcc",
        "comprobado": "2026-12-09",
    },
    "google_cyber": {
        "nombre": "Google Cybersecurity Professional Certificate",
        "emisor": "Google (Coursera)",
        "nivel": "entry",
        "menciones": ["google cybersecurity", "google cybersecurity certificate",
                      "certificado de ciberseguridad de google"],
        "cubre": ["siem", "redes", "sistemas", "scripting", "incidentes",
                  "riesgos", "datos"],
        "costo_usd": 294, "horas": 170,
        "costo_nota": ("suscripcion de Coursera, 49 USD al mes en EE.UU. y Canada; "
                       "unos 6 meses a 5-10 h/semana. Coursera ofrece ayuda "
                       "economica: solicitala antes de pagar"),
        "ruta_gratis": None,
        "fuente": "https://grow.google/certificates/cybersecurity/",
        "comprobado": "2026-12-09",
    },
    "comptia_secplus": {
        "nombre": "CompTIA Security+",
        "emisor": "CompTIA",
        "nivel": "entry",
        "menciones": ["security+", "comptia security+", "sec+", "comptia security"],
        "cubre": ["grc", "riesgos", "redes", "iam", "incidentes", "amenazas",
                  "vulnerabilidades", "nube"],
        "costo_usd": 425, "horas": 100,
        "costo_nota": "precio aproximado del voucher; varia por pais",
        "ruta_gratis": "https://www.professormesser.com/security-plus/",
        "fuente": None,
        "comprobado": None,
    },
    "ms_sc900": {
        "nombre": "Microsoft SC-900 Security, Compliance and Identity Fundamentals",
        "emisor": "Microsoft",
        "nivel": "entry",
        "menciones": ["sc-900", "sc900"],
        "cubre": ["iam", "grc", "nube", "privacidad"],
        "costo_usd": 99, "horas": 15,
        "costo_nota": "precio de EE.UU.; Microsoft ajusta el precio por pais",
        "ruta_gratis": "https://learn.microsoft.com/es-mx/credentials/certifications/security-compliance-and-identity-fundamentals/",
        "fuente": "datos_cursos.py (AZ-900, mismo nivel de precio)",
        "comprobado": "2026-08-20",
    },
    "ms_az900": {
        "nombre": "Microsoft AZ-900 Azure Fundamentals",
        "emisor": "Microsoft",
        "nivel": "entry",
        "menciones": ["az-900", "az900", "azure fundamentals"],
        "cubre": ["nube", "iam"],
        "costo_usd": 99, "horas": 15,
        "costo_nota": "Microsoft Virtual Training Days ya NO regala el examen (solo 50%)",
        "ruta_gratis": "https://learn.microsoft.com/es-mx/credentials/certifications/azure-fundamentals/",
        "fuente": "datos_cursos.py (comprobado a mano)",
        "comprobado": "2026-08-20",
    },
    "ms_sc200": {
        "nombre": "Microsoft SC-200 Security Operations Analyst",
        "emisor": "Microsoft",
        "nivel": "medium",
        "menciones": ["sc-200", "sc200", "security operations analyst"],
        "cubre": ["siem", "edr", "incidentes", "amenazas", "nube"],
        "costo_usd": 165, "horas": 60,
        "costo_nota": "precio aproximado de EE.UU.; varia por pais",
        "ruta_gratis": "https://learn.microsoft.com/es-mx/credentials/certifications/security-operations-analyst/",
        "fuente": None,
        "comprobado": None,
    },
    "aws_ccp": {
        "nombre": "AWS Certified Cloud Practitioner",
        "emisor": "Amazon Web Services",
        "nivel": "entry",
        "menciones": ["cloud practitioner", "aws certified cloud practitioner",
                      "aws certified"],
        "cubre": ["nube", "iam"],
        "costo_usd": 100, "horas": 20,
        "costo_nota": "AWS Educate y Skill Builder dan la preparacion gratis",
        "ruta_gratis": "https://skillbuilder.aws/",
        "fuente": "datos_cursos.py (comprobado a mano)",
        "comprobado": "2026-08-18",
    },
    "splunk_user": {
        "nombre": "Splunk Core Certified User",
        "emisor": "Splunk",
        "nivel": "entry",
        "menciones": ["splunk core certified", "splunk certified", "splunk"],
        "cubre": ["siem", "datos"],
        "costo_usd": 130, "horas": 20,
        "costo_nota": "precio aproximado; Splunk ofrece cursos introductorios gratis",
        "ruta_gratis": "https://www.splunk.com/en_us/training/free-courses/overview.html",
        "fuente": None,
        "comprobado": None,
    },
    "ccna": {
        "nombre": "Cisco CCNA",
        "emisor": "Cisco",
        "nivel": "medium",
        "menciones": ["ccna"],
        "cubre": ["redes", "sistemas"],
        "costo_usd": 300, "horas": 200,
        "costo_nota": "precio aproximado; el temario de NetAcad es gratis",
        "ruta_gratis": "https://www.netacad.com/",
        "fuente": None,
        "comprobado": None,
    },
    "ejpt": {
        "nombre": "INE eLearnSecurity Junior Penetration Tester (eJPT)",
        "emisor": "INE",
        "nivel": "entry",
        "menciones": ["ejpt", "elearnsecurity junior"],
        "cubre": ["ofensiva", "redes", "appsec", "sistemas"],
        "costo_usd": 249, "horas": 120,
        "costo_nota": "precio aproximado del voucher; el curso de preparacion de INE es gratis",
        "ruta_gratis": "https://ine.com/",
        "fuente": None,
        "comprobado": None,
    },
    "comptia_cysa": {
        "nombre": "CompTIA CySA+",
        "emisor": "CompTIA",
        "nivel": "medium",
        "menciones": ["cysa+", "cysa", "comptia cysa+"],
        "cubre": ["siem", "incidentes", "vulnerabilidades", "amenazas", "edr"],
        "costo_usd": 425, "horas": 120,
        "costo_nota": "precio aproximado del voucher",
        "ruta_gratis": None,
        "fuente": None,
        "comprobado": None,
        "requiere": ["comptia_secplus"],
    },
    "iso27001_foundation": {
        "nombre": "ISO/IEC 27001 Foundation",
        "emisor": "varios (PECB, APMG, SkillFront...)",
        "nivel": "entry",
        "menciones": ["iso 27001 foundation", "iso/iec 27001 foundation",
                      "iso 27001 lead auditor", "iso 27001 lead implementer"],
        "cubre": ["grc", "riesgos", "privacidad"],
        "costo_usd": None, "horas": 20,
        "costo_nota": ("el precio depende mucho del emisor; hay opciones de "
                       "bajo costo. Compara antes de pagar"),
        "ruta_gratis": None,
        "fuente": None,
        "comprobado": None,
    },
}


# Cuanto pesa, en el plan, una hora de estudio frente a un dolar. Con
# presupuesto cero cualquier costo es un muro, asi que el plan NO elige nada de
# pago si `presupuesto_usd` es 0: no es una penalizacion, es un filtro.
HORAS_POR_DOLAR = 0.2


# ---------------------------------------------------------------------------
# DOMINIO: cuanto ensena de verdad un curso de cada familia.
#
# EL FALLO QUE LO TRAJO (9-dic-2026). La cobertura era binaria: si un curso
# MENCIONABA una familia, el plan la daba por dominada. "Red Teaming LLM
# Applications" (1 hora) contaba como "IA y aprendizaje automatico" completa y
# subia las vacantes alcanzables de 34% a 63% --las de "AI-Native Engineer" y
# "Analista de Datos" incluidas--. Con una hora no se defiende eso en ninguna
# entrevista.
#
# Ahora cada familia necesita unas horas para contar entera, y las horas de un
# curso se REPARTEN entre lo que ensena: un curso de 20 h sobre dos familias
# pone 10 h en cada una. El dominio de una familia (0 a 1) se acumula de curso
# en curso. Las del perfil declarado valen 1.
#
# Es un SUPUESTO, dicho en voz alta: ~20 h para defender en una entrevista de
# ENTRADA una familia amplia (IA, datos, nube, programar...) y ~10 h para una
# acotada (concientizacion, privacidad, un marco...). No mide experiencia: mide
# si tienes de que hablar. Cambialo aqui y todo el plan se recalcula.
HORAS_DOMINIO_AMPLIA = 20.0
HORAS_DOMINIO_ACOTADA = 10.0
FAMILIAS_AMPLIAS = {"ia_ml", "datos", "nube", "scripting", "redes", "sistemas",
                    "ofensiva", "appsec"}


def horas_para_dominar(familia: str) -> float:
    return HORAS_DOMINIO_AMPLIA if familia in FAMILIAS_AMPLIAS else HORAS_DOMINIO_ACOTADA


# ---------------------------------------------------------------------------
# LO QUE HACE EL 10% (Y EL 1%)
#
# La peticion, el 9-dic-2026: "comparame con el 10% bueno, no con gente
# normal" (la ley de Sturgeon: el 90% de todo es mediocre) y "dime que hace
# ese 10%". Aqui esta lo que se sabe de ese 10%, con su fuente, y lo que es
# CRITERIO, dicho como tal.
#
# Lo que NO existe: un registro de "los mejores de ciberseguridad" contra el
# que medir a nadie. Ningun estudio publica el percentil 90 de los candidatos
# de entrada. Por eso el 10% y el 1% de este archivo son una RUBRICA escrita a
# mano, con una regla de prueba por practica, y el agente lo dice. Excepcion:
# los percentiles que publica una plataforma ("Top 7%" en TryHackMe) SI
# comparan contra una poblacion real, la de esa plataforma.
#
# LA ESCALERA, la misma en todas las practicas:
#   90%  no lo hace, o solo consume: ve cursos, lee, "esta aprendiendo".
#   10%  PRODUCE pruebas publicas, con regularidad: un perfil activo, un
#        writeup, un repositorio, un reporte. Algo que cualquiera puede abrir.
#   1%   lo suyo lo USAN, CITAN o PREMIAN otros: una herramienta con usuarios,
#        un CVE, un podio, una charla aceptada.
#
# Por que se miden pruebas y no horas: en las profesiones, la practica
# deliberada explica menos del 1% de las diferencias de rendimiento (fuente
# `macnamara_2014`). Estudiar mas horas no te pone en el 10%; lo que haces con
# ellas, y que se pueda ver, si.
# ---------------------------------------------------------------------------
FUENTES_10: dict[str, dict] = {
    "isc2_2025": {
        "que": ("ISC2 Cybersecurity Hiring Trends (jun-2025), 929 responsables de "
                "contratacion de 6 paises: para puestos de entrada pesan mas la "
                "experiencia practica y las certificaciones que los estudios. El 90% "
                "consideraria a alguien solo con experiencia previa en TI y el 89% a "
                "alguien solo con una certificacion de entrada (81% con solo "
                "estudios). Lo que mas dicen que hace un junior: documentar procesos "
                "(43%), gestionar alertas y eventos, y redactar reportes."),
        "url": "https://www.isc2.org/insights/2025/06/cybersecurity-hiring-trends-study",
        "comprobado": "2026-12-09",
    },
    "fortinet_2025": {
        "que": ("Fortinet Cybersecurity Skills Gap Report 2025: el 89% de los "
                "responsables de TI prefiere contratar a candidatos con certificaciones."),
        "url": ("https://www.globenewswire.com/news-release/2025/10/08/3163383/0/en/"
                "Fortinet-Annual-Report-Indicates-AI-Skillsets-Critical-to-Cybersecurity-"
                "Skills-Gap-Solution.html"),
        "comprobado": "2026-12-09",
    },
    "macnamara_2014": {
        "que": ("Macnamara, Hambrick y Oswald (2014), Psychological Science, "
                "meta-analisis de 157 efectos y mas de 11.000 personas: la practica "
                "deliberada explica el 26% de las diferencias de rendimiento en juegos, "
                "el 21% en musica, el 18% en deporte, el 4% en educacion y menos del 1% "
                "en profesiones."),
        "url": "https://pubmed.ncbi.nlm.nih.gov/24986855/",
        "comprobado": "2026-12-09",
    },
    "thm_puntos": {
        "que": ("TryHackMe: el 'Top X%' ordena por puntos a los usuarios con 100 "
                "puntos o mas (regla vigente desde el 1-sep-2023). La formula exacta "
                "no se publica, y los puntos miden cuantas salas haces, no tu nivel."),
        "url": "https://help.tryhackme.com/en/articles/6563910-points-explained",
        "comprobado": "2026-12-09",
    },
    "ef_epi_2025": {
        "que": ("EF English Proficiency Index 2025: Mexico en el lugar 103 de 123, con "
                "440 puntos (media mundial: 488). La muestra es quien hace el examen "
                "EF SET por su cuenta: no representa a toda la poblacion."),
        "url": ("https://www.ef.com/assetscdn/WIBIwq6RdJvcD9bc8RMd/cefcom-epi-site/"
                "fact-sheets/2025/ef-epi-fact-sheet-mexico-english.pdf"),
        "comprobado": "2026-12-09",
    },
    "imco_2015": {
        "que": ("IMCO, 'Ingles es posible' (2015): en Mexico no hay una medicion "
                "oficial periodica de cuanta gente habla ingles; cita una estimacion "
                "de CIDAC (2009) de alrededor del 4% de la poblacion."),
        "url": ("https://imco.org.mx/wp-content/uploads/2015/04/"
                "2015_Presentacion_Ingles_es_posible.pdf"),
        "comprobado": "2026-12-09",
    },
}

# Cada practica:
#   hace_el_10 / hace_el_1  lo que hace cada escalon, en concreto.
#   tipos      que tipos de prueba acepta y cuanto vale cada uno ("10" o "1").
#              "percentil" vale lo que diga la plataforma ("Top 7%" -> 10%).
#   minimo_10 / ventana_10  cuantas pruebas de nivel 10% (o mas) hacen falta
#              en cuantos dias. CRITERIO, no medicion: "con regularidad" hay
#              que escribirlo como numero para poder contarlo. Cambialo aqui.
#   senales    como lo piden los anuncios (se MIDE en tu base).
#   horas_semana  la dosis minima del habito, para el plan de Carrera.
#   fuentes    claves de FUENTES_10; vacio = criterio del oficio, sin cifra.
# Lo viejo caduca a proposito: el 10% se define por lo que haces AHORA.
PRACTICAS_10: dict[str, dict] = {
    "practicar": {
        "nombre": "Practicar con las manos (laboratorios)",
        "hace_el_10": ("practica cada semana en laboratorios reales (TryHackMe, Hack "
                       "The Box, LetsDefend, CyberDefenders, PortSwigger Academy) y "
                       "tiene un perfil publico que lo demuestra"),
        "hace_el_1": ("esta en el Top 1% de una plataforma, o resuelve retos de nivel "
                      "dificil y publica como lo hizo"),
        "tipos": {"perfil": "10", "reto-dificil": "1", "percentil": None},
        "minimo_10": 1, "ventana_10": 120,
        "senales": ["hands-on", "hands on", "experiencia practica",
                    "practical experience", "laboratorio*", "home lab", "homelab",
                    "tryhackme", "hack the box", "hackthebox", "letsdefend",
                    "cyberdefenders", "portswigger"],
        "horas_semana": 2.0,
        "primer_paso": ("abre un perfil publico en TryHackMe o LetsDefend (gratis) y "
                        "haz un laboratorio por semana de la ruta inicial de tu rol"),
        "fuentes": ["isc2_2025", "thm_puntos"],
    },
    "competir": {
        "nombre": "Competir (CTF y retos)",
        "hace_el_10": ("juega CTF con regularidad, solo o en equipo, y deja constancia "
                       "(perfil de CTFtime o writeup)"),
        "hace_el_1": ("queda en el podio o en el top 10 de una competencia nacional o "
                      "internacional"),
        "tipos": {"ctf": "10", "podio": "1", "percentil": None},
        "minimo_10": 2, "ventana_10": 365,
        "senales": ["ctf", "ctfs", "capture the flag", "hackathon*",
                    "competencias de ciberseguridad", "cyber competition*"],
        "horas_semana": 1.0,
        "primer_paso": ("entra a un CTF para principiantes de CTFtime.org y escribe "
                        "que resolviste y como"),
        "fuentes": [],
    },
    "escribir": {
        "nombre": "Escribir y publicar lo que aprende",
        "hace_el_10": ("publica con regularidad writeups, analisis o guias (blog, "
                       "Medium o GitHub): documentar y reportar es lo que mas hace un "
                       "junior en su puesto"),
        "hace_el_1": ("lo que escribe lo usan otros: lo citan, lo enlaza una "
                      "newsletter o comunidad, o lo aceptan como charla"),
        "tipos": {"writeup": "10", "articulo": "10", "citado": "1"},
        "minimo_10": 4, "ventana_10": 365,
        "senales": ["documentacion", "documentation", "reportes", "informes",
                    "reporting", "redaccion", "technical writing",
                    "comunicacion escrita", "written communication", "blog",
                    "writeup*", "write-up*"],
        "horas_semana": 1.0,
        "primer_paso": ("convierte tu proximo laboratorio en un writeup de una pagina: "
                        "que buscabas, que hiciste, que encontraste y como se detecta "
                        "o mitiga"),
        "fuentes": ["isc2_2025"],
    },
    "construir": {
        "nombre": "Construir y publicar (GitHub)",
        "hace_el_10": ("tiene en GitHub al menos un proyecto de su rol que funciona y "
                       "esta documentado: el del portafolio"),
        "hace_el_1": ("algo suyo lo usan otros: una herramienta con usuarios "
                      "(estrellas, forks, issues de terceros) o contribuciones "
                      "aceptadas en un proyecto conocido"),
        "tipos": {"proyecto": "10", "contribucion": "10", "herramienta-usada": "1"},
        "minimo_10": 1, "ventana_10": 365,
        "senales": ["github", "gitlab", "portafolio", "portfolio",
                    "proyectos personales", "personal projects", "side projects",
                    "open source", "open-source", "codigo abierto"],
        "horas_semana": 2.0,
        "primer_paso": "publica el proyecto de portafolio de tu rol (abajo)",
        "fuentes": [],
    },
    "certificar": {
        "nombre": "Certificarse con examen",
        "hace_el_10": ("tiene al menos una certificacion de entrada con examen (no una "
                       "constancia de asistencia)"),
        "hace_el_1": ("tiene una certificacion practica exigente (OSCP, GCIH...) o de "
                      "nivel medio antes de su primer empleo"),
        "tipos": {"cert-entrada": "10", "cert-avanzada": "1"},
        "minimo_10": 1, "ventana_10": 1095,
        "senales": [],          # se llenan abajo con las menciones del catalogo
        "horas_semana": 0.0,    # no es un habito: la pone el plan de Carrera
        "primer_paso": ("la certificacion que elige el plan de Carrera (la que mas "
                        "mercado abre por hora, dentro de tu presupuesto)"),
        "fuentes": ["isc2_2025", "fortinet_2025"],
    },
    "ingles": {
        "nombre": "Ingles demostrable",
        "hace_el_10": ("tiene B2 o mas CON constancia (un examen, no una "
                       "autoevaluacion) y lee documentacion tecnica en ingles a diario"),
        "hace_el_1": ("tiene C1 o mas certificado y produce en ingles: escribe, "
                      "presenta o trabaja con equipos de fuera"),
        "tipos": {"b2": "10", "c1": "1", "c2": "1"},
        "minimo_10": 1, "ventana_10": 1095,
        "senales": [],          # las de la familia "ingles"
        "horas_semana": 1.0,
        "primer_paso": ("haz el EF SET (gratis, en linea) para tener tu nivel con "
                        "constancia, y pon el enlace del certificado"),
        "fuentes": ["ef_epi_2025", "imco_2015"],
    },
    "comunidad": {
        "nombre": "Comunidad y red",
        "hace_el_10": ("participa con regularidad en una comunidad de seguridad "
                       "(capitulo OWASP, BSides, meetups) y conoce a gente del area"),
        "hace_el_1": "da charlas o talleres, organiza o es mentor",
        "tipos": {"participacion": "10", "charla": "1", "organiza": "1"},
        "minimo_10": 2, "ventana_10": 365,
        "senales": ["comunidad de seguridad", "security community", "conferencias",
                    "conferences", "meetup*", "bsides", "charlas", "speaker",
                    "ponente*"],
        "horas_semana": 0.5,
        "primer_paso": ("busca el capitulo OWASP o el meetup de seguridad de tu ciudad "
                        "y ve a la proxima sesion con algo tuyo que ensenar"),
        "fuentes": [],
    },
    "hallazgos": {
        "nombre": "Hallazgos reales (bug bounty, divulgacion responsable)",
        "hace_el_10": ("reporta vulnerabilidades en programas publicos (VDP o bug "
                       "bounty) dentro del alcance autorizado, aunque sean menores"),
        "hace_el_1": ("tiene un hallazgo aceptado con reconocimiento publico: CVE, "
                      "Hall of Fame o recompensa"),
        "tipos": {"reporte": "10", "aceptado": "1", "cve": "1"},
        "minimo_10": 1, "ventana_10": 365,
        # "cve" a secas NO va: en un anuncio casi siempre es gestion de
        # vulnerabilidades ("CVE/CVSS"), no "has encontrado un CVE".
        "senales": ["bug bounty", "responsible disclosure", "divulgacion responsable",
                    "vulnerability research", "investigacion de vulnerabilidades",
                    "hall of fame"],
        "horas_semana": 2.0,
        "primer_paso": ("practica en PortSwigger Academy y lee las reglas de un "
                        "programa VDP publico antes de probar nada: nunca fuera del "
                        "alcance autorizado"),
        "fuentes": [],
    },
    "foco": {
        "nombre": "Profundidad en un rol",
        "hace_el_10": "cubre al menos el 80% del nucleo de su rol objetivo",
        "hace_el_1": "cubre todo el nucleo de su rol y al menos la mitad del complemento",
        "tipos": {},             # no se declara: se calcula con tu perfil
        "minimo_10": 0, "ventana_10": 0,
        "senales": [],
        "horas_semana": 0.0,     # lo cierra el plan de estudio de Carrera
        "primer_paso": "sigue el plan del ULTRAGENTE de Carrera: cierra el nucleo del rol",
        "fuentes": [],
    },
}

# Las certificaciones se reconocen en un anuncio por su nombre: las del
# catalogo y las practicas exigentes que no estan en el (no se planifican
# porque no son de entrada, pero si las pide un anuncio, se cuenta).
CERTS_AVANZADAS = ["oscp", "oswe", "osep", "crto", "gcih", "gpen", "gcfa", "cissp",
                   "cism", "cisa", "pnpt", "btl1"]
# Menciones del catalogo que en un anuncio NO son una certificacion: una
# herramienta ("splunk"), una plataforma ("oracle cloud") o un titulo de puesto.
NO_SON_CERTIFICACION = {"splunk", "oracle cloud", "security operations analyst"}
PRACTICAS_10["certificar"]["senales"] = sorted(
    ({m for c in CERTIFICACIONES.values() for m in c["menciones"] if len(m) > 3}
     - NO_SON_CERTIFICACION)
    | set(CERTS_AVANZADAS) | {"ceh", "gsec", "comptia"})
PRACTICAS_10["ingles"]["senales"] = list(FAMILIAS["ingles"]["terminos"])

# Un 1% no es 1% en todo: es nivel 10% en lo que define su rol y un PICO de 1%
# en una practica. Que practicas sostienen ese pico en cada rol, en orden.
# CRITERIO: sale de lo que produce cada rol en su trabajo (detecciones,
# informes, hallazgos), no de una medicion.
PICO_POR_ROL: dict[str, list[str]] = {
    "soc": ["practicar", "construir", "escribir"],
    "grc": ["escribir", "certificar", "comunidad"],
    "pentest": ["hallazgos", "competir", "practicar"],
    "nube": ["construir", "certificar", "practicar"],
    "iam": ["construir", "certificar", "escribir"],
    "ia_seguridad": ["hallazgos", "construir", "escribir"],
}
# Las que cuentan para todo rol, ademas de sus tres.
PRACTICAS_COMUNES = ["certificar", "ingles", "foco"]

# "foco": desde que proporcion del nucleo del rol se esta en el 10%. CRITERIO.
FOCO_10 = 0.8
FOCO_1_COMPLEMENTO = 0.5
