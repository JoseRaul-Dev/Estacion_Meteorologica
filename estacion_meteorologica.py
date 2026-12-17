"""Estación meteorológica.
Consulta la previsión meteorológica de 7 días para varias ciudades mediante la API de Open-Meteo, calcula estadísticas semanales,
muestra un informe por consola y genera gráficos comparativos y de detalle con Matplotlib.
"""

# Importaciones
from matplotlib import pyplot as plt
import requests

# Constantes del programa
URL_GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
URL_PREVISION = "https://api.open-meteo.com/v1/forecast"

CIUDADES = ["Santiago de Compostela", "Madrid", "Barcelona", "Sevilla", "Bilbao"]

DIAS_PREVISION = 7
MAX_CIUDADES = 8

DESCRIPCION_TIEMPO = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nuboso",
    3: "Nublado",
    45: "Niebla",
    51: "Llovizna",
    61: "Lluvia débil",
    63: "Lluvia moderada",
    65: "Lluvia fuerte",
    80: "Chubascos",
    95: "Tormenta",
}


def normalizar_ciudades(texto):
    """Limpia el texto que recibe del usuario que ha introducido separado por comas y elimina duplicados.
    Parámetros:
        texto: Texto introducido por el usuario con nombres de ciudades.
    Devuelve:
        list: Lista de nombres ya normalizados en minúsculas y sin repetir.
    """
    nombres = []

    # Se divide la cadena usando la coma como separador
    ciudades = texto.split(",")

    # Se recorre la lista de ciudades, quitar los espacios y convertir la ciudad a minúsculas. También se añade solo si no esta vacío ni repetido.
    for ciudad in ciudades:
        nombre = ciudad.strip().lower()
        if nombre != "" and nombre not in nombres:
            nombres.append(nombre)

    return nombres


def buscar_ciudad(nombre):
    """Busca una ciudad en la API de geocoding de Open-Meteo.
    Parámetros:
        nombre: Nombre de la ciudad que se quiere buscar.
    Devuelve:
        diccionario: Diccionario con los datos de la primera coincidencia.
        None: Si no se encuentra la ciudad o hay un error en la petición.
    """
    diccionario_parametros = {"name": nombre, "count": 1, "language": "es"}

    # Se realiza la peticion a la api de geocoding y se comprueba si se puede conectar.
    try:
        respuesta = requests.get(
            URL_GEOCODING, params=diccionario_parametros, timeout=10
        )

        # Se verifica que la respuesta sea correcta.
        if respuesta.status_code == 200:
            datos = respuesta.json()
            resultados = datos.get("results")

            # Se devuelve el primer resultado que aparezca si existe.
            if resultados:
                return resultados[0]
    except requests.RequestException:
        return None
    return None


def unir_ciudades_sin_repetir(ciudades_iniciales, nuevas):
    """Añade ciudades nuevas a la lista existente sin duplicados hasta MAX_CIUDADES.
    Parámetros:
        ciudades_iniciales: Lista de ciudades por defecto.
        nuevas: Lista de ciudades que han sido introducidas por el usuario.
    Devuelve:
        list: Lista nueva con la suma de las ciudades iniciales y las nuevas, sin duplicados, respetando el límite de MAX_CIUDADES.
    """
    ciudades = []
    ciudades_minusculas = []

    # Se añaden primero las ciudades iniciales evitando que se dupliquen.
    for nombre in ciudades_iniciales:
        if nombre.lower() not in ciudades_minusculas and len(ciudades) < MAX_CIUDADES:
            ciudades.append(nombre)
            ciudades_minusculas.append(nombre.lower())

    # Se añaden las nuevas ciudades evitando duplicados y respetando el límite de MAX_CIUDADES.
    for nombre in nuevas:
        if len(ciudades) >= MAX_CIUDADES:
            break
        if nombre.lower() not in ciudades_minusculas:
            ciudades.append(nombre)
            ciudades_minusculas.append(nombre.lower())

    return ciudades


def descargar_prevision(latitud, longitud):
    """Descarga la previsión diaria de Open-Meteo a partir de las coordenadas.
    Parámetros:
        latitud: Latitud geográfica de la ciudad.
        longitud: Longitud geográfica de la ciudad.
    Devuelve:
        datos: Devuelve un diccionario con la previsión diaria en formato JSON.
        None: Devuelve None si ocurre un error en la petición.
    """
    diccionario_parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "auto",
        "forecast_days": DIAS_PREVISION,
    }

    # Se realiza la peticion a la api de previsión y se comprueba si se puede conectar.
    try:
        respuesta = requests.get(
            URL_PREVISION, params=diccionario_parametros, timeout=10
        )
        if respuesta.status_code == 200:
            datos = respuesta.json()
            if "daily" in datos:
                return datos
    except requests.RequestException:
        return None
    return None


