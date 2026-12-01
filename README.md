# Torneo de Valorant — Sprint 5 (Persistencia, autenticación e historial)

Integra el Sprint 4 (modelado de datos, reglas Data Driven, recomendaciones, usuarios)
con la persistencia del Sprint 5 (JSON, TXT y un CSV propio) y el paradigma funcional.

## Cómo ejecutar
    python main.py

Flujo: **Acceso** (registrar / iniciar sesión) → **INICIO → CONSULTAS → HISTORIAL → ESTADÍSTICAS** (+ Ver reglas).
En el menú, la opción 1 se llama "Armar torneo (nueva consulta)": cada vez que se arma un torneo se guarda una *consulta*.

## Alcance del problema (Sprint 1)
- **Problema**: un organizador de torneos de Valorant (dominio: organización de eventos) tiene 4 equipos y 2 salas con PCs y necesita saber si el torneo se puede jugar y qué tiene que corregir.
- **Quién lo usa**: el organizador del torneo. Cada uno tiene su usuario y su propio historial.
- **Información que pide**: de cada equipo (4) el nombre, la cantidad de jugadores y el turno; de cada sala (2) la cantidad de PCs y el turno.
- **Resultados que genera**: las dos partidas armadas con su sala, el score, el resultado general (*Se puede jugar bien* / *Revisar* / *No se puede jugar*), las recomendaciones, el historial y las estadísticas.
- **Cálculos**: armado de las partidas (rival del mismo turno y sala por turno), suma de jugadores por partida y total, PCs de la sala asignada a cada partida, score (suma de los impactos de las reglas), y promedios, máximos, mínimos y porcentajes en las estadísticas.
- **Queda fuera**: más de 4 equipos o 2 salas; horarios dentro del turno; registrar los resultados de las partidas jugadas; fixture o ranking de varias rondas; recuperación o cambio de claves.

## Estructura
| Archivo | Qué contiene |
|---|---|
| `main.py` | Coordina el programa: flujo de menús y consultas (todo lo que se imprime está en `presentacion.py`) |
| `presentacion.py` | Menús y todo lo que se muestra por consola (consultas, reglas, estadísticas, gráfico) |
| `inputs.py` / `validaciones.py` | Pedido y validación de datos (turnos válidos en un set) |
| `calculos.py` | Armado de partidas, **funciones recursivas** y variables calculadas para las reglas |
| `reglas.py` | Reglas por defecto, validación y carga/guardado de `reglas.json` |
| `reglas.json` | **Las reglas como archivo** (se edita sin tocar el código) |
| `motor_reglas.py` | Motor genérico: evalúa condiciones, aplica reglas (2 etapas), clasifica el score |
| `modelos.py` | Constructores de usuario, equipo, sala, partida y consulta (diccionarios) |
| `usuarios.py` | Registro, login, consultas por usuario |
| `historial.py` | Texto de partidas, copias de listas y diccionarios, importación sin duplicados |
| `estadisticas.py` | Promedios, máximos, mínimos, porcentajes, conteos y gráfico |
| `persistencia.py` | Lectura/escritura de JSON, TXT y **CSV propio** (sin el módulo `csv`) |

## Variables que usan las reglas
Datos ingresados: `pcs_sala1`, `pcs_sala2`, `jugadores_equipo1` ... `jugadores_equipo4`.
Datos de las partidas: `sala_p1_asignada`, `sala_p2_asignada`, `salas_compartidas`.
**Datos calculados** (`calculos.armar_variables`):
- `total_jugadores`: suma de los jugadores de los 4 equipos (función recursiva `sumar_jugadores`).
- `jugadores_partida1`, `jugadores_partida2`: suma de los jugadores de los dos equipos de cada partida.
- `pcs_sala_partida1`, `pcs_sala_partida2`: PCs de la sala que le tocó a cada partida (0 si no tiene sala).
- `score`: solo para las reglas de etapa 2 (es la suma de los impactos de la etapa 1).

Las salas se asignan con la función recursiva `buscar_sala`, que revisa una sala por llamada hasta encontrar la primera del turno que no esté excluida.

