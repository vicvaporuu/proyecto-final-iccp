# Batalla Naval contra una computadora que piensa

Programa basado en el juego de mesa "Batalla Naval", con interfaz gráfica (Pygame), en el que juegas contra la computadora, que tiene tres niveles de inteligencia. También contiene estadísticas de las partidas anteriores y una sección donde se pueden visualizar las aproximaciones de movimientos de la computadora.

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

2. (Recomendado) Crear y activar un entorno virtual. En algunas distribuciones de Linux es obligatorio, porque `pip` no permite instalar paquetes de forma global.

   - Windows:
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
   - Linux / macOS:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. Instalar las librerías:
   ```bash
   python -m pip install -r requirements.txt
   ```

4. Jugar:
   ```bash
   python main.py
   ```

5. (Opcional) Correr las pruebas automáticas:
   ```bash
   python pruebas.py
   ```

6. (Opcional) Simular las IAs desde la consola y generar la gráfica:
   ```bash
   python estadisticas.py
   ```

> Con el entorno virtual activado (se ve `(venv)` en la terminal), el comando `python` funciona también en Linux. Si abres una terminal nueva, hay que volver a activarlo.

## Cómo se juega

1. Si es tu primera vez, entra a **Cómo jugar** (tutorial). Luego elige el nivel de la IA.
2. **Ubica tu flota.** Con clic izquierdo colocas el barco y con clic derecho (o la tecla `R`) lo giras. El botón **Aleatorio** coloca los barcos que te falten.
3. **Batalla.** Haz clic en el tablero enemigo para disparar. Después dispara la computadora; su último disparo se marca en amarillo.
4. Con la tecla `M`, o el botón, ves el mapa de calor de la IA sobre tu tablero.
5. Ficha blanca = agua, ficha roja = tocado. Los barcos hundidos aparecen en rojo oscuro.
6. La tecla `S` activa o silencia el sonido.
7. Al terminar, la partida se guarda en `datos/estadisticas.json`.

## Requisitos del enunciado

| Requisito | Dónde se cumple |
|---|---|
| Recibe datos del usuario | Clics para ubicar barcos y disparar, teclas, elección de nivel |
| Al menos 3 funciones propias | Más de 40, repartidas en `tablero.py`, `ia.py`, `estadisticas.py` e `interfaz.py` |
| Muestra o guarda resultados | Interfaz gráfica, historial en archivo JSON y gráfica PNG con matplotlib |

## Estructura

```
proyecto iccp/
├── main.py            ← punto de entrada
├── tablero.py         ← reglas: tablero, barcos, disparos, quién perdió
├── ia.py              ← las 3 IAs y el mapa de calor
├── estadisticas.py    ← guardar partidas, simulación y gráfica
├── interfaz.py        ← todo lo visual (Pygame): pantallas, tutorial, barcos y fichas
├── sonidos.py         ← efectos de sonido generados con matemáticas (sin archivos de audio)
├── pruebas.py         ← pruebas automáticas de la lógica
├── requirements.txt   ← librerías necesarias (pygame-ce, matplotlib)
└── datos/             ← estadisticas.json y comparacion_ias.png (se crean solos)
```

La lógica (`tablero.py`, `ia.py`) **no depende** de la interfaz, así que se puede probar y explicar por separado.

## Las tres IAs

| Nivel | Estrategia | Disparos promedio para ganar* |
|---|---|---|
| Fácil | Dispara al azar | ~94 |
| Medio | Cazar y rematar: busca en patrón de tablero de ajedrez y, al acertar, dispara a las casillas vecinas | ~55 |
| Difícil | Mapa de probabilidades: para cada barco que falta, cuenta en cuántas posiciones podría estar y dispara a la casilla más probable | ~46 |

\* Valores obtenidos en la simulación. Usa el botón **Comparar las IAs** para generarlos de nuevo.

## Referencias

- Documentación de pygame-ce: https://pyga.me/docs/
- Documentación de matplotlib: https://matplotlib.org/stable/
- Documentación de Python, módulos `random` y `json`: https://docs.python.org/3/
- Estrategia de densidad de probabilidad para Batalla Naval: Nick Berry, *"Battleship"*, DataGenetics (2011). http://www.datagenetics.com/blog/december32011/

## Uso de IA

Se usó **Claude** para generar la estructura inicial del código.