def formatear_fecha(fecha):
    """Convierte una fecha de formato AAAA-MM-DD a DD/MM/AAAA.
    Parámetros:
        fecha: Fecha con formato AAAA-MM-DD.
    Devuelve:
        string: Fecha con formato DD/MM/AAAA.
    """
    # Se divide la fecha en partes usando el guion como separador.
    partes = fecha.split("-")

    # Se devuelve la fecha en formato DD/MM/AAAA.
    return partes[2] + "/" + partes[1] + "/" + partes[0]


def construir_ficha(ciudad, prevision):
    """Construye la ficha estructurada de una ciudad con su previsión semanal.
    Parámetros:
        ciudad: Datos geográficos devueltos por la API de geocoding.
        prevision: Datos meteorológicos devueltos por la API de previsión.
    Devuelve:
        ficha: Devuelve la ficha con nombre, país, región, coordenadas y lista de días.
    """
    # Mediante estas variables se extraen las coordenadas de la ciudad y se obtiene la previsión diaria.
    latitud = ciudad.get("latitude")
    longitud = ciudad.get("longitude")
    daily = prevision["daily"]
    dias = []

    # Se recorre cada dia y se guardan los datos en el diccionario dias.
    for indice in range(len(daily["time"])):
        codigo_tiempo = daily["weather_code"][indice]
        dia = {
            "fecha": formatear_fecha(daily["time"][indice]),
            "tmax": daily["temperature_2m_max"][indice],
            "tmin": daily["temperature_2m_min"][indice],
            "lluvia": daily["precipitation_sum"][indice],
            "tiempo": DESCRIPCION_TIEMPO.get(codigo_tiempo, "Sin descripción"),
        }
        dias.append(dia)

    # Se muestra la ficha con la información general de la ciudad y los días.
    ficha = {
        "nombre": ciudad.get("name", "Desconocido"),
        "pais": ciudad.get("country", "Desconocido"),
        "region": ciudad.get("admin1", ""),
        "coordenadas": (round(latitud, 2), round(longitud, 2)),
        "dias": dias,
    }
    return ficha


def temperatura_media(ficha):
    """Calcula la temperatura media semanal de una ciudad.
    Parámetros:
        ficha: Ficha meteorológica de la ciudad.
    Devuelve:
        Devuelve la temperatura media redondeada a un decimal.
    """
    acumulado = 0
    cantidad = 0

    # Se suma la media diaria de cada jornada.
    for dia in ficha["dias"]:
        media_dia = (dia["tmax"] + dia["tmin"]) / 2
        acumulado += media_dia
        cantidad += 1

    # En el caso de que no hubiera días se evita la división entre cero.
    if cantidad == 0:
        return 0

    return round(acumulado / cantidad, 1)


def extremos_semana(ficha):
    """Obtiene las temperaturas mínimas y máximas de toda la semana.
    Parámetros:
        ficha: Ficha meteorológica de la ciudad.
    Devuelve:
        Devuelve  las temperaturas mínimas y máximas redondeadas a un decimal.
    """
    minima = None
    maxima = None

    # Se recorren los días actualizando la mínima más baja y la máxima más alta.
    for dia in ficha["dias"]:
        if minima is None or dia["tmin"] < minima:
            minima = dia["tmin"]
        if maxima is None or dia["tmax"] > maxima:
            maxima = dia["tmax"]

    if minima is None:
        return (0, 0)

    return (round(minima, 1), round(maxima, 1))


def lluvia_total(ficha):
    """Calcula la precipitación acumulada durante la semana.
    Parámetros:
        ficha: Ficha meteorológica de la ciudad.
    Devuelve:
        Devuelve el total de lluvia en milímetros redondeado a un decimal.
    """
    total = 0

    # Se recorre este bucle para acumular los milimetros de lluvia de cada día.
    for dia in ficha["dias"]:
        total += dia["lluvia"]

    return round(total, 1)


def dia_mas_lluvioso(ficha):
    """Identifica el día con mayor cantidad de lluvia en una ciudad.
    Parámetros:
        ficha: Ficha meteorológica de la ciudad.
    Devuelve:
        Devuelve la fecha y la cantidad de lluvia del día más lluvioso.
    """
    fecha = ""
    cantidad_de_lluvia = None

    # Se busca el dia con mayor cantidad de lluvia que se registre.
    for dia in ficha["dias"]:
        if cantidad_de_lluvia is None or dia["lluvia"] > cantidad_de_lluvia:
            cantidad_de_lluvia = dia["lluvia"]
            fecha = dia["fecha"]

    if cantidad_de_lluvia is None:
        return ("", 0)

    return (fecha, round(cantidad_de_lluvia, 1))


