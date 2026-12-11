# ULTRA CHAMBA — ciberseguridad

Buscador, clasificador y panel de **vacantes de ciberseguridad e IA de nivel
inicial** (prácticas, becario, junior) en el mercado mexicano y en remoto.
Recolecta de fuentes públicas, descarta lo que no encaja **explicando por qué**,
comprueba que la vacante siga viva, y deja el trabajo del día en una cola corta
con el correo ya redactado para que tú solo revises y envíes.

> **Antes de nada: edita `app/perfil.py`.** Viene con una plantilla de valores
> `EJEMPLO — …` claramente ficticios. De ese archivo salen el scoring, los
> correos y el rótulo del panel: si no lo rellenas, el sistema funciona pero
> puntúa contra un perfil vacío.

---

## 1. Propósito y público

Está pensado para **alguien que estudia o empieza en ciberseguridad** y necesita
convertir "hay miles de vacantes" en "hoy toco estas tres puertas". El problema
que ataca no es encontrar anuncios: es que una lista larga no produce
candidaturas.

- **Público:** estudiantes y perfiles de nivel inicial en seguridad de la
  información, GRC, Blue Team/SOC y seguridad de IA.
- **Mercado por defecto:** área metropolitana de Monterrey (México) + remoto
  abierto a México. Es un valor por defecto de mercado, no una limitación del
  código: se cambia en `app/perfil.py`.
- **No es** un scraper masivo ni un autopostulador. No envía nada sin tu gesto.

## 2. Funcionalidades disponibles

**Recolección y clasificación**
- Colectores de ATS públicos (Greenhouse, Lever, Ashby y similares), bolsas
  mexicanas, LinkedIn público y, opcionalmente, Indeed.
- Clasificador de dominio (`app/dominio.py`): separa ciberseguridad real de la
  auditoría contable o la seguridad física, que usan las mismas palabras.
- Scoring contra tu perfil (`app/analisis.py`) con geografía (`app/geo.py`) y
  años de experiencia exigidos (`app/experiencia.py`). Cada vacante llega con
  los motivos escritos.
- Detector de **vacantes fantasma** (`app/fantasma.py`): anuncios que llevan
  demasiado tiempo abiertos o se republican sin contratar.

**Verificación**
- Tres capas (`app/verificador.py`, `app/verificar_pendientes.py`,
  `app/verificador_chrome.py`) para saber si la vacante sigue viva. La tercera
  genera JavaScript que **tú** pegas en una pestaña ya abierta del portal: usa
  tu propia sesión, no guarda credenciales ni abre navegadores por su cuenta.

**Panel**
- Servidor local (`app/servidor.py`) que sirve `panel.html` y consulta SQLite.
  Filtros por prioridad, área, nivel, modalidad y verificación; búsqueda;
  pestañas de vacantes, formación y plan del día. Vista móvil en `/movil`.

**Trabajo del día**
- Cola corta (`app/cola.py`) con el correo redactado (`app/generador_correos.py`,
  `app/correos_frios.py`), aprobaciones (`app/aprobaciones.py`) y seguimiento de
  lo enviado (`app/seguimiento.py`, `app/tramites.py`).

**Formación**
- Cursos y becas gratuitos (`app/cursos.py`, `app/fuentes_cursos.py`,
  `app/formacion.py`) puntuados contra lo que piden las vacantes de tu base, no
  por prestigio de marca.
- Catálogo comprobado a mano (`app/datos_cursos.py`, 40 entradas, cada URL
  abierta con una petición real y fechada) y **clasificado por nivel**:
  `entry` (sin requisitos), `medium` (pide bases del área) y `advanced`. El
  panel filtra por nivel.
- Cada recurso dice también **para qué práctica del 10% sirve** (`practicas`:
  laboratorios, CTF, inglés…) y, si es de un rol, de cuál (`roles`). Así los
  hábitos del 10% llegan con un lugar donde hacerlos gratis (ver abajo).