## Estructuras de datos (Sprint 4)
- **Usuario**: diccionario con `id`, `nombre`, `usuario`, `credenciales` (otro diccionario) y `consultas` (lista de consultas).
- **Consulta**: diccionario con los datos ingresados (`datos`), los calculados (`calculados`), `reglas_aplicadas`, `recomendaciones`, `score` y `resultado`.
- **Regla**: diccionario con `nombre`, `condiciones` (lista de diccionarios), `impacto` y `recomendacion`.
- **Listas de diccionarios**: usuarios, consultas, reglas, equipos, salas y partidas.
- **Set**: `TURNOS_VALIDOS` (`validaciones.py`). **Tuplas**: `UMBRALES_POR_DEFECTO` (`reglas.py`) y los pares `minimo, texto` que se recorren en el motor.
- **Búsquedas y recorridos**: `buscar_usuario`, `buscar_sala`, `generar_partidas`.

## Reglas y recomendaciones (Data Driven)
Datos → reglas compuestas → múltiples recomendaciones → modificaciones del score → score final → regla de evaluación del score → resultado general.

- Una regla es un diccionario: `nombre`, `condiciones` (lista de `variable` / `operador` / `valor`), `impacto`, `recomendacion` y, opcional, `etapa`.
- **Reglas compuestas**: una regla se aplica si se cumplen *todas* sus condiciones. Hay 3 reglas con 3 variables: «Partida 1 con 18 o mas jugadores en una sala con menos de 10 PCs», «Partida 2 con 18 o mas jugadores en una sala con menos de 10 PCs», «32 o mas jugadores y las dos salas con menos de 10 PCs».
- **Dos etapas**: la etapa 1 calcula el score; la etapa 2 se evalúa *después* y puede leer la variable `score` para interpretarlo.
- Cada regla que se cumple suma/resta puntos y puede generar una recomendación; pueden activarse varias en la misma consulta.
- **Regla de evaluación del score**: los umbrales (también en `reglas.json`): **99 o más → Se puede jugar bien**, **de 0 a 98 → Revisar**, **negativo → No se puede jugar**.
- Si `reglas.json` no existe o está vacío, se crea con los valores por defecto. Si está incompleto o es de una versión anterior (campo `version`), se usan los valores por defecto sin borrar el archivo; las reglas inválidas (sin alguna clave, sin condiciones o con un operador desconocido) se descartan con un aviso.

### Reglas del torneo que cubre el sistema
- **Equipos**: entre 6 y 10 jugadores (6 juegan en simultáneo + hasta 4 suplentes). Si no se cumple, se recomienda y el score se vuelve negativo.
- **Salas**: mínimo 6 PCs, si no, no funcionan (también score negativo). De 6 a 9 PCs **funciona** pero queda justa; lo ideal son 10.
- **Score negativo = No se puede jugar.** Los problemas que impiden jugar restan 150, así el score queda negativo aunque todo lo demás esté perfecto (lo máximo que se puede sumar es 100).
- Los límites (6, 10, 150, etc.) están en `reglas.json`: el programa solo pide la cantidad de jugadores y de PCs (cualquier número mayor a 0) y las reglas deciden si es válido.

