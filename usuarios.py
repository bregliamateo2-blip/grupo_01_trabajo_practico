from modelos import crear_usuario
from historial import es_consulta_valida, copiar_diccionario


# Busca un usuario por su nombre de usuario. Devuelve el diccionario o None.
def buscar_usuario(usuarios, nombre_usuario):
    for usuario in usuarios:
        if usuario["usuario"] == nombre_usuario:
            return usuario
    return None


# Devuelve una lista nueva con el usuario agregado (id incremental).
def registrar_usuario(usuarios, nombre, nombre_usuario, clave):
    nuevo = crear_usuario(len(usuarios) + 1, nombre, nombre_usuario, clave)
    return usuarios + [nuevo]


# Devuelve el usuario si el usuario y la clave coinciden. Si no, devuelve None.
def iniciar_sesion(usuarios, nombre_usuario, clave):
    usuario = buscar_usuario(usuarios, nombre_usuario)
    if usuario is not None and usuario["credenciales"]["clave"] == clave:
        return usuario
    return None


# Devuelve una lista nueva de usuarios donde el indicado tiene esas consultas.
# (No modifica la lista original ni sus diccionarios.)
def reemplazar_consultas(usuarios, nombre_usuario, consultas):
    nuevos = []
    for usuario in usuarios:
        if usuario["usuario"] == nombre_usuario:
            actualizado = copiar_diccionario(usuario)
            actualizado["consultas"] = consultas
            nuevos.append(actualizado)
        else:
            nuevos.append(usuario)
    return nuevos


# Devuelve una lista nueva de usuarios con la consulta agregada al usuario indicado.
def agregar_consulta(usuarios, nombre_usuario, consulta):
    actuales = buscar_usuario(usuarios, nombre_usuario)["consultas"]
    return reemplazar_consultas(usuarios, nombre_usuario, actuales + [consulta])


# Verifica que un usuario leído de un archivo tenga todas las claves necesarias.
def es_usuario_guardado_valido(usuario):
    for clave in ("id", "nombre", "usuario", "credenciales", "consultas"):
        if clave not in usuario:
            return False
    if "clave" not in usuario["credenciales"]:
        return False
    return True


# Limpia lo leído de usuarios.json: descarta usuarios y consultas incompletos. Devuelve lista nueva.
def limpiar_usuarios(datos):
    limpios = []
    for usuario in datos:
        if es_usuario_guardado_valido(usuario):
            consultas_validas = []
            for consulta in usuario["consultas"]:
                if es_consulta_valida(consulta):
                    consultas_validas.append(consulta)
            limpio = copiar_diccionario(usuario)
            limpio["consultas"] = consultas_validas
            limpios.append(limpio)
    return limpios
