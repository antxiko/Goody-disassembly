"""Lo que dicen los listados, comprobado sin ejecutar el juego. Sin numpy ni PIL."""
import glob
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "tools"))
import formatos as F  # noqa: E402
import monta_cinta  # noqa: E402

ORG = {"cargador": 0x9000, "lector": 0xF000, "juego": 0x0100}


def lee(*p):
    with open(os.path.join(RAIZ, *p), encoding="utf-8") as f:
        return f.read()


def crudo(m):
    with open(os.path.join(RAIZ, "work", m + ".raw"), "rb") as f:
        return f.read()


class Cinta(unittest.TestCase):
    def test_la_cinta_se_monta(self):
        """Con los cinco trozos sale el sha256 de la original. make verify lo hace con lo reensamblado."""
        d = tempfile.mkdtemp(dir=os.path.join(RAIZ, "work"))
        try:
            for m in tuple(ORG) + ("cola", "pantalla"):
                with open(os.path.join(d, m + ".bin"), "wb") as f:
                    f.write(crudo(m))
            self.assertEqual(hashlib.sha256(monta_cinta.monta(d)).hexdigest(), monta_cinta.SHA)
        finally:
            shutil.rmtree(d)


class Listados(unittest.TestCase):
    def test_todo_explicado(self):
        for m, org in ORG.items():
            n = len(crudo(m))
            hecho = bytearray(n)
            for k, a, b in json.loads(lee("work", m + ".trace.json"))["blocks"]:
                if k == "c":
                    hecho[a - org:b - org] = b"\1" * (b - a)
            for ln in lee("src", m + ".notes").splitlines():
                if ln.startswith("D "):
                    a, b = (int(x, 0) for x in ln.split()[1:3])
                    hecho[max(0, a - org):b - org] = b"\1" * (min(b, org + n) - max(a, org))
            self.assertEqual(hecho.count(0), 0, m)

    def test_todas_las_instrucciones_comentadas(self):
        for m in ORG:
            ins = [x for x in lee("src", m + ".asm").splitlines() if re.match(r"^\t(?!defb|defw|org).*;[0-9a-f]{4}", x)]
            self.assertEqual([x for x in ins if not re.search(r";[0-9a-f]{4}\s+;", x)], [], m)

    def test_los_comentarios_dicen_algo(self):
        """Ninguno se queda en "vuelve", "lo aparta" o "avanza en la tabla": dice que, de donde o para que."""
        import contexto
        for m in ORG:
            t = [ln.split(" ", 2)[2] for ln in lee("src", m + ".notes").splitlines() if ln.startswith("C ")]
            self.assertEqual([x for x in t if contexto.generico(x) or x == contexto.PONE], [], m)

    def test_ninguna_rutina_llamada_sin_nombre(self):
        for m in ORG:
            self.assertEqual(re.findall(r"call L_[0-9A-F]{4}", lee("src", m + ".asm")), [], m)

    def test_segunda_linea(self):
        for m in ORG:
            self.assertRegex(lee("src", m + ".asm").splitlines()[1], r"^; GOODY - MSX \(Opera Soft\) - ")

    def test_nada_de_mas(self):
        self.assertEqual({os.path.basename(x)[:-4] for x in glob.glob(os.path.join(RAIZ, "src", "*.asm"))}, set(ORG))

    def test_nada_de_otros_juegos(self):
        malos = ["living" + "stone", "cosa " + "nostra", "cosmic" + " sheriff", "turbo" + " girl", "mega" + "nova", "phan" + "tis", "hun" + "dra", "nona" + "med", "con" + "sola"]
        for f in glob.glob(os.path.join(RAIZ, "src", "*")) + glob.glob(os.path.join(RAIZ, "tools", "*.*")) + [os.path.join(RAIZ, "Makefile")]:
            if os.path.isfile(f) and "contenido_web" not in f and not f.endswith("z80msx.dll"):
                with open(f, encoding="utf-8", errors="replace") as h:
                    t = h.read().lower()
                for x in malos:
                    self.assertNotRegex(t, r"\b%s\b" % re.escape(x), os.path.basename(f))


class Datos(unittest.TestCase):
    def test_salas(self):
        self.assertEqual(sum(len(F.sala(n)[1]) for n in range(85)), 155)
        d = {F.sala(n)[0][4] for n in range(85)}
        self.assertLess(max(d), 70)

    def test_lo_que_se_recoge(self):
        """12 cifras, 12 jarras, 9 bolsas y 8 herramientas; cada herramienta, su sala y su obstaculo."""
        self.assertEqual((F.M[0x6ABA], F.M[0x6AEB]), (12, 9))
        self.assertEqual([F.M[0x6A69 + 2 * k] for k in range(8)], [F.M[0x6A7A + 6 * k] for k in range(8)])
        self.assertEqual([F.M[0x6A29 + 8 * k] for k in range(8)], [66] * 8)

    def test_el_truco(self):
        """Las teclas de la lista 0xA57F: G, O, D, Y."""
        nombre = {(3, 0x10): "G", (4, 0x10): "O", (3, 2): "D", (5, 0x40): "Y"}
        self.assertEqual(F.M[0xA57F], 4)
        self.assertEqual({nombre[F.M[0xA581 + 2 * k], F.M[0xA580 + 2 * k]] for k in range(4)}, set("GODY"))

    def test_de_de(self):
        self.assertIn(b"OBLIGACION DE \0\7\1DE DECLARARNOS", F.M)

    def test_efectos_sin_uso(self):
        """Nadie nombra los cuatro: ni una carga ni una partitura."""
        import re as r
        t = lee("src", "juego.asm")
        for d in ("0ac0eh", "0ac1fh", "0ac2bh", "0ac37h"):
            self.assertIsNone(r.search(r"\tld .*%s" % d, t), d)

    def test_el_grabador(self):
        """0xBD10: 22 bloques; 0xBD12: desde 0x0100; 0xBD1E: de 2048 bytes."""
        self.assertEqual(F.M[0xBD10:0xBD15], bytes.fromhex("0616210001"))
        self.assertEqual(F.M[0xBD1E:0xBD21], bytes.fromhex("110008"))


if __name__ == "__main__":
    unittest.main()