def agrupar_por_tiempo(ficha):
    """Agrupa las fechas de la semana según la descripción del tiempo.

    Parámetros:
        ficha: Ficha meteorológica de la ciudad.
    Devuelve:
        grupos_tiempo: Devuelve un diccionario donde cada clave es un estado del tiempo y el valor es una lista de fechas.
    """
    grupos_tiempo = {}

    # Se clasifica cada fecha con su descripción del tiempo correspondiente.
    for dia in ficha["dias"]:
        descripcion_tiempo = dia["tiempo"]

        # Se crea la lista en el caso de que el estado del tiempo aparezca por primera vez.
        if descripcion_tiempo not in grupos_tiempo:
            grupos_tiempo[descripcion_tiempo] = []
        grupos_tiempo[descripcion_tiempo].append(dia["fecha"])

    return grupos_tiempo


def ranking(ciudades):
    """Ordena una lista de ciudades de mayor a menor temperatura media semanal.
    Parámetros:
        ciudades: Lista de fichas de ciudades.
    Devuelve:
        ordenadas: Nueva lista de ciudades ordenadas de forma descendente.
    """
    ordenadas = sorted(ciudades, key=temperatura_media, reverse=True)

    return ordenadas


def buscar_dias(ficha, texto):
    """Busca los días en los que la descripción del tiempo coincide con el texto introducido por el usuario, sin distinguir mayúsculas ni minúsculas.
    Parámetros:
        ficha: Ficha meteorológica de la ciudad.
        texto: Texto a buscar sin distinguir mayúsculas ni minúsculas.
    Devuelve:
        Devuelve un booleano indicando si hubo resultados y la lista de días que coinciden con el texto.
    """
    lista_de_dias = []
    texto_dias = texto.lower().strip()

    # Si el texto está vacío, se devuelve False indicando que no ha habido resultados.
    if texto_dias == "":
        return (False, lista_de_dias)

    # Se comprueba que días incluyen el texto en su descripción.
    for dia in ficha["dias"]:
        if texto_dias in dia["tiempo"].lower():
            lista_de_dias.append(dia)

    # Esta variable indica si se ha encontrado al menos un día.
    hay_resultados = len(lista_de_dias) > 0

    return (hay_resultados, lista_de_dias)


def color_temperatura(temperatura):
    """Asigna un color a una barra según el rango de temperatura.
    Parámetros:
        temperatura: Temperatura media.
    Devuelve:
        string: Nombre del color para Matplotlib.
    """
    if temperatura >= 30:
        return "red"
    elif temperatura >= 20:
        return "orange"
    elif temperatura >= 10:
        return "green"
    else:
        return "deepskyblue"


def grafico_comparativo(ciudades):
    """Genera y guarda un gráfico de barras comparando la temperatura media por ciudad.
    Parámetros:
        ciudades: Lista de fichas de ciudades ordenadas.
    Devuelve:
        None: Guarda la imagen en 'comparativa.png'.
    """
    nombres = []
    medias = []
    colores = []

    # Se rellenan las listas con los datos correspondientes de cada ciudad.
    for ficha in ciudades:
        media = temperatura_media(ficha)
        nombres.append(ficha["nombre"])
        medias.append(media)
        colores.append(color_temperatura(media))

    # Se crea la figura y se dibujan las barras.
    plt.figure(figsize=(10, 6))
    plt.bar(nombres, medias, color=colores)
    plt.title("Temperatura media de la semana por ciudad")
    plt.xlabel("Ciudad")
    plt.ylabel("Temperatura media (°C)")
    plt.xticks(rotation=20, ha="right")

    # Se ajustan los márgenes guardando la imagen correctamente.
    plt.tight_layout()
    plt.savefig("comparativa.png")


