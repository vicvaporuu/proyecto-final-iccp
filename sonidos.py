"""
sonidos.py - Efectos de sonido generados con matemáticas.

No se usan archivos de audio: cada sonido se fabrica muestra por muestra
sumando una onda seno (un tono) y ruido aleatorio (un "shhh"), multiplicados
por una envolvente que hace que el volumen baje hasta cero.

Un sonido digital es una lista de números (muestras). A 22050 muestras por
segundo, medio segundo de sonido son 11025 números entre -32767 y 32767.

Uso de IA: código escrito con ayuda de Claude (Anthropic), revisado y probado
por el grupo. Referencia: documentación de pygame.mixer (https://pyga.me/docs/).
"""

import math
import random
from array import array

import pygame

FRECUENCIA_MUESTREO = 22050   # muestras por segundo
VOLUMEN_MAXIMO = 32767        # el valor más alto de un número de 16 bits

# Cada sonido es una lista de segmentos que suenan uno tras otro:
#   (frecuencia inicial Hz, frecuencia final Hz, duración s, proporción de ruido 0..1)
RECETAS = {
    "clic":     [(900, 900, 0.04, 0.0)],
    "disparo":  [(500, 120, 0.18, 0.5)],
    "agua":     [(300, 150, 0.35, 0.85)],
    "tocado":   [(120, 50, 0.45, 0.7)],
    "hundido":  [(140, 40, 0.5, 0.7), (440, 220, 0.4, 0.0)],
    "victoria": [(523, 523, 0.15, 0.0), (659, 659, 0.15, 0.0), (784, 784, 0.15, 0.0), (1047, 1047, 0.4, 0.0)],
    "derrota":  [(392, 392, 0.25, 0.0), (330, 330, 0.25, 0.0), (262, 262, 0.6, 0.0)],
}


def generar_segmento(f_inicio, f_fin, duracion, ruido):
    """
    Devuelve una lista de muestras para un segmento de sonido.
    - La frecuencia cambia en línea recta de f_inicio a f_fin (efecto "piuuu").
    - La envolvente (1 - progreso)^2 hace que el sonido se apague suavemente.
    """
    cantidad = int(FRECUENCIA_MUESTREO * duracion)
    muestras = []
    fase = 0.0
    for i in range(cantidad):
        progreso = i / cantidad
        frecuencia = f_inicio + (f_fin - f_inicio) * progreso
        fase += 2 * math.pi * frecuencia / FRECUENCIA_MUESTREO
        tono = math.sin(fase)
        shhh = random.uniform(-1, 1)
        envolvente = (1 - progreso) ** 2
        valor = envolvente * ((1 - ruido) * tono + ruido * shhh)
        muestras.append(int(valor * VOLUMEN_MAXIMO * 0.5))
    return muestras


def generar_sonido(receta):
    """Une los segmentos de una receta y crea un objeto Sound de Pygame."""
    muestras = []
    for (f_inicio, f_fin, duracion, ruido) in receta:
        muestras.extend(generar_segmento(f_inicio, f_fin, duracion, ruido))
    datos = array("h", muestras)  # "h" = enteros de 16 bits con signo
    return pygame.mixer.Sound(buffer=datos.tobytes())


def cargar_sonidos():
    """
    Inicia el mezclador de audio y genera todos los sonidos.
    Si el computador no tiene audio, devuelve un diccionario vacío y el
    juego sigue funcionando en silencio.
    """
    try:
        pygame.mixer.init(frequency=FRECUENCIA_MUESTREO, size=-16, channels=1)
        sonidos = {}
        for nombre, receta in RECETAS.items():
            sonidos[nombre] = generar_sonido(receta)
        return sonidos
    except pygame.error:
        return {}
