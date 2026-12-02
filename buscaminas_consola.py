import random


def crear_tablero(filas, columnas, valor):
    tablero = []
    for i in range(filas):
        fila = []
        for j in range(columnas):
            fila.append(valor)
        tablero.append(fila)
    return tablero


def poner_minas(tablero, cantidad):
    filas = len(tablero)
    columnas = len(tablero[0])
    puestas = 0
    while puestas < cantidad:
        f = random.randint(0, filas - 1)
        c = random.randint(0, columnas - 1)
        if not tablero[f][c]:               #con == False funciona, pero con not se usa el valor de verdad directamente
            tablero[f][c] = True          # asignación, no comparación
            puestas += 1                #importante, si no, el ciclo es infinito
    return tablero


def vecinas_validas(f, c, filas, columnas):
    """Lista de tuplas (fila, columna) de las casillas vecinas que existen."""
    lista = []
    for df in range(-1, 2):
        for dc in range(-1, 2):
            if not (df == 0 and dc == 0):          # no contarse a sí misma
                nf = f + df
                nc = c + dc
                if 0 <= nf < filas and 0 <= nc < columnas:   # sin salirse del borde
                    lista.append((nf, nc))
    return lista


def calcular_numeros(minas):
    filas = len(minas)
    columnas = len(minas[0])
    numeros = crear_tablero(filas, columnas, 0)
    for f in range(filas):
        for c in range(columnas):
            for (nf, nc) in vecinas_validas(f, c, filas, columnas):
                if minas[nf][nc]:
                    numeros[f][c] += 1
    return numeros


def mostrar(visible):
    columnas = len(visible[0])
    encabezado = "   "
    for c in range(columnas):
        encabezado += str(c) + " "
    print(encabezado)
    for f in range(len(visible)):
        linea = str(f) + "  "
        for c in range(columnas):
            linea += visible[f][c] + " "
        print(linea)


def destapar(f, c, numeros, visible):
    """Descubre la casilla (f, c). Si tiene 0 vecinas, abre en cadena.
    Retorna cuántas casillas se descubrieron."""
    filas = len(numeros)
    columnas = len(numeros[0])
    pendientes = [(f, c)]
    abiertas = 0
    while len(pendientes) > 0:
        pf, pc = pendientes.pop()
        if visible[pf][pc] == "#":                 # solo si sigue tapada
            if numeros[pf][pc] == 0:
                visible[pf][pc] = " "
            else:
                visible[pf][pc] = str(numeros[pf][pc])
            abiertas += 1
            if numeros[pf][pc] == 0:               # abrir también las vecinas
                for (nf, nc) in vecinas_validas(pf, pc, filas, columnas):
                    if visible[nf][nc] == "#":
                        pendientes.append((nf, nc))
    return abiertas


def revelar_minas(minas, visible):
    for f in range(len(minas)):
        for c in range(len(minas[0])):
            if minas[f][c]:
                visible[f][c] = "*"


def main():
    filas, columnas, cantidad = 5, 6, 5
    if cantidad < 0 or cantidad >= filas * columnas or filas < 1 or columnas < 1: #esto porque no pueden haber más minas que casillas, ni menos de 0
        print("Error: parámetros inválidos")
        return
    minas = crear_tablero(filas, columnas, False)
    poner_minas(minas, cantidad)
    numeros = calcular_numeros(minas)
    visible = crear_tablero(filas, columnas, "#")

    seguras = filas * columnas - cantidad
    descubiertas = 0
    jugando = True
    
    while jugando:
        mostrar(visible)
        entrada = input("Jugada (d fila col = descubrir, b fila col = bandera): ").split()

        valida = len(entrada) == 3
        if valida:
            valida = entrada[0] in ("d", "b") and entrada[1].isdigit() and entrada[2].isdigit()
        if not valida:
            print("Entrada inválida. Ejemplo: d 2 3")
        else:
            accion = entrada[0]
            f = int(entrada[1])
            c = int(entrada[2])
            if not (0 <= f < filas and 0 <= c < columnas):
                print("Esa casilla no existe")
            elif accion == "b":
                if visible[f][c] == "#":
                    visible[f][c] = "F"
                elif visible[f][c] == "F":
                    visible[f][c] = "#"
            elif visible[f][c] != "#":
                print("Esa casilla ya está descubierta o tiene bandera")
            elif minas[f][c]:
                revelar_minas(minas, visible)
                print("¡BOOM! Perdiste")
                jugando = False
            else:
                descubiertas += destapar(f, c, numeros, visible)
                if descubiertas == seguras:
                    revelar_minas(minas, visible)
                    print("¡Ganaste!")
                    jugando = False

    mostrar(visible)

main()
