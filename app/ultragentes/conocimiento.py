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
