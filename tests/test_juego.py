"""El juego, ejecutado en nuestro emulador (tools/maquina.py). Hace falta la BIOS de un MSX1 (MSX_BIOS), numpy y PIL."""
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "tools"))
import numpy as np  # noqa: E402
import escenas as E  # noqa: E402
import formatos as F  # noqa: E402
import partida as P  # noqa: E402
import sonidos  # noqa: E402
from maquina import VUELTA  # noqa: E402
from vdp import PALETA  # noqa: E402

J = P.JUGADOR


def salta(g, d, a=None):
    """Sigue la partida como si se hubiera llamado a d desde la vuelta principal."""
    g.hasta_pc(VUELTA)
    g.z.sp -= 2
    g.mem[g.z.sp], g.mem[g.z.sp + 1] = VUELTA & 255, VUELTA >> 8
    if a is not None:
        g.z.a = a
    g.z.pc = d


class Dibujos(unittest.TestCase):
    def test_los_decorados(self):
        """Los de las 85 salas, montados por el juego y por formatos.py: 0 losetas distintas."""
        g = P.partida()
        for n in range(85):
            d = F.sala(n)[0][4]
            g.mem[P.DECORADO] = d
            g.llama(0x8F1F)
            self.assertEqual(bytes(g.mem[0xAC62:0xAC62 + 640]), bytes(v for f in F.decorado(d) for v in f), n)

    def test_las_salas_en_la_pantalla(self):
        """Las 85, recien pintadas por el juego, contra las imagenes de la web sin gente: 0 puntos distintos."""
        from imagenes import sala
        for n in range(85):
            g = P.partida()
            g.mem[P.DECORADO] = F.sala(n)[0][4]
            g.llama(0xA35C)
            g.llama(0x8F1F)
            g.llama(0xA3D3)
            i = g.indices()[:160]
            v = np.array(PALETA, np.uint8)[i]
            v[i == 0] = PALETA[1]
            self.assertEqual(int((np.asarray(sala(n, gente=False)) != v).any(axis=2).sum()), 0, n)

    def test_las_figuras(self):
        """La direccion de cada dibujo, sacada por el juego (0xA153) y por formatos.py."""
        g = P.partida()
        for n, r in F.FIG.items():
            for k, x in enumerate(r):
                g.llama(0xA153, a=k, bc=n, ix=J + 11 * P.LARGO)
                self.assertEqual(g.z.h << 8 | g.z.l, (x & 0x7FFF) + 2, (n, k))


class Reglas(unittest.TestCase):
    def test_empieza(self):
        g = P.partida()
        self.assertEqual([g.mem[a] for a in (P.SALA, P.VIDAS, P.ENERGIA, P.DINERO)], [80, 15, 22, 0])

    def test_el_truco(self):
        """G, O, D e Y a la vez en el titulo: se muere y siguen 15 vidas. La K, en la partida, lo quita."""
        g = P.titulo()
        for _ in range(50):
            g.un_cuadro()
        g.pulsa("G", "O", "D", "Y")
        for _ in range(100):
            g.un_cuadro()
        g.pulsa()
        self.assertEqual(g.mem[0x7247], 0)
        g.pulsa("espacio")
        g.hasta_pc(VUELTA)
        g.pulsa()
        salta(g, 0x7244)
        g.hasta_pc(VUELTA)
        self.assertEqual(g.mem[P.VIDAS], 15)
        g.pulsa("K")
        for _ in range(3):
            g.hasta_pc(VUELTA)
        g.pulsa()
        self.assertEqual(g.mem[0x7247], 0x3D)
        salta(g, 0x7244)
        g.hasta_pc(VUELTA)
        self.assertEqual(g.mem[P.VIDAS], 14)

    def test_la_combinacion_cambia(self):
        """Sale de una cuenta que no para en el titulo; las doce son cifras."""
        v = set()
        for n in (20, 75, 130):
            g = P.titulo()
            for _ in range(n):
                g.un_cuadro()
            g.llama(0x77BA)
            c = bytes(g.mem[P.CAJA:P.CAJA + 12])
            self.assertLess(max(c), 10)
            v.add(c)
        self.assertGreater(len(v), 1)

    def test_doce_cifras(self):
        """Hay doce cifras repartidas, y la caja mira doce, aunque se sortean trece."""
        n = 0
        while F.M[0x5EF1 + 3 * n] != 0xFF:
            n += 1
        self.assertEqual((n, F.M[0x8B4C:0x8B4E]), (12, b"\x06\x0c"))
        g = P.partida()
        for mal in range(13):
            for k in range(13):
                g.mem[P.MARCADA + k] = (g.mem[P.CAJA + k] & 15) + (k == mal)
            g.llama(0x8B45)
            self.assertEqual(g.z.f & 1, int(mal < 12), mal)

    def test_cada_cifra_da_una_vida(self):
        g = P.partida()
        P.a_sala(g, 27, 25, 8)
        c = E.Camara(g)
        g.pulsa("derecha")
        E._hasta(c, lambda: g.mem[P.VIDAS] == 16, 60, 0)

    def test_la_caja_se_abre(self):
        c = E.Camara(P.partida())
        E._caja(c, True)
        c.g.hasta_pc(0x9883)                                  # espera_y_titulo, detras del texto de la quiebra
        self.assertEqual(c.g.mem[P.SALA], 59)

    def test_una_cifra_mal_es_la_carcel(self):
        c = E.Camara(P.partida())
        E._caja(c, False)
        E._hasta(c, lambda: c.g.mem[P.SALA] == 82, 60, 0)

    def test_las_herramientas(self):
        """Cada una abre lo suyo, y con las demas suena la alarma."""
        for n in range(8):
            for h in range(8):
                g = P.partida()
                g.mem[P.LLEVA + 3] = h
                g.mem[P.SALA] = F.M[0x6A69 + 2 * n]
                g.llama(0x8D47, a=h)
                self.assertEqual(g.z.f & 1, int(n != h), (n, h))

    def test_salir_del_calabozo(self):
        c = E.Camara(P.partida())
        E.calabozo(c)
        self.assertLess(c.g.mem[J + 0x0C], 18)
        self.assertEqual(c.g.mem[P.OBSTACULOS + 25], 0)

    def test_energia(self):
        """Un punto cada ocho segundos: de 22 a nada, 176 segundos."""
        g = P.partida()
        g.mem[P.ENERGIA], g.mem[0xAF04] = 22, 8
        for n in range(1, 17):
            g.mem[0xAEFA] |= 0x40
            g.llama(0x88FF)
            self.assertEqual(g.mem[P.ENERGIA], 22 - n // 8)

    def test_el_tren(self):
        c = E.Camara(P.partida())
        E.tren(c)
        self.assertEqual(c.g.mem[P.SALA], 64)


class Sonido(unittest.TestCase):
    def test_la_musica_vuelve(self):
        cu, v = sonidos.graba("musica")
        self.assertEqual((len(cu), v), (3928, 1576))


class Restos(unittest.TestCase):
    def test_no_se_ejecutan(self):
        """La version anterior y el grabador de cinta: ni una instruccion ejecutada en todas las escenas."""
        g = P.titulo()
        n = 0
        for k, (monta, juega, _t) in E.ESCENAS.items():
            g = monta()
            juega(E.Camara(g))
            n += sum(1 for a in range(0xBAE7, 0xC000) if g.fue[a])
        self.assertEqual(n, 0)


if __name__ == "__main__":
    unittest.main()
