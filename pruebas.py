"""
pruebas.py - Pruebas automáticas de la lógica del juego (sin interfaz).

Ejecutar con:
    python pruebas.py

Cada función prueba_... revisa un caso con 'assert': si algo falla, el
programa se detiene y muestra cuál prueba falló.
"""

import tablero as tb
import ia as modulo_ia


def prueba_tablero_vacio():
    t = tb.crear_tablero()
    assert len(t) == 10 and len(t[0]) == 10
    assert all(casilla == tb.AGUA for fila in t for casilla in fila)


def prueba_colocar_barco_valido():
    j = tb.crear_jugador()
    assert tb.colocar_barco(j, "Crucero", 3, 0, 0, True)
    assert j["tablero"][0][0] == tb.BARCO and j["tablero"][0][2] == tb.BARCO
    assert j["tablero"][0][3] == tb.AGUA


def prueba_no_se_sale_del_tablero():
    j = tb.crear_jugador()
    assert not tb.colocar_barco(j, "Portaaviones", 5, 0, 7, True)   # columnas 7..11
    assert not tb.colocar_barco(j, "Portaaviones", 5, 8, 0, False)  # filas 8..12
    assert j["barcos"] == []


def prueba_no_se_enciman():
    j = tb.crear_jugador()
    assert tb.colocar_barco(j, "Crucero", 3, 2, 2, True)
    assert not tb.colocar_barco(j, "Destructor", 2, 1, 3, False)  # cruza (2, 3)


def prueba_disparos():
    j = tb.crear_jugador()
    tb.colocar_barco(j, "Destructor", 2, 5, 5, True)
    assert tb.disparar(j, 0, 0) == ("agua", None)
    assert tb.disparar(j, 0, 0) == ("repetido", None)
    resultado, barco = tb.disparar(j, 5, 5)
    assert resultado == "tocado" and barco["nombre"] == "Destructor"
    resultado, barco = tb.disparar(j, 5, 6)
    assert resultado == "hundido"
    assert tb.flota_hundida(j)


def prueba_flota_aleatoria():
    for _ in range(50):
        j = tb.crear_jugador()
        tb.colocar_flota_aleatoria(j)
        casillas_barco = sum(fila.count(tb.BARCO) for fila in j["tablero"])
        assert len(j["barcos"]) == 5
        assert casillas_barco == 17  # 5 + 4 + 3 + 3 + 2


def prueba_ia_no_repite_disparos():
    for nivel in modulo_ia.NIVELES:
        objetivo = tb.crear_jugador()
        tb.colocar_flota_aleatoria(objetivo)
        cerebro = modulo_ia.crear_ia(nivel)
        disparadas = set()
        while not tb.flota_hundida(objetivo):
            f, c = modulo_ia.elegir_disparo(cerebro)
            assert (f, c) not in disparadas, f"La IA {nivel} repitió {(f, c)}"
            disparadas.add((f, c))
            resultado, barco = tb.disparar(objetivo, f, c)
            modulo_ia.registrar_resultado(cerebro, f, c, resultado, barco)
        assert len(disparadas) <= 100


def prueba_mapa_calor_evita_agua():
    cerebro = modulo_ia.crear_ia("dificil")
    cerebro["vista"][4][4] = modulo_ia.FALLO
    mapa = modulo_ia.calcular_mapa_calor(cerebro)
    assert mapa[4][4] == 0            # donde ya hay agua no puede haber barco
    assert mapa[4][5] > mapa[0][0]    # el centro es más probable que la esquina


def prueba_mapa_calor_remata_tocados():
    cerebro = modulo_ia.crear_ia("dificil")
    cerebro["vista"][5][5] = modulo_ia.TOCADO
    f, c = modulo_ia.disparo_dificil(cerebro)
    assert (f, c) in modulo_ia.vecinos(5, 5)  # dispara al lado del acierto


if __name__ == "__main__":
    pruebas = [valor for nombre, valor in list(globals().items()) if nombre.startswith("prueba_")]
    for prueba in pruebas:
        prueba()
        print("OK  ", prueba.__name__)
    print(f"\nTodas las pruebas pasaron ({len(pruebas)}).")
