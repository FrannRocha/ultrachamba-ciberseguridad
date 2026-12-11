---
name: ver-como-vas
description: Revisa cómo va el usuario en su plan de carrera de ciberseguridad frente al 10% de arriba (y el 1%), con los ULTRAGENTES de ULTRA CHAMBA. Úsala cuando diga "cómo voy", "ver cómo vas", "¿voy bien?", "compárame con el 10%", "qué hace el 10% / los mejores de cyber", "cómo ser del 1%", o cuando cuente algo nuevo que hizo (un laboratorio, un CTF, un writeup, un proyecto en GitHub, una certificación, un curso terminado) y quiera que cuente. Corre los agentes sobre la base local, registra su foto del día y le contesta con las cifras del informe, sin inventar ninguna.
---

# Ver cómo vas (frente al 10% de arriba)

El usuario pidió compararse con el 10% bueno, no con gente normal. La ley de
Sturgeon dice que el 90% de todo es mediocre. El usuario también quiere saber
qué hace ese 10% y cómo llegar al 1%. Esta skill junta las piezas que ya
existen en el repo:

- **ULTRAGENTE del 10%** (`python app/ultra.py elite`): qué hace el 10% y el 1%
  de su rol, práctica por práctica. Muestra en qué escalón está el usuario según
  sus pruebas, qué piden los anuncios como prueba (medido) y cómo va contra su
  primera foto.
- **ULTRAGENTE de Plan de Carrera** (`python app/ultra.py carrera`): a dónde
  llevarlo. Arma el plan de estudio y reserva horas para los hábitos del 10% que
  le faltan, según `PLAN_CARRERA["meta"]`.

Los dos usan la misma regla (`app/ultragentes/practicas.py`), así que lo que
uno dice el otro lo respeta.

## 1. Si trae algo nuevo, regístralo como prueba

Una prueba es algo que cualquiera puede abrir: **URL + fecha**. Va en `PRACTICAS`
de `app/perfil.py` como `(practica, tipo, fecha, url, nota)`:

| practica | tipos que valen |
|---|---|
| practicar | `perfil`, `reto-dificil`, `percentil` (la nota lleva "Top N%") |
| competir | `ctf`, `podio`, `percentil` |
| escribir | `writeup`, `articulo`, `citado` |
| construir | `proyecto`, `contribucion`, `herramienta-usada` |
| certificar | `cert-entrada`, `cert-avanzada` |
| ingles | `b2`, `c1`, `c2` (con la URL del certificado; EF SET es gratis) |
| comunidad | `participacion`, `charla`, `organiza` |
| hallazgos | `reporte`, `aceptado`, `cve` |

Qué vale cada tipo (escalón 10% o 1%) está en `PRACTICAS_10` de
`app/ultragentes/conocimiento.py`. Reglas:

- **Pide la URL y la fecha** en que lo hizo. No las inventes ni las completes.
- **Si no hay URL, no lo anotes como prueba.** Dile que así no cuenta, y que
  tampoco le contaría a un reclutador.
- Enséñale la línea exacta que vas a añadir y añádela solo con su sí. Si hay una
  fila de muestra que empieza por `EJEMPLO`, puedes sustituirla.
- Si terminó un curso o sacó una certificación, aplica la regla de Carrera. Lo
  que domina va a `COMPETENCIAS` y las certificaciones **obtenidas** a
  `CERTIFICACIONES["obtenidas"]`. Una pendiente nunca va como obtenida.

## 2. Corre los agentes y registra la foto de hoy

Desde la raíz del repo:

```bash
python app/ultra.py elite --registrar   # compara y guarda la foto de hoy (una por día)
python app/ultra.py carrera             # el plan: a dónde lo lleva y en cuánto
```

`--registrar` solo escribe en la tabla local `trayectoria`. Si registra dos veces
el mismo día, la foto se reemplaza. Si el usuario solo pregunta qué hace el 10%,
sin querer revisar su avance, corre `elite` sin `--registrar`.

Si la base no tiene vacantes, los informes lo dicen. Para llenarla se corre
`python app/pipeline.py`, que sale a internet: pregúntale antes.

## 3. Contesta con lo que dicen los informes

En español, de tú y directo, con esta forma:

1. **Dónde estás:** en cuántas de las prácticas de su rol tiene el escalón del
   10%, y cuáles.
2. **Cómo vas:** contra su primera foto y contra el ritmo del plan. Si no hay
   historia, dile que hoy queda su punto de partida y que vuelva en unas semanas.
3. **Qué hace el 10% que tú aún no:** las 2 o 3 que más le separan, cada una con
   su primer paso.
4. **Tu pico para el 1%:** una práctica, no todas.
5. **Esta semana:** de 1 a 3 acciones con horas. Salen del primer paso del plan de
   Carrera y del hábito que el plan reserva. Cada hábito trae **dónde hacerlo sin
   pagar** (columna "Donde, sin pagar" y la URL en la recomendación), sacado del
   catálogo comprobado: nómbralo con su URL tal cual sale del informe. No
   propongas una plataforma de pago ni una que el informe no nombre.

Reglas que no se negocian:

- **Ninguna cifra que no esté en los informes.** Si estimas algo, dilo con
  palabras ("a ojo") y sin porcentaje.
- **El 10% y el 1% son una rúbrica, no un percentil medido.** No digas "estás en
  el top X%" salvo que el informe cite un percentil de plataforma (TryHackMe
  "Top N%").
- **"Sin pruebas registradas" no es "no sabe".** Significa que no lo ha
  demostrado. Díselo así.
- No lo halagues ni lo hundas: el informe ya dice dónde está.
- `python app/ultra.py interpretar` manda los informes a la API de Claude y
  cuesta dinero (unos 0,10 a 0,35 USD). Úsalo solo si el usuario lo pide.
- Nada de `perfil.py` sale de su máquina por esta skill.

## Si quiere cambiar contra quién se mide

En `PLAN_CARRERA["meta"]` de `app/perfil.py`:

- `"promedio"`: el plan llena todas sus horas con cursos.
- `"10%"` (por defecto): reserva hasta un cuarto de sus horas para producir
  pruebas.
- `"1%"`: reserva hasta dos quintos y empieza por su pico.

Después vuelve a correr los dos agentes.