- Para el hueco de SOC que el plan señalaba (sistemas operativos y EDR):
  Linux Unhatched (Cisco, 8 h), Introduction to Linux (LFS101, Linux
  Foundation, con insignia) y la ruta SC-200 de Microsoft Learn **en español**
  (Defender XDR y Defender para punto de conexión, 12 h). Las horas de las
  rutas de Microsoft salen de la API pública de su catálogo.
- Si el proveedor pide otro curso antes (`requiere_cursos`), el plan no lo
  propone antes. Ejemplo: la ruta SC-200 va después de la de SC-900.

**ULTRAGENTES — agentes ultra especializados** (`app/ultragentes/`)

Cada ULTRAGENTE contesta **una sola pregunta** de tu carrera y la contesta
**midiendo tu base de vacantes**, no opinando: sin internet y sin modelos de
lenguaje, con cada cifra reproducible con una consulta. Todos entregan el mismo
informe: titular, tablas de evidencia, recomendaciones, **lo que el agente no
sabe** (muestra chica, precio sin comprobar) y el método.

| Agente | Pregunta que contesta |
|---|---|
| `mercado` | ¿Qué habilidades pide tu segmento y **con qué probabilidad**? Intervalo de Wilson al 95% y tendencia de los últimos 30 días (prueba z). |
| `roles` | ¿A qué puesto de entrada apuntar? Demanda por rol (título del anuncio) × encaje con tu núcleo de habilidades. |
| `brechas` | ¿Qué te falta? Cobertura vacante por vacante y "si aprendes X, desbloqueas N vacantes". |
| `certificaciones` | ¿Qué certificación da más mercado por hora y por dólar? Por nombre y por temario, con precio, fuente y fecha de comprobación. |
| `carrera` | **El plan de carrera**: orquesta a los cuatro y arma fases (0-3, 3-6, 6-12 meses) con el antes y después de cada paso, respetando presupuesto, requisitos (también entre cursos), nivel y horas. El temario gratis de una certificación que no puedes pagar sí entra (sin la credencial). Si algo del núcleo del rol no cabe en los pasos, nombra el curso gratis que sigue. Reserva horas para los hábitos del 10% que te faltan. |
| `elite` | **¿Qué hace el 10% de arriba, y cómo vas tú frente a ellos?** Práctica por práctica (laboratorios, CTF, escribir, GitHub, certificación, inglés, comunidad, hallazgos), tu escalón según tus **pruebas**, lo que los anuncios piden como prueba (medido) y tu trayectoria en el tiempo. |

**El ULTRAGENTE del 10%.** Pediste compararte con el 10% bueno, no con gente
normal (la ley de Sturgeon), y saber qué hace ese 10%. Lo hace así:

- **Una escalera por práctica:** **90%**, no lo hace o solo consume cursos;
  **10%**, produce pruebas públicas con regularidad (un perfil de labs activo,
  4 writeups al año, un proyecto en GitHub…); **1%**, lo suyo lo usan, citan o
  premian otros (un CVE, un podio, una herramienta con usuarios). Cada
  afirmación lleva su fuente fechada (ISC2 2025, Fortinet 2025, EF EPI 2025…)
  o dice **criterio** cuando nadie lo ha medido.
- **Cuentan pruebas, no horas.** Una prueba es una URL y una fecha en
  `PRACTICAS` de `app/perfil.py`. Sin URL no cuenta, y lo viejo caduca. Por
  qué pruebas: en las profesiones, la práctica deliberada explica menos del 1%
  de las diferencias de rendimiento (meta-análisis de Macnamara, 2014).
- **Lo que piden los anuncios se mide:** con la base del 9-dic-2026, la
  práctica con laboratorios aparece en el 12% de tu segmento y en el 39% de los
  puestos de arriba. Una certificación por su nombre, en el 2% y el 18%.
- **Habla con el Plan de Carrera.** Con `PLAN_CARRERA["meta"] = "10%"` (por
  defecto), Carrera reserva hasta un cuarto de tus horas para los hábitos del
  10% que te faltan. Con `"1%"`, reserva hasta dos quintos y empieza por tu
  **pico**: el 1% no es 1% en todo, es 10% en lo que define tu rol y un pico en
  una práctica.
