#!/usr/bin/env python3
"""Lo que hace falta para llevar la partida a una escena: variables, fichas y salas (los nombres, en src/variables.txt)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maquina import VUELTA, Maquina  # noqa: E402

VIDAS, DECORADO, SALA, ENERGIA, FUERZA, DINERO, LLEVA, AVISOS = 0xAEFB, 0xAEFC, 0xAEFD, 0xAF05, 0xAF07, 0xAF0A, 0xAEE2, 0xAF0B
CAJA, MARCADA, TIENDA, OBSTACULOS, MONTACARGAS = 0xAEE7, 0xB108, 0xB1EC, 0xB22D, 0xB11D
JUGADOR, LARGO = 0xAF62, 0x23
BASE = {}


def titulo():
    """El juego recien arrancado, en el titulo."""
    if "titulo" not in BASE:
        BASE["g"] = BASE.get("g") or Maquina()
        g = BASE["g"].carga()
        g.hasta_pc(0x6CAA)                                   # va a empezar el paseo del titulo
        BASE["titulo"] = g.guarda()
    g = BASE["g"].vuelve(BASE["titulo"])
    g.pulsa()
    return g


def partida():
    """El principio de la partida, en la sala 80."""
    if "partida" not in BASE:
        g = titulo()
        for _ in range(100):
            g.un_cuadro()
        g.pulsa("espacio")
        g.hasta_pc(VUELTA)
        g.pulsa()
        for _ in range(10):
            g.hasta_pc(VUELTA)
        BASE["partida"] = g.guarda()
    g = BASE["g"].vuelve(BASE["partida"])
    g.pulsa()
    return g


def fichas(g, tipo=None):
    r = [JUGADOR + LARGO * k for k in range(12) if g.mem[JUGADOR + LARGO * k] & 0x80]
    return [f for f in r if tipo is None or g.mem[f + 0x0F] == tipo]


def pon(g, f, x=None, y=None):
    if x is not None:
        g.mem[f + 0x0B], g.mem[f + 0x0C] = 0, x
        g.mem[f + 3], g.mem[f + 4] = 0, x
    if y is not None:
        g.mem[f + 0x0D], g.mem[f + 0x0E] = 0, y
        g.mem[f + 5], g.mem[f + 6] = 0, y


def a_sala(g, n, x, y, mira=1):
    """Pone a Goody en X, Y y monta la sala n con las rutinas del juego (0x755E, lo que hace al pasar de sala)."""
    j = JUGADOR
    g.mem[SALA] = n
    pon(g, j, x, y)
    g.mem[j] = 0xC0
    g.mem[j + 1] = g.mem[j + 0x11] = g.mem[j + 2] = g.mem[j + 0x14] = 0
    g.mem[j + 0x13] = mira & 255
    g.llama(0x755E)
    for _ in range(2):
        g.hasta_pc(VUELTA)


def en_el_suelo(g, x, y, alto=3):
    """La fila mas cercana a Y en la que una figura de esa altura pisa suelo en X."""
    m = [bytes(g.mem[0xAC62 + 32 * f:0xAC82 + 32 * f]) for f in range(20)]
    def solido(f, c):
        return f < 20 and 0 < m[f][c] < 0x4E
    r = [f for f in range(0, 18) if (solido(f + alto, x) or solido(f + alto, min(31, x + 1))) and not any(solido(f + k, x) or solido(f + k, min(31, x + 1)) for k in range(alto))]
    return min(r, key=lambda f: abs(f - y)) if r else y