### Documentación de cada regla: qué hace y por qué
| # | Regla | Condición | Variables | Impacto | Recomendación | Por qué |
|---|---|---|---|---|---|---|
| 1 | Partida 1 con sala asignada | `sala_p1_asignada == True` | 1 | +20 | — | Sin sala no se puede jugar: que la partida tenga sala es la condición básica, por eso suma. |
| 2 | Partida 1 sin sala | `sala_p1_asignada == False` | 1 | -30 | La partida 1 no tiene sala: registrar una sala en su turno o mover un equipo de turno. | Una partida sin sala no se puede jugar: resta y recomienda conseguir una sala en ese turno o mover un equipo de turno. |
| 3 | Partida 2 con sala asignada | `sala_p2_asignada == True` | 1 | +20 | — | Igual que la partida 1: tener sala es la condición básica. |
| 4 | Partida 2 sin sala | `sala_p2_asignada == False` | 1 | -30 | La partida 2 no tiene sala: registrar una sala en su turno o mover un equipo de turno. | Igual que la partida 1: sin sala no se puede jugar. |
| 5 | Sala 1 con menos de 6 PCs (no funciona) | `pcs_sala1 < 6` | 1 | -150 | La sala 1 tiene menos de 6 PCs: no funciona, hacen falta como minimo 6. | Con menos de 6 PCs la sala no funciona. Resta 150 para que el score quede negativo (No se puede jugar) aunque todo lo demás esté perfecto: lo máximo que se puede sumar es 100. |
| 6 | Sala 1 con 6 a 9 PCs | `pcs_sala1 >= 6 Y pcs_sala1 < 10` | 1 | -10 | La sala 1 tiene entre 6 y 9 PCs: funciona pero queda justa, sumar PCs hasta llegar a 10. | Funciona pero queda justa (lo ideal son 10): resta poco y recomienda sumar PCs, sin llevar el resultado a 'No se puede jugar' por sí sola. |
| 7 | Sala 1 con exactamente 10 PCs | `pcs_sala1 == 10` | 1 | +25 | — | Es la cantidad ideal, por eso es lo que más suma. |
| 8 | Sala 1 con mas de 10 PCs | `pcs_sala1 > 10` | 1 | +15 | La sala 1 tiene mas de 10 PCs: alcanza con 10, las demas quedan sin uso. | Cubre todo, pero las PCs que sobran no se usan: suma menos que el ideal y lo recomienda. |
| 9 | Sala 2 con menos de 6 PCs (no funciona) | `pcs_sala2 < 6` | 1 | -150 | La sala 2 tiene menos de 6 PCs: no funciona, hacen falta como minimo 6. | Igual que la sala 1: con menos de 6 PCs no funciona. |
| 10 | Sala 2 con 6 a 9 PCs | `pcs_sala2 >= 6 Y pcs_sala2 < 10` | 1 | -10 | La sala 2 tiene entre 6 y 9 PCs: funciona pero queda justa, sumar PCs hasta llegar a 10. | Igual que la sala 1: funciona pero queda justa. |
| 11 | Sala 2 con exactamente 10 PCs | `pcs_sala2 == 10` | 1 | +25 | — | Igual que la sala 1: es la cantidad ideal. |
| 12 | Sala 2 con mas de 10 PCs | `pcs_sala2 > 10` | 1 | +15 | La sala 2 tiene mas de 10 PCs: alcanza con 10, las demas quedan sin uso. | Igual que la sala 1: las PCs que sobran no se usan. |
| 13 | Las dos partidas comparten sala | `salas_compartidas == True` | 1 | -45 | Las dos partidas usan la misma sala: separarlas en salas distintas o en turnos distintos. | Dos partidas en la misma sala se pisan, por eso resta mucho. Hoy no llega a activarse: generar_partidas nunca le asigna la misma sala a las dos partidas. |
| 14 | Cada partida tiene su propia sala | `salas_compartidas == False` | 1 | +10 | — | Premia que las partidas no compartan sala. |
| 15 | Equipo 1 con menos de 6 jugadores | `jugadores_equipo1 < 6` | 1 | -150 | El equipo 1 tiene menos de 6 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes). | Cada equipo debe tener entre 6 y 10 jugadores (6 en juego a la vez + hasta 4 suplentes). Con menos de 6 no completa el equipo: bloquea el torneo (-150). |
| 16 | Equipo 1 con mas de 10 jugadores | `jugadores_equipo1 > 10` | 1 | -150 | El equipo 1 tiene mas de 10 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes). | Con más de 10 se pasa del máximo (6 en juego + 4 suplentes): también bloquea (-150). |
| 17 | Equipo 2 con menos de 6 jugadores | `jugadores_equipo2 < 6` | 1 | -150 | El equipo 2 tiene menos de 6 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes). | Igual que el equipo 1: menos de 6 no completa el equipo. |
| 18 | Equipo 2 con mas de 10 jugadores | `jugadores_equipo2 > 10` | 1 | -150 | El equipo 2 tiene mas de 10 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes). | Igual que el equipo 1: más de 10 se pasa del máximo. |
| 19 | Equipo 3 con menos de 6 jugadores | `jugadores_equipo3 < 6` | 1 | -150 | El equipo 3 tiene menos de 6 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes). | Igual que el equipo 1: menos de 6 no completa el equipo. |
| 20 | Equipo 3 con mas de 10 jugadores | `jugadores_equipo3 > 10` | 1 | -150 | El equipo 3 tiene mas de 10 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes). | Igual que el equipo 1: más de 10 se pasa del máximo. |
| 21 | Equipo 4 con menos de 6 jugadores | `jugadores_equipo4 < 6` | 1 | -150 | El equipo 4 tiene menos de 6 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes). | Igual que el equipo 1: menos de 6 no completa el equipo. |
| 22 | Equipo 4 con mas de 10 jugadores | `jugadores_equipo4 > 10` | 1 | -150 | El equipo 4 tiene mas de 10 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes). | Igual que el equipo 1: más de 10 se pasa del máximo. |
| 23 | Ambas salas con 6 a 9 PCs | `pcs_sala1 >= 6 Y pcs_sala1 < 10 Y pcs_sala2 >= 6 Y pcs_sala2 < 10` | 2 | -5 | Las dos salas tienen entre 6 y 9 PCs: funcionan, pero conviene llegar a 10 en las dos. | Regla compuesta: si las dos salas están justas el riesgo es mayor que con una sola, por eso resta un poco más y recomienda llegar a 10 en las dos. |
| 24 | Ninguna partida tiene sala | `sala_p1_asignada == False Y sala_p2_asignada == False` | 2 | -20 | Ninguna partida tiene sala: el torneo no se puede realizar hasta registrar salas en los turnos de los equipos. | Regla compuesta: si ninguna partida tiene sala el torneo no se puede realizar. Se suma a los -30 de cada partida sin sala. |
| 25 | Partida 1 con 18 o mas jugadores en una sala con menos de 10 PCs | `sala_p1_asignada == True Y pcs_sala_partida1 < 10 Y jugadores_partida1 >= 18` | 3 | -10 | La partida 1 tiene 18 o mas jugadores y su sala tiene menos de 10 PCs: el plantel no entra completo, sumar PCs. | Regla de 3 variables con datos calculados: 18 o más jugadores en una partida significa equipos de 9 o 10 (con suplentes). Si su sala tiene menos de 10 PCs, el plantel no entra completo. |
| 26 | Partida 2 con 18 o mas jugadores en una sala con menos de 10 PCs | `sala_p2_asignada == True Y pcs_sala_partida2 < 10 Y jugadores_partida2 >= 18` | 3 | -10 | La partida 2 tiene 18 o mas jugadores y su sala tiene menos de 10 PCs: el plantel no entra completo, sumar PCs. | Igual que la partida 1. |
| 27 | 32 o mas jugadores y las dos salas con menos de 10 PCs | `total_jugadores >= 32 Y pcs_sala1 < 10 Y pcs_sala2 < 10` | 3 | -10 | Hay 32 o mas jugadores en total y ninguna de las dos salas llega a 10 PCs: sumar PCs o reducir los planteles. | Regla de 3 variables con un dato calculado (total de jugadores): 32 o más es un promedio de 8 por equipo; con las dos salas por debajo de las 10 PCs ideales, todo el torneo queda corto de PCs. |
| 28 | Score negativo (no se puede jugar) (etapa 2) | `score < 0` | 1 | 0 | El score es negativo: no se puede jugar hasta resolver las recomendaciones anteriores. | Regla de etapa 2: interpreta el score ya calculado. Si es negativo explica que no se puede jugar y que primero hay que resolver las recomendaciones anteriores. No cambia el score. |
| 29 | Score mejorable (entre 0 y 98) (etapa 2) | `score >= 0 Y score < 99` | 1 | 0 | El score esta entre 0 y 98: aplicando las recomendaciones anteriores se puede llegar a 99 o mas. | Regla de etapa 2: si el score no es negativo pero no llega a 99, avisa que aplicando las recomendaciones se puede mejorar. No cambia el score. |

