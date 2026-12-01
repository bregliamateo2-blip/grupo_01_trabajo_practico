import json
from motor_reglas import OPERADORES_VALIDOS
from persistencia import leer_texto

# ============================================================
# REGLAS DEL TORNEO (DATOS, NO CODIGO)
# Las reglas viven en el archivo reglas.json. Si el archivo no existe, se crea
# con los valores por defecto de este módulo (la primera vez que se ejecuta).
# Para agregar o cambiar una regla se edita reglas.json: el programa no se toca.
# (Si cambian REGLAS_POR_DEFECTO, hay que borrar reglas.json para regenerarlo.)
#
# Reglas del torneo:
#   - Cada equipo tiene entre 6 y 10 jugadores (6 juegan en simultaneo + hasta 4 suplentes).
#   - Cada sala necesita como minimo 6 PCs, si no, no funciona (lo ideal son 10).
#   - Un score negativo significa "No se puede jugar".
#   Los problemas que impiden jugar restan 150: asi el score queda negativo aunque
#   todo lo demas este perfecto (lo maximo que se puede sumar es 100).
#
# Variables disponibles (las arma calculos.armar_variables):
#   sala_p1_asignada  -> True/False  (la partida 1 consiguio sala)
#   sala_p2_asignada  -> True/False  (la partida 2 consiguio sala)
#   pcs_sala1         -> cantidad de PCs de la sala 1
#   pcs_sala2         -> cantidad de PCs de la sala 2
#   salas_compartidas -> True/False  (las dos partidas usan la misma sala)
#   jugadores_equipo1 ... jugadores_equipo4 -> jugadores de cada equipo (en el orden en que se cargaron)
#   -- Variables CALCULADAS (salen de sumas y búsquedas, ver calculos.armar_variables) --
#   total_jugadores     -> suma de los jugadores de los 4 equipos
#   jugadores_partida1  -> jugadores de los dos equipos de la partida 1 (suma)
#   jugadores_partida2  -> jugadores de los dos equipos de la partida 2 (suma)
#   pcs_sala_partida1   -> PCs de la sala asignada a la partida 1 (0 si no tiene sala)
#   pcs_sala_partida2   -> PCs de la sala asignada a la partida 2 (0 si no tiene sala)
#   score             -> solo en reglas de "etapa": 2 (score que dio la etapa 1)
#
# Operadores: ==  !=  <  <=  >  >=
# Una regla se aplica si se cumplen TODAS sus condiciones (reglas compuestas).
# "etapa" es opcional: 1 (por defecto) calcula el score, 2 interpreta el score ya calculado.
# Si "recomendacion" esta vacia, la regla suma/resta puntos pero no recomienda nada.
# ============================================================

ARCHIVO_REGLAS = "reglas.json"