- **Dónde, sin pagar.** Cada hábito que te falta trae hasta tres lugares del
  catálogo para hacerlo gratis, primero los de tu rol: para practicar SOC,
  LetsDefend, Blue Team Labs Online y CyberDefenders; para pentest, Juice Shop
  y la Web Security Academy. Las becas no entran (no son gratis hasta que te
  las aprueban) y lo que descartaste en Formación no vuelve. Si declaras inglés
  sin certificado, propone una sola cosa: el **EF SET**, gratis y de una hora.
  El EF SET certifica, no enseña, así que no entra al plan de estudio como
  curso.
- **"¿Voy bien?":** `python app/ultra.py elite --registrar` guarda una foto al
  día. Desde la segunda, el agente compara contra tu punto de partida y contra
  el ritmo que prometía el plan.
- **Lo que no sabe, dicho:** el 10% y el 1% son una **rúbrica**, no un
  percentil medido. No existe un registro de "los mejores de ciberseguridad"
  contra el cual medirte. Solo un "Top N%" de plataforma (TryHackMe) compara
  contra una población real.

En Claude Code, la skill **ver-como-vas** (`.claude/skills/ver-como-vas/`) lo
hace todo de una vez. Di "ver cómo voy" o "hice un CTF". La skill anota tu
prueba (con su URL), corre `elite` y `carrera`, registra tu foto y te contesta
con las cifras del informe, sin inventar ninguna.

Dos reglas que hacen que los números signifiquen algo:

- **Las habilidades se miden solo en anuncios con descripción** (300+
  caracteres). Una tarjeta de listado de 200 caracteres no dice "SIEM" aunque
  el puesto lo pida; contarla como "no lo piden" subestima la demanda. Por eso
  `enriquecer.py` trae la descripción completa de la ficha (Computrabajo y
  LinkedIn), y la recolección siguiente ya no la pisa con la tarjeta.
- **Un curso no da una habilidad entera por mencionarla.** Sus horas se
  reparten entre lo que enseña, y una familia se llena con ~20 h si es amplia
  (IA, datos, nube, programar…) o ~10 h si es acotada. Un curso de una hora
  sobre LLM deja 2,5% de "IA y aprendizaje automático", no 100%. El plan dice,
  al final, qué podrás declarar en tu perfil y qué quedará a medias.

**Interpretación con Claude** (`app/ultragentes/interprete.py`, opcional)