### "Si mañana agregamos diez reglas nuevas, ¿qué hay que modificar?"
Solo `reglas.json` (diez diccionarios más). El motor, el menú y las estadísticas no cambian.
Se toca código únicamente para una **variable nueva** (`calculos.armar_variables`) o un **operador nuevo** (`motor_reglas.comparar`).

## Estadísticas (Sprint 2)
Se calculan a partir de las consultas guardadas del usuario (nada está escrito a mano):
- Cantidad de consultas, score promedio, máximo y mínimo.
- Cantidad de recomendaciones y cuántas veces apareció cada una.
- Gráfico por consola de los resultados y **porcentaje** de consultas de cada resultado.
- **Variables del torneo**: promedio de jugadores por equipo (con el mínimo y el máximo), promedio de PCs por sala y partidas sin sala (cantidad y porcentaje). Solo cuentan las consultas que tienen esos datos: las importadas desde un CSV no los traen.

## Archivos que genera el programa
- `usuarios.json`: usuarios, credenciales y **todas sus consultas** (datos, calculados, reglas aplicadas, recomendaciones, score, resultado).
- `registro_<usuario>.txt`: una línea por consulta (se agrega, no se pisa).
- `historial_<usuario>.csv`: exportación/importación del historial.
- `reglas.json`: reglas y umbrales. Si no existe se crea con los valores por defecto.

