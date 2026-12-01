# Motor genérico: recorre las reglas (datos) y las aplica sobre un diccionario de variables.
# Nada de lo que hay acá menciona una regla concreta del torneo.

# Operadores que pueden usarse en las condiciones de reglas.json.
OPERADORES_VALIDOS = {"==", "!=", "<", "<=", ">", ">="}


# Compara el valor de una variable contra el valor de referencia usando el operador indicado.
def comparar(valor, operador, referencia):
    if operador == "==":
        return valor == referencia
    elif operador == "!=":
        return valor != referencia
    elif operador == "<":
        return valor < referencia
    elif operador == "<=":
        return valor <= referencia
    elif operador == ">":
        return valor > referencia
    elif operador == ">=":
        return valor >= referencia
    return False


# Evalúa una condición {"variable", "operador", "valor"} contra las variables.
# Si la variable no existe, la condición no se cumple.
def cumple_condicion(condicion, variables):
    if condicion["variable"] not in variables:
        return False
    return comparar(variables[condicion["variable"]], condicion["operador"], condicion["valor"])


# Una regla se cumple si TODAS sus condiciones se cumplen (regla compuesta).
def cumple_regla(regla, variables):
    for condicion in regla["condiciones"]:
        if not cumple_condicion(condicion, variables):
            return False
    return True


# Devuelve la etapa de una regla: 1 si no la tiene escrita.
def etapa_de(regla):
    if "etapa" in regla:
        return regla["etapa"]
    return 1


# Aplica una lista de reglas. Devuelve (score, reglas_aplicadas, recomendaciones).
# reglas_aplicadas es una lista de pares [nombre, impacto]. No modifica nada de lo que recibe.
def aplicar_reglas(reglas, variables):
    score = 0
    reglas_aplicadas = []
    recomendaciones = []
    for regla in reglas:
        if cumple_regla(regla, variables):
            score = score + regla["impacto"]
            reglas_aplicadas.append([regla["nombre"], regla["impacto"]])
            if regla["recomendacion"] != "":
                recomendaciones.append(regla["recomendacion"])
    return score, reglas_aplicadas, recomendaciones


# Evalúa todas las reglas en dos etapas:
#   etapa 1 (por defecto): usan las variables de la consulta y calculan el score.
#   etapa 2: se aplican DESPUES y pueden leer la variable "score" ya calculada
#            (es la regla "posterior" que interpreta el resultado).
def evaluar_reglas(reglas, variables):
    etapa_1 = []
    etapa_2 = []
    for regla in reglas:
        if etapa_de(regla) == 1:
            etapa_1.append(regla)
        elif etapa_de(regla) == 2:
            etapa_2.append(regla)
    score_1, aplicadas_1, recomendaciones_1 = aplicar_reglas(etapa_1, variables)
    variables_2 = {}
    for nombre in variables:
        variables_2[nombre] = variables[nombre]
    variables_2["score"] = score_1
    score_2, aplicadas_2, recomendaciones_2 = aplicar_reglas(etapa_2, variables_2)
    return score_1 + score_2, aplicadas_1 + aplicadas_2, recomendaciones_1 + recomendaciones_2


# Devuelve el texto del primer umbral (de mayor a menor) que el score alcanza.
# Si no alcanza ninguno, devuelve el texto "por_debajo" (ej.: score negativo -> "No se puede jugar").
def clasificar_score(score, umbrales, por_debajo):
    for minimo, texto in umbrales:
        if score >= minimo:
            return texto
    return por_debajo


# Devuelve un diccionario {resultado: rango de score}, calculado desde los umbrales.
# Con los umbrales por defecto: 99 o mas / 0 a 98 / -1 o menos.
def obtener_rangos(umbrales, por_debajo):
    rangos = {}
    for posicion in range(len(umbrales)):
        minimo = umbrales[posicion][0]
        texto = umbrales[posicion][1]
        if posicion == 0:
            rangos[texto] = str(minimo) + " o mas"
        else:
            rangos[texto] = str(minimo) + " a " + str(umbrales[posicion - 1][0] - 1)
    rangos[por_debajo] = str(umbrales[-1][0] - 1) + " o menos"
    return rangos


# Devuelve la lista de textos posibles del resultado general (de mejor a peor).
def obtener_categorias(umbrales, por_debajo):
    categorias = []
    for minimo, texto in umbrales:
        categorias.append(texto)
    categorias.append(por_debajo)
    return categorias
