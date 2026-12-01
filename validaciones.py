# Turnos permitidos (set: sin repetidos y búsqueda directa).
TURNOS_VALIDOS = {"mañana", "tarde"}


# Verifica que el turno sea 'mañana' o 'tarde'.
def es_turno_valido(turno):
    return turno in TURNOS_VALIDOS


# Verifica que el nombre no esté vacío.
def es_nombre_valido(nombre):
    return nombre.strip() != ""


# Verifica que el nombre de un equipo no esté vacío y no tenga ";" (separador de nuestro CSV).
def es_nombre_equipo_valido(nombre):
    return es_nombre_valido(nombre) and ";" not in nombre


# Verifica que la cantidad de PCs sea mayor a 0.
def es_cantidad_pcs_valida(pcs):
    return pcs > 0


# Verifica que la cantidad de jugadores sea mayor a 0.
# (El mínimo y el máximo por equipo NO se validan acá: son reglas en reglas.json
#  y generan recomendaciones.)
def es_cantidad_jugadores_valida(jugadores):
    return jugadores > 0


# Verifica que el texto sea un número entero, que puede ser negativo: "50", "-1".
def es_numero_entero(texto):
    if len(texto) > 0 and texto[0] == "-":
        return texto[1:].isdigit()
    return texto.isdigit()


# Caracteres permitidos en un nombre de usuario (en minúscula, sin tildes).
CARACTERES_USUARIO = "abcdefghijklmnopqrstuvwxyz0123456789_"


# Verifica que el usuario tenga solo letras (sin tildes), números o guión bajo.
# (Se usa para armar nombres de archivo, por eso no admite otros símbolos.)
def es_usuario_valido(usuario):
    if usuario == "":
        return False
    for caracter in usuario:
        if caracter not in CARACTERES_USUARIO:
            return False
    return True