Cada usuario solo ve su propio historial, TXT, CSV y estadísticas.

## CSV propio (sin el módulo csv)
Se arma con `open`, `write`, `split` y `join`. Una línea por consulta, columnas separadas por `;`:

    id;partida_1;partida_2;score;resultado;recomendaciones
    2;A vs B (mañana, Sala 1);C vs D (tarde, Sala 2);-50;No se puede jugar;Rec uno | Rec dos

- Las recomendaciones de una consulta van juntas en la última columna, separadas por ` | `.
- Se usa `;` porque las partidas llevan comas. Por eso el nombre de un equipo no puede tener `;`.
- Al importar se valida el encabezado, la cantidad de columnas y que id y score sean números enteros (el score puede ser negativo). Si algo falla no se importa nada.
- Las consultas que ya están no se duplican (se compara id, partidas, score y resultado).

## Paradigma funcional
- **Una función que recibe otra función como parámetro**: `aplicar_a_todos(funcion, lista)` en `estadisticas.py` (la usan `obtener_scores`, pasándole `obtener_score`, y las estadísticas del torneo, pasándole `obtener_jugadores` y `obtener_pcs`). Está escrita con un `for` simple.
- **Funciones puras**: reciben datos y devuelven listas/diccionarios **nuevos** sin modificar los originales (`agregar_consulta`, `reemplazar_consultas`, `combinar_consultas`, `aplicar_reglas`). Para copiar usan `copiar_lista` y `copiar_diccionario` (`historial.py`).
- Funciones chicas y reutilizables, que reciben todo por parámetro y no dependen de variables globales.

## Qué es dato y qué es comportamiento
- **Dato**: reglas, umbrales, turnos válidos, usuarios, consultas, equipos, salas, partidas.
- **Comportamiento**: evaluar condiciones, aplicar reglas, clasificar, generar partidas, calcular estadísticas, leer/escribir archivos.

## Módulos usados
Solo `json` (para los archivos JSON). No se usa el módulo `csv`.

## Cómo probar la persistencia
1. Registrar un usuario, iniciar sesión y armar un torneo.
2. Cerrar el programa y volver a abrirlo: iniciar sesión y entrar a Historial → la consulta sigue ahí; Estadísticas la incluye.
3. Historial → Exportar a CSV, e Importar: no duplica las consultas que ya están.
4. Editar una regla en `reglas.json` y armar otro torneo: cambia el resultado sin tocar el código (cuidado con las comas y las comillas al editar).

## Limitaciones
- La regla "Las dos partidas comparten sala" hoy no llega a activarse: `generar_partidas` nunca le asigna la misma sala a las dos partidas (se heredó del Sprint 3).
- El CSV es un resumen: una consulta importada conserva score, resultado, partidas y recomendaciones, pero no el detalle de reglas aplicadas ni los datos ingresados.
- Las recomendaciones se separan con ` | ` en el CSV, por eso ese texto no debe usarse dentro de una recomendación.
- Las consultas no guardan fecha, solo su número.
- Las claves de usuario se guardan en texto plano en `usuarios.json` (alcance académico).
- **Si un archivo JSON queda mal escrito** (por ejemplo, falta una coma o una comilla al editar `reglas.json` a mano), el programa se detiene con un error de Python: no se usa `try/except`. Se arregla corrigiendo el archivo o borrándolo (`reglas.json` se vuelve a crear solo).
- Los archivos JSON solo se validan en sus claves: si se edita uno a mano y se pone un tipo equivocado (por ejemplo texto donde va un número), el programa puede fallar.
- Los archivos que no existen se crean vacíos al intentar leerlos (se abren en modo `"a"`): por ejemplo, importar un CSV que no existe crea uno vacío y avisa del error.
- Si se cambia `REGLAS_POR_DEFECTO` en el código, hay que borrar `reglas.json` para regenerarlo.
- Las dos reglas de etapa 2 repiten los números 0 y 99 de los umbrales: si se cambian los umbrales, hay que ajustar también esas reglas (y su texto).
- Los textos que piden los datos ("Minimo 6 jugadores, ideal 10", "Minimo 6, ideal 10") están escritos a mano en `inputs.py`.
- Los datos se guardan en archivos locales, sin base de datos.