Los seis agentes miden; **Claude los lee juntos** y te dice qué significan:
qué hallazgos aguantan una decisión, qué se contradice entre agentes (p. ej.
"la IA que pide tu segmento viene de puestos de datos, no del rol SOC que te
recomiendan"), qué no permiten concluir los datos y qué hacer esta semana,
este mes y en tres meses. Puedes hacerle una pregunta ("¿me conviene más SOC
o GRC?").

Lo que lo hace fiable no es el modelo sino la comprobación:

- La salida es **estructurada**: cada hallazgo, contradicción y acción trae
  **citas literales** de los informes, con el agente del que salen.
- El código **comprueba cada cita** contra el texto del informe (sin acentos
  ni formato Markdown) y la marca ✓ o ⚠ con el motivo ("no aparece en el
  informe", "está en el de carrera, no en el de mercado").
- Cada **porcentaje** que escribe Claude se busca en los informes; los que no
  aparecen se listan como "cifras sin respaldo".

Se usa desde la pestaña "Ultragentes" del panel (botón *Interpretar con
Claude*; corre en segundo plano y el panel sigue usable) o desde la terminal:

```bash
pip install -r requirements-opcional.txt
ant auth login                      # o define ANTHROPIC_API_KEY
python app/ultra.py interpretar
python app/ultra.py interpretar --pregunta "¿SOC o GRC?"
```

- **Qué sale de tu ordenador:** el texto de los seis informes (las familias
  de habilidades que declaras, tu `PLAN_CARRERA`, títulos y empresas de
  vacantes públicas, nombres de cursos) y tu pregunta. Antes de enviar se
  tachan correos y teléfonos. Nada más de `perfil.py`.
- **Cuánto cuesta:** unos 0,10–0,35 USD por lectura (modelo
  `claude-opus-5-5`, ~7.000 tokens de entrada). El informe guarda el costo
  real de cada una. Solo se gasta al pulsar el botón; nada lo llama solo.
- **Modelo:** `claude-opus-5-5` con esfuerzo alto; cámbialo con la variable
  `ULTRACHAMBA_MODELO`. Si el clasificador de seguridad de Anthropic declina
  (el tema es ciberseguridad), la API reintenta sola con el modelo de reserva
  que recomienda (`fallbacks: "default"`).
- Otra pestaña del navegador no puede lanzar una lectura (y gastar tu crédito)
  aunque el panel esté abierto sin token: ver «El panel frente a otras webs».
- La última lectura se guarda en `app/datos/ultragentes/interpretacion.json`,
  y el panel avisa cuando tus datos cambiaron desde entonces.

El conocimiento que no se puede contar (precios, temarios, horas) vive en
`app/ultragentes/conocimiento.py` con su fuente y su fecha. Ejemplo de por qué:
el ISC2 *Certified in Cybersecurity* tuvo examen gratis cuatro años y **cerró
el programa el 20 de mayo de 2026**; el agente lo sabe y no te lo recomienda
como gratis. Presupuesto, horas por semana y rol objetivo se ajustan en
`PLAN_CARRERA` de `app/perfil.py` (por defecto: 0 USD, 8 h/semana, 12 meses y
meta `"10%"`).

**Integraciones opcionales (desactivadas por defecto)**
- Gmail (`app/correo_gmail.py`): deja borradores; leer y enviar exigen permisos
  y gestos tuyos aparte. Ver §5.
- Drive/NotebookLM (`app/sincronizar_drive.py`, `app/exportar_corpus.py`).
- Bóveda de Obsidian (`app/generar_obsidian*.py`) y dashboard estático
  (`app/generar_dashboard.py`).

## 3. Requisitos

**Imprescindibles**

- **Python 3.10 o más nuevo** (probado en 3.10, 3.12, 3.13 y 3.14).
- **Windows 10 u 11, o Linux.** Probado en **Linux Mint 21.3 y 22.2** con el
  Python que traen (3.10 y 3.12) y en la versión de desarrollo de Mint 23
  (Python 3.14). Instalación en Mint: §4. macOS no se ha probado.
- Un navegador para abrir el panel.
- Conexión a internet para recolectar (peticiones GET a fuentes públicas).

**Opcionales — el núcleo funciona sin todos ellos**

| Qué | Para qué | Si falta |
|---|---|---|
| **Google Chrome** | `app/agente_local.py` lo abre para ejecutar lo que apruebas, y el flujo de fichas de OCC usa una pestaña tuya | En Windows lo busca en tres rutas típicas; en Linux, `google-chrome`, `chromium` o el Flatpak del Gestor de software. Si no lo encuentra, usa tu navegador por defecto (en Linux Mint, Firefox) |
| **Cuenta de Google propia + credenciales OAuth** | Borradores en tu Gmail, seguimiento de respuestas, copia a tu Drive | Esos módulos avisan y no hacen nada; el resto sigue igual |
| **`requirements-opcional.txt`** | Las librerías de Google que necesitan Gmail y Drive | Sin instalarlas, esos módulos fallan con `ImportError` al usarlos |
| **Clave de la API de Indeed** | Activa esa fuente (`INDEED_API_KEY`) | La fuente se desactiva sola y lo dice por el log |
| **Obsidian** | Abrir la bóveda que generan `app/generar_obsidian*.py` | Las notas se generan igual: son archivos Markdown |
| **Git** | Publicar el proyecto (sección 9) | Todo lo demás funciona sin él |

> **Nota sobre las tipografías.** `panel.html` carga Bebas Neue y Mulish desde
> `fonts.googleapis.com` / `fonts.gstatic.com`. Sin internet, el panel se ve con
> las tipografías de reserva del sistema: cambia el aspecto, no el
> funcionamiento.

## 4. Instalación

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

**Solo si vas a usar Gmail o Google Drive**, instala además las librerías de
Google. No están en `requirements.txt` a propósito: el núcleo —recolectar,
clasificar, verificar y el panel— funciona entero sin ellas.

```bash
pip install -r requirements-opcional.txt
```

No hace falta crear `app/datos/`: el código la crea sola al arrancar.

### Linux Mint (21.3 y 22.x)

Mint trae Python 3, pero no el módulo para crear entornos virtuales, y desde
Mint 22 `pip` se niega a instalar fuera de uno (*externally-managed-environment*).
Desde la carpeta del proyecto:

```bash
sudo apt install python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-opcional.txt   # solo si usarás Gmail, Drive o Claude
python app/pruebas.py                       # todo "ok" = tu Mint está listo
```

En Mint el comando `python` solo existe dentro del `.venv`: con él activado
(`source .venv/bin/activate`), todos los comandos de este README valen tal
cual; sin activarlo, usa `.venv/bin/python`. Los atajos `.sh` (§6) ya eligen
ese Python solos.

## 5. Configuración

**a) Tu perfil — obligatorio.** Edita `app/perfil.py`:
- `CANDIDATO`: nombre, correo, teléfono, enlaces, ciudad.
- `POSTULACION`: las respuestas que piden los formularios de las bolsas. Lo que
  dejes en `None` **no se inventa**: el sistema para y te lo pregunta.
- `LOGROS`, `CERTIFICACIONES`, `COMPETENCIAS`: solo lo que puedas sostener en
  una entrevista. Los ULTRAGENTES miden tu cobertura con esto: lo que no
  declares, no lo cuentan. Y miran el nivel: «básico» cuenta la mitad de una
  familia; «medio» o más, entera.
- `PLAN_CARRERA`: presupuesto en USD, horas de estudio por semana, horizonte
  en meses, rol objetivo (o `None` para que lo elija el ULTRAGENTE de Roles) y
  `meta` (`"promedio"`, `"10%"` o `"1%"`: contra quién te mides).
- `PRACTICAS`: tus **pruebas** de lo que haces, para el ULTRAGENTE del 10%.
  Cada una es `(practica, tipo, fecha, url, nota)`: un writeup, un perfil de
  TryHackMe, un CTF, un proyecto en GitHub… Sin URL no cuenta.
- El resto del archivo (`HABILIDADES`, `AREA_*`, `NIVEL_*`, geografía) **no es
  personal**: es el vocabulario del clasificador. Tócalo solo si quieres afinar
  el criterio.

**b) Variables de entorno — opcionales.** Ver `.env.example`. Hoy solo hay una,
`INDEED_API_KEY`, y el código **no carga `.env` automáticamente**: expórtala en
tu terminal si la vas a usar. Sin ella, la fuente de Indeed se desactiva sola y
lo dice por el log.

**c) Google — opcional.** Hacen falta **dos cosas**, y sin las dos no funciona:

