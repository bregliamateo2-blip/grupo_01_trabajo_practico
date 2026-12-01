# Devuelve el score de una consulta.
def obtener_score(consulta):
    return consulta["score"]


# Aplica una función a cada elemento de una lista y devuelve una lista NUEVA.
# La función se recibe como parámetro (idea de la programación funcional).
def aplicar_a_todos(funcion, lista):
    resultado = []
    for elemento in lista:
        resultado.append(funcion(elemento))
    return resultado


# Devuelve solo los scores de las consultas.
def obtener_scores(consultas):
    return aplicar_a_todos(obtener_score, consultas)


# Calcula el promedio de una lista de scores. Si está vacía, devuelve 0.
def calcular_promedio(scores):
    if len(scores) == 0:
        return 0
    total = 0
    for score in scores:
        total = total + score
    return total / len(scores)


# Devuelve el score más alto de una lista (la lista no puede estar vacía).
def calcular_maximo(scores):
    maximo = scores[0]
    for score in scores:
        if score > maximo:
            maximo = score
    return maximo


# Devuelve el score más bajo de una lista (la lista no puede estar vacía).
def calcular_minimo(scores):
    minimo = scores[0]
    for score in scores:
        if score < minimo:
            minimo = score
    return minimo


# Devuelve una lista con TODAS las recomendaciones de todas las consultas (juntas).
def todas_las_recomendaciones(consultas):
    todas = []
    for consulta in consultas:
        for recomendacion in consulta["recomendaciones"]:
            todas.append(recomendacion)
    return todas


# Devuelve un diccionario {recomendacion: veces que apareció}.
def contar_recomendaciones(consultas):
    conteo = {}
    for recomendacion in todas_las_recomendaciones(consultas):
        if recomendacion in conteo:
            conteo[recomendacion] = conteo[recomendacion] + 1
        else:
            conteo[recomendacion] = 1
    return conteo


# Devuelve un diccionario {resultado: cantidad} incluyendo las categorías con 0.
def contar_resultados(consultas, categorias):
    conteo = {}
    for categoria in categorias:
        conteo[categoria] = 0
    for consulta in consultas:
        if consulta["resultado"] in conteo:
            conteo[consulta["resultado"]] = conteo[consulta["resultado"]] + 1
    return conteo


# Agrega espacios al final del texto hasta que tenga el ancho indicado (para alinear columnas).
def rellenar(texto, ancho):
    while len(texto) < ancho:
        texto = texto + " "
    return texto


# Calcula qué porcentaje es "cantidad" de "total" (número entero, sin decimales). Si el total es 0, devuelve 0.
def calcular_porcentaje(cantidad, total):
    if total == 0:
        return 0
    return int(cantidad * 100 / total)


# Deja un número con 2 decimales (corta, no redondea): 25.8333 -> 25.83.
def con_dos_decimales(numero):
    return int(numero * 100) / 100


# ---------- Estadísticas de las variables del torneo (equipos, salas y partidas) ----------
# Solo cuentan las consultas que tienen esos datos: las importadas desde un CSV no los traen.

# Devuelve la cantidad de jugadores de un equipo / las PCs de una sala (se pasan a aplicar_a_todos).
def obtener_jugadores(equipo):
    return equipo["jugadores"]


def obtener_pcs(sala):
    return sala["pcs"]


# Junta en una lista los equipos de todas las consultas que los tienen.
def juntar_equipos(consultas):
    equipos = []
    for consulta in consultas:
        if "equipos" in consulta["datos"]:
            for equipo in consulta["datos"]["equipos"]:
                if "jugadores" in equipo:
                    equipos.append(equipo)
    return equipos


# Junta en una lista las salas de todas las consultas que las tienen.
def juntar_salas(consultas):
    salas = []
    for consulta in consultas:
        if "salas" in consulta["datos"]:
            for sala in consulta["datos"]["salas"]:
                salas.append(sala)
    return salas


# Cuenta cuántas partidas quedaron sin sala en total. Devuelve (partidas sin sala, partidas totales).
def contar_partidas_sin_sala(consultas):
    sin_sala = 0
    total = 0
    for consulta in consultas:
        if "sala_p1_asignada" in consulta["calculados"]:
            total = total + 2
            if not consulta["calculados"]["sala_p1_asignada"]:
                sin_sala = sin_sala + 1
            if not consulta["calculados"]["sala_p2_asignada"]:
                sin_sala = sin_sala + 1
    return sin_sala, total


# Muestra el gráfico: categoría | rango de score | un asterisco por consulta.
# "rangos" es un diccionario {categoria: texto del rango} (ver motor_reglas.obtener_rangos).
def mostrar_grafico(conteo, rangos):
    for categoria in conteo:
        print(rellenar(categoria, 20), "|", rellenar(rangos[categoria], 12), "|", "*" * conteo[categoria])
