# Constantes del programa
import requests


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
        respuesta = requests.get(URL_GEOCODING, params=diccionario_parametros,timeout=10)
        if respuesta.status_code == 200:
            datos = respuesta.json()
            resultados = datos.get("results")
            if resultados:
                return resultados[0]
    except requests.RequestException:
        return None
    return None