#!/usr/bin/env python3
"""La cinta (un TSX), en las dos direcciones.

  prepara   de la cinta a los binarios que se desensamblan, cada uno en la direccion donde se ejecuta:
              cargador.raw  0x9000-0x901F del BIN "goody": copia el lector a 0xF000
              lector.raw    0xF000-0xF2DF: busca la RAM y lee la cinta (en el BIN, 0x9020)
              cola.raw      0x9300: el ultimo byte del BIN
              pantalla.raw  0xA000-0xBAFF: la pantalla de carga, como las del Spectrum
              juego.raw     0x0100-0xBFFF: el juego, de los dos ultimos bloques
  monta     de lo ensamblado (work/monta/*.bin) y src/cinta.json a la cinta entera, y mira que su sha256 es el de la original
"""
import hashlib
import json
import os
import struct
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(RAIZ, "work")
SHA = "058a94e45d65b01e967d82b229cdf72edbdfb0061c8442bddd39e0555c0e3c84"
CABECERA = b"\xD0" * 10 + b"goody "


def lee(*r):
    with open(os.path.join(*r), "rb") as f:
        return f.read()


def bloques():
    """{numero de bloque del TSX: datos}"""
    return {n: lee(W, "cinta", "block%02d.raw" % n) for n in range(4, 9)}


def trozos():
    b = bloques()
    c = b[5][6:]
    assert b[4] == CABECERA and struct.unpack("<HHH", b[5][:6]) == (0x9000, 0x9300, 0x9000)
    return {"cargador": c[:0x20], "lector": c[0x20:0x300], "cola": c[0x300:], "pantalla": b[6], "juego": b[7] + b[8]}


def monta(c):
    d = {n: lee(c, n + ".bin") for n in ("cargador", "lector", "cola", "pantalla", "juego")}
    datos = {"block04.raw": CABECERA, "block05.raw": struct.pack("<HHH", 0x9000, 0x9300, 0x9000) + d["cargador"] + d["lector"] + d["cola"],
             "block06.raw": d["pantalla"], "block07.raw": d["juego"][:0x3F00], "block08.raw": d["juego"][0x3F00:]}
    with open(os.path.join(RAIZ, "src", "cinta.json"), encoding="utf-8") as f:
        man = json.load(f)
    out = bytearray(b"ZXTape!\x1a" + bytes(man["version"]))
    for b in man["blocks"]:
        head = bytes.fromhex(b["head"])
        pay = datos[b["data"]] if b.get("data") else b""
        out.append(b["id"])
        if b["id"] == 0x4B:
            out += struct.pack("<I", len(head) + len(pay))
        out += head + pay
    return bytes(out)


def main():
    if sys.argv[1] == "prepara":
        for n, x in trozos().items():
            with open(os.path.join(W, n + ".raw"), "wb") as f:
                f.write(x)
        return 0
    t = monta(sys.argv[2])
    h = hashlib.sha256(t).hexdigest()
    print("  cinta: %d bytes  %s  %s" % (len(t), h, "IDENTICA a la original" if h == SHA else "DISTINTA"))
    return h != SHA


if __name__ == "__main__":
    sys.exit(main())
