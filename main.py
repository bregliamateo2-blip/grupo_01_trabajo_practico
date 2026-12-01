from inputs import pedir_texto, pedir_usuario_nuevo, pedir_opcion, pedir_equipos, pedir_salas
from modelos import crear_consulta
from calculos import generar_partidas, armar_variables
from reglas import cargar_reglas
from motor_reglas import evaluar_reglas, clasificar_score
from usuarios import (buscar_usuario, registrar_usuario, iniciar_sesion, agregar_consulta,
                      reemplazar_consultas, limpiar_usuarios)
from historial import texto_partida, describir_consulta, combinar_consultas
from persistencia import (ARCHIVO_USUARIOS, ruta_txt, ruta_csv, leer_json, guardar_json,
                          agregar_linea_txt, leer_lineas_txt, guardar_csv, leer_csv)
from presentacion import (mostrar_menu_acceso, mostrar_menu_inicio, mostrar_menu_historial,
                          mostrar_consulta, mostrar_historial_consultas, mostrar_lineas,
                          mostrar_reglas, mostrar_estadisticas)


# ---------- Consultas ----------

# Evalúa las reglas con los datos del torneo y devuelve la consulta ya armada (no guarda nada).
def armar_consulta(id_consulta, equipos, salas, partidas, config):
    variables = armar_variables(partidas, salas, equipos)
    score, reglas_aplicadas, recomendaciones = evaluar_reglas(config["reglas"], variables)
    resultado = clasificar_score(score, config["umbrales"], config["por_debajo"])
    return crear_consulta(id_consulta, texto_partida(partidas[0]), texto_partida(partidas[1]),
                          {"equipos": equipos, "salas": salas}, variables,
                          reglas_aplicadas, recomendaciones, score, resultado)


# Guarda la consulta en usuarios.json y en el TXT del usuario. Devuelve los usuarios actualizados.
def guardar_consulta(usuarios, nombre_usuario, consulta):
    usuarios = agregar_consulta(usuarios, nombre_usuario, consulta)
    guardar_json(ARCHIVO_USUARIOS, usuarios)
    agregar_linea_txt(ruta_txt(nombre_usuario), describir_consulta(consulta))
    return usuarios


# Pide los datos, evalúa las reglas, guarda y muestra la consulta. Devuelve los usuarios.
def hacer_consulta(usuarios, nombre_usuario, config):
    equipos = pedir_equipos()
    salas = pedir_salas()
    partidas = generar_partidas(equipos, salas)
    if len(partidas) == 0:
        print("No hay un rival del mismo turno para el equipo 1.")
        return usuarios

    consultas_previas = buscar_usuario(usuarios, nombre_usuario)["consultas"]
    consulta = armar_consulta(len(consultas_previas) + 1, equipos, salas, partidas, config)
    usuarios = guardar_consulta(usuarios, nombre_usuario, consulta)
    mostrar_consulta(consulta)
    print("(Consulta guardada en", ARCHIVO_USUARIOS, "y", ruta_txt(nombre_usuario) + ")")
    return usuarios


# ---------- Historial ----------

# Importa un CSV al historial del usuario. Devuelve los usuarios (cambian solo si se importó algo).
def importar_historial(usuarios, nombre_usuario):
    ruta = ruta_csv(nombre_usuario)
    importadas = leer_csv(ruta)
    if importadas is None:
        print("Error: no se pudo importar", ruta + ". Revisa que exista (exportalo con la opcion 2)",
              "y que tenga el formato correcto.")
        return usuarios

    existentes = buscar_usuario(usuarios, nombre_usuario)["consultas"]
    combinadas, agregadas = combinar_consultas(existentes, importadas)
    usuarios = reemplazar_consultas(usuarios, nombre_usuario, combinadas)
    guardar_json(ARCHIVO_USUARIOS, usuarios)
    print("(Se importaron", agregadas, "consultas nuevas;", len(importadas) - agregadas,
          "ya estaban en el historial)")
    return usuarios