REGLAS_POR_DEFECTO = [
    # ---------- Sala de cada partida ----------
    {
        "nombre": "Partida 1 con sala asignada",
        "condiciones": [{"variable": "sala_p1_asignada", "operador": "==", "valor": True}],
        "impacto": 20,
        "recomendacion": "",
    },
    {
        "nombre": "Partida 1 sin sala",
        "condiciones": [{"variable": "sala_p1_asignada", "operador": "==", "valor": False}],
        "impacto": -30,
        "recomendacion": "La partida 1 no tiene sala: registrar una sala en su turno o mover un equipo de turno.",
    },
    {
        "nombre": "Partida 2 con sala asignada",
        "condiciones": [{"variable": "sala_p2_asignada", "operador": "==", "valor": True}],
        "impacto": 20,
        "recomendacion": "",
    },
    {
        "nombre": "Partida 2 sin sala",
        "condiciones": [{"variable": "sala_p2_asignada", "operador": "==", "valor": False}],
        "impacto": -30,
        "recomendacion": "La partida 2 no tiene sala: registrar una sala en su turno o mover un equipo de turno.",
    },
    # ---------- PCs de cada sala (minimo 6, ideal 10) ----------
    {
        "nombre": "Sala 1 con menos de 6 PCs (no funciona)",
        "condiciones": [{"variable": "pcs_sala1", "operador": "<", "valor": 6}],
        "impacto": -150,
        "recomendacion": "La sala 1 tiene menos de 6 PCs: no funciona, hacen falta como minimo 6.",
    },
    {
        "nombre": "Sala 1 con 6 a 9 PCs",
        "condiciones": [
            {"variable": "pcs_sala1", "operador": ">=", "valor": 6},
            {"variable": "pcs_sala1", "operador": "<", "valor": 10},
        ],
        "impacto": -10,
        "recomendacion": "La sala 1 tiene entre 6 y 9 PCs: funciona pero queda justa, sumar PCs hasta llegar a 10.",
    },
    {
        "nombre": "Sala 1 con exactamente 10 PCs",
        "condiciones": [{"variable": "pcs_sala1", "operador": "==", "valor": 10}],
        "impacto": 25,
        "recomendacion": "",
    },
    {
        "nombre": "Sala 1 con mas de 10 PCs",
        "condiciones": [{"variable": "pcs_sala1", "operador": ">", "valor": 10}],
        "impacto": 15,
        "recomendacion": "La sala 1 tiene mas de 10 PCs: alcanza con 10, las demas quedan sin uso.",
    },
    {
        "nombre": "Sala 2 con menos de 6 PCs (no funciona)",
        "condiciones": [{"variable": "pcs_sala2", "operador": "<", "valor": 6}],
        "impacto": -150,
        "recomendacion": "La sala 2 tiene menos de 6 PCs: no funciona, hacen falta como minimo 6.",
    },
    {
        "nombre": "Sala 2 con 6 a 9 PCs",
        "condiciones": [
            {"variable": "pcs_sala2", "operador": ">=", "valor": 6},
            {"variable": "pcs_sala2", "operador": "<", "valor": 10},
        ],
        "impacto": -10,
        "recomendacion": "La sala 2 tiene entre 6 y 9 PCs: funciona pero queda justa, sumar PCs hasta llegar a 10.",
    },
    {
        "nombre": "Sala 2 con exactamente 10 PCs",
        "condiciones": [{"variable": "pcs_sala2", "operador": "==", "valor": 10}],
        "impacto": 25,
        "recomendacion": "",
    },
    {
        "nombre": "Sala 2 con mas de 10 PCs",
        "condiciones": [{"variable": "pcs_sala2", "operador": ">", "valor": 10}],
        "impacto": 15,
        "recomendacion": "La sala 2 tiene mas de 10 PCs: alcanza con 10, las demas quedan sin uso.",
    },
    # ---------- Salas compartidas ----------
    {
        "nombre": "Las dos partidas comparten sala",
        "condiciones": [{"variable": "salas_compartidas", "operador": "==", "valor": True}],
        "impacto": -45,
        "recomendacion": "Las dos partidas usan la misma sala: separarlas en salas distintas o en turnos distintos.",
    },
    {
        "nombre": "Cada partida tiene su propia sala",
        "condiciones": [{"variable": "salas_compartidas", "operador": "==", "valor": False}],
        "impacto": 10,
        "recomendacion": "",
    },
    # ---------- Jugadores de cada equipo (entre 6 y 10: 6 en juego + hasta 4 suplentes) ----------
    {
        "nombre": "Equipo 1 con menos de 6 jugadores",
        "condiciones": [{"variable": "jugadores_equipo1", "operador": "<", "valor": 6}],
        "impacto": -150,
        "recomendacion": "El equipo 1 tiene menos de 6 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes).",
    },
    {
        "nombre": "Equipo 1 con mas de 10 jugadores",
        "condiciones": [{"variable": "jugadores_equipo1", "operador": ">", "valor": 10}],
        "impacto": -150,
        "recomendacion": "El equipo 1 tiene mas de 10 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes).",
    },
    {
        "nombre": "Equipo 2 con menos de 6 jugadores",
        "condiciones": [{"variable": "jugadores_equipo2", "operador": "<", "valor": 6}],
        "impacto": -150,
        "recomendacion": "El equipo 2 tiene menos de 6 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes).",
    },
    {
        "nombre": "Equipo 2 con mas de 10 jugadores",
        "condiciones": [{"variable": "jugadores_equipo2", "operador": ">", "valor": 10}],
        "impacto": -150,
        "recomendacion": "El equipo 2 tiene mas de 10 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes).",
    },
    {
        "nombre": "Equipo 3 con menos de 6 jugadores",
        "condiciones": [{"variable": "jugadores_equipo3", "operador": "<", "valor": 6}],
        "impacto": -150,
        "recomendacion": "El equipo 3 tiene menos de 6 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes).",
    },
    {
        "nombre": "Equipo 3 con mas de 10 jugadores",
        "condiciones": [{"variable": "jugadores_equipo3", "operador": ">", "valor": 10}],
        "impacto": -150,
        "recomendacion": "El equipo 3 tiene mas de 10 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes).",
    },
    {
        "nombre": "Equipo 4 con menos de 6 jugadores",
        "condiciones": [{"variable": "jugadores_equipo4", "operador": "<", "valor": 6}],
        "impacto": -150,
        "recomendacion": "El equipo 4 tiene menos de 6 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes).",
    },
    {
        "nombre": "Equipo 4 con mas de 10 jugadores",
        "condiciones": [{"variable": "jugadores_equipo4", "operador": ">", "valor": 10}],
        "impacto": -150,
        "recomendacion": "El equipo 4 tiene mas de 10 jugadores: cada equipo debe tener entre 6 y 10 (6 jugando en simultaneo y hasta 4 suplentes).",
    },
    # ---------- Reglas compuestas (varias condiciones a la vez) ----------
    {
        "nombre": "Ambas salas con 6 a 9 PCs",
        "condiciones": [
            {"variable": "pcs_sala1", "operador": ">=", "valor": 6},
            {"variable": "pcs_sala1", "operador": "<", "valor": 10},
            {"variable": "pcs_sala2", "operador": ">=", "valor": 6},
            {"variable": "pcs_sala2", "operador": "<", "valor": 10},
        ],
        "impacto": -5,
        "recomendacion": "Las dos salas tienen entre 6 y 9 PCs: funcionan, pero conviene llegar a 10 en las dos.",
    },
    {
        "nombre": "Ninguna partida tiene sala",
        "condiciones": [
            {"variable": "sala_p1_asignada", "operador": "==", "valor": False},
            {"variable": "sala_p2_asignada", "operador": "==", "valor": False},
        ],
        "impacto": -20,
        "recomendacion": "Ninguna partida tiene sala: el torneo no se puede realizar hasta registrar salas en los turnos de los equipos.",
    },
    # ---------- Reglas compuestas con 3 variables (usan variables calculadas) ----------
    {
        "nombre": "Partida 1 con 18 o mas jugadores en una sala con menos de 10 PCs",
        "condiciones": [
            {"variable": "sala_p1_asignada", "operador": "==", "valor": True},
            {"variable": "pcs_sala_partida1", "operador": "<", "valor": 10},
            {"variable": "jugadores_partida1", "operador": ">=", "valor": 18},
        ],
        "impacto": -10,
        "recomendacion": "La partida 1 tiene 18 o mas jugadores y su sala tiene menos de 10 PCs: el plantel no entra completo, sumar PCs.",
    },
    {
        "nombre": "Partida 2 con 18 o mas jugadores en una sala con menos de 10 PCs",
        "condiciones": [
            {"variable": "sala_p2_asignada", "operador": "==", "valor": True},
            {"variable": "pcs_sala_partida2", "operador": "<", "valor": 10},
            {"variable": "jugadores_partida2", "operador": ">=", "valor": 18},
        ],
        "impacto": -10,
        "recomendacion": "La partida 2 tiene 18 o mas jugadores y su sala tiene menos de 10 PCs: el plantel no entra completo, sumar PCs.",
    },
    {
        "nombre": "32 o mas jugadores y las dos salas con menos de 10 PCs",
        "condiciones": [
            {"variable": "total_jugadores", "operador": ">=", "valor": 32},
            {"variable": "pcs_sala1", "operador": "<", "valor": 10},
            {"variable": "pcs_sala2", "operador": "<", "valor": 10},
        ],
        "impacto": -10,
        "recomendacion": "Hay 32 o mas jugadores en total y ninguna de las dos salas llega a 10 PCs: sumar PCs o reducir los planteles.",
    },
    # ---------- Etapa 2: reglas que interpretan el score ya calculado ----------
    {
        "nombre": "Score negativo (no se puede jugar)",
        "etapa": 2,
        "condiciones": [{"variable": "score", "operador": "<", "valor": 0}],
        "impacto": 0,
        "recomendacion": "El score es negativo: no se puede jugar hasta resolver las recomendaciones anteriores.",
    },
    {
        "nombre": "Score mejorable (entre 0 y 98)",
        "etapa": 2,
        "condiciones": [
            {"variable": "score", "operador": ">=", "valor": 0},
            {"variable": "score", "operador": "<", "valor": 99},
        ],
        "impacto": 0,
        "recomendacion": "El score esta entre 0 y 98: aplicando las recomendaciones anteriores se puede llegar a 99 o mas.",
    },
]

