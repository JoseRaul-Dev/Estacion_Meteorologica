# Estación meteorológica
Aplicación de consola desarrollada en Python que consulta la previsión meteorológica de los próximos 7 días mediante la API de **Open-Meteo**, genera un informe detallado y crea gráficos con **Matplotlib**.

## Descripción
El programa parte de una lista inicial de cinco ciudades (Santiago de Compostela, Madrid, Barcelona, Sevilla y Bilbao) y permite al usuario añadir ciudades adicionales hasta un máximo de ocho.
Al finalizar la consulta, el programa muestra un informe por consola y genera dos gráficos en formato PNG:
- Un gráfico comparativo (`comparativa.png`) con la temperatura media semanal de todas las ciudades obtenidas.
- Un gráfico de detalle (`detalle_<ciudad>.png`) con las temperaturas máximas, mínimas y precipitaciones diarias de la ciudad más cálida.

## Funcionalidades
- Solicitud de ciudades adicionales separadas por comas con un límite máximo de 8 ciudades.
- Normalización de los nombres introducidos y eliminación de duplicados.
- Búsqueda de coordenadas geográficas y descarga de la previsión de 7 días mediante `requests` y la API de Open-Meteo.
- Cálculo de la temperatura media semanal, temperaturas extremas (mínima y máxima), lluvia total y día más lluvioso.
- Ranking de ciudades ordenadas de mayor a menor temperatura media.
- Búsqueda por texto del estado del tiempo en la ciudad más cálida.
- Resumen final con la ciudad más cálida, la más fría, la más lluviosa y la agrupación de fechas por estado del tiempo.
- Generación y guardado automático de gráficos comparativos y de detalle con `matplotlib`.
- Control de errores de conexión y aviso de ciudades no encontradas sin interrumpir la ejecución.

## Autor
**Realizado por José Raúl Álvarez**