1. Las librerías: `pip install -r requirements-opcional.txt`. Si te saltas este
   paso, los módulos de Gmail y Drive fallan con `ImportError` al usarlos.
2. Tus credenciales OAuth de escritorio, descargadas de Google Cloud Console y
   guardadas en `app/datos/credenciales_drive.json` (está en `.gitignore`).

Sin credenciales, los módulos de correo y Drive avisan y no hacen nada. El
resto del sistema funciona igual.

**d) Envío de correo — tres llaves, las tres tuyas.** Para que el sistema pueda
*enviar* y no solo dejar borradores hacen falta a la vez: (1) un token de Gmail
con permiso de envío, (2) el interruptor `app/datos/permitir_envio.json`, y
(3) una candidatura que tú hayas aprobado en el panel. Si falta una, no sale
nada. Cada envío queda registrado en `app/datos/envios.log`.

## 6. Ejecución local

```bash
# El panel (lo más habitual)
python app/servidor.py                 # http://127.0.0.1:8800
python app/servidor.py --puerto 8811   # otro puerto: el 8800 puede estar ocupado
                                       # por otra copia del proyecto
python app/servidor.py --host 0.0.0.0  # en la red: exige token, lo imprime

# El ciclo completo del día: recolectar, analizar, seguir y preparar la cola
python app/dia.py

# Piezas sueltas
python app/pipeline.py        # recolección + análisis
python app/excavadora.py      # recolección amplia por oleadas
python app/generar_todo.py    # regenera dashboard y bóveda
python app/salud.py           # comprobaciones de integridad de los datos
python app/cursos.py --cargar # carga el catalogo de cursos comprobado a mano
                              # (el ciclo diario ya lo hace en el paso "formacion")
python app/enriquecer.py --computrabajo 100 --linkedin 60
                              # trae la descripcion completa de las fichas
                              # (el ciclo diario ya lo hace en "enriquecer")

# ULTRAGENTES (tambien en el panel, pestana "Ultragentes")
python app/ultra.py                  # lista los agentes y su pregunta
python app/ultra.py carrera          # tu plan de carrera, en Markdown
python app/ultra.py mercado --json   # probabilidad de demanda, en JSON
python app/ultra.py todos --guardar  # los seis, en app/datos/ultragentes/
python app/ultra.py elite            # que hace el 10% de arriba y como vas tu
python app/ultra.py elite --registrar  # ...y guarda la foto de hoy ("¿voy bien?")
python app/ultra.py interpretar      # Claude los lee juntos (opcional, de pago)
```

