#!/usr/bin/env python3
"""Los GIF: el juego ejecutado (tools/maquina.py) y las imagenes que pinta el haz, a su ritmo (50 cuadros por segundo).

Para llegar a cada escena se escribe en la memoria la situacion de partida; TOCADO dice que en cada una.
Uso: escenas.py carpeta [escena ...]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pantalla  # noqa: E402
import partida as P  # noqa: E402
from maquina import VUELTA  # noqa: E402


class Camara:
    def __init__(self, g, borde=0):
        self.g, self.im, self.t, self.k, self.borde = g, [], [], 0, borde   # borde: puntos de borde que se ven alrededor

    def foto(self):
        i = np.frombuffer(bytes(self.g.cuadro), np.uint8).reshape(192, 256)
        if self.borde:
            i = np.pad(i, self.borde, constant_values=self.g.vr[7] & 15 or 1)
        if not self.im or (i != self.im[-1]).any():
            self.im.append(i.copy())
            self.t.append(self.k)
        self.k += 1

    def cuadros(self, n):
        for _ in range(n):
            self.g.un_cuadro()
            self.foto()

    def hasta(self, *pcs, tope=20000):
        """Hasta que el juego pase por una de esas direcciones."""
        for _ in range(tope):
            r = self.g.un_cuadro(*pcs)
            if r is not None and r in pcs:
                return r
            self.foto()
        raise RuntimeError("no llega a " + " ".join("%04X" % p for p in pcs))

    def vueltas(self, n=1):
        for _ in range(n):
            self.hasta(VUELTA)

    def guarda(self, ruta, escala=2, cola=1.0):
        """El GIF cuenta en centesimas y un cuadro son dos."""
        t = [2 * k for k in self.t] + [2 * self.k + int(100 * cola)]
        ims = [pantalla.a_imagen(i, escala) for i in self.im]
        ims[0].save(ruta, save_all=True, append_images=ims[1:], duration=[10 * (b - a) for a, b in zip(t, t[1:])], loop=0, disposal=1, optimize=False)
        print("%-26s %5d imagenes %6.1f s %6d KB" % (os.path.basename(ruta), len(ims), t[-1] / 100, os.path.getsize(ruta) // 1024), flush=True)


J = P.JUGADOR


def _solo(c, *deja):
    """Quita de la sala a todos menos a esos tipos."""
    for f in P.fichas(c.g):
        if f != J and c.g.mem[f + 0x0F] not in deja:
            c.g.mem[f] |= 0x10
    c.vueltas(2)
    c.im, c.t, c.k = [], [], 0


def _hasta(c, cond, tope=300, cola=20):
    for _ in range(tope):
        c.vueltas()
        if cond():
            break
    else:
        raise AssertionError("no pasa")
    c.vueltas(cola)


def _ve(c, n, x, y, mira=1):
    P.a_sala(c.g, n, x, y, mira)
    P.pon(c.g, J, x, P.en_el_suelo(c.g, x, y))
    c.vueltas(3)
    c.im, c.t, c.k = [], [], 0


def _teclas(c, *pasos):
    for t, n in pasos:
        c.g.pulsa(*t)
        c.vueltas(n)
    c.g.pulsa()


def _lleva(g, *h):
    for k in range(4):
        g.mem[P.LLEVA + k] = h[3 - k] if k >= 4 - len(h) else 0xFF
    g.llama(0xA4CF)


def _llama_a(c, rutina, tipo, tope=4000):
    """Los que entran al azar: se llama a su rutina hasta que sale."""
    for _ in range(tope):
        c.g.llama(rutina)
        f = P.fichas(c.g, tipo)
        if f:
            return f[0]
    raise AssertionError("no sale")


def titulo(c):
    c.cuadros(50 * 26)


def paseo(c):
    _teclas(c, (("derecha",), 10), ((), 6), (("izquierda",), 6), (("arriba",), 2), ((), 14), (("abajo",), 6), ((), 4), (("derecha",), 9), (("derecha", "arriba"), 2), ((), 14))


def escalera(c):
    _ve(c, 20, 23, 15, -1)
    _solo(c)
    _teclas(c, (("RETURN",), 2), ((), 8), (("arriba",), 26), ((), 6), (("abajo",), 26), ((), 6), (("RETURN",), 2), ((), 15))


def ladrillo(c):
    _ve(c, 38, 4, 16)
    _solo(c, 19)
    for f in (6, 14, 22):
        _teclas(c, (("espacio",), f), ((), 34))


def tienda(c):
    g = c.g
    g.mem[P.DINERO] = 4
    P.a_sala(g, 66, 5, 14)
    P.pon(g, J, 5, P.en_el_suelo(g, 5, 14))
    g.llama(0x8866)
    c.vueltas(3)
    c.im, c.t, c.k = [], [], 0
    m = P.fichas(g, 28)[0]
    for x, y in ((6, 7), (24, 7), (21, 7), (9, 7)):
        for _ in range(90):
            dx, dy = x + 1 - g.mem[m + 0x0C], y + 1 - g.mem[m + 0x0E]
            if not dx and not dy:
                break
            g.pulsa("espacio", *([("izquierda" if dx < 0 else "derecha")] if dx else [("arriba" if dy < 0 else "abajo")]))
            c.vueltas()
        g.pulsa("espacio")
        c.vueltas(4)
        g.pulsa()
        c.vueltas(12)


def bolsa(c):
    P.a_sala(c.g, 80, 8, 3)
    P.pon(c.g, J, 4, P.en_el_suelo(c.g, 4, 4))
    c.g.pulsa("derecha")
    _hasta(c, lambda: c.g.mem[P.DINERO] > 0, 120, 25)


def montacargas(c):
    _ve(c, 10, 17, 1)
    P.pon(c.g, J, 17, c.g.mem[0xAF12] - 3)
    _solo(c)
    _teclas(c, (("abajo",), 2), ((), 90), (("abajo",), 2), ((), 25), (("abajo",), 2), ((), 60))


def rubia(c):
    _ve(c, 7, 5, 16)
    c.vueltas(110)


def ladron(c):
    c.g.mem[P.DINERO] = 6
    c.g.llama(0x8866)
    _ve(c, 34, 20, 13)
    _solo(c)
    _llama_a(c, 0x7DCF, 30)
    _hasta(c, lambda: not c.g.mem[P.DINERO], 900, 60)


def policia(c):
    _ve(c, 33, 20, 16)
    _solo(c)
    _llama_a(c, 0x7DC4, 38)
    v = c.g.mem[P.VIDAS]
    _hasta(c, lambda: c.g.mem[P.VIDAS] < v, 900, 25)


def gorila(c):
    _ve(c, 37, 12, 16)
    _solo(c)
    _llama_a(c, 0x7DE5, 7)
    v = c.g.mem[P.VIDAS]
    _hasta(c, lambda: c.g.mem[P.VIDAS] < v, 900, 25)


def helicoptero(c):
    _ve(c, 33, 25, 16)
    _solo(c)
    _llama_a(c, 0x7DF0, 23)
    v = c.g.mem[P.VIDAS]
    _hasta(c, lambda: c.g.mem[P.VIDAS] < v or bool(P.fichas(c.g, 33)), 1500, 60)


def rata(c):
    _ve(c, 25, 20, 16)
    _solo(c)
    _llama_a(c, 0x7CA7, 37, 60000)
    c.vueltas(90)


def camara(c):
    _ve(c, 48, 14, 9)
    _hasta(c, lambda: bool(P.fichas(c.g, 36)), 900, 90)


def pez(c):
    _ve(c, 57, 13, 8)
    c.vueltas(140)


def agua(c):
    _ve(c, 53, 6, 12)
    _solo(c, 15)
    v = c.g.mem[P.VIDAS]
    c.g.pulsa("derecha")
    _hasta(c, lambda: c.g.mem[P.VIDAS] < v, 200, 20)


def estanque(c):
    P.a_sala(c.g, 40, 27, 15)
    c.vueltas(120)


def mansion(c):
    _ve(c, 7, 6, 16)
    _solo(c, 44, 16)
    c.g.pulsa("derecha")
    c.vueltas(60)


def tablon(c):
    _ve(c, 58, 3, 8)
    c.vueltas(120)


def banco(c):
    _ve(c, 52, 27, 7)
    c.vueltas(120)


def obras(c):
    _ve(c, 26, 2, 3)
    c.vueltas(110)


def tren(c):
    P.a_sala(c.g, 62, 28, 15)
    _ve(c, 63, 3, 14)
    c.g.pulsa("derecha")
    c.cuadros(50 * 14)


def _herramienta(c, n, sala, x, y, ok=True):
    g = c.g
    _lleva(g, n, 2, 5, 1)
    _ve(c, sala, x, y)
    _solo(c)
    g.pulsa("espacio")
    c.vueltas(3)
    g.pulsa()
    c.vueltas(30)


def alicates(c):
    _herramienta(c, 0, 44, 22, 11)


def se_equivoca(c):
    _herramienta(c, 3, 44, 22, 11)
    c.cuadros(50 * 5)


def calabozo(c):
    _lleva(c.g, 4, 1, 2, 0)
    _ve(c, 82, 10, 14)
    _hasta(c, lambda: c.g.mem[P.SALA] == 65, 400, 20)
    P.pon(c.g, J, 18, 14)
    c.vueltas(4)
    c.g.pulsa("espacio")
    c.vueltas(3)
    c.g.pulsa()
    c.vueltas(12)
    c.g.pulsa("izquierda")
    c.vueltas(30)


def _caja(c, bien):
    """Marca las doce ruedas con la mano. Si bien es False, la ultima se queda una por encima."""
    g = c.g
    _ve(c, 59, 4, 14)
    m = P.fichas(g, 28)[0]
    for k in range(12):
        for _ in range(60):
            if g.mem[0xB116] == k:
                break
            g.pulsa("espacio", "izquierda" if g.mem[m + 0x0C] - 5 > k else "derecha")
            c.vueltas()
        g.pulsa("espacio")
        c.vueltas(1)
        q = (g.mem[P.CAJA + k] + (0 if bien or k < 11 else 1)) % 10
        while g.mem[P.MARCADA + k] != q:
            g.pulsa("espacio", "arriba" if (q - g.mem[P.MARCADA + k]) % 10 < 6 else "abajo")
            c.vueltas()
        g.pulsa("espacio")
        c.vueltas(1)
    c.vueltas(6)
    g.pulsa("espacio", "RETURN")
    c.cuadros(6)
    g.pulsa()


def caja(c):
    _caja(c, True)
    c.cuadros(50 * 4)


def caja_mal(c):
    _caja(c, False)
    c.cuadros(50 * 6)


def fin_detenido(c):
    _ve(c, 82, 10, 14)
    _hasta(c, lambda: c.g.mem[P.SALA] == 65, 400, 0)
    c.cuadros(50 * 8)


SITIO = "la sala y el sitio de Goody"
SOLO = SITIO + ", y se ha quitado a quien estorbaba"
VIENE = SOLO + "; al que viene se le ha llamado con su rutina, que sale al azar"
NADA = "nada"
ESCENAS = {
    "titulo": (P.titulo, titulo, NADA), "paseo": (P.partida, paseo, NADA), "escalera": (P.partida, escalera, SOLO), "ladrillo": (P.partida, ladrillo, SOLO),
    "tienda": (P.partida, tienda, SITIO + " y cuatro bolsas de dinero"), "bolsa": (P.partida, bolsa, SITIO), "montacargas": (P.partida, montacargas, SOLO),
    "rubia": (P.partida, rubia, SITIO), "ladron": (P.partida, ladron, VIENE + " y seis bolsas de dinero"), "policia": (P.partida, policia, VIENE), "gorila": (P.partida, gorila, VIENE),
    "helicoptero": (P.partida, helicoptero, VIENE), "rata": (P.partida, rata, VIENE), "camara": (P.partida, camara, SITIO), "pez": (P.partida, pez, SITIO),
    "agua": (P.partida, agua, SOLO), "estanque": (P.partida, estanque, SITIO), "mansion": (P.partida, mansion, SOLO), "tablon": (P.partida, tablon, SITIO), "banco": (P.partida, banco, SITIO),
    "obras": (P.partida, obras, SITIO), "tren": (P.partida, tren, SITIO), "alicates": (P.partida, alicates, SOLO + ", y las herramientas"), "se_equivoca": (P.partida, se_equivoca, SOLO + ", y las herramientas"),
    "calabozo": (P.partida, calabozo, SITIO + " y las herramientas"), "caja": (P.partida, caja, SITIO), "caja_mal": (P.partida, caja_mal, SITIO),
    "fin_detenido": (P.partida, fin_detenido, SITIO),
}
TOCADO = {k: v[2] for k, v in ESCENAS.items()}


def main(d, cuales):
    os.makedirs(d, exist_ok=True)
    for n in cuales or ESCENAS:
        monta, juega, _t = ESCENAS[n]
        c = Camara(monta())
        try:
            juega(c)
        except (AssertionError, RuntimeError, StopIteration) as e:
            print("MAL", n, repr(e))
        if c.im:
            c.guarda(os.path.join(d, n + ".gif"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
