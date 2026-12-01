from motor_reglas import etapa_de, obtener_categorias, obtener_rangos
from estadisticas import (aplicar_a_todos, obtener_scores, obtener_jugadores, obtener_pcs,
                          calcular_promedio, calcular_maximo, calcular_minimo, calcular_porcentaje,
                          con_dos_decimales, contar_resultados, contar_recomendaciones,
                          todas_las_recomendaciones, juntar_equipos, juntar_salas,
                          contar_partidas_sin_sala, mostrar_grafico)


# ---------- Menús ----------

# Menú antes de iniciar sesión.
def mostrar_menu_acceso():
    print("\n" + "=" * 35)
    print("--- TORNEO DE VALORANT (Sprint 5) ---")
    print("1. Registrar usuario")
    print("2. Iniciar sesion")
    print("3. Salir")
    print("=" * 35)


# Menú de inicio con la sesión iniciada: INICIO -> CONSULTAS -> HISTORIAL -> ESTADISTICAS.
def mostrar_menu_inicio(nombre_usuario):
    print("\n" + "=" * 35)
    print("--- INICIO | " + nombre_usuario + " ---")
    print("1. Armar torneo (nueva consulta)")
    print("2. Historial")
    print("3. Estadisticas")
    print("4. Ver reglas")
    print("5. Cerrar sesion")
    print("=" * 35)


# Submenú de historial.
def mostrar_menu_historial():
    print("\n-- HISTORIAL --")
    print("1. Ver consultas")
    print("2. Exportar historial a CSV")
    print("3. Importar historial desde CSV")
    print("4. Ver registro de texto (TXT)")
    print("5. Volver")


# ---------- Consultas ----------

# Devuelve el impacto con signo: +20 o -30.
def texto_impacto(impacto):
    if impacto > 0:
        return "+" + str(impacto)
    return str(impacto)


# Muestra una consulta: partidas, reglas aplicadas, score, resultado y recomendaciones.
def mostrar_consulta(consulta):
    print("\n--- Consulta #" + str(consulta["id"]) + " ---")
    print("Partida 1:", consulta["partida_1"])
    print("Partida 2:", consulta["partida_2"])
    if len(consulta["reglas_aplicadas"]) == 0:
        print("Reglas aplicadas: sin detalle (consulta importada desde CSV)")
    else:
        print("Reglas aplicadas:")
        for nombre, impacto in consulta["reglas_aplicadas"]:
            print("  [" + texto_impacto(impacto) + "]", nombre)
    print("Score total:", consulta["score"])
    print("Resultado general:", consulta["resultado"])
    if len(consulta["recomendaciones"]) == 0:
        print("Recomendaciones: ninguna, esta todo bien.")
    else:
        print("Recomendaciones:")
        for recomendacion in consulta["recomendaciones"]:
            print("  -", recomendacion)


# Muestra todas las consultas guardadas (o avisa que todavía no hay).
def mostrar_historial_consultas(consultas):
    if len(consultas) == 0:
        print("Todavia no hay consultas en el historial.")
    for consulta in consultas:
        mostrar_consulta(consulta)


# Muestra las líneas del registro de texto (o avisa que está vacío).
def mostrar_lineas(lineas):
    if len(lineas) == 0:
        print("El registro de texto todavia esta vacio.")
    for linea in lineas:
        print(linea)


# ---------- Reglas ----------

# Devuelve una condición como texto: "pcs_sala1 < 10".
def texto_condicion(condicion):
    return condicion["variable"] + " " + condicion["operador"] + " " + str(condicion["valor"])


# Devuelve todas las condiciones de una regla en un solo texto, unidas con " Y ".
def texto_condiciones(condiciones):
    texto = ""
    for condicion in condiciones:
        if texto != "":
            texto = texto + " Y "
        texto = texto + texto_condicion(condicion)
    return texto