# Umbrales del resultado general: (score minimo, texto), de mayor a menor.
# Se devuelve el primero cuyo minimo se alcanza.
UMBRALES_POR_DEFECTO = [
    (99, "Se puede jugar bien"),
    (0, "Revisar"),
]

# Texto cuando el score no alcanza ningun umbral (es decir, es negativo).
POR_DEBAJO_POR_DEFECTO = "No se puede jugar"

# Version del formato de reglas.json. Si el archivo es de otra version, se ignora.
VERSION_REGLAS = 4


# ---------- Validación (detecta reglas incompletas o mal escritas en el archivo) ----------

CLAVES_CONDICION = ("variable", "operador", "valor")
CLAVES_REGLA = ("nombre", "condiciones", "impacto", "recomendacion")


# Una condición necesita variable, operador (uno de los válidos) y valor.
def es_condicion_valida(condicion):
    for clave in CLAVES_CONDICION:
        if clave not in condicion:
            return False
    if condicion["operador"] not in OPERADORES_VALIDOS:
        return False
    return True


# Una regla necesita nombre, al menos una condición válida, impacto y recomendación.
def es_regla_valida(regla):
    for clave in CLAVES_REGLA:
        if clave not in regla:
            return False
    if len(regla["condiciones"]) == 0:
        return False
    for condicion in regla["condiciones"]:
        if not es_condicion_valida(condicion):
            return False
    if "etapa" in regla and regla["etapa"] != 1 and regla["etapa"] != 2:
        return False
    return True