En Windows hay dos atajos: `ciclo-diario.bat` (el ciclo del día) y
`agente-en-casa.bat` (panel en red + agente que ejecuta lo aprobado). Los dos
prefieren el Python del `.venv` del proyecto y, si no existe, caen al del PATH.

En Linux (Mint incluido) son `./ciclo-diario.sh` y `./agente-en-casa.sh`, y
hacen lo mismo. `agente-en-casa.sh` corre el panel y el agente en una sola
terminal: **Ctrl+C cierra los dos**, y si uno se cae apaga el otro y lo dice.
Opcionales, en el entorno: `ULTRACHAMBA_TOKEN` (token fijo, para que el enlace
del teléfono no cambie en cada arranque), `ULTRACHAMBA_PUERTO` y
`ULTRACHAMBA_PYTHON`. Por ejemplo:
`ULTRACHAMBA_TOKEN=una-clave-larga ./agente-en-casa.sh`.
Arráncalo desde tu sesión de escritorio, no desde cron: para abrir Chrome
necesita tu pantalla.

> **`agente-en-casa.bat` (y `.sh`) saca el panel a la red.** Úsalo solo en una **red de
> confianza** o detrás de una **VPN privada** — `app/servidor.py` sugiere
> Tailscale, para que solo lleguen tus dispositivos. **Nunca en una wifi
> pública.** El token es obligatorio al salir a la red y el servidor lo imprime
> al arrancar, pero es la cerradura mínima, no cifrado.

### El panel frente a otras webs

En local el panel no lleva token, pero tu navegador sí habla con él, y con tu
navegador cualquier web que tengas abierta. El servidor rechaza lo que no viene
del propio panel:

- **CSRF:** una acción (aprobar, rechazar, marcar aplicada, borrador de Gmail,
  interpretar con Claude) solo pasa con el `Origin` del panel y un cuerpo
  `application/json` de verdad; una web ajena no puede mandar eso sin una
  petición previa, y el servidor la rechaza. Antes del 9-dic-2026 bastaba un
  `fetch` en `text/plain` desde cualquier pestaña: se reprodujo en Chromium.
- **DNS rebinding:** sin token solo se atiende a `127.0.0.1`, `localhost` o
  `[::1]` en la cabecera `Host`, así que un dominio ajeno que resuelva a tu
  máquina no puede leer tus correos ni tus contactos.
- **Peticiones de otra web** (`Sec-Fetch-Site`): ni datos ni efectos; solo se
  puede *navegar* hasta el panel, y no meterlo en un iframe.
- El buzón de fichas (`/api/detalle`) sigue aceptando a OCC, Indeed y LinkedIn,
  que es para lo que existe.

