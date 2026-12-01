# Claves que tiene que tener una consulta guardada para poder usarse.
CLAVES_CONSULTA = ("id", "partida_1", "partida_2", "datos", "calculados",
                   "reglas_aplicadas", "recomendaciones", "score", "resultado")


# Devuelve una partida como texto: "A vs B (mañana, Sala 1)".
def texto_partida(partida):
    if partida["sala"] is None:
        sala = "sin sala"
    else:
        sala = "Sala " + str(partida["sala"])
    return partida["equipo_a"] + " vs " + partida["equipo_b"] + " (" + partida["turno"] + ", " + sala + ")"


# Devuelve una línea de texto que describe una consulta (para el TXT y para listar).
def describir_consulta(consulta):
    return (
        "Consulta #" + str(consulta["id"]) + " | "
        + consulta["partida_1"] + " | " + consulta["partida_2"]
        + " | Score: " + str(consulta["score"])
        + " | " + consulta["resultado"]
        + " | Recomendaciones: " + str(len(consulta["recomendaciones"]))
    )


# Verifica que una consulta leída de un archivo tenga todas las claves necesarias.
def es_consulta_valida(consulta):
    for clave in CLAVES_CONSULTA:
        if clave not in consulta:
            return False
    return True


# Devuelve una lista NUEVA con los mismos elementos (así no se modifica la original).
def copiar_lista(lista):
    nueva = []
    for elemento in lista:
        nueva.append(elemento)
    return nueva


# Devuelve un diccionario NUEVO con las mismas claves y valores.
def copiar_diccionario(diccionario):
    nuevo = {}
    for clave in diccionario:
        nuevo[clave] = diccionario[clave]
    return nuevo


# Devuelve True si dos consultas son la misma (mismo id, partidas, score y resultado).
def es_misma_consulta(consulta_a, consulta_b):
    return (consulta_a["id"] == consulta_b["id"]
            and consulta_a["partida_1"] == consulta_b["partida_1"]
            and consulta_a["partida_2"] == consulta_b["partida_2"]
            and consulta_a["score"] == consulta_b["score"]
            and consulta_a["resultado"] == consulta_b["resultado"])


# Devuelve True si la consulta ya está en la lista.
def esta_en_la_lista(consulta, lista):
    for otra in lista:
        if es_misma_consulta(consulta, otra):
            return True
    return False


# Suma a las consultas existentes las importadas que todavía no estén.
# Devuelve (lista_nueva, cantidad_agregada). No modifica las listas recibidas.
def combinar_consultas(existentes, importadas):
    combinadas = copiar_lista(existentes)
    agregadas = 0
    for consulta in importadas:
        if not esta_en_la_lista(consulta, combinadas):
            nueva = copiar_diccionario(consulta)
            nueva["id"] = len(combinadas) + 1
            combinadas.append(nueva)
            agregadas = agregadas + 1
    return combinadas, agregadas
