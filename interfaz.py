"""
interfaz.py - Interfaz gráfica del juego con Pygame.

Este archivo solo DIBUJA y RECIBE CLICS. Toda la lógica del juego está en
tablero.py, ia.py y estadisticas.py; aquí solo se llaman sus funciones.

Pantallas del juego (se guardan en estado["pantalla"]):
    "menu"          -> elegir nivel, ver estadísticas o simular
    "colocar"       -> el jugador ubica sus barcos con el mouse
    "batalla"       -> turnos de disparo jugador vs computadora
    "fin"           -> resultado de la partida
    "estadisticas"  -> historial guardado en archivo
    "simulacion"    -> gráfica que compara las tres IAs
    "tutorial"      -> páginas que explican cómo jugar

Uso de IA: la estructura de la interfaz se generó con ayuda de Claude
(Anthropic) y fue revisada, modificada y probada por el grupo.
Documentación consultada: https://pyga.me/docs/ (pygame-ce).
"""

import random

import pygame

import tablero as tb
import ia as modulo_ia
import estadisticas as est
import sonidos as snd

# ----------------------------------------------------------- configuración

ANCHO, ALTO = 1100, 720
CELDA = 40
TABLERO_PX = CELDA * tb.TAMANO
ORIGEN_IZQ = (70, 120)    # tablero del jugador
ORIGEN_DER = (630, 120)   # tablero enemigo
LETRAS = "ABCDEFGHIJ"
RETRASO_IA = 700          # milisegundos que "piensa" la computadora
PARTIDAS_SIMULACION = 100

# Colores (R, G, B)
FONDO = (12, 28, 54)
MAR = (30, 90, 150)
MAR_OSCURO = (22, 70, 120)
LINEA = (70, 130, 190)
BARCO_COLOR = (150, 155, 165)
TOCADO_COLOR = (230, 60, 50)
HUNDIDO_COLOR = (120, 20, 20)
FALLO_COLOR = (230, 240, 250)
TEXTO = (235, 240, 245)
TEXTO_SUAVE = (150, 170, 195)
AMARILLO = (255, 210, 60)
VERDE = (80, 200, 120)
ROJO = (230, 80, 80)
BOTON = (40, 110, 180)
BOTON_ENCIMA = (60, 140, 215)

NOMBRES_NIVEL = est.NOMBRES_NIVEL


# ------------------------------------------------------- ayudas de dibujo

_fuentes = {}  # guarda las fuentes ya creadas, porque crearlas es lento


def fuente(tamano, negrita=False):
    """Devuelve una fuente del sistema (o la de Pygame si no existe)."""
    clave = (tamano, negrita)
    if clave not in _fuentes:
        _fuentes[clave] = pygame.font.SysFont("segoeui,arial", tamano, bold=negrita)
    return _fuentes[clave]


def escribir(pantalla, texto, pos, tamano=20, color=TEXTO, centrado=False, negrita=False):
    """Escribe un texto en la pantalla. Si 'centrado', pos es el centro."""
    superficie = fuente(tamano, negrita).render(texto, True, color)
    rect = superficie.get_rect()
    if centrado:
        rect.center = pos
    else:
        rect.topleft = pos
    pantalla.blit(superficie, rect)


def boton(pantalla, texto, rect, botones, accion):
    """
    Dibuja un botón y lo registra en la lista 'botones' como (rect, accion),
    para saber luego qué hacer si el usuario hace clic sobre él.
    """
    rect = pygame.Rect(rect)
    encima = rect.collidepoint(pygame.mouse.get_pos())
    pygame.draw.rect(pantalla, BOTON_ENCIMA if encima else BOTON, rect, border_radius=8)
    escribir(pantalla, texto, rect.center, 20, centrado=True, negrita=True)
    botones.append((rect, accion))


def rect_celda(origen, fila, col):
    """Rectángulo en pantalla de la casilla (fila, col) de un tablero."""
    x0, y0 = origen
    return pygame.Rect(x0 + col * CELDA, y0 + fila * CELDA, CELDA, CELDA)


def celda_en_posicion(origen, pos):
    """Convierte la posición del mouse en (fila, col), o None si está afuera."""
    x0, y0 = origen
    x, y = pos
    col = (x - x0) // CELDA
    fila = (y - y0) // CELDA
    if tb.dentro_del_tablero(fila, col):
        return (fila, col)
    return None


def nombre_casilla(fila, col):
    """Nombre tipo 'C7' para mostrar en los mensajes."""
    return f"{LETRAS[fila]}{col + 1}"