def grafico_detalle(ficha):
    """Genera y guarda el gráfico combinado de temperaturas y lluvia para una ciudad.
    Parámetros:
        ficha: Ficha meteorológica de la ciudad.
    Devuelve:
        None: Guarda la imagen en detalle_(nombre_archivo_grafico).png.
    """
    fechas = []
    temp_max = []
    temp_min = []
    lluvia = []

    # Se extraen las fechas, temperaturas y lluvia de cada uno de los dias
    for dia in ficha["dias"]:
        fechas.append(dia["fecha"][:5])
        temp_max.append(dia["tmax"])
        temp_min.append(dia["tmin"])
        lluvia.append(dia["lluvia"])

    latitud, longitud = ficha["coordenadas"]
    if ficha["region"] != "":
        ubicacion = f"{ficha['region']}, {ficha['pais']}"
    else:
        ubicacion = ficha["pais"]
    titulo = f"{ficha['nombre']} ({ubicacion}) | Coordenadas: {latitud}, {longitud}"

    figura, grafico_temp = plt.subplots(figsize=(10, 6))
    grafico_lluvia = grafico_temp.twinx()

    # Mediante estas variables se dibujan las lineas de temperatura y las barras de precipitacion
    linea_max = grafico_temp.plot(
        fechas, temp_max, color="red", marker="o", label="Temperatura máxima"
    )
    linea_min = grafico_temp.plot(
        fechas, temp_min, color="blue", marker="o", label="Temperatura mínima"
    )
    barra_de_lluvia = grafico_lluvia.bar(
        fechas, lluvia, color="deepskyblue", alpha=0.35, label="Lluvia"
    )

    grafico_temp.set_title(titulo)
    grafico_temp.set_xlabel("Fecha")
    grafico_temp.set_ylabel("Temperatura (°C)")
    grafico_lluvia.set_ylabel("Lluvia (mm)")

    elementos = linea_max + linea_min + [barra_de_lluvia]
    etiquetas = [elemento.get_label() for elemento in elementos]
    grafico_temp.legend(elementos, etiquetas, loc="best")

    # Ajustamos el diseño y guardamos el archivo con el nombre de la ciudad.
    figura.tight_layout()
    nombre_archivo_grafico = ficha["nombre"].lower().replace(" ", "_")
    plt.savefig(f"detalle_{nombre_archivo_grafico}.png")


def mostrar_ranking_ciudades(ciudades):
    """Imprime el ranking de ciudades con sus temperaturas y lluvia total.
    Parámetros:
        ciudades: Lista de ciudades ordenadas por temperatura media.
    Devuelve:
        Devuelve None y muestra el ranking por consola.
    """
    print("\nRanking de ciudades por temperatura media de la semana")

    # Se recorren las ciudades desde el primero hasta el ultimo mostrando sus datos.
    for posicion, ficha in enumerate(ciudades, start=1):
        minima, maxima = extremos_semana(ficha)
        nombre = ficha["nombre"].ljust(24)
        print(
            f"{posicion}. {nombre} | media: {temperatura_media(ficha)} °C | mín: {minima} °C | máx: {maxima} °C | lluvia: {lluvia_total(ficha)} mm"
        )


def mostrar_busqueda_usuario(ciudad):
    """Le pide una descripción de tiempo al usuario y muestra los días que coinciden con esa descripción.
    Parámetros:
        ciudad: Ficha de la ciudad sobre la que se realiza la búsqueda.
    Devuelve:
        Devuelve None y muestra los resultados por consola.
    """
    texto = input(
        f"\nIntroduce el tipo de tiempo que quieres buscar en {ciudad['nombre']} (despejado, lluvia, tormenta, etc.): "
    )

    # Se buscan las coincidencias del texto que ha introducido el usuario y mostramos el resultado en pantalla.
    hay_resultados, lista_de_dias = buscar_dias(ciudad, texto)
    if hay_resultados:
        print(
            f"\nResultados para '{texto}' en {ciudad['nombre']} ({len(lista_de_dias)} día/s):"
        )
        for dia in lista_de_dias:
            print(f"- {dia['fecha']}: {dia['tiempo']}")
    else:
        print(f"\nNo se encontraron resultados para '{texto}' en {ciudad['nombre']}.")


