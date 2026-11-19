"""
tablero.py - Lógica del tablero de Batalla Naval.

Aquí está todo lo que tiene que ver con el tablero: crearlo, colocar barcos,
disparar y saber si un jugador ya perdió. Este archivo NO sabe nada de la
interfaz gráfica; solo usa listas, diccionarios y funciones.

Representación:
- El tablero es una lista de listas de TAMANO x TAMANO casillas.
  Cada casilla es un texto de un carácter:
    AGUA    "~"  -> casilla vacía, nadie ha disparado
    BARCO   "B"  -> hay un barco, nadie ha disparado
    TOCADO  "X"  -> había un barco y le dispararon
    FALLO   "O"  -> era agua y le dispararon
- Cada barco es un diccionario:
    {"nombre": "Crucero", "tamano": 3, "casillas": [(f, c), ...], "impactos": 0}

Uso de IA: la estructura inicial de este archivo se generó con ayuda de
Claude (Anthropic) y fue revisada y probada por el grupo.
"""

import random

TAMANO = 10  # el tablero es de 10 x 10

AGUA = "~"
BARCO = "B"
TOCADO = "X"
FALLO = "O"

# Flota estándar: (nombre, tamaño). Total = 17 casillas con barco.
FLOTA = [
    ("Portaaviones", 5),
    ("Acorazado", 4),
    ("Crucero", 3),
    ("Submarino", 3),
    ("Destructor", 2),
]


def crear_tablero():
    """Devuelve un tablero nuevo lleno de agua (lista de listas)."""
    tablero = []
    for _ in range(TAMANO):
        fila = [AGUA] * TAMANO
        tablero.append(fila)
    return tablero


def crear_jugador():
    """Un jugador es un diccionario con su tablero y su lista de barcos."""
    return {"tablero": crear_tablero(), "barcos": []}


def casillas_del_barco(fila, col, tamano, horizontal):
    """
    Calcula las casillas que ocuparía un barco que empieza en (fila, col).
    Si es horizontal avanza por columnas; si no, avanza por filas.
    """
    casillas = []
    for i in range(tamano):
        if horizontal:
            casillas.append((fila, col + i))
        else:
            casillas.append((fila + i, col))
    return casillas


def dentro_del_tablero(fila, col):
    """True si la casilla (fila, col) existe en el tablero."""
    return 0 <= fila < TAMANO and 0 <= col < TAMANO


def puede_colocar(tablero, fila, col, tamano, horizontal):
    """
    Revisa si un barco cabe en esa posición: todas sus casillas deben estar
    dentro del tablero y ser agua (no se permiten barcos encimados).
    """
    for f, c in casillas_del_barco(fila, col, tamano, horizontal):
        if not dentro_del_tablero(f, c):
            return False
        if tablero[f][c] != AGUA:
            return False
    return True


def colocar_barco(jugador, nombre, tamano, fila, col, horizontal):
    """
    Coloca un barco en el tablero del jugador si es posible.
    Devuelve True si lo colocó y False si no cabía.
    """
    tablero = jugador["tablero"]
    if not puede_colocar(tablero, fila, col, tamano, horizontal):
        return False

    casillas = casillas_del_barco(fila, col, tamano, horizontal)
    for f, c in casillas:
        tablero[f][c] = BARCO

    barco = {"nombre": nombre, "tamano": tamano, "casillas": casillas, "impactos": 0}
    jugador["barcos"].append(barco)
    return True


def colocar_flota_aleatoria(jugador):
    """
    Coloca todos los barcos de FLOTA en posiciones al azar.
    Para cada barco prueba posiciones aleatorias hasta encontrar una válida.
    """
    for nombre, tamano in FLOTA:
        colocado = False
        while not colocado:
            fila = random.randint(0, TAMANO - 1)
            col = random.randint(0, TAMANO - 1)
            horizontal = random.choice([True, False])
            colocado = colocar_barco(jugador, nombre, tamano, fila, col, horizontal)


def buscar_barco(jugador, fila, col):
    """Devuelve el barco que ocupa la casilla (fila, col), o None si no hay."""
    for barco in jugador["barcos"]:
        if (fila, col) in barco["casillas"]:
            return barco
    return None


def esta_hundido(barco):
    """Un barco está hundido cuando recibió tantos impactos como su tamaño."""
    return barco["impactos"] >= barco["tamano"]


def disparar(jugador, fila, col):
    """
    Dispara a la casilla (fila, col) del tablero del jugador.

    Devuelve una tupla (resultado, barco):
      ("repetido", None) -> ya se había disparado ahí
      ("agua", None)     -> no había barco
      ("tocado", barco)  -> le dio a un barco que sigue a flote
      ("hundido", barco) -> le dio a un barco y lo hundió
    """
    tablero = jugador["tablero"]
    casilla = tablero[fila][col]

    if casilla == TOCADO or casilla == FALLO:
        return ("repetido", None)

    if casilla == AGUA:
        tablero[fila][col] = FALLO
        return ("agua", None)

    # Si no era agua ni repetido, entonces había un barco.
    tablero[fila][col] = TOCADO
    barco = buscar_barco(jugador, fila, col)
    barco["impactos"] += 1
    if esta_hundido(barco):
        return ("hundido", barco)
    return ("tocado", barco)


def flota_hundida(jugador):
    """True si todos los barcos del jugador están hundidos (perdió)."""
    for barco in jugador["barcos"]:
        if not esta_hundido(barco):
            return False
    return True


def barcos_a_flote(jugador):
    """Cuenta cuántos barcos del jugador siguen sin hundirse."""
    contador = 0
    for barco in jugador["barcos"]:
        if not esta_hundido(barco):
            contador += 1
    return contador


def imprimir_tablero(tablero, ocultar_barcos=False):
    """Muestra el tablero en consola (útil para depurar y para las pruebas)."""
    print("   " + " ".join(str(c) for c in range(TAMANO)))
    for f in range(TAMANO):
        fila_texto = []
        for c in range(TAMANO):
            casilla = tablero[f][c]
            if ocultar_barcos and casilla == BARCO:
                casilla = AGUA
            fila_texto.append(casilla)
        print(f"{f:2} " + " ".join(fila_texto))
