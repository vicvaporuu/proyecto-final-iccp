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

- Entrada inválida.`Ejemplo: c 2 3`: Falta algún dato, la acción no es `d` ni `b`, o las coordenadas no son números 
- Esa casilla no existe: La fila o la columna están fuera del tablero 
- Esa casilla ya está descubierta o tiene bandera: Intentaste descubrir una casilla que ya está abierta o marcada 

**8. Cambiar el tamaño o la dificultad**

En la primera línea de la función `main` están el número de filas, de columnas y de minas:

```python
filas, columnas, cantidad = 5, 6, 5
```

Cambia esos valores para tableros más grandes o con más minas. Con más de 10 columnas el encabezado se desalinea un poco.


**Funciones**

- `crear_tablero`: crea un tablero (lista de listas) lleno con un valor.
- `poner_minas`: coloca las minas al azar.
- `vecinas_validas`: da las casillas vecinas que existen.
- `calcular_numeros`: cuenta las minas vecinas de cada casilla.
- `mostrar`: imprime el tablero.
- `destapar`: descubre una casilla y abre las vecinas si no hay minas cerca.
- `revelar_minas`: muestra todas las minas al terminar.
- `main`: controla el juego de principio a fin.

## Contribución de cada integrante

| Integrante | Usuario de GitHub | Tareas realizadas |
|---|---|---|
| Victor Manuel Gómez Cespedes | @vicvaporuu | Revisión de código junto con comentarios, desarrollo del código, video |
| Laura Sofía Riveros Rodríguez  | @Dinamic5012 | Reporte técnico, desarrollo del código, video | 


## Referencias

- J. Gómez, A. Rodríguez, C. Cubides y C. Sierra. Universidad Nacional de Colombia. Presentaciones del curso: Estructuras Cíclicas I (mientras / hacer-mientras), Estructuras Cíclicas II (para), Estructuras de Datos I (Cadenas), Estructuras de Datos II (Listas y Tuplas), Estructuras de Datos IV (Arreglos y Matrices)


## Uso de IA

Se usó **Claude** para generar la estructura inicial del código.