def mostrar_resumen_ciudad(ciudades, ordenadas, no_encontradas):
    """Imprime el resumen general y la agrupación por tiempo de la ciudad más calurosa.
    Parámetros:
        ciudades: Lista de ciudades obtenidas.
        ordenadas: Lista de ciudades ordenadas por temperatura media.
        no_encontradas: Lista de nombres de ciudades que no se encontraron.
    Devuelve:
        Devuelve None y muestra el resumen por consola.
    """

    # Mediante estas variables se obtienen la ciudad más calurosa, la más friolera y la más lluviosa.
    ciudad_calurosa = ordenadas[0]
    ciudad_friolera = ordenadas[-1]
    ciudad_lluviosa = sorted(ciudades, key=lluvia_total, reverse=True)[0]
    fecha_lluviosa, cantidad_lluvia = dia_mas_lluvioso(ciudad_lluviosa)

    print("\nResumen de las ciudades que se han obtenido:")
    if len(no_encontradas) > 0:
        print(
            f"Obtenidas: {len(ciudades)} ciudades, No encontradas: {len(no_encontradas)} ({no_encontradas})"
        )
    else:
        print(f"Obtenidas: {len(ciudades)} ciudades")

    print(
        f"Más cálida: {ciudad_calurosa['nombre']} ({temperatura_media(ciudad_calurosa)} °C)"
        f" | Más fría: {ciudad_friolera['nombre']} ({temperatura_media(ciudad_friolera)} °C)"
    )
    print(
        f"Más lluviosa: {ciudad_lluviosa['nombre']} ({lluvia_total(ciudad_lluviosa)} mm)"
        f" | Día más lluvioso: {fecha_lluviosa} ({cantidad_lluvia} mm)"
    )

    # Se muestran el estado del tiempo con su fecha correspondiente en la ciudad más calurosa.
    print(f"\nAgrupación por tiempo en {ciudad_calurosa['nombre']}")
    grupos = agrupar_por_tiempo(ciudad_calurosa)
    for descripcion in grupos:
        fechas_texto = ""
        for fecha in grupos[descripcion]:
            if fechas_texto == "":
                fechas_texto = fecha
            else:
                fechas_texto += ", " + fecha
        print(f"{descripcion}: {fechas_texto}")


def mostrar_informe(ciudades_encontradas, ciudades_no_encontradas):
    """Imprime un informe completo utilizando las ciudades encontradas y las no encontradas junto a las funciones anteriores.
    Parámetros:
        ciudades_encontradas: Lista de ciudades que se han encontrado.
        ciudades_no_encontradas: Lista de nombres de ciudades que no se encontraron.
    Devuelve:
        ordenadas: Lista de ciudades ordenadas por temperatura media.
    """

    # Se muestra un aviso por cada ciudad que no se ha podido consultar.
    for nombre in ciudades_no_encontradas:
        print(f"\nAVISO: No se ha podido obtener la previsión de {nombre}")

    # En el caso de que no se encuentre una ciudad avisamos de que no hay ciudades.
    if len(ciudades_encontradas) == 0:
        print("\nERROR: No se encontraron ciudades")
        return []

    ordenadas = ranking(ciudades_encontradas)
    mostrar_ranking_ciudades(ordenadas)
    mostrar_busqueda_usuario(ordenadas[0])
    mostrar_resumen_ciudad(ciudades_encontradas, ordenadas, ciudades_no_encontradas)

    return ordenadas


def obtener_ciudades(nombres):
    """Obtiene las fichas de cada ciudad y separa las encontradas de las no encontradas.
    Parámetros:
        nombres: Lista de nombres de ciudades para comprobar si existen.
    Devuelve:
        Devuelve que ciudades han sido encontradas y las que no.
    """
    ciudades_encontradas = []
    ciudades_no_encontradas = []

    # Se recorre cada nombre, busca sus coordenadas y descarga su previsión.
    for nombre in nombres:
        ciudad = buscar_ciudad(nombre)
        if ciudad is not None:
            latitud = ciudad.get("latitude")
            longitud = ciudad.get("longitude")
            prevision = descargar_prevision(latitud, longitud)
            if prevision is not None:
                ficha = construir_ficha(ciudad, prevision)
                ciudades_encontradas.append(ficha)
            else:
                ciudades_no_encontradas.append(nombre)
        else:
            ciudades_no_encontradas.append(nombre)

    return (ciudades_encontradas, ciudades_no_encontradas)


def main():
    """Es la función principal de la aplicación.
    Parámetros:
        No recibe parámetros.
    Devuelve:
        Devuelve None ya que ejecuta la aplicación y muestra los gráficos generados.
    """
    print("Bienvenido al programa de previsión meteorológica")

    # Se pide ciudades adicionales al usuario.
    texto = input(
        f"Añade ciudades separadas por comas (actualmente hay {len(CIUDADES)}, máximo {MAX_CIUDADES}): "
    )
    ciudades_nuevas = normalizar_ciudades(texto)
    nombres = unir_ciudades_sin_repetir(CIUDADES, ciudades_nuevas)

    # Consultamos la API y mostramos el informe.
    print(f"\nCiudades que se van a consultar: {nombres}")
    ciudades, no_encontradas = obtener_ciudades(nombres)
    ordenadas = mostrar_informe(ciudades, no_encontradas)

    # Si hay al menos una ciudad, generamos y mostramos las gráficas.
    if len(ordenadas) > 0:
        grafico_comparativo(ordenadas)
        grafico_detalle(ordenadas[0])
        plt.show()


if __name__ == "__main__":
    main()
