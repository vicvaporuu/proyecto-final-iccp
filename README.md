# Buscaminas en consola 

Juego de Buscaminas hecho en Python que se juega en la consola. El jugador descubre casillas de un tablero en el que hay minas escondidas al azar. Gana si descubre todas las casillas seguras y pierde si descubre una mina, junto con la posibilidad de marcar banderas en casillas en donde podrian estar las minas.

## Cómo ejecutarlo

1. Instalar Python 3.10 o superior. Para verificar la versión:

   - Windows:
     ```bash
     python --version
     ```
   - Linux / macOS:
     ```bash
     python3 --version
     ```

2. Ejecutar el juego

    ```bash
     python buscaminas_consola.py
     ```


## Cómo se juega

**1. Ejecutar el juego**

Especificado anteriormente

**2. Leer el tablero**

Al empezar, todas las casillas están tapadas. Las filas y las columnas se numeran desde 0:

```
   0 1 2 3 4 5 
0  # # # # # # 
1  # # # # # # 
2  # # # # # # 
3  # # # # # # 
4  # # # # # # 
```

| Símbolo | Significado |
|---|---|
| `#` | Casilla tapada |
| `F` | Casilla marcada con bandera |
| `1` a `8` | Casilla descubierta: cantidad de minas en las casillas vecinas (incluidas las diagonales) |
| (espacio) | Casilla descubierta sin minas alrededor |
| `*` | Mina (solo se muestran al terminar la partida) |

**3. Escribir una jugada**

Cada turno el programa pide una jugada con el formato `acción fila columna`, separados por espacios:

| Jugada | Qué hace |
|---|---|
| `d 2 3` | **Descubre** la casilla de la fila 2, columna 3 |
| `b 0 1` | Pone una **bandera** en la fila 0, columna 1. Si ya tenía bandera, la quita |

Una casilla con bandera no se puede descubrir hasta que se le quite la bandera.

**4. Ejemplo de una partida**

```
Jugada (d fila col = descubrir, b fila col = bandera): d 4 3
   0 1 2 3 4 5 
0  # # # # # # 
1  # # # # # # 
2  # # # # # # 
3  # # 1 1 1 # 
4  # # 1   1 # 
```

Si descubres una casilla sin minas alrededor, se abren solas todas las vecinas, y si alguna de ellas también tiene 0, se sigue abriendo en cadena. En el ejemplo, la casilla (4, 3) estaba vacía y por eso aparecieron los números que la rodean.

**5. Estrategia básica**

- Un `1` en una casilla significa que **exactamente una** de sus vecinas tapadas tiene mina.
- Si una casilla muestra un número y tiene justo esa cantidad de vecinas tapadas, todas esas vecinas son minas: márcalas con `F`.
- Si ya marcaste todas las minas de un número, el resto de sus vecinas tapadas son seguras y puedes descubrirlas.

**6. Fin del juego**

- **Ganas** cuando descubres todas las casillas que no tienen mina. Se muestra `¡Ganaste!` y todas las minas aparecen como `*`.
- **Pierdes** si descubres una casilla con mina. Se muestra `¡BOOM! Perdiste` y el tablero con todas las minas.

**7. Mensajes de error**

| Mensaje | Causa |
|---|---|
| `Entrada inválida. Ejemplo: c 2 3` | Falta algún dato, la acción no es `d` ni `b`, o las coordenadas no son números |
| `Esa casilla no existe` | La fila o la columna están fuera del tablero |
| `Esa casilla ya está descubierta o tiene bandera` | Intentaste descubrir una casilla que ya está abierta o marcada |

**8. Cambiar el tamaño o la dificultad**

En la primera línea de la función `main` están el número de filas, de columnas y de minas:

```python
filas, columnas, cantidad = 5, 6, 5
```

Cambia esos valores para tableros más grandes o con más minas. Con más de 10 columnas el encabezado se desalinea un poco.

## Requisitos del enunciado

**Requisitos funcionales**
- Juego de Buscaminas que se ejecuta completamente en la terminal, sin librerías gráficas.
- Tablero rectangular con minas ubicadas al azar (por defecto 5 filas × 6 columnas y 5 minas, configurable en `main`).
- El jugador descubre casillas con `d fila columna` y marca o desmarca banderas con `b fila columna` (coordenadas desde 0).
- Cada casilla descubierta muestra el número de minas vecinas. Las casillas con 0 minas alrededor se abren automáticamente en cadena.
- El juego termina con **derrota** si se descubre una mina y con **victoria** si se descubren todas las casillas seguras. En ambos casos se muestran todas las minas (`*`).
- Las entradas inválidas (formato incorrecto, casilla fuera del tablero, casilla ya descubierta) se rechazan sin que el programa se detenga.

**Requisitos de programación**
- Uso de listas anidadas para representar los tableros y de tuplas para las coordenadas.
- Uso de ciclos `for` (anidados) y `while`, y de una variable bandera para el ciclo principal.
- Descomposición en funciones con parámetros y valores de retorno.
- Manejo de cadenas para leer la jugada (`split`, `int`) y para dibujar el tablero (concatenación).

## Estructura

**Archivo:** `buscaminas.py` (único archivo). Se ejecuta con `python buscaminas.py`.

**Estructuras de datos** (tres listas de listas del mismo tamaño):

| Tablero | Contenido | Quién lo crea |
|---|---|---|
| `minas` | `True` si hay mina, `False` si no | `crear_tablero` + `poner_minas` |
| `numeros` | cantidad de minas vecinas (0 a 8) | `calcular_numeros` |
| `visible` | lo que ve el jugador: `#` tapada, `F` bandera, número, espacio vacío o `*` | `crear_tablero` |

**Funciones**

| Función | Qué hace |
|---|---|
| `crear_tablero(filas, columnas, valor)` | Construye una lista de listas llena con `valor` |
| `poner_minas(tablero, cantidad)` | Sortea posiciones con `random.randint` hasta colocar `cantidad` minas sin repetir |
| `vecinas_validas(f, c, filas, columnas)` | Retorna la lista de tuplas `(fila, columna)` de las vecinas que están dentro del tablero |
| `calcular_numeros(minas)` | Retorna el tablero con el número de minas vecinas de cada casilla |
| `mostrar(visible)` | Imprime el tablero con encabezado de columnas y número de fila |
| `destapar(f, c, numeros, visible)` | Descubre una casilla y abre en cadena las vecinas de las casillas con 0. Retorna cuántas abrió |
| `revelar_minas(minas, visible)` | Muestra todas las minas al terminar la partida |
| `main()` | Ciclo principal del juego: lee la jugada, la valida, la aplica y revisa victoria o derrota |

**Flujo del programa**
1. `main` crea los tableros, coloca las minas y calcula los números.
2. Ciclo `while jugando`: mostrar tablero → leer jugada → validar → aplicar.
3. Si la casilla tiene mina, se pierde. Si es segura, `destapar` la abre y se suma al contador `descubiertas`.
4. Se gana cuando `descubiertas` es igual al total de casillas menos las minas.

## Referencias

- J. Gómez, A. Rodríguez, C. Cubides y C. Sierra. Universidad Nacional de Colombia. Presentaciones del curso: Estructuras Cíclicas I (mientras / hacer-mientras), Estructuras Cíclicas II (para), Estructuras de Datos I (Cadenas), Estructuras de Datos II (Listas y Tuplas), Estructuras de Datos IV (Arreglos y Matrices)


## Uso de IA

Se usó **Claude** para generar la estructura inicial del código.