# Muestra todas las reglas cargadas (son datos que el programa puede leer y listar).
def mostrar_reglas(config):
    print("\n-- REGLAS (leidas de reglas.json) --")
    numero = 1
    for regla in config["reglas"]:
        print(str(numero) + ". " + regla["nombre"] + " [etapa " + str(etapa_de(regla))
              + ", impacto " + texto_impacto(regla["impacto"]) + "]")
        print("   Si:", texto_condiciones(regla["condiciones"]))
        if regla["recomendacion"] != "":
            print("   Recomienda:", regla["recomendacion"])
        numero = numero + 1
    print("\nResultado general segun el score:")
    for minimo, texto in config["umbrales"]:
        print("  desde", minimo, "->", texto)
    print("  menos de", config["umbrales"][-1][0], "->", config["por_debajo"])


# ---------- Estadísticas ----------

# Muestra cantidad de consultas, promedio, máximo y mínimo de los scores.
def mostrar_estadisticas_de_scores(consultas):
    scores = obtener_scores(consultas)
    print("Cantidad de consultas:", len(scores))
    print("Score promedio:", con_dos_decimales(calcular_promedio(scores)))
    print("Score maximo:", calcular_maximo(scores))
    print("Score minimo:", calcular_minimo(scores))


# Muestra cuántas recomendaciones hubo y cuántas veces apareció cada una.
def mostrar_estadisticas_de_recomendaciones(consultas):
    print("Total de recomendaciones generadas:", len(todas_las_recomendaciones(consultas)))
    frecuencias = contar_recomendaciones(consultas)
    if len(frecuencias) > 0:
        print("\n-- RECOMENDACIONES (veces que aparecio cada una) --")
        for texto in frecuencias:
            print(" ", frecuencias[texto], "x", texto)


# Muestra el gráfico de resultados y el porcentaje de consultas de cada resultado.
def mostrar_estadisticas_de_resultados(consultas, config):
    categorias = obtener_categorias(config["umbrales"], config["por_debajo"])
    conteo = contar_resultados(consultas, categorias)
    print("\n-- GRAFICO DE RESULTADOS --")
    mostrar_grafico(conteo, obtener_rangos(config["umbrales"], config["por_debajo"]))
    print("\n-- PORCENTAJE DE CONSULTAS POR RESULTADO --")
    for categoria in conteo:
        print(" ", categoria + ":", str(calcular_porcentaje(conteo[categoria], len(consultas))) + "%")


# Muestra promedios y totales de las variables del torneo (equipos, salas y partidas).
def mostrar_estadisticas_del_torneo(consultas):
    equipos = juntar_equipos(consultas)
    salas = juntar_salas(consultas)
    print("\n-- VARIABLES DEL TORNEO --")
    if len(equipos) == 0:
        print("Ninguna consulta guardada tiene datos de equipos y salas (las importadas desde CSV no los traen).")
        return
    jugadores = aplicar_a_todos(obtener_jugadores, equipos)
    pcs = aplicar_a_todos(obtener_pcs, salas)
    print("Promedio de jugadores por equipo:", con_dos_decimales(calcular_promedio(jugadores)))
    print("Equipo con menos jugadores:", calcular_minimo(jugadores), "| con mas jugadores:", calcular_maximo(jugadores))
    print("Promedio de PCs por sala:", con_dos_decimales(calcular_promedio(pcs)))
    sin_sala, total = contar_partidas_sin_sala(consultas)
    print("Partidas sin sala:", sin_sala, "de", total, "(" + str(calcular_porcentaje(sin_sala, total)) + "%)")


# Muestra todas las estadísticas de las consultas del usuario.
def mostrar_estadisticas(consultas, config):
    if len(consultas) == 0:
        print("Todavia no hay datos para estadisticas.")
        return
    mostrar_estadisticas_de_scores(consultas)
    mostrar_estadisticas_de_recomendaciones(consultas)
    mostrar_estadisticas_de_resultados(consultas, config)
    mostrar_estadisticas_del_torneo(consultas)
