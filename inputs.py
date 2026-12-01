from modelos import crear_equipo, crear_sala
from validaciones import (es_turno_valido, es_nombre_valido, es_nombre_equipo_valido, es_cantidad_pcs_valida,
                          es_cantidad_jugadores_valida, es_usuario_valido)


# Pide un texto cualquiera y repite hasta que no esté vacío.
def pedir_texto(mensaje):
    texto = input(mensaje).strip()
    while not es_nombre_valido(texto):
        print("Error: no puede estar vacio.")
        texto = input(mensaje).strip()
    return texto


# Pide un nombre de usuario (solo letras, números y guión bajo). Se guarda en minúsculas.
def pedir_usuario_nuevo(mensaje):
    usuario = input(mensaje).strip().lower()
    while not es_usuario_valido(usuario):
        print("Error: use solo letras, numeros o guion bajo (sin espacios ni tildes).")
        usuario = input(mensaje).strip().lower()
    return usuario


# Pide el nombre de un equipo y repite hasta que no esté vacío.
def pedir_nombre_equipo(numero):
    nombre = input("Ingrese el nombre del equipo " + str(numero) + ": ").strip()
    while not es_nombre_equipo_valido(nombre):
        print("Error: El nombre no puede estar vacio ni tener ';'.")
        nombre = input("Ingrese el nombre del equipo " + str(numero) + ": ").strip()
    return nombre


# Pide el turno (mañana/tarde) y repite hasta que sea válido.
def pedir_turno(etiqueta):
    turno = input("Turno de " + etiqueta + " (mañana/tarde): ").strip().lower()
    while not es_turno_valido(turno):
        print("Error: Solo se acepta escribir 'mañana' o 'tarde'.")
        turno = input("Turno de " + etiqueta + " (mañana/tarde): ").strip().lower()
    return turno


# Pide la cantidad de PCs de una sala. Repite si no es un número mayor a 0.
def pedir_cantidad_pcs(numero):
    while True:
        texto = input("Cantidad de PCs Sala " + str(numero) + " (Minimo 6, ideal 10): ").strip()
        if texto.isdigit() and es_cantidad_pcs_valida(int(texto)):
            return int(texto)
        print("Error: Ingrese un numero mayor a 0.")


# Pide la cantidad de jugadores de un equipo. Repite si no es un número mayor a 0.
def pedir_cantidad_jugadores(numero):
    while True:
        texto = input("Cantidad de jugadores del equipo " + str(numero) + " (Minimo 6 jugadores, ideal 10): ").strip()
        if texto.isdigit() and es_cantidad_jugadores_valida(int(texto)):
            return int(texto)
        print("Error: Ingrese un numero mayor a 0.")


# Pide los datos de los 4 equipos (nombre, jugadores y turno) y devuelve la lista de equipos.
def pedir_equipos():
    equipos = []
    for numero in range(1, 5):
        nombre = pedir_nombre_equipo(numero)
        jugadores = pedir_cantidad_jugadores(numero)
        turno = pedir_turno("equipo " + str(numero))
        equipos.append(crear_equipo(nombre, turno, jugadores))
    return equipos


# Pide los datos de las 2 salas (PCs y turno) y devuelve la lista de salas.
def pedir_salas():
    salas = []
    for numero in range(1, 3):
        pcs = pedir_cantidad_pcs(numero)
        turno = pedir_turno("sala " + str(numero))
        salas.append(crear_sala(numero, pcs, turno))
    return salas


# Pide un número de opción entre minimo y maximo, y lo devuelve.
def pedir_opcion(minimo, maximo):
    while True:
        texto = input("Seleccione una opcion (" + str(minimo) + " al " + str(maximo) + "): ").strip()
        if texto.isdigit() and minimo <= int(texto) <= maximo:
            return int(texto)
        print("Error: Opcion invalida.")
