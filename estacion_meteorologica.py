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
    nombres = []
    ciudades = texto.split(",")

    for ciudad in ciudades:
        nombre = ciudad.strip().lower()
        if nombre != "" and nombre not in nombres:
            nombres.append(nombre)

    return nombres


def buscar_ciudad(nombre):
    diccionario_parametros = {"name": nombre, "count": 1, "language": "es"}

    try:
        respuesta = requests.get(
            URL_GEOCODING, params=diccionario_parametros, timeout=10
        )
        if respuesta.status_code == 200:
            datos = respuesta.json()
            resultados = datos.get("results")
            if resultados:
                return resultados[0]
    except requests.RequestException:
        return None
    return None


def unir_ciudades_sin_repetir(ciudades_iniciales, nuevas):
    ciudades = []
    ciudades_minusculas = []

    for nombre in ciudades_iniciales:
        if nombre.lower() not in ciudades_minusculas and len(ciudades) < MAX_CIUDADES:
            ciudades.append(nombre)
            ciudades_minusculas.append(nombre.lower())

    for nombre in nuevas:
        if len(ciudades) >= MAX_CIUDADES:
            break
        if nombre.lower() not in ciudades_minusculas:
            ciudades.append(nombre)
            ciudades_minusculas.append(nombre.lower())

    return ciudades


def descargar_prevision(latitud, longitud):
    diccionario_parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "auto",
        "forecast_days": DIAS_PREVISION,
    }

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
    partes = fecha.split("-")

    return partes[2] + "/" + partes[1] + "/" + partes[0]


def construir_ficha(ciudad, prevision):
    latitud = ciudad.get("latitude")
    longitud = ciudad.get("longitude")
    daily = prevision["daily"]
    dias = []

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
    ficha = {
        "nombre": ciudad.get("name", "Desconocido"),
        "pais": ciudad.get("country", "Desconocido"),
        "region": ciudad.get("admin1", ""),
        "coordenadas": (round(latitud, 2), round(longitud, 2)),
        "dias": dias,
    }
    return ficha


def temperatura_media(ficha):
    acumulado = 0
    cantidad = 0

    for dia in ficha["dias"]:
        media_dia = (dia["tmax"] + dia["tmin"]) / 2
        acumulado += media_dia
        cantidad += 1

    if cantidad == 0:
        return 0

    return round(acumulado / cantidad, 1)


def extremos_semana(ficha):
    minima = None
    maxima = None

    for dia in ficha["dias"]:
        if minima is None or dia["tmin"] < minima:
            minima = dia["tmin"]
        if maxima is None or dia["tmax"] > maxima:
            maxima = dia["tmax"]

    if minima is None:
        return (0, 0)

    return (round(minima, 1), round(maxima, 1))


def lluvia_total(ficha):
    total = 0

    for dia in ficha["dias"]:
        total += dia["lluvia"]

    return round(total, 1)


def dia_mas_lluvioso(ficha):
    fecha = ""
    cantidad_de_lluvia = None

    for dia in ficha["dias"]:
        if cantidad_de_lluvia is None or dia["lluvia"] > cantidad_de_lluvia:
            cantidad_de_lluvia = dia["lluvia"]
            fecha = dia["fecha"]

    if cantidad_de_lluvia is None:
        return ("", 0)

    return (fecha, round(cantidad_de_lluvia, 1))


def agrupar_por_tiempo(ficha):
    grupos_tiempo = {}

    for dia in ficha["dias"]:
        descripcion_tiempo = dia["tiempo"]
        if descripcion_tiempo not in grupos_tiempo:
            grupos_tiempo[descripcion_tiempo] = []
        grupos_tiempo[descripcion_tiempo].append(dia["fecha"])

    return grupos_tiempo


def ranking(ciudades):
    ordenadas = sorted(ciudades, key=temperatura_media, reverse=True)

    return ordenadas


def buscar_dias(ficha, texto):
    lista_de_dias = []
    texto_dias = texto.lower().strip()

    if texto_dias == "":
        return (False, lista_de_dias)

    for dia in ficha["dias"]:
        if texto_dias in dia["tiempo"].lower():
            lista_de_dias.append(dia)

    hay_resultados = len(lista_de_dias) > 0

    return (hay_resultados, lista_de_dias)


def color_temperatura(temperatura):
    if temperatura >= 30:
        return "red"
    elif temperatura >= 20:
        return "orange"
    elif temperatura >= 10:
        return "green"
    else:
        return "deepskyblue"


def grafico_comparativo(ciudades):

    nombres = []
    medias = []
    colores = []

    for ficha in ciudades:
        media = temperatura_media(ficha)
        nombres.append(ficha["nombre"])
        medias.append(media)
        colores.append(color_temperatura(media))

    plt.figure(figsize=(10, 6))
    plt.bar(nombres, medias, color=colores)
    plt.title("Temperatura media de la semana por ciudad")
    plt.xlabel("Ciudad")
    plt.ylabel("Temperatura media (°C)")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig("comparativa.png")


def grafico_detalle(ficha):
    fechas = []
    temp_max = []
    temp_min = []
    lluvia = []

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

    figura.tight_layout()
    nombre_archivo_grafico = ficha["nombre"].lower().replace(" ", "_")
    plt.savefig(f"detalle_{nombre_archivo_grafico}.png")


def mostrar_ranking_ciudades(ciudades):
    print("\nRanking de ciudades por temperatura media de la semana")
    for posicion, ficha in enumerate(ciudades, start=1):
        minima, maxima = extremos_semana(ficha)
        nombre = ficha["nombre"].ljust(24)
        print(
            f"{posicion}. {nombre} | media: {temperatura_media(ficha)} °C | min: {minima} °C | máx: {maxima} °C | lluvia: {lluvia_total(ficha)} mm"
        )


def mostrar_busqueda_usuario(ciudad):
    texto = input(
        f"\nIntroduce el tipo de tiempo que quieres buscar en {ciudad['nombre']} (despejado, lluvia, tormenta, etc.): "
    )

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
    for nombre in ciudades_no_encontradas:
        print(f"\nAVISO: No se ha podido obtener la previsión de {nombre}")

    if len(ciudades_encontradas) == 0:
        print("\nERROR: No se encontraron ciudades")
        return []

    ordenadas = ranking(ciudades_encontradas)
    mostrar_ranking_ciudades(ordenadas)
    mostrar_busqueda_usuario(ordenadas[0])
    mostrar_resumen_ciudad(ciudades_encontradas, ordenadas, ciudades_no_encontradas)

    return ordenadas


def obtener_ciudades(nombres):
    ciudades_encontradas = []
    ciudades_no_encontradas = []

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

    print("Bienvenido al programa de previsión meteorológica")
    texto = input(
        f"Añade ciudades separadas por comas (actualmente hay {len(CIUDADES)}, máximo {MAX_CIUDADES}): "
    )
    ciudades_nuevas = normalizar_ciudades(texto)
    nombres = unir_ciudades_sin_repetir(CIUDADES, ciudades_nuevas)

    print(f"\nCiudades que se van a consultar: {nombres}")
    ciudades, no_encontradas = obtener_ciudades(nombres)
    ordenadadas = mostrar_informe(ciudades, no_encontradas)

    if len(ordenadadas) > 0:
        grafico_comparativo(ordenadadas)
        grafico_detalle(ordenadadas[0])
        plt.show()


if __name__ == "__main__":
    main()