# Un umbral es una lista [score minimo, texto].
def es_umbral_valido(umbral):
    return len(umbral) == 2


# Los umbrales tienen que estar ordenados de mayor a menor.
def umbrales_estan_ordenados(umbrales):
    for posicion in range(len(umbrales) - 1):
        if umbrales[posicion][0] <= umbrales[posicion + 1][0]:
            return False
    return True


# Devuelve la configuración limpia {"reglas": [...], "umbrales": [...], "por_debajo": "..."}
# o None si el archivo no sirve. Descarta las reglas inválidas.
def limpiar_config(datos):
    if "reglas" not in datos or "umbrales" not in datos:
        return None

    reglas = []
    for regla in datos["reglas"]:
        if es_regla_valida(regla):
            reglas.append(regla)
    umbrales = []
    for umbral in datos["umbrales"]:
        if es_umbral_valido(umbral):
            umbrales.append(umbral)
    if len(reglas) == 0 or len(umbrales) == 0 or not umbrales_estan_ordenados(umbrales):
        return None

    por_debajo = POR_DEBAJO_POR_DEFECTO
    if "por_debajo" in datos and datos["por_debajo"] != "":
        por_debajo = datos["por_debajo"]
    return {"reglas": reglas, "umbrales": umbrales, "por_debajo": por_debajo}


# ---------- Lectura y escritura ----------

def config_por_defecto():
    return {"version": VERSION_REGLAS, "reglas": REGLAS_POR_DEFECTO,
            "umbrales": UMBRALES_POR_DEFECTO, "por_debajo": POR_DEBAJO_POR_DEFECTO}


# Guarda las reglas y umbrales en el archivo JSON.
def guardar_reglas(ruta, config):
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(config, archivo, ensure_ascii=False, indent=2)


# Lee las reglas desde el archivo JSON. Si no existe, lo crea con los valores por defecto.
# Si el archivo está incompleto o es de otra versión, usa los valores por defecto SIN borrar el archivo.
# Si solo algunas reglas son inválidas, las descarta y avisa.
# OJO: si el JSON está mal escrito (por ejemplo, le falta una coma), el programa se detiene:
# hay que corregir el archivo o borrarlo para que se regenere.
def cargar_reglas(ruta=ARCHIVO_REGLAS):
    texto = leer_texto(ruta)
    if texto.strip() == "":
        guardar_reglas(ruta, config_por_defecto())
        return config_por_defecto()
    datos = json.loads(texto)

    if "version" not in datos or datos["version"] != VERSION_REGLAS:
        print("Aviso:", ruta, "es de una version anterior. Se usan las reglas por defecto",
              "(borra", ruta, "para regenerarlo).")
        return config_por_defecto()

    config = limpiar_config(datos)
    if config is None:
        print("Aviso:", ruta, "esta incompleto. Se usan las reglas por defecto.")
        return config_por_defecto()
    descartadas = len(datos["reglas"]) - len(config["reglas"])
    if descartadas > 0:
        print("Aviso: se descartaron", descartadas, "regla(s) invalidas de", ruta + ".")
    return config
