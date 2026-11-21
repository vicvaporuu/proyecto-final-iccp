"""
estadisticas.py - Guardado de partidas, simulación de las IAs y gráficas.

- Las partidas jugadas se guardan en datos/estadisticas.json, así se
  conservan aunque se cierre el programa.
- La simulación pone a cada IA a jugar sola muchas veces contra flotas
  aleatorias y cuenta cuántos disparos necesita para ganar.
- Con esos datos se genera una gráfica (PNG) que compara los tres niveles.

También se puede ejecutar solo, desde la consola:
    python estadisticas.py

Uso de IA: código escrito con ayuda de Claude (Anthropic), revisado y probado
por el grupo. La gráfica usa matplotlib (ver referencias del README).
"""

import json
import os
from datetime import datetime

import matplotlib
matplotlib.use("Agg")  # dibuja en archivos, sin abrir ventanas propias
import matplotlib.pyplot as plt

import ia as modulo_ia
from tablero import crear_jugador, colocar_flota_aleatoria, disparar, flota_hundida

CARPETA_DATOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos")
RUTA_ESTADISTICAS = os.path.join(CARPETA_DATOS, "estadisticas.json")
RUTA_GRAFICA = os.path.join(CARPETA_DATOS, "comparacion_ias.png")

NOMBRES_NIVEL = {"facil": "Fácil", "medio": "Medio", "dificil": "Difícil"}


# ----------------------------------------------------- partidas del jugador

def cargar_estadisticas():
    """Lee el archivo JSON. Si no existe o está dañado, empieza vacío."""
    if not os.path.exists(RUTA_ESTADISTICAS):
        return {"partidas": []}
    try:
        with open(RUTA_ESTADISTICAS, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except (json.JSONDecodeError, OSError):
        return {"partidas": []}


def guardar_estadisticas(datos):
    """Escribe el diccionario de estadísticas en el archivo JSON."""
    os.makedirs(CARPETA_DATOS, exist_ok=True)
    with open(RUTA_ESTADISTICAS, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)


def registrar_partida(nivel, gano_jugador, disparos, aciertos):
    """Agrega una partida terminada al historial y lo guarda."""
    datos = cargar_estadisticas()
    datos["partidas"].append({
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "nivel": nivel,
        "gano_jugador": gano_jugador,
        "disparos": disparos,
        "aciertos": aciertos,
    })
    guardar_estadisticas(datos)


def resumen_por_nivel(datos):
    """
    Calcula, para cada nivel: partidas jugadas, ganadas y precisión del
    jugador (aciertos / disparos, en porcentaje).
    """
    resumen = {}
    for nivel in modulo_ia.NIVELES:
        resumen[nivel] = {"jugadas": 0, "ganadas": 0, "disparos": 0, "aciertos": 0}

    for partida in datos["partidas"]:
        r = resumen[partida["nivel"]]
        r["jugadas"] += 1
        if partida["gano_jugador"]:
            r["ganadas"] += 1
        r["disparos"] += partida["disparos"]
        r["aciertos"] += partida["aciertos"]

    for nivel in resumen:
        r = resumen[nivel]
        if r["disparos"] > 0:
            r["precision"] = round(100 * r["aciertos"] / r["disparos"], 1)
        else:
            r["precision"] = 0.0
    return resumen


# ------------------------------------------------------------- simulación

def simular_partida(nivel):
    """
    La IA juega sola contra una flota colocada al azar.
    Devuelve cuántos disparos necesitó para hundir todos los barcos.
    """
    objetivo = crear_jugador()
    colocar_flota_aleatoria(objetivo)
    cerebro = modulo_ia.crear_ia(nivel)

    disparos = 0
    while not flota_hundida(objetivo):
        fila, col = modulo_ia.elegir_disparo(cerebro)
        resultado, barco = disparar(objetivo, fila, col)
        modulo_ia.registrar_resultado(cerebro, fila, col, resultado, barco)
        disparos += 1
    return disparos


def simular_niveles(cantidad):
    """Simula 'cantidad' partidas por nivel. Devuelve {nivel: [disparos, ...]}."""
    resultados = {}
    for nivel in modulo_ia.NIVELES:
        lista = []
        for _ in range(cantidad):
            lista.append(simular_partida(nivel))
        resultados[nivel] = lista
    return resultados


def promedio(lista):
    """Promedio de una lista de números."""
    return sum(lista) / len(lista)


def graficar_simulacion(resultados, ruta=RUTA_GRAFICA):
    """
    Genera un histograma por nivel con la cantidad de disparos necesarios y
    marca el promedio. Guarda la imagen en 'ruta' y la devuelve.
    """
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    colores = {"facil": "#4caf50", "medio": "#ff9800", "dificil": "#e53935"}

    figura, eje = plt.subplots(figsize=(8, 4.5), dpi=100)
    for nivel, disparos in resultados.items():
        prom = promedio(disparos)
        etiqueta = f"{NOMBRES_NIVEL[nivel]} (promedio {prom:.1f})"
        eje.hist(disparos, bins=range(17, 104, 3), alpha=0.6,
                 color=colores[nivel], label=etiqueta)
        eje.axvline(prom, color=colores[nivel], linestyle="--", linewidth=2)

    cantidad = len(next(iter(resultados.values())))
    eje.set_title(f"¿Cuántos disparos necesita cada IA para ganar? ({cantidad} partidas por nivel)")
    eje.set_xlabel("Disparos hasta hundir toda la flota (mínimo posible: 17)")
    eje.set_ylabel("Número de partidas")
    eje.legend()
    figura.tight_layout()
    figura.savefig(ruta)
    plt.close(figura)
    return ruta


# ---------------------------------------------- ejecución desde la consola

if __name__ == "__main__":
    texto = input("¿Cuántas partidas simular por nivel? (ej. 200): ")
    try:
        cantidad = int(texto)
    except ValueError:
        cantidad = 200
    if cantidad < 1:
        cantidad = 200

    print("Simulando... (el nivel difícil es el más lento)")
    resultados = simular_niveles(cantidad)
    for nivel, disparos in resultados.items():
        print(f"{NOMBRES_NIVEL[nivel]:8}: promedio {promedio(disparos):.1f} disparos, "
              f"mejor {min(disparos)}, peor {max(disparos)}")
    print("Gráfica guardada en:", graficar_simulacion(resultados))
