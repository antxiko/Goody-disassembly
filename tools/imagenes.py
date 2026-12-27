#!/usr/bin/env python3
"""Las imagenes de la web, dibujadas desde los datos de la cinta (tools/formatos.py): el mapa, las 85 salas, los personajes y los objetos.

Uso: imagenes.py carpeta
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formatos as F  # noqa: E402
from vdp import PALETA  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

P = [tuple(c) for c in PALETA]
NOMBRE = {0: "goody", 1: "ladrillo", 4: "herramientas", 5: "lanzador", 6: "fajo", 7: "gorila", 11: "bolsa", 13: "vibora", 14: "policia", 15: "pez", 16: "amarillo", 18: "explosion", 19: "luna",
          20: "rotulos", 21: "jarra", 23: "helicoptero", 24: "camara", 25: "rata", 27: "gota", 28: "mano", 30: "charly", 31: "rubia", 32: "obrero", 34: "bomba", 35: "bola", 39: "pala",
          41: "oficinista", 44: "fantasma"}
HERRAMIENTAS = ("alicates", "taladro", "destornillador", "sierra", "llave", "llave_inglesa", "martillo", "soplete")


def pinta_figura(im, d, x, y, s=1):
    an, al, g = F.dibujo(d)
    for r in range(al):
        for c in range(an):
            if g[r][c]:
                im.paste(P[g[r][c]], (x + c * s, y + r * s, x + c * s + s, y + r * s + s))
    return an, al


def sala(n, gente=True, extra=False):
    m = F.decorado(F.sala(n)[0][4])
    im = Image.new("RGB", (256, F.FILAS * 8))
    px = im.load()
    for f in range(F.FILAS):
        for c in range(32):
            pat, col = F.loseta(m[f][c])
            for y in range(8):
                for x in range(8):
                    px[c * 8 + x, f * 8 + y] = P[(col[y] >> 4 if pat[y] & 0x80 >> x else col[y] & 15) or 1]
    if gente:
        for g in F.sala(n)[1]:
            v, q = F.FIG[g[1]], g[2]
            if g[1] == 20 and n in (63, 68, 71):             # el rotulo de la via lo pone el de la sala de antes (0x8D58)
                q = next(x[2] for x in F.sala(n - 1)[1] if x[1] == 20)
            pinta_figura(im, v[min(q, len(v) - 1)], (g[4] * 256 + g[3]) // 32, (g[6] * 256 + g[5]) // 32)
    if extra:                                                # lo que se coge: jarras, bolsas, cifras y herramientas
        for t, base, y0 in ((21, 0x6ABA, 0x80), (11, 0x6AEB, 0x20)):
            for k in range(F.M[base]):
                r, _q, x, y = F.M[base + 1 + 4 * k:base + 5 + 4 * k]
                if r == n:
                    pinta_figura(im, F.FIG[t][0], x * 8, (y * 256 + y0) // 32)
        d = ImageDraw.Draw(im)
        for k in range(12):
            r, x, y = F.M[0x5EF1 + 3 * k:0x5EF4 + 3 * k]
            if r == n:
                d.rectangle((x * 8 - 4, y * 8 - 6, x * 8 + 14, y * 8 + 10), fill=P[11], outline=P[1])
                d.text((x * 8 + 5, y * 8 + 2), str(k + 1), P[1], font=ImageFont.load_default(size=14), anchor="mm")
        for k in range(8):
            if F.M[0x6A69 + 2 * k] == n:
                o = F.M[0x6A7A + 6 * k:0x6A80 + 6 * k]
                d.rectangle((o[2] * 8, o[3] * 8, (o[2] + o[4]) * 8 - 1, (o[3] + o[5]) * 8 - 1), outline=P[13], width=2)
                x, y = max(2, min(236, (2 * o[2] + o[4]) * 4 - 9)), (2 * o[3] + o[5]) * 4 - 8
                d.rectangle((x, y, x + 19, y + 17), fill=P[1])
                pinta_figura(im, F.FIG[4][k], x + 2, y + 2)
            r, _m, _t, q, _x, x, _y, y = F.M[0x6A29 + 8 * k:0x6A31 + 8 * k]
            if r == n:
                pinta_figura(im, F.FIG[4][q], x * 8, y * 8)
    return im


def salidas(n):
    return {k: v for k, v in zip(("izq", "abajo", "der", "arriba"), F.sala(n)[0]) if v < 85}


PLANO = [("LA GUARIDA Y EL PATIO", "THE HIDEOUT AND THE YARD", ["80 0 1 66 2 3 4 5"]),
         ("LA MANSION", "THE MANSION", [". . . 11 12", ". . . 10 60", "6 7 8 9 13"]),
         ("METRO DE OPERA A GONZO, Y LAS OBRAS", "SUBWAY FROM OPERA TO GONZO, AND THE BUILDING SITE", [". . . . 28 27 29 32", "62 63 64 24 25 26 30 31", "22 23 33"]),
         ("METRO DE GONZO A RETIRO, Y EL PARQUE", "SUBWAY FROM GONZO TO RETIRO, AND THE PARK", ["67 68 69 34 35 36 37 38", "39 40 41 42 43"]),
         ("METRO DE RETIRO A BANCO, Y EL BANCO", "SUBWAY FROM RETIRO TO BANCO, AND THE BANK", ["70 71 72 44 45 46 47 48", "49 50 51 52 53 54"]),
         ("EL SOTANO DEL BANCO Y LAS ALCANTARILLAS", "THE BANK'S CELLAR AND THE SEWERS", [". . 55", ". . 56", "59 58 57 61 73 79 74 17", "19 20 75 15 16 18 76 77", "78 21 14"]),
         ("DETENIDO", "UNDER ARREST", ["65 82"])]


def mapa(idioma="es"):
    k = ("es", "en").index(idioma)
    t = [dict(izq="izq.", der="der.", arriba="arriba", abajo="abajo"), dict(izq="left", der="right", arriba="up", abajo="down")][k]
    W, H, TI = 262, 190, 44
    filas = [f.split() for _a, _b, r in PLANO for f in r]
    assert sorted(int(x) for f in filas for x in f if x != ".") == list(range(81)) + [82]
    im = Image.new("RGB", (8 * W + 6, sum(TI + len(r) * H for *_x, r in PLANO) + 6), (24, 24, 32))
    d, gr, ti, pe = ImageDraw.Draw(im), ImageFont.load_default(size=20), ImageFont.load_default(size=28), ImageFont.load_default(size=15)
    y = 6
    for z in PLANO:
        d.text((8, y + 4), z[k], P[11], font=ti)
        y += TI
        g = [f.split() for f in z[2]]
        en = {int(v): (i, j) for j, f in enumerate(g) for i, v in enumerate(f) if v != "."}
        for n, (i, j) in en.items():
            x, yy = 6 + i * W, y + j * H
            im.paste(sala(n, extra=True), (x, yy))
            d.text((x, yy + 161), str(n), P[15], font=gr)
            r = []
            for lado, v in salidas(n).items():
                dx, dy = dict(izq=(-1, 0), der=(1, 0), arriba=(0, -1), abajo=(0, 1))[lado]
                if en.get(v) != (i + dx, j + dy):
                    r.append("%s %d" % (t[lado], v))
            d.text((x + 34, yy + 165), "   ".join(r), P[11], font=pe)
        y += len(g) * H
    return im


def tira(n, s=3):
    v = list(dict.fromkeys(F.FIG[n]))
    v = [d for d in v if F.dibujo(d)[1] < 64]              # detras de la ultima figura ya no hay posturas
    if n == 0:                                               # las de Goody, sin las vueltas del reves
        v = [d for d in v if not d >> 15]
    an, al = max(F.dibujo(d)[0] for d in v), max(F.dibujo(d)[1] for d in v)
    por = max(1, min(len(v), 900 // ((an + 4) * s)))
    im = Image.new("RGB", ((an + 4) * s * por, (al + 4) * s * -(-len(v) // por)), (70, 70, 110))
    for i, d in enumerate(v):
        pinta_figura(im, d, ((an + 4) * (i % por) + 2) * s, ((al + 4) * (i // por) + 2) * s, s)
    return im


def main(c):
    os.makedirs(os.path.join(c, "salas"), exist_ok=True)

    def g(n, im):
        im.quantize(64, dither=Image.Dither.NONE).save(os.path.join(c, n + ".png"), optimize=True)
    for n in range(85):
        g("salas/sala_%02d" % n, sala(n))
    for suf, i in (("", "es"), ("_en", "en")):
        m = mapa(i)
        g("mapa" + suf, m)
        g("mapa%s_peq" % suf, m.resize((m.width // 2, m.height // 2), Image.LANCZOS))
    for n, x in NOMBRE.items():
        g("fig_" + x, tira(n))
    for k, x in enumerate(HERRAMIENTAS):
        i = Image.new("RGB", (72, 60), (70, 70, 110))
        pinta_figura(i, F.FIG[4][k], 4, 4, 4)
        g("her_" + x, i)
    import numpy as np
    import pantalla
    import partida
    j = partida.titulo()
    for _ in range(330):
        j.un_cuadro()
    pantalla.a_imagen(np.frombuffer(bytes(j.cuadro), np.uint8).reshape(192, 256), 2).save(os.path.join(c, "pantalla_titulo.png"), optimize=True)


if __name__ == "__main__":
    main(sys.argv[1])
