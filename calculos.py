from modelos import crear_partida


# FUNCION RECURSIVA. Busca, desde la posición indicada, la primera sala del turno que no sea la excluida.
# Devuelve el número de la sala, o None si ya no quedan salas por revisar (caso base).
# Se llama con posicion = 0 y cada llamada revisa la sala siguiente.
def buscar_sala(salas, turno, excluir, posicion):
    if posicion >= len(salas):
        return None
    sala = salas[posicion]
    if sala["turno"] == turno and sala["numero"] != excluir:
        return sala["numero"]
    return buscar_sala(salas, turno, excluir, posicion + 1)


# FUNCION RECURSIVA. Suma los jugadores de los equipos desde la posición indicada.
# Caso base: si no quedan equipos, suma 0. Se llama con posicion = 0.
def sumar_jugadores(equipos, posicion):
    if posicion >= len(equipos):
        return 0
    return equipos[posicion]["jugadores"] + sumar_jugadores(equipos, posicion + 1)


# Devuelve las PCs de la sala con ese número (0 si la partida no tiene sala).
def pcs_de_la_sala(salas, numero):
    for sala in salas:
        if sala["numero"] == numero:
            return sala["pcs"]
    return 0


# Arma 2 partidas a partir de 4 equipos y les asigna sala.
# Devuelve [] si el equipo 1 no tiene rival en su mismo turno.
def generar_partidas(equipos, salas):
    equipo_base = equipos[0]
    # Rival: el primer equipo (desde el 2do) con el mismo turno que el equipo 1.
    rival = None
    for equipo in equipos[1:]:
        if rival is None and equipo["turno"] == equipo_base["turno"]:
            rival = equipo
    if rival is None:
        return []
    # Los equipos que quedan sin partida (se comparan por objeto, no por nombre).
    restantes = []
    for equipo in equipos[1:]:
        if equipo is not rival:
            restantes.append(equipo)

    turno1 = equipo_base["turno"]
    turno2 = restantes[0]["turno"]

    sala1 = buscar_sala(salas, turno1, None, 0)
    sala2 = buscar_sala(salas, turno2, sala1, 0)

    jugadores1 = equipo_base["jugadores"] + rival["jugadores"]
    jugadores2 = restantes[0]["jugadores"] + restantes[1]["jugadores"]
    partida1 = crear_partida(equipo_base["nombre"], rival["nombre"], turno1, sala1, jugadores1)
    partida2 = crear_partida(restantes[0]["nombre"], restantes[1]["nombre"], turno2, sala2, jugadores2)
    return [partida1, partida2]


# Convierte equipos, partidas y salas en el diccionario de variables que leen las reglas.
# Mezcla datos ingresados (PCs, jugadores) con datos CALCULADOS (sumas y búsquedas).
# Los límites (mínimo 6 PCs, entre 6 y 10 jugadores, etc.) NO están acá: están en reglas.json.
def armar_variables(partidas, salas, equipos):
    sala1 = partidas[0]["sala"]
    sala2 = partidas[1]["sala"]
    variables = {
        "sala_p1_asignada": sala1 is not None,
        "sala_p2_asignada": sala2 is not None,
        "pcs_sala1": salas[0]["pcs"],
        "pcs_sala2": salas[1]["pcs"],
        "salas_compartidas": sala1 is not None and sala1 == sala2,
        "pcs_sala_partida1": pcs_de_la_sala(salas, sala1),
        "pcs_sala_partida2": pcs_de_la_sala(salas, sala2),
        "jugadores_partida1": partidas[0]["jugadores"],
        "jugadores_partida2": partidas[1]["jugadores"],
        "total_jugadores": sumar_jugadores(equipos, 0),
    }
    for posicion in range(len(equipos)):
        variables["jugadores_equipo" + str(posicion + 1)] = equipos[posicion]["jugadores"]
    return variables