# Exporta el historial del usuario a su CSV.
def exportar_historial(consultas, nombre_usuario):
    guardar_csv(ruta_csv(nombre_usuario), consultas)
    print("(Historial exportado a", ruta_csv(nombre_usuario) + ":", len(consultas), "consultas)")


# Submenú de historial. Devuelve los usuarios (pueden cambiar si se importa un CSV).
def menu_historial(usuarios, nombre_usuario):
    mostrar_menu_historial()
    opcion = pedir_opcion(1, 5)
    consultas = buscar_usuario(usuarios, nombre_usuario)["consultas"]

    if opcion == 1:
        mostrar_historial_consultas(consultas)
    elif opcion == 2:
        exportar_historial(consultas, nombre_usuario)
    elif opcion == 3:
        usuarios = importar_historial(usuarios, nombre_usuario)
    elif opcion == 4:
        mostrar_lineas(leer_lineas_txt(ruta_txt(nombre_usuario)))
    return usuarios


# ---------- Flujo principal ----------

# Menú con la sesión iniciada. Devuelve los usuarios al cerrar sesión.
def menu_inicio(usuarios, nombre_usuario, config):
    opcion = 0
    while opcion != 5:
        mostrar_menu_inicio(nombre_usuario)
        opcion = pedir_opcion(1, 5)

        if opcion == 1:
            usuarios = hacer_consulta(usuarios, nombre_usuario, config)
        elif opcion == 2:
            usuarios = menu_historial(usuarios, nombre_usuario)
        elif opcion == 3:
            mostrar_estadisticas(buscar_usuario(usuarios, nombre_usuario)["consultas"], config)
        elif opcion == 4:
            mostrar_reglas(config)
        elif opcion == 5:
            print("Sesion cerrada.")
    return usuarios


# Pide los datos de un usuario nuevo y lo guarda. Devuelve los usuarios.
def registrar_nuevo_usuario(usuarios):
    nombre = pedir_texto("Nombre: ")
    nombre_usuario = pedir_usuario_nuevo("Usuario: ")
    if buscar_usuario(usuarios, nombre_usuario) is not None:
        print("Error: ese usuario ya existe.")
        return usuarios
    clave = pedir_texto("Clave: ")
    usuarios = registrar_usuario(usuarios, nombre, nombre_usuario, clave)
    guardar_json(ARCHIVO_USUARIOS, usuarios)
    print("Usuario registrado. Ahora podes iniciar sesion.")
    return usuarios


# Pide usuario y clave; si son correctos, entra al menú de inicio. Devuelve los usuarios.
def entrar_con_usuario(usuarios, config):
    if len(usuarios) == 0:
        print("Primero tenes que registrar un usuario.")
        return usuarios
    nombre_usuario = pedir_texto("Usuario: ").lower()
    clave = pedir_texto("Clave: ")
    usuario = iniciar_sesion(usuarios, nombre_usuario, clave)
    if usuario is None:
        print("Error: usuario o clave incorrectos.")
        return usuarios
    print("Bienvenido,", usuario["nombre"] + "!")
    return menu_inicio(usuarios, nombre_usuario, config)


# Ejecuta el programa. Usuarios, consultas y reglas se cargan de archivos al arrancar,
# así los datos siguen disponibles aunque se cierre el programa.
def main():
    usuarios = limpiar_usuarios(leer_json(ARCHIVO_USUARIOS))
    config = cargar_reglas()

    opcion = 0
    while opcion != 3:
        mostrar_menu_acceso()
        opcion = pedir_opcion(1, 3)

        if opcion == 1:
            usuarios = registrar_nuevo_usuario(usuarios)
        elif opcion == 2:
            usuarios = entrar_con_usuario(usuarios, config)
        elif opcion == 3:
            print("¡Hasta luego!")


main()
