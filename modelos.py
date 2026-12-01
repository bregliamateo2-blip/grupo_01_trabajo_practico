# Constructores de las entidades del sistema. Cada entidad es un diccionario.

# Usuario: identificador, nombre, usuario, credenciales y consultas realizadas.
def crear_usuario(id_usuario, nombre, usuario, clave):
    return {
        "id": id_usuario,
        "nombre": nombre,
        "usuario": usuario,
        "credenciales": {"clave": clave},
        "consultas": [],
    }


def crear_equipo(nombre, turno, jugadores):
    return {"nombre": nombre, "turno": turno, "jugadores": jugadores}


def crear_sala(numero, pcs, turno):
    return {"numero": numero, "pcs": pcs, "turno": turno}


# La sala de la partida es el número de sala, o None si no hay sala disponible.
# "jugadores" es la suma de los jugadores de los dos equipos que se enfrentan.
def crear_partida(equipo_a, equipo_b, turno, sala, jugadores):
    return {"equipo_a": equipo_a, "equipo_b": equipo_b, "turno": turno, "sala": sala,
            "jugadores": jugadores}


# Consulta: datos ingresados, datos calculados, recomendaciones, score y resultado general.
# partida_1 y partida_2 son el resumen en texto (es lo que viaja al CSV y al TXT).
def crear_consulta(id_consulta, partida_1, partida_2, datos, calculados,
                   reglas_aplicadas, recomendaciones, score, resultado):
    return {
        "id": id_consulta,
        "partida_1": partida_1,
        "partida_2": partida_2,
        "datos": datos,
        "calculados": calculados,
        "reglas_aplicadas": reglas_aplicadas,
        "recomendaciones": recomendaciones,
        "score": score,
        "resultado": resultado,
    }
