import json
from modelos import crear_consulta
from validaciones import es_numero_entero


# Archivo donde se guardan usuarios (con sus consultas) entre ejecuciones.
ARCHIVO_USUARIOS = "usuarios.json"

# Nuestro CSV: una fila por consulta, columnas separadas por ";" (no usamos el módulo csv).
# Las recomendaciones de una consulta van juntas en una sola columna, separadas por " | ".
SEPARADOR_COLUMNAS = ";"
SEPARADOR_RECOMENDACIONES = " | "
CAMPOS = ["id", "partida_1", "partida_2", "score", "resultado", "recomendaciones"]


# Cada usuario tiene su propio TXT y su propio CSV.
def ruta_txt(nombre_usuario):
    return "registro_" + nombre_usuario + ".txt"


def ruta_csv(nombre_usuario):
    return "historial_" + nombre_usuario + ".csv"


# ---------- Leer archivos que pueden no existir todavía ----------

# Crea el archivo vacío si todavía no existe.
# (Abrir un archivo en modo "a" lo crea si no está, y no borra nada si ya existe.)
def crear_si_no_existe(ruta):
    archivo = open(ruta, "a", encoding="utf-8")
    archivo.close()


# Devuelve todo el texto de un archivo. Si no existía, lo crea vacío y devuelve "".
def leer_texto(ruta):
    crear_si_no_existe(ruta)
    with open(ruta, "r", encoding="utf-8") as archivo:
        return archivo.read()


# Saca el salto de línea del final de una línea leída de un archivo.
def sacar_salto_de_linea(linea):
    return linea.replace("\r", "").replace("\n", "")


# ---------- JSON ----------

# Lee un archivo JSON. Si no existe todavía (o está vacío), devuelve una lista vacía.
# OJO: si el archivo tiene el JSON mal escrito (por ejemplo, le falta una coma), el programa se detiene.
def leer_json(ruta):
    texto = leer_texto(ruta)
    if texto.strip() == "":
        return []
    return json.loads(texto)


# Guarda una lista en un archivo JSON (reemplaza el contenido anterior).
def guardar_json(ruta, datos):
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)


# ---------- TXT ----------

# Agrega una línea al final de un archivo de texto (sin borrar lo anterior).
def agregar_linea_txt(ruta, linea):
    with open(ruta, "a", encoding="utf-8") as archivo:
        archivo.write(linea + "\n")


# Lee todas las líneas de un archivo de texto. Si no existe, devuelve lista vacía.
def leer_lineas_txt(ruta):
    crear_si_no_existe(ruta)
    lineas = []
    with open(ruta, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            lineas.append(sacar_salto_de_linea(linea))
    return lineas


# ---------- Conversión consulta <-> línea de CSV ----------

# Saca del texto los caracteres que romperían el CSV (el separador y los saltos de línea).
def limpiar_campo(texto):
    return str(texto).replace(SEPARADOR_COLUMNAS, ",").replace("\n", " ")


# Convierte una consulta en una línea de CSV (todo texto, columnas separadas por ";").
def consulta_a_linea(consulta):
    campos = [
        str(consulta["id"]),
        consulta["partida_1"],
        consulta["partida_2"],
        str(consulta["score"]),
        consulta["resultado"],
        SEPARADOR_RECOMENDACIONES.join(consulta["recomendaciones"]),
    ]
    limpios = []
    for campo in campos:
        limpios.append(limpiar_campo(campo))
    return SEPARADOR_COLUMNAS.join(limpios)


# Convierte una línea de CSV en una consulta. El id y el score vuelven a ser números.
# Devuelve None si la línea no tiene las 6 columnas o si el id o el score no son números.
# El CSV es un resumen: los datos detallados quedan vacíos.
def linea_a_consulta(linea):
    columnas = linea.split(SEPARADOR_COLUMNAS)
    if len(columnas) != len(CAMPOS):
        return None
    if not es_numero_entero(columnas[0]) or not es_numero_entero(columnas[3]):
        return None
    if columnas[5] == "":
        recomendaciones = []
    else:
        recomendaciones = columnas[5].split(SEPARADOR_RECOMENDACIONES)
    return crear_consulta(int(columnas[0]), columnas[1], columnas[2],
                          {"equipos": [], "salas": []}, {}, [], recomendaciones,
                          int(columnas[3]), columnas[4])


# ---------- CSV ----------

# Guarda las consultas en un archivo CSV: primero los nombres de las columnas y después una línea por consulta.
def guardar_csv(ruta, consultas):
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(SEPARADOR_COLUMNAS.join(CAMPOS) + "\n")
        for consulta in consultas:
            archivo.write(consulta_a_linea(consulta) + "\n")


# Lee un CSV y devuelve la lista de consultas.
# Devuelve None si el archivo no existe (queda vacío) o no tiene el formato esperado (así no se importa nada a medias).
def leer_csv(ruta):
    crear_si_no_existe(ruta)
    with open(ruta, "r", encoding="utf-8") as archivo:
        lineas = archivo.readlines()
    if len(lineas) == 0 or sacar_salto_de_linea(lineas[0]) != SEPARADOR_COLUMNAS.join(CAMPOS):
        return None
    consultas = []
    for linea in lineas[1:]:
        linea = sacar_salto_de_linea(linea)
        if linea != "":
            consulta = linea_a_consulta(linea)
            if consulta is None:
                return None
            consultas.append(consulta)
    return consultas
