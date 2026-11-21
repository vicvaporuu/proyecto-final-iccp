"""
ia.py - Las tres inteligencias artificiales de la computadora.

La IA nunca mira el tablero del jugador directamente (eso sería trampa).
Solo conoce su propia "vista": lo que ha aprendido con sus disparos.

Vista de la IA (lista de listas, igual tamaño que el tablero):
    DESCONOCIDA "?" -> todavía no ha disparado ahí
    FALLO       "O" -> disparó y era agua
    TOCADO      "X" -> disparó y le dio a un barco que aún no se hunde
    HUNDIDO     "H" -> casilla de un barco que ya se hundió

Niveles:
    "facil"   -> dispara al azar.
    "medio"   -> "cazar y rematar": al acertar, dispara a las casillas vecinas.
    "dificil" -> mapa de calor de probabilidades: cuenta en cuántas posiciones
                 posibles cabría cada barco restante y dispara a la casilla
                 donde más barcos podrían estar.

Uso de IA: la idea del mapa de probabilidades es una técnica conocida para
este juego (ver referencias del README). El código se escribió con ayuda de
Claude (Anthropic) y fue revisado y probado por el grupo.
"""

import random

from tablero import TAMANO, FLOTA, casillas_del_barco, dentro_del_tablero

DESCONOCIDA = "?"
FALLO = "O"
TOCADO = "X"
HUNDIDO = "H"

NIVELES = ["facil", "medio", "dificil"]

# Cuánto "pesa" una posición de barco que pasa por casillas ya tocadas.
# Un número grande hace que la IA difícil remate los barcos que ya encontró.
PESO_TOCADO = 20


def crear_ia(nivel):
    """Crea el diccionario con todo lo que la IA recuerda durante la partida."""
    vista = []
    for _ in range(TAMANO):
        vista.append([DESCONOCIDA] * TAMANO)

    tamanos = []
    for _, tamano in FLOTA:
        tamanos.append(tamano)

    return {
        "nivel": nivel,
        "vista": vista,
        "objetivos": [],               # casillas pendientes por rematar (nivel medio)
        "barcos_restantes": tamanos,   # tamaños de los barcos que faltan por hundir
    }


def casillas_desconocidas(ia):
    """Lista de casillas (fila, col) donde la IA todavía no ha disparado."""
    lista = []
    for f in range(TAMANO):
        for c in range(TAMANO):
            if ia["vista"][f][c] == DESCONOCIDA:
                lista.append((f, c))
    return lista


def vecinos(fila, col):
    """Las casillas de arriba, abajo, izquierda y derecha que existen."""
    resultado = []
    for df, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        f, c = fila + df, col + dc
        if dentro_del_tablero(f, c):
            resultado.append((f, c))
    return resultado


# ---------------------------------------------------------------- nivel fácil

def disparo_facil(ia):
    """Elige cualquier casilla desconocida al azar."""
    return random.choice(casillas_desconocidas(ia))


# ---------------------------------------------------------------- nivel medio

def disparo_medio(ia):
    """
    Modo "rematar": si tiene objetivos pendientes (vecinos de un acierto),
    dispara a uno de ellos.
    Modo "cazar": si no, dispara al azar, pero solo a casillas tipo tablero
    de ajedrez ((fila + col) par). Como el barco más pequeño mide 2, siempre
    ocupa al menos una casilla de ese patrón, así que no se pierde ninguno.
    """
    while ia["objetivos"]:
        f, c = ia["objetivos"].pop()
        if ia["vista"][f][c] == DESCONOCIDA:
            return (f, c)

    desconocidas = casillas_desconocidas(ia)
    patron = [(f, c) for (f, c) in desconocidas if (f + c) % 2 == 0]
    if patron:
        return random.choice(patron)
    return random.choice(desconocidas)


# -------------------------------------------------------------- nivel difícil

def calcular_mapa_calor(ia):
    """
    Devuelve una lista de listas de números: cuanto más alto el número,
    más probable es que haya un barco en esa casilla.

    Para cada barco que falta por hundir, prueba TODAS las posiciones
    (horizontal y vertical) y descarta las que pasan por agua conocida o por
    barcos ya hundidos. Cada posición válida suma puntos a sus casillas
    desconocidas. Si la posición pasa por casillas tocadas, suma mucho más,
    porque es muy probable que el resto del barco esté ahí.
    """
    mapa = []
    for _ in range(TAMANO):
        mapa.append([0] * TAMANO)

    vista = ia["vista"]
    for tamano in ia["barcos_restantes"]:
        for f in range(TAMANO):
            for c in range(TAMANO):
                for horizontal in [True, False]:
                    casillas = casillas_del_barco(f, c, tamano, horizontal)

                    valida = True
                    tocadas = 0
                    for (cf, cc) in casillas:
                        if not dentro_del_tablero(cf, cc):
                            valida = False
                            break
                        if vista[cf][cc] == FALLO or vista[cf][cc] == HUNDIDO:
                            valida = False
                            break
                        if vista[cf][cc] == TOCADO:
                            tocadas += 1

                    if not valida:
                        continue

                    peso = 1 + PESO_TOCADO * tocadas
                    for (cf, cc) in casillas:
                        if vista[cf][cc] == DESCONOCIDA:
                            mapa[cf][cc] += peso
    return mapa


def disparo_dificil(ia):
    """Dispara a la casilla desconocida con el valor más alto del mapa de calor."""
    mapa = calcular_mapa_calor(ia)
    mejor_valor = -1
    mejores = []
    for (f, c) in casillas_desconocidas(ia):
        if mapa[f][c] > mejor_valor:
            mejor_valor = mapa[f][c]
            mejores = [(f, c)]
        elif mapa[f][c] == mejor_valor:
            mejores.append((f, c))
    # Si hay empate entre varias casillas, se elige una al azar.
    return random.choice(mejores)


# ------------------------------------------------------- funciones generales

def elegir_disparo(ia):
    """Elige la casilla a disparar según el nivel de la IA."""
    if ia["nivel"] == "facil":
        return disparo_facil(ia)
    if ia["nivel"] == "medio":
        return disparo_medio(ia)
    return disparo_dificil(ia)


def registrar_resultado(ia, fila, col, resultado, barco):
    """
    Actualiza lo que la IA sabe después de disparar.
    'resultado' y 'barco' son lo que devolvió tablero.disparar().
    """
    vista = ia["vista"]

    if resultado == "agua":
        vista[fila][col] = FALLO

    elif resultado == "tocado":
        vista[fila][col] = TOCADO
        # Las casillas vecinas pasan a ser objetivos para rematar.
        for (f, c) in vecinos(fila, col):
            if vista[f][c] == DESCONOCIDA:
                ia["objetivos"].append((f, c))

    elif resultado == "hundido":
        # Al hundir un barco, el juego anuncia cuál fue, así que la IA marca
        # todas sus casillas como hundidas y lo quita de los barcos restantes.
        for (f, c) in barco["casillas"]:
            vista[f][c] = HUNDIDO
        ia["barcos_restantes"].remove(barco["tamano"])
        # Solo se conservan los objetivos vecinos de algún tocado que quede.
        nuevos = []
        for (f, c) in ia["objetivos"]:
            for (vf, vc) in vecinos(f, c):
                if vista[vf][vc] == TOCADO:
                    nuevos.append((f, c))
                    break
        ia["objetivos"] = nuevos