`python app/test_servidor.py` prueba cada ataque junto a la petición legítima
que no se puede romper.

### Este proyecto no programa nada por su cuenta

No registra tareas en el Programador de tareas de Windows ni en cron, no se
añade al inicio de sesión y no deja nada corriendo en segundo plano: los `.bat`
y los `.sh` se ejecutan sólo cuando tú los lanzas. Si quieres que el ciclo
diario corra solo, regístralo tú. En Windows:

```bat
schtasks /create /tn "ULTRA CHAMBA - ciclo diario" ^
  /tr "\"C:\ruta\a\tu\copia\ciclo-diario.bat\"" ^
  /sc daily /st 07:00 /rl LIMITED
```

`/rl LIMITED` es deliberado: privilegios normales, sin UAC. Para quitarla:
`schtasks /delete /tn "ULTRA CHAMBA - ciclo diario" /f`.

En Linux Mint, con cron (`crontab -e` y añade esta línea; las comillas
aguantan espacios en la ruta):

```bash
0 7 * * * "/ruta/a/tu/copia/ciclo-diario.sh" >> "/ruta/a/tu/copia/app/datos/cron.log" 2>&1
```

Con tu usuario, sin `sudo`. Cron no avisa de nada: lo que imprima el ciclo
queda en ese `cron.log`, y el resumen en `app/datos/dia.log`. Si a las 7 el
equipo suele estar apagado, cron se salta ese día. Para quitarla, borra la
línea con `crontab -e`.

Antes de programarlo, ten claro lo que implica: una tarea así **sale a internet
a recolectar y escribe en `app/datos/` sin que tú estés delante**, y si además
programas `agente-en-casa.bat` habrá un proceso ejecutando lo que hayas
aprobado. Comprueba primero a mano que el ciclo hace lo que esperas.

La primera vez la base está vacía: el panel dirá que no hay datos hasta que
corras una recolección.

## 7. Pruebas

Todas de una vez, en unos segundos y sin salir a internet:

```bash
python app/pruebas.py              # las doce; sale con 1 si alguna falla
python app/pruebas.py elite serv   # solo las que contienen esos textos
pytest                             # lo mismo, un test por guion
```

GitHub las corre solo en cada push y en cada pull request
(`.github/workflows/pruebas.yml`): Windows y Linux con Python 3.12, Linux
Mint 21.3 y 22.2 con su propio Python (instalado como dice §4), y otra vez
**solo con `requirements.txt`**, para que el núcleo nunca dependa
de Gmail, Drive ni Claude. Corren en limpio, sin tu base ni tu perfil: si algo
solo funciona porque tu ordenador ya tiene datos, ahí se ve.

Ninguna prueba escribe en tu base: las que la necesitan usan una temporal o
una copia (`test_formacion` hace el ciclo de inscripción sobre una copia).

Los `app/test_*.py` son guiones, no módulos de pytest (importados ejecutarían
sus casos al recogerlos); `tests/test_guiones.py` los lanza uno a uno. También
se pueden correr sueltos:

```bash
python app/test_modulos.py     # clasificador de dominio, geo y experiencia
python app/test_analisis.py    # scoring de extremo a extremo
python app/test_fantasma.py    # detector de vacantes fantasma (crea la base)
python app/test_formacion.py   # elegibilidad de cursos y ciclo de inscripcion (copia de la base)
python app/test_ultragentes.py # estadistica, vocabulario y planificador de los
                               # ULTRAGENTES (horas del catalogo, requisitos entre
                               # cursos), con vacantes sinteticas y base temporal
python app/test_elite.py       # el ULTRAGENTE del 10%: regla de prueba, escalones,
                               # habitos que reserva Carrera, donde hacerlos gratis,
                               # trayectoria y skill
python app/test_interprete.py  # la lectura de Claude SIN llamar a la API:
                               # peticion, comprobacion de citas y cifras,
                               # respuestas declinadas/cortadas, doble clic
python app/test_enriquecer.py  # descripcion de la ficha (JSON-LD), que la
                               # recoleccion no la pise y el 429 de LinkedIn;
                               # base temporal y red falsa, no sale a internet
python app/test_cola.py        # el marcador de candidaturas: que estado cuenta, lo que
                               # espera el acuse y la confirmacion por Gmail (falso)
python app/test_servidor.py    # el panel frente a otras webs: CSRF, DNS rebinding y
                               # peticiones de otra web, con su control legitimo;
                               # servidor real en un hilo y base temporal
python app/test_indeed.py      # sin INDEED_API_KEY dice «NO EJECUTADO» y sale con 0;
                               # CON clave hace peticiones REALES a Indeed
```