def dibujar_cuadricula(pantalla, origen, titulo):
    """Dibuja el mar, las líneas, las letras/números y el título del tablero."""
    x0, y0 = origen
    escribir(pantalla, titulo, (x0 + TABLERO_PX // 2, y0 - 55), 24, centrado=True, negrita=True)
    for f in range(tb.TAMANO):
        for c in range(tb.TAMANO):
            color = MAR if (f + c) % 2 == 0 else MAR_OSCURO
            pygame.draw.rect(pantalla, color, rect_celda(origen, f, c))
    for i in range(tb.TAMANO + 1):
        pygame.draw.line(pantalla, LINEA, (x0 + i * CELDA, y0), (x0 + i * CELDA, y0 + TABLERO_PX))
        pygame.draw.line(pantalla, LINEA, (x0, y0 + i * CELDA), (x0 + TABLERO_PX, y0 + i * CELDA))
    for i in range(tb.TAMANO):
        escribir(pantalla, str(i + 1), (x0 + i * CELDA + CELDA // 2, y0 - 14), 16, TEXTO_SUAVE, True)
        escribir(pantalla, LETRAS[i], (x0 - 16, y0 + i * CELDA + CELDA // 2), 16, TEXTO_SUAVE, True)


def dibujar_barco(pantalla, origen, casillas, hundido=False):
    """
    Dibuja un barco como un modelo visto desde arriba: casco con proa en
    punta, puente de mando en el centro y torretas en los extremos.

    Se trabaja con dos medidas: 'u' avanza a lo largo del barco y 'v' a lo
    ancho. La función punto(u, v) las convierte en coordenadas de pantalla,
    así el mismo dibujo sirve para barcos horizontales y verticales.
    """
    f0, c0 = casillas[0]
    horizontal = len(casillas) > 1 and casillas[1][0] == f0
    largo = len(casillas) * CELDA - 8   # el barco deja 4 px libres en cada punta
    ancho = CELDA - 12
    x0, y0 = rect_celda(origen, f0, c0).topleft
    x0, y0 = x0 + (4 if horizontal else 6), y0 + (6 if horizontal else 4)

    def punto(u, v):
        if horizontal:
            return (x0 + u, y0 + v)
        return (x0 + v, y0 + u)

    casco = (95, 25, 25) if hundido else BARCO_COLOR
    borde = (60, 10, 10) if hundido else (85, 90, 100)
    cubierta = (140, 45, 45) if hundido else (185, 190, 198)

    # Casco: popa recta (u = 0) y proa en punta (u = largo).
    contorno = [punto(0, 5), punto(5, 0), punto(largo - 16, 0), punto(largo, ancho / 2),
                punto(largo - 16, ancho), punto(5, ancho), punto(0, ancho - 5)]
    pygame.draw.polygon(pantalla, casco, contorno)
    pygame.draw.polygon(pantalla, borde, contorno, 2)

    # Puente de mando: un rectángulo más claro en el centro del barco.
    medio = largo / 2
    puente = [punto(medio - largo * 0.15, ancho * 0.28), punto(medio + largo * 0.15, ancho * 0.28),
              punto(medio + largo * 0.15, ancho * 0.72), punto(medio - largo * 0.15, ancho * 0.72)]
    pygame.draw.polygon(pantalla, cubierta, puente)
    pygame.draw.polygon(pantalla, borde, puente, 1)

    # Torretas: un círculo cerca de cada extremo.
    for u in (CELDA * 0.45, largo - CELDA * 0.65):
        pygame.draw.circle(pantalla, cubierta, punto(u, ancho / 2), 5)
        pygame.draw.circle(pantalla, borde, punto(u, ancho / 2), 5, 1)


def dibujar_ficha(pantalla, centro, color):
    """
    Dibuja una ficha (clavija) vista desde arriba, como en el juego de mesa:
    sombra, cuerpo, borde oscuro y un brillo pequeño arriba a la izquierda.
    """
    x, y = centro
    oscuro = (color[0] // 2, color[1] // 2, color[2] // 2)
    pygame.draw.circle(pantalla, (10, 20, 35), (x + 2, y + 3), 10)   # sombra
    pygame.draw.circle(pantalla, color, (x, y), 10)                  # cuerpo
    pygame.draw.circle(pantalla, oscuro, (x, y), 10, 2)              # borde
    pygame.draw.circle(pantalla, (255, 255, 255), (x - 3, y - 3), 3) # brillo


def dibujar_casillas(pantalla, origen, jugador, mostrar_barcos):
    """
    Pinta los barcos y las fichas de un jugador.
    - Los barcos se ven si 'mostrar_barcos' es True (tu flota, o al final),
      y los hundidos se ven siempre (en rojo oscuro).
    - Ficha roja = disparo que tocó un barco; ficha blanca = agua.
    """
    for barco in jugador["barcos"]:
        hundido = tb.esta_hundido(barco)
        if mostrar_barcos or hundido:
            dibujar_barco(pantalla, origen, barco["casillas"], hundido)

    tablero = jugador["tablero"]
    for f in range(tb.TAMANO):
        for c in range(tb.TAMANO):
            centro = rect_celda(origen, f, c).center
            if tablero[f][c] == tb.TOCADO:
                dibujar_ficha(pantalla, centro, TOCADO_COLOR)
            elif tablero[f][c] == tb.FALLO:
                dibujar_ficha(pantalla, centro, FALLO_COLOR)


def color_calor(t):
    """Color para el mapa de calor: t=0 azul (frío) ... t=1 rojo (caliente)."""
    if t < 0.5:
        k = t / 0.5
        return (int(40 + 215 * k), int(80 + 140 * k), int(200 - 150 * k))
    k = (t - 0.5) / 0.5
    return (255, int(220 - 180 * k), int(50 - 30 * k))


def dibujar_mapa_calor(pantalla, origen, mapa):
    """Pinta encima del tablero el mapa de calor de la IA, semitransparente."""
    maximo = max(max(fila) for fila in mapa)
    if maximo == 0:
        return
    capa = pygame.Surface((CELDA, CELDA), pygame.SRCALPHA)
    for f in range(tb.TAMANO):
        for c in range(tb.TAMANO):
            if mapa[f][c] > 0:
                r, g, b = color_calor(mapa[f][c] / maximo)
                capa.fill((r, g, b, 170))
                pantalla.blit(capa, rect_celda(origen, f, c))


def dibujar_estado_flota(pantalla, jugador, x, y):
    """Lista los barcos: blancos si siguen a flote, tachados si se hundieron."""
    for barco in jugador["barcos"]:
        hundido = tb.esta_hundido(barco)
        texto = f"{barco['nombre']} ({barco['tamano']})"
        color = ROJO if hundido else TEXTO
        superficie = fuente(14).render(texto, True, color)
        pantalla.blit(superficie, (x, y))
        if hundido:
            medio = y + superficie.get_height() // 2
            pygame.draw.line(pantalla, ROJO, (x, medio), (x + superficie.get_width(), medio), 2)
        x += superficie.get_width() + 8


# ----------------------------------------------------------- estado del juego

def estado_inicial():
    """Diccionario con todo lo que la interfaz necesita recordar."""
    return {
        "pantalla": "menu",
        "nivel": "medio",
        "jugador": None,
        "enemigo": None,
        "ia": None,
        "indice_barco": 0,       # qué barco de FLOTA se está colocando
        "horizontal": True,
        "turno": "jugador",
        "momento_ia": 0,
        "mensaje": "",
        "disparos": 0,
        "aciertos": 0,
        "ver_mapa": False,
        "mapa": None,
        "ultimo_ia": None,
        "ganador": None,
        "imagen_simulacion": None,
        "promedios": None,
        "pagina_tutorial": 0,
        "sonido": True,          # el jugador puede silenciar con la tecla S
        "sonidos": {},           # se llenan en main() con sonidos.cargar_sonidos()
    }


def reproducir(estado, nombre):
    """Reproduce un efecto de sonido si el sonido está activado y existe."""
    if estado["sonido"] and nombre in estado["sonidos"]:
        estado["sonidos"][nombre].play()


def nueva_partida(estado, nivel):
    """Prepara una partida nueva: flota enemiga al azar, la tuya por colocar."""
    estado["nivel"] = nivel
    estado["jugador"] = tb.crear_jugador()
    estado["enemigo"] = tb.crear_jugador()
    tb.colocar_flota_aleatoria(estado["enemigo"])
    estado["ia"] = modulo_ia.crear_ia(nivel)
    estado["indice_barco"] = 0
    estado["horizontal"] = True
    estado["turno"] = "jugador"
    estado["disparos"] = 0
    estado["aciertos"] = 0
    estado["ver_mapa"] = False
    estado["mapa"] = None
    estado["ultimo_ia"] = None
    estado["ganador"] = None
    estado["mensaje"] = "Clic izquierdo: colocar  |  Clic derecho o R: girar"
    estado["pantalla"] = "colocar"


def empezar_batalla(estado):
    estado["pantalla"] = "batalla"
    estado["turno"] = "jugador"
    estado["mensaje"] = "¡Tu turno! Dispara en el tablero enemigo."


def terminar_partida(estado, ganador):
    """Cambia a la pantalla final y guarda la partida en el archivo."""
    estado["ganador"] = ganador
    estado["pantalla"] = "fin"
    reproducir(estado, "victoria" if ganador == "jugador" else "derrota")
    est.registrar_partida(estado["nivel"], ganador == "jugador",
                          estado["disparos"], estado["aciertos"])


def actualizar_mapa(estado):
    """Recalcula el mapa de calor (solo si el jugador quiere verlo)."""
    if estado["ver_mapa"]:
        estado["mapa"] = modulo_ia.calcular_mapa_calor(estado["ia"])


# ------------------------------------------------------- acciones del juego

def clic_colocar(estado, pos):
    """Intenta colocar el barco actual donde el jugador hizo clic."""
    celda = celda_en_posicion(ORIGEN_IZQ, pos)
    if celda is None:
        return
    nombre, tamano = tb.FLOTA[estado["indice_barco"]]
    fila, col = celda
    if tb.colocar_barco(estado["jugador"], nombre, tamano, fila, col, estado["horizontal"]):
        estado["indice_barco"] += 1
        if estado["indice_barco"] == len(tb.FLOTA):
            estado["mensaje"] = "¡Flota lista! Presiona 'A la batalla'."
    else:
        estado["mensaje"] = "Ahí no cabe: se sale del tablero o choca con otro barco."


def colocar_resto_aleatorio(estado):
    """Coloca al azar los barcos que el jugador aún no ha puesto."""
    jugador = estado["jugador"]
    while estado["indice_barco"] < len(tb.FLOTA):
        nombre, tamano = tb.FLOTA[estado["indice_barco"]]
        fila = random.randint(0, tb.TAMANO - 1)
        col = random.randint(0, tb.TAMANO - 1)
        horizontal = random.choice([True, False])
        if tb.colocar_barco(jugador, nombre, tamano, fila, col, horizontal):
            estado["indice_barco"] += 1
    estado["mensaje"] = "¡Flota lista! Presiona 'A la batalla'."


def clic_disparo(estado, pos):
    """El jugador dispara a una casilla del tablero enemigo."""
    if estado["turno"] != "jugador":
        return
    celda = celda_en_posicion(ORIGEN_DER, pos)
    if celda is None:
        return
    fila, col = celda
    resultado, barco = tb.disparar(estado["enemigo"], fila, col)
    if resultado == "repetido":
        estado["mensaje"] = "Ya disparaste ahí. Elige otra casilla."
        return

    estado["disparos"] += 1
    reproducir(estado, resultado)  # "agua", "tocado" o "hundido"
    casilla = nombre_casilla(fila, col)
    if resultado == "agua":
        estado["mensaje"] = f"Disparaste a {casilla}: agua."
    elif resultado == "tocado":
        estado["aciertos"] += 1
        estado["mensaje"] = f"Disparaste a {casilla}: ¡tocado!"
    else:
        estado["aciertos"] += 1
        estado["mensaje"] = f"Disparaste a {casilla}: ¡hundiste el {barco['nombre']}!"

    if tb.flota_hundida(estado["enemigo"]):
        terminar_partida(estado, "jugador")
        return
    estado["turno"] = "ia"
    estado["momento_ia"] = pygame.time.get_ticks() + RETRASO_IA


def turno_ia(estado):
    """La computadora elige una casilla, dispara y aprende del resultado."""
    cerebro = estado["ia"]
    fila, col = modulo_ia.elegir_disparo(cerebro)
    resultado, barco = tb.disparar(estado["jugador"], fila, col)
    modulo_ia.registrar_resultado(cerebro, fila, col, resultado, barco)
    estado["ultimo_ia"] = (fila, col)
    reproducir(estado, resultado)

    casilla = nombre_casilla(fila, col)
    if resultado == "agua":
        texto = f"La computadora disparó a {casilla}: agua."
    elif resultado == "tocado":
        texto = f"La computadora disparó a {casilla}: ¡te tocó un barco!"
    else:
        texto = f"La computadora disparó a {casilla}: ¡hundió tu {barco['nombre']}!"
    estado["mensaje"] = texto + "  Tu turno."

    actualizar_mapa(estado)
    if tb.flota_hundida(estado["jugador"]):
        terminar_partida(estado, "ia")
    else:
        estado["turno"] = "jugador"


def correr_simulacion(pantalla, reloj, estado):
    """
    Simula PARTIDAS_SIMULACION partidas por nivel mostrando una barra de
    progreso, genera la gráfica con matplotlib y la carga como imagen.
    """
    resultados = {}
    total = PARTIDAS_SIMULACION * len(modulo_ia.NIVELES)
    hechas = 0
    for nivel in modulo_ia.NIVELES:
        resultados[nivel] = []
        for _ in range(PARTIDAS_SIMULACION):
            resultados[nivel].append(est.simular_partida(nivel))
            hechas += 1
            if hechas % 5 == 0:
                pygame.event.pump()  # evita que Windows crea que el programa se colgó
                pantalla.fill(FONDO)
                escribir(pantalla, f"Simulando partidas de la IA {NOMBRES_NIVEL[nivel]}...",
                         (ANCHO // 2, ALTO // 2 - 40), 26, centrado=True)
                barra = pygame.Rect(250, ALTO // 2, 600, 26)
                pygame.draw.rect(pantalla, MAR_OSCURO, barra, border_radius=6)
                lleno = barra.copy()
                lleno.width = int(600 * hechas / total)
                pygame.draw.rect(pantalla, VERDE, lleno, border_radius=6)
                pygame.display.flip()
                reloj.tick(120)

    ruta = est.graficar_simulacion(resultados)
    estado["imagen_simulacion"] = pygame.image.load(ruta)
    estado["promedios"] = {n: est.promedio(r) for n, r in resultados.items()}
    estado["pantalla"] = "simulacion"


# ------------------------------------------------------- dibujo de pantallas

def pantalla_menu(pantalla, estado, botones):
    escribir(pantalla, "BATALLA NAVAL", (ANCHO // 2, 110), 64, AMARILLO, True, True)
    escribir(pantalla, "contra una computadora que piensa", (ANCHO // 2, 170), 24, TEXTO_SUAVE, True)
    boton(pantalla, "Cómo jugar (tutorial)", (400, 215, 300, 46), botones, ("tutorial", None))
    y = 290
    for nivel in modulo_ia.NIVELES:
        boton(pantalla, f"Jugar - IA {NOMBRES_NIVEL[nivel]}", (400, y, 300, 46), botones, ("jugar", nivel))
        y += 58
    boton(pantalla, "Mis estadísticas", (400, y + 15, 300, 46), botones, ("ir", "estadisticas"))
    boton(pantalla, "Comparar las IAs", (400, y + 73, 300, 46), botones, ("simular", None))
    boton(pantalla, "Salir", (400, y + 131, 300, 46), botones, ("salir", None))


# Cada página del tutorial: título, líneas de texto y el nombre de un dibujo
# de ejemplo (o None). Los dibujos se hacen en dibujar_ejemplo_tutorial().
PAGINAS_TUTORIAL = [
    ("1. El objetivo",
     ["Tú y la computadora esconden 5 barcos en un tablero de 10 x 10.",
      "Por turnos, cada uno dispara a una casilla del tablero rival.",
      "Gana quien hunda primero TODOS los barcos del otro."],
     "flota"),
    ("2. Ubica tu flota",
     ["Mueve el mouse sobre tu tablero: verás el barco que vas a colocar.",
      "Clic izquierdo = colocarlo.   Clic derecho o tecla R = girarlo.",
      "Los barcos no pueden salirse del tablero ni encimarse.",
      "¿Sin ideas? El botón 'Aleatorio' los ubica por ti."],
     "girar"),
    ("3. Dispara",
     ["Haz clic en una casilla del tablero ENEMIGO (el de la derecha).",
      "Ficha blanca = agua.   Ficha roja = ¡tocaste un barco!",
      "Cuando todas las casillas de un barco son rojas, se hunde",
      "y aparece su silueta en rojo oscuro."],
     "fichas"),
    ("4. La computadora",
     ["Fácil: dispara al azar.",
      "Medio: cuando te toca un barco, sigue disparando alrededor.",
      "Difícil: calcula dónde es más probable que esté cada barco.",
      "Su último disparo se marca con un cuadro amarillo en tu tablero."],
     None),
    ("5. Mira cómo piensa la IA",
     ["Durante la batalla presiona M (o el botón 'Ver qué piensa la IA').",
      "Tu tablero se pinta como un mapa de calor:",
      "rojo = donde la IA cree que están tus barcos; azul = poco probable.",
      "¡Úsalo para entender por qué dispara donde dispara!"],
     "calor"),
    ("6. Estadísticas y sonido",
     ["Cada partida se guarda en el archivo datos/estadisticas.json.",
      "'Mis estadísticas' muestra tus victorias y tu precisión por nivel.",
      "'Comparar las IAs' simula cientos de partidas y dibuja una gráfica.",
      "La tecla S (o el botón de arriba a la derecha) activa o silencia el sonido."],
     None),
]


def dibujar_ejemplo_tutorial(pantalla, nombre):
    """Dibuja una pequeña ilustración para la página del tutorial."""
    if nombre == "flota":
        y = 360
        for i, (barco, tamano) in enumerate(tb.FLOTA):
            x = 300 + (i % 2) * 300
            fila_y = y + (i // 2) * 66
            casillas = [(0, c) for c in range(tamano)]
            dibujar_barco(pantalla, (x, fila_y), casillas)
            escribir(pantalla, barco, (x, fila_y + CELDA + 2), 15, TEXTO_SUAVE)
    elif nombre == "girar":
        dibujar_barco(pantalla, (380, 440), [(0, c) for c in range(4)])
        escribir(pantalla, "horizontal", (380 + 2 * CELDA, 500), 16, TEXTO_SUAVE, True)
        escribir(pantalla, "→  R  →", (ANCHO // 2 + 30, 470), 24, AMARILLO, True)
        dibujar_barco(pantalla, (660, 400), [(f, 0) for f in range(4)])
        escribir(pantalla, "vertical", (720, 560), 16, TEXTO_SUAVE)
    elif nombre == "fichas":
        dibujar_ficha(pantalla, (400, 450), FALLO_COLOR)
        escribir(pantalla, "agua", (400, 480), 16, TEXTO_SUAVE, True)
        dibujar_ficha(pantalla, (520, 450), TOCADO_COLOR)
        escribir(pantalla, "tocado", (520, 480), 16, TEXTO_SUAVE, True)
        casillas = [(0, c) for c in range(3)]
        dibujar_barco(pantalla, (620, 430), casillas, hundido=True)
        for c in range(3):
            dibujar_ficha(pantalla, (620 + c * CELDA + CELDA // 2, 450), TOCADO_COLOR)
        escribir(pantalla, "hundido", (620 + 60, 480), 16, TEXTO_SUAVE, True)
    elif nombre == "calor":
        for i in range(10):
            color = color_calor(i / 9)
            pygame.draw.rect(pantalla, color, (350 + i * 40, 440, 40, 30))
        escribir(pantalla, "poco probable", (350, 480), 16, TEXTO_SUAVE)
        escribir(pantalla, "muy probable", (750, 480), 16, TEXTO_SUAVE)


def pantalla_tutorial(pantalla, estado, botones):
    pagina = estado["pagina_tutorial"]
    titulo, lineas, dibujo = PAGINAS_TUTORIAL[pagina]
    escribir(pantalla, "Cómo jugar", (ANCHO // 2, 70), 40, AMARILLO, True, True)
    escribir(pantalla, titulo, (ANCHO // 2, 150), 32, TEXTO, True, True)
    for i, linea in enumerate(lineas):
        escribir(pantalla, linea, (ANCHO // 2, 220 + i * 38), 22, TEXTO, True)
    dibujar_ejemplo_tutorial(pantalla, dibujo)

    # Puntos que indican en qué página vamos.
    for i in range(len(PAGINAS_TUTORIAL)):
        x = ANCHO // 2 - (len(PAGINAS_TUTORIAL) - 1) * 12 + i * 24
        pygame.draw.circle(pantalla, AMARILLO if i == pagina else LINEA, (x, 610), 6)

    if pagina > 0:
        boton(pantalla, "< Anterior", (250, 640, 180, 46), botones, ("pagina", -1))
    if pagina < len(PAGINAS_TUTORIAL) - 1:
        boton(pantalla, "Siguiente >", (670, 640, 180, 46), botones, ("pagina", 1))
    else:
        boton(pantalla, "¡A jugar!", (670, 640, 180, 46), botones, ("ir", "menu"))
    boton(pantalla, "Menú", (460, 640, 180, 46), botones, ("ir", "menu"))


def pantalla_colocar(pantalla, estado, botones):
    dibujar_cuadricula(pantalla, ORIGEN_IZQ, "Ubica tu flota")
    dibujar_casillas(pantalla, ORIGEN_IZQ, estado["jugador"], True)

    x = ORIGEN_DER[0]
    if estado["indice_barco"] < len(tb.FLOTA):
        nombre, tamano = tb.FLOTA[estado["indice_barco"]]
        orientacion = "horizontal" if estado["horizontal"] else "vertical"
        escribir(pantalla, "Barco a colocar:", (x, 140), 22, TEXTO_SUAVE)
        escribir(pantalla, f"{nombre} ({tamano} casillas)", (x, 170), 30, AMARILLO, negrita=True)
        escribir(pantalla, f"Orientación: {orientacion}", (x, 215), 22)

        # Vista previa del barco bajo el mouse: verde si cabe, rojo si no.
        celda = celda_en_posicion(ORIGEN_IZQ, pygame.mouse.get_pos())
        if celda is not None:
            fila, col = celda
            cabe = tb.puede_colocar(estado["jugador"]["tablero"], fila, col, tamano, estado["horizontal"])
            if cabe:
                dibujar_barco(pantalla, ORIGEN_IZQ,
                              tb.casillas_del_barco(fila, col, tamano, estado["horizontal"]))
            for (f, c) in tb.casillas_del_barco(fila, col, tamano, estado["horizontal"]):
                if tb.dentro_del_tablero(f, c):
                    pygame.draw.rect(pantalla, VERDE if cabe else ROJO,
                                     rect_celda(ORIGEN_IZQ, f, c).inflate(-6, -6), 3, border_radius=6)

    escribir(pantalla, "Barcos de la flota:", (x, 270), 22, TEXTO_SUAVE)
    for i, (nombre, tamano) in enumerate(tb.FLOTA):
        listo = i < estado["indice_barco"]
        y = 300 + i * 30
        # Círculo relleno = ya colocado; círculo vacío = falta por colocar.
        pygame.draw.circle(pantalla, VERDE if listo else TEXTO, (x + 16, y + 14), 7, 0 if listo else 2)
        escribir(pantalla, f"{nombre} ({tamano})", (x + 32, y), 20, VERDE if listo else TEXTO)

    boton(pantalla, "Aleatorio", (x, 470, 160, 46), botones, ("aleatorio", None))
    boton(pantalla, "Reiniciar", (x + 180, 470, 160, 46), botones, ("reiniciar", None))
    if estado["indice_barco"] == len(tb.FLOTA):
        boton(pantalla, "¡A la batalla!", (x, 530, 340, 50), botones, ("batalla", None))
    boton(pantalla, "Menú", (960, 650, 110, 44), botones, ("ir", "menu"))


def pantalla_batalla(pantalla, estado, botones):
    fin = estado["pantalla"] == "fin"
    dibujar_cuadricula(pantalla, ORIGEN_IZQ, "Tu flota")
    dibujar_casillas(pantalla, ORIGEN_IZQ, estado["jugador"], True)
    if estado["ver_mapa"] and estado["mapa"] is not None and not fin:
        dibujar_mapa_calor(pantalla, ORIGEN_IZQ, estado["mapa"])
    if estado["ultimo_ia"] is not None:
        f, c = estado["ultimo_ia"]
        pygame.draw.rect(pantalla, AMARILLO, rect_celda(ORIGEN_IZQ, f, c), 3)

    dibujar_cuadricula(pantalla, ORIGEN_DER, f"Enemigo (IA {NOMBRES_NIVEL[estado['nivel']]})")
    dibujar_casillas(pantalla, ORIGEN_DER, estado["enemigo"], fin)  # al final se revela
    celda = celda_en_posicion(ORIGEN_DER, pygame.mouse.get_pos())
    if celda is not None and estado["turno"] == "jugador" and not fin:
        pygame.draw.rect(pantalla, AMARILLO, rect_celda(ORIGEN_DER, *celda), 2)

    dibujar_estado_flota(pantalla, estado["jugador"], ORIGEN_IZQ[0], 530)
    dibujar_estado_flota(pantalla, estado["enemigo"], ORIGEN_DER[0], 530)

    escribir(pantalla, estado["mensaje"], (ANCHO // 2, 590), 22, AMARILLO, True)
    precision = 0 if estado["disparos"] == 0 else 100 * estado["aciertos"] / estado["disparos"]
    escribir(pantalla, f"Tus disparos: {estado['disparos']}   Aciertos: {estado['aciertos']}   "
                       f"Precisión: {precision:.0f}%", (ANCHO // 2, 620), 18, TEXTO_SUAVE, True)

    if not fin:
        texto = "Ocultar mapa de la IA" if estado["ver_mapa"] else "Ver qué piensa la IA (M)"
        boton(pantalla, texto, (30, 650, 290, 44), botones, ("mapa", None))
        boton(pantalla, "Menú", (960, 650, 110, 44), botones, ("ir", "menu"))
        if estado["ver_mapa"]:
            escribir(pantalla, "Rojo = donde la IA cree que están tus barcos",
                     (340, 662), 17, TEXTO_SUAVE)


def pantalla_fin(pantalla, estado, botones):
    pantalla_batalla(pantalla, estado, botones)
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((0, 0, 0, 150))
    pantalla.blit(velo, (0, 0))
    gano = estado["ganador"] == "jugador"
    titulo = "¡GANASTE!" if gano else "La computadora ganó"
    escribir(pantalla, titulo, (ANCHO // 2, 230), 60, VERDE if gano else ROJO, True, True)
    precision = 0 if estado["disparos"] == 0 else 100 * estado["aciertos"] / estado["disparos"]
    escribir(pantalla, f"Disparos: {estado['disparos']}   Aciertos: {estado['aciertos']}   "
                       f"Precisión: {precision:.0f}%", (ANCHO // 2, 300), 24, TEXTO, True)
    escribir(pantalla, "La partida quedó guardada en datos/estadisticas.json",
             (ANCHO // 2, 340), 18, TEXTO_SUAVE, True)
    boton(pantalla, "Jugar otra vez", (330, 400, 210, 50), botones, ("jugar", estado["nivel"]))
    boton(pantalla, "Menú", (560, 400, 210, 50), botones, ("ir", "menu"))


def pantalla_estadisticas(pantalla, estado, botones):
    escribir(pantalla, "Mis estadísticas", (ANCHO // 2, 80), 44, AMARILLO, True, True)
    datos = est.cargar_estadisticas()
    resumen = est.resumen_por_nivel(datos)

    columnas = ["Nivel IA", "Jugadas", "Ganadas", "% victorias", "Precisión"]
    xs = [200, 370, 510, 650, 820]
    for x, titulo in zip(xs, columnas):
        escribir(pantalla, titulo, (x, 170), 22, TEXTO_SUAVE, True, True)
    for i, nivel in enumerate(modulo_ia.NIVELES):
        r = resumen[nivel]
        victorias = 0 if r["jugadas"] == 0 else 100 * r["ganadas"] / r["jugadas"]
        fila = [NOMBRES_NIVEL[nivel], r["jugadas"], r["ganadas"], f"{victorias:.0f}%", f"{r['precision']}%"]
        for x, valor in zip(xs, fila):
            escribir(pantalla, str(valor), (x, 220 + i * 45), 24, TEXTO, True)

    escribir(pantalla, "Últimas partidas:", (200, 380), 22, TEXTO_SUAVE)
    for i, p in enumerate(reversed(datos["partidas"][-6:])):
        resultado = "Ganaste" if p["gano_jugador"] else "Perdiste"
        escribir(pantalla, f"{p['fecha']}  -  IA {NOMBRES_NIVEL[p['nivel']]}  -  {resultado}  -  "
                           f"{p['disparos']} disparos", (200, 415 + i * 30), 19)
    if not datos["partidas"]:
        escribir(pantalla, "Todavía no hay partidas. ¡Juega una!", (200, 415), 19)
    boton(pantalla, "Volver", (ANCHO // 2 - 80, 640, 160, 46), botones, ("ir", "menu"))


def pantalla_simulacion(pantalla, estado, botones):
    imagen = estado["imagen_simulacion"]
    rect = imagen.get_rect(center=(ANCHO // 2, 300))
    pantalla.blit(imagen, rect)
    p = estado["promedios"]
    escribir(pantalla, f"Promedio de disparos para ganar  -  Fácil: {p['facil']:.1f}   "
                       f"Medio: {p['medio']:.1f}   Difícil: {p['dificil']:.1f}",
             (ANCHO // 2, 590), 20, AMARILLO, True)
    escribir(pantalla, "Gráfica guardada en datos/comparacion_ias.png", (ANCHO // 2, 620), 17, TEXTO_SUAVE, True)
    boton(pantalla, "Volver", (ANCHO // 2 - 80, 650, 160, 46), botones, ("ir", "menu"))


DIBUJAR = {
    "menu": pantalla_menu,
    "colocar": pantalla_colocar,
    "batalla": pantalla_batalla,
    "fin": pantalla_fin,
    "estadisticas": pantalla_estadisticas,
    "simulacion": pantalla_simulacion,
    "tutorial": pantalla_tutorial,
}


def boton_sonido(pantalla, estado, botones):
    """Botón pequeño, arriba a la derecha en todas las pantallas."""
    texto = "Sonido: sí" if estado["sonido"] else "Sonido: no"
    rect = pygame.Rect(ANCHO - 140, 10, 125, 32)
    encima = rect.collidepoint(pygame.mouse.get_pos())
    pygame.draw.rect(pantalla, BOTON_ENCIMA if encima else MAR_OSCURO, rect, border_radius=8)
    escribir(pantalla, texto + " (S)", rect.center, 15, centrado=True)
    botones.append((rect, ("sonido", None)))


# ------------------------------------------------------- ciclo principal

def ejecutar_accion(estado, accion, pantalla, reloj):
    """Hace lo que corresponde al botón presionado. Devuelve False para salir."""
    tipo, valor = accion
    if tipo == "salir":
        return False
    if tipo == "jugar":
        nueva_partida(estado, valor)
    elif tipo == "ir":
        estado["pantalla"] = valor
    elif tipo == "aleatorio":
        colocar_resto_aleatorio(estado)
    elif tipo == "reiniciar":
        nueva_partida(estado, estado["nivel"])
    elif tipo == "batalla":
        empezar_batalla(estado)
    elif tipo == "mapa":
        estado["ver_mapa"] = not estado["ver_mapa"]
        actualizar_mapa(estado)
    elif tipo == "simular":
        correr_simulacion(pantalla, reloj, estado)
    elif tipo == "tutorial":
        estado["pagina_tutorial"] = 0
        estado["pantalla"] = "tutorial"
    elif tipo == "pagina":
        estado["pagina_tutorial"] += valor
    elif tipo == "sonido":
        estado["sonido"] = not estado["sonido"]
    return True


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Batalla Naval - Proyecto Final ICCP")
    reloj = pygame.time.Clock()
    estado = estado_inicial()
    estado["sonidos"] = snd.cargar_sonidos()

    corriendo = True
    while corriendo:
        # 1. Dibujar la pantalla actual (y anotar dónde quedaron los botones).
        botones = []
        pantalla.fill(FONDO)
        DIBUJAR[estado["pantalla"]](pantalla, estado, botones)
        boton_sonido(pantalla, estado, botones)
        pygame.display.flip()

        # 2. Atender eventos: cerrar ventana, clics y teclas.
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                accion = None
                for rect, acc in botones:
                    if evento.button == 1 and rect.collidepoint(evento.pos):
                        accion = acc
                if accion is not None:
                    reproducir(estado, "clic")
                    corriendo = ejecutar_accion(estado, accion, pantalla, reloj)
                elif estado["pantalla"] == "colocar" and estado["indice_barco"] < len(tb.FLOTA):
                    if evento.button == 1:
                        clic_colocar(estado, evento.pos)
                    elif evento.button == 3:
                        estado["horizontal"] = not estado["horizontal"]
                elif estado["pantalla"] == "batalla" and evento.button == 1:
                    clic_disparo(estado, evento.pos)

            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_s:
                    estado["sonido"] = not estado["sonido"]
                elif evento.key == pygame.K_r and estado["pantalla"] == "colocar":
                    estado["horizontal"] = not estado["horizontal"]
                elif evento.key == pygame.K_m and estado["pantalla"] == "batalla":
                    estado["ver_mapa"] = not estado["ver_mapa"]
                    actualizar_mapa(estado)

        # 3. Si es el turno de la computadora y ya "pensó", que dispare.
        if (estado["pantalla"] == "batalla" and estado["turno"] == "ia"
                and pygame.time.get_ticks() >= estado["momento_ia"]):
            turno_ia(estado)

        reloj.tick(60)  # máximo 60 cuadros por segundo

    pygame.quit()