Comprobación estática sin instalar nada extra:

```bash
python -m compileall -q app
```

## 8. Fuentes de datos y limitaciones

**Fuentes.** ATS públicos de empresas, bolsas de empleo mexicanas, LinkedIn
público, portales de cursos y becas. Todo por peticiones GET a páginas
públicas, con caché en disco para no repetir consultas.

**Limitaciones conocidas, medidas y no disimuladas:**
- **OCC responde 403** a cualquier petición directa a la ficha de una vacante.
  Por eso el detalle se lee con el flujo de Chrome (§2), que exige un gesto tuyo.
- **Indeed** requiere `INDEED_API_KEY`. Sin ella esa fuente aporta cero, y lo
  dice; no finge recolectar.
- **Ubicación inventada:** algunos parsers rellenan `"Nuevo Leon, Mexico"` como
  ubicación por defecto cuando el anuncio no la trae. Eso etiqueta vacantes en
  Nuevo León sin que lo estén; `app/salud.py` lo mide como `ubicacion-inventada`.
  Se conserva el comportamiento del proyecto original — tenlo en cuenta al leer
  el filtro "En Monterrey".
- **Descripciones recortadas:** OCC y Computrabajo entran con el texto de la
  tarjeta de resultados, no completo. Los conteos de habilidades se apoyan sobre
  todo en LinkedIn y en bolsas oficiales.
- **Contactos y empresas de ejemplo:** `app/datos_contactos.py` y
  `app/datos_empresas.py` traen entradas ficticias e inertes (dominios
  `example.com`, confianza `no-verificado`, score 0). Son una plantilla, **no
  oportunidades reales**. Un correo inferido por patrón puede rebotar: el campo
  `correo_origen` lo dice y el panel lo enseña.
- **Sin datos de partida:** este repositorio no incluye base de datos, caché ni
  exportaciones. Todo se genera en tu máquina.

## 9. Privacidad

- `app/datos/` (base, respaldos, cachés, tokens, registros) está en
  `.gitignore` y **no** forma parte del repositorio.
- No se incluye ninguna credencial, token ni clave de API.
- `app/perfil.py` es una plantilla con valores `EJEMPLO — …` ficticios.
- Antes de subir cualquier cambio, revisa qué entra: `git status` y
  `git ls-files --cached`.

## 10. Publicar en GitHub

El repositorio está inicializado en `main` y con los archivos preparados, pero
**sin ningún commit**: el commit graba tu nombre y tu correo en los metadatos, y
esa decisión es tuya.

```bash
# 1. Comprueba qué se va a subir
git status
git ls-files --cached

# 2. Identifícate (una vez, si no lo tienes configurado)
git config user.name  "Tu Nombre"
git config user.email "tu-correo@example.com"

# 3. El primer commit
git commit -m "ULTRA CHAMBA — ciberseguridad: version inicial"

# 4. Crea el repositorio VACÍO en github.com y enlázalo
git remote add origin https://github.com/<tu-usuario>/<tu-repo>.git
git push -u origin main
```

**Antes del `push`:** decide si el repositorio será público o privado, y revisa
que `app/perfil.py` no lleve tus datos reales si no quieres publicarlos.

**Licencia:** MIT (archivo `LICENSE`). Puedes usar, modificar y redistribuir
el código conservando el aviso de copyright.

**Atribuciones de terceros:** `app/vendor/` incluye React y htm con sus
cabeceras de licencia originales; consérvalas.
