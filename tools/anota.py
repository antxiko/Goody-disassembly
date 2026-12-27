#!/usr/bin/env python3
"""Hace src/<modulo>.notes con lo escrito a mano (src/<modulo>.mano) y los nombres de las variables (src/variables.txt).

Lo escrito a mano manda. Lo demas se comenta solo: la llamada, con lo que hace la rutina; el acceso a una variable, con su nombre; lo que va
con IX o IY, con el campo de la ficha; los puertos y la BIOS; y los operandos
que el propio juego cambia sobre la marcha. Lo que en otro modulo es la misma instruccion en el mismo sitio hereda su comentario.
Uso: anota.py              escribe las notas
     anota.py --faltan     ademas cuenta las que quedan sin comentar
     anota.py MOD A-B      ensenia lo que falta en ese tramo
"""
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "tools"))
from z80trace import Tracer  # noqa: E402
from contexto import Contexto, generico  # noqa: E402
from valores import Valores  # noqa: E402

S, W = os.path.join(RAIZ, "src"), os.path.join(RAIZ, "work")
ORG = {"cargador": 0x9000, "lector": 0xF000, "juego": 0x0100}
COPIA = {}
FICHA = {0: "estado", 1: "que bordes toca", 2: "su cuenta", 3: "X anterior, fraccion", 4: "X anterior", 5: "Y anterior, fraccion", 6: "Y anterior",
         7: "tipo, al crearla", 8: "postura, al crearla", 0xA: "marca de recogido", 0xB: "X, fraccion", 0xC: "X, en losetas", 0xD: "Y, fraccion",
         0xE: "Y, en losetas", 0xF: "tipo", 0x10: "postura", 0x11: "suelo, paredes y salto", 0x12: "su objeto, o cuenta", 0x13: "velocidad en X",
         0x14: "velocidad en Y", 0x15: "cuenta de la postura", 0x16: "columna del rectangulo", 0x17: "fila del rectangulo", 0x18: "sus sprites o su tamano",
         0x19: "sus sprites o su tamano, byte alto", 0x1A: "su dibujo", 0x1B: "su dibujo, byte alto", 0x1C: "ancho, en losetas", 0x1D: "alto, en puntos",
         0x1E: "tramos de su guion, o pasos", 0x1F: "tramos de su guion, byte alto", 0x20: "su guion", 0x21: "su guion, byte alto"}
CANAL = {0: "estado del canal", 1: "periodo", 2: "periodo, byte alto", 3: "lo que queda de nota", 4: "lo que queda, byte alto", 5: "envolvente de volumen",
         6: "envolvente de volumen, byte alto", 7: "por donde va la de volumen", 8: "por donde va, byte alto", 9: "espera de la de volumen",
         0xA: "ritmo de la de volumen", 0xB: "envolvente de tono", 0xC: "envolvente de tono, byte alto", 0xD: "por donde va la de tono",
         0xE: "por donde va, byte alto", 0xF: "espera de la de tono", 0x10: "ritmo de la de tono", 0x11: "por donde va la partitura",
         0x12: "la partitura, byte alto", 0x13: "la pila del canal", 0x14: "la pila, byte alto", 0x15: "volumen que suena", 0x16: "volumen de la nota",
         0x17: "fondo de la pila", 0x18: "fondo de la pila, byte alto"}
SALA = {-1: "marca de recogido", 0: "tipo, y bit 7 si ya se cogio", 1: "postura", 2: "X, fraccion", 3: "X", 4: "Y, fraccion", 5: "Y", 6: "su guion",
        7: "su guion, byte alto"}
DECORADO = {0: "columna de la pieza", 1: "fila de la pieza", 2: "que pieza", 3: "que pieza, byte alto"}
GUION = {0: "alto para chocar", 1: "ancho para chocar", 2: "el guion de lo que lanza", 3: "el guion, byte alto", 4: "que tipo lanza"}
TRAMO = {0: "pasos del tramo", 1: "velocidad en X", 2: "velocidad en Y"}
SPRITE = {0: "Y del sprite en la figura", 1: "X del sprite en la figura", 2: "color del sprite"}
OBSTACULO = {0: "si sigue cerrado", 1: "columna del obstaculo", 2: "fila del obstaculo", 3: "ancho del obstaculo", 4: "alto del obstaculo"}
CIFRA = {0: "sala de la cifra", 1: "columna de la cifra, y bit 7 si ya se cogio", 2: "fila de la cifra"}
NACE = {0: "sala en la que sale", 1: "Y, fraccion", 2: "Y", 3: "columna"}
# (desde, hasta, registro, campos): donde IX o IY no es una ficha
SALTADOS = [(0x6DB0, 0x6DFA, "iy", {0: "tipo del que pasa", 1: "primera postura", 2: "ultima postura"}), (0x6F94, 0x6FAA, "iy", {1: "columna donde se levanta", 2: "fila donde se levanta"}),
            (0x73F5, 0x7440, "iy", {0: "la loseta que se mira, contada desde la de Goody"}), (0x74B3, 0x7554, "iy", {0: "la sala de ese lado", 3: "la sala de arriba"}),
            (0x79D2, 0x7A1B, "iy", SALA), (0x7E11, 0x7E64, "iy", NACE), (0x7EA0, 0x7EDE, "iy", {0: "si queda esa bolsa"}),
            (0x82E8, 0x8336, "ix", {0: "tope de arriba", 1: "tope de abajo", 2: "columna del montacargas"}), (0x82E8, 0x8336, "iy", {4: "el decorado de la sala"}),
            (0x8336, 0x83C0, "ix", {0: "tope de arriba", 1: "tope de abajo"}), (0x83C0, 0x83F1, "iy", {0: "loseta", 1: "su dibujo", 2: "su dibujo, byte alto"}),
            (0x859E, 0x85C5, "iy", {0: "loseta de la puerta"}), (0x85F8, 0x8603, "ix", {0: "la ficha que toca", 1: "la ficha, byte alto"}),
            (0x861B, 0x862F, "iy", {0: "la rutina de su tipo", 1: "la rutina, byte alto"}), (0x8928, 0x89BC, "iy", CIFRA),
            (0x8A0E, 0x8A31, "iy", {0: "sala de la herramienta", 3: "que herramienta es"}), (0x8C36, 0x8C6A, "ix", {4: "X de la herramienta", 6: "Y de la herramienta"}),
            (0x8CEF, 0x8D2D, "ix", OBSTACULO), (0x8D58, 0x8D7C, "ix", {8: "postura del primer personaje: que rotulo"}), (0x8D7C, 0x8D83, "ix", {8: "la loseta del rotulo", 0x11: "la loseta del rotulo, al otro lado"}),
            (0x8F3E, 0x8F8B, "iy", DECORADO), (0x8F99, 0x8FC6, "iy", {0: "la direccion de la ficha de la sala", 1: "byte alto"}), (0x8FC6, 0x8FF9, "iy", {-1: "decorado", 0: "tipo, y bit 7 si ya se cogio"}),
            (0x8FFA, 0x901D, "iy", {0: "cuantas rutinas, o su direccion", 1: "la direccion, byte alto"}), (0x90A1, 0x93CD, "ix", CANAL), (0x94A8, 0x94BB, "iy", GUION),
            (0x9513, 0x957B, "iy", GUION), (0x957B, 0x9594, "iy", {0x12: "su objeto", 0x13: "velocidad en X", 0x14: "velocidad en Y", 2: "el guion de lo que lanza"}), (0x9594, 0x95AB, "iy", GUION),
            (0x97D5, 0x981F, "ix", {k: "%s cifra" % x for k, x in enumerate(("primera", "segunda", "tercera", "cuarta", "quinta"))} | {5: "fin de las cifras"}),
            (0x9B07, 0x9B40, "ix", {0: "la ficha que toca", 1: "la ficha, byte alto"}), (0x9DCA, 0x9F24, "iy", {0: "la tinta de esa fila de puntos"}), (0xA033, 0xA131, "iy", SPRITE),
            (0xA3C2, 0xA433, "iy", {0: "la loseta que hay pintada"}), (0xA3C2, 0xA433, "ix", {0: "la loseta del mapa"}), (0xA4CF, 0xA532, "ix", {0: "el dibujo de la herramienta", 1: "el dibujo, byte alto"})]
BITS = {0: {7: "viva", 6: "acaba de entrar", 4: "para borrar", 2: "dibujo del reves", 1: "de losetas", 0: "tiene fondo que reponer"},
        1: {7: "arriba del todo", 6: "abajo del todo", 5: "a la derecha del todo", 4: "a la izquierda del todo", 3: "saltando", 2: "en el segundo paso", 1: "muerto", 0: "quieto"},
        0x11: {7: "pared encima", 6: "suelo debajo", 5: "pared a la derecha", 4: "pared a la izquierda", 3: "salta", 2: "tira", 1: "ya esta en ello", 0: "le han dado"},
        0x13: {7: "hacia la izquierda"}, 0x14: {7: "hacia arriba"}}
BITS_CANAL = {7: "sonando", 6: "en silencio", 2: "envolvente de tono acabada", 1: "envolvente de volumen acabada", 0: "partitura acabada"}
BIOS = {0x0C: "lee un byte de otra ranura", 0x14: "escribe un byte en otra ranura", 0x5F: "cambia de pantalla", 0x62: "cambia los colores", 0xD5: "la palanca del mando",
        0xD8: "el disparo del mando", 0xE1: "arranca la cinta y busca la cabecera", 0xE4: "lee un byte de la cinta", 0xE7: "para la cinta", 0xEA: "arranca la cinta y graba la cabecera",
        0xED: "graba un byte en la cinta", 0xF0: "acaba de grabar", 0xF3: "enciende o apaga el motor de la cinta", 0x141: "lee una fila del teclado"}
PUERTO = {0x98: "a la VRAM", 0x99: "al VDP", 0xA0: "elige el registro del PSG", 0xA1: "su valor", 0xA8: "las ranuras de las cuatro paginas", 0xFE: "que RAM se ve en 0x8000"}


def corta(t):
    t = re.split(r"[.:;(]", t)[0].strip()
    return t[0].lower() + t[1:] if t[1:2].islower() else t


class Modulo:
    def __init__(self, m):
        self.m, self.org = m, ORG[m]
        with open(os.path.join(W, m + ".raw"), "rb") as f:
            self.raw = f.read()
        with open(os.path.join(W, m + ".trace.json"), encoding="utf-8") as f:
            self.tr = json.load(f)
        self.t, self.ins = Tracer(self.raw, self.org), []
        for k, a, b in self.tr["blocks"]:
            while k == "c" and a < b:
                self.ins.append(a)
                a += self.t.ilen(a)
        self.k = {a: i for i, a in enumerate(self.ins)}
        self.ent = set(self.tr["entries"])

    def b(self, a, i=0):
        a += i - self.org
        return self.raw[a] if 0 <= a < len(self.raw) else 0

    def w(self, a, i=0):
        return self.b(a, i) | self.b(a, i + 1) << 8

    def tramo(self, a):
        """Las instrucciones seguidas desde a hasta la siguiente entrada o doce, como las ensenia work/v.py."""
        i, out = self.k[a], []
        while i < len(self.ins) and (not out or self.ins[i] not in self.ent and self.ins[i] == out[-1] + self.t.ilen(out[-1])):
            out.append(self.ins[i])
            i += 1
        return out


def lee(n):
    with open(os.path.join(S, n), encoding="utf-8") as f:
        return [x.rstrip("\n") for x in f if x.strip() and not x.startswith("#")]


def reparte(lineas, mod, nombre):
    com, resto = {}, []
    for ln in lineas:
        if ln[0] in "C=":
            _c, a, t = ln.split(" ", 2)
            a = int(a, 16)
            if a not in mod.k:
                raise SystemExit("%s: %04X no es el principio de una instruccion: %s" % (nombre, a, t))
            for i, c in enumerate(t.split("|") if ln[0] == "=" else [t]):
                if c.strip():
                    com[mod.ins[mod.k[a] + i]] = c.strip()
        else:
            resto.append(ln)
    return resto, com


def propios(mod):
    """Direcciones que caen dentro de una instruccion y que el programa escribe: el operando que se cambia sobre la marcha."""
    d, dentro = {}, {}
    for a in mod.ins:
        for i in range(mod.t.ilen(a)):
            dentro[a + i] = a
    for a in mod.ins:
        op, op2 = mod.b(a), mod.b(a, 1)
        w = mod.w(a, 1) if op in (0x32, 0x22) else mod.w(a, 2) if op == 0xED and op2 in (0x43, 0x53, 0x63, 0x73) or op in (0xDD, 0xFD) and op2 == 0x22 else None
        if w in dentro:
            d.setdefault(w, dentro[w])
    return d


FLAG = {0: "si no", 1: "si si", 2: "si no llega", 3: "si pasa", 4: "", 5: "", 6: "si es positivo", 7: "si es negativo"}


def automatico(mod, rut, va, datos):
    out, prop = {}, propios(mod)
    suyo = {}
    for x, a in prop.items():
        suyo.setdefault(a, x)

    for i, a in enumerate(mod.ins):
        op, n, c = mod.b(a), mod.t.ilen(a), None
        op2 = mod.b(a, 1) if n > 1 else 0
        w = mod.w(a, 1) if n == 3 and op not in (0xDD, 0xFD) else (mod.w(a, 2) if n == 4 and (op == 0xED or op2 in (0x21, 0x22, 0x2A)) else None)
        if w is not None and w < 0x100 and op in (0x01, 0x11, 0x21) and mod.m == "juego":
            w = None                                          # es un numero, no una direccion
        seq = bytes(mod.raw[a - mod.org:a - mod.org + 8])
        if c:
            pass
        elif op in (0xC3, 0xCD) or (op & 0xC7) in (0xC2, 0xC4):
            c = BIOS.get(w) if w < 0x200 and w in BIOS else rut.get(w)
            if c and (op & 0xC7) == 0xC2:
                c = "%s: %s" % (["no", "si", "no", "si"][op >> 3 & 3] if op < 0xE0 else "salta", c)
        elif op in (0x18, 0x20, 0x28, 0x30, 0x38):
            c = rut.get(a + 2 + (op2 ^ 0x80) - 0x80)
            if c and op != 0x18:
                c = "%s: %s" % ({0x20: "no", 0x28: "si", 0x30: "no", 0x38: "si"}[op], c)
        elif w is not None:
            guarda = op in (0x32, 0x22) or (op == 0xED and op2 in (0x43, 0x53, 0x63, 0x73)) or op2 == 0x22 and op in (0xDD, 0xFD)
            if w in va:
                c = ("guarda " if guarda else "") + va[w]
            elif guarda and w in prop:
                c = "lo escribe dentro de la instruccion de 0x%04X" % prop[w]
            elif a in suyo:
                c = "el numero lo pone el programa sobre la marcha"
            elif w in datos and (op != 0x01):
                c = datos[w]
            elif w in rut and op != 0x01:
                c = "la rutina: " + rut[w]
        elif op in (0xDD, 0xFD) and n >= 3:
            r, d = "ix" if op == 0xDD else "iy", mod.b(a, 2)
            d -= 256 * (d > 127)
            t = next((t for x, y, q, t in SALTADOS if x <= a < y and q == r and (n < 4 or op2 == 0xCB or op2 == 0x36)), FICHA) if mod.m == "juego" else {}
            c = t.get(d)
            if op2 == 0xCB and c:
                q = mod.b(a, 3)
                bit, que = q >> 3 & 7, q >> 6
                nom = BITS.get(d, {}).get(bit) if t is FICHA else BITS_CANAL.get(bit) if t is CANAL and d == 0 else None
                c = ({1: "%s?", 2: "quita la marca: %s", 3: "pone la marca: %s"}.get(que, "%s") % nom) if nom else {1: "mira el bit %d: %s", 2: "quita el bit %d: %s", 3: "pone el bit %d: %s"}.get(que, "%d %s") % (bit, c)
            elif c and op2 == 0x36:
                q = mod.b(a, 3)
                c = "%s, a cero" % c if q == 0 else "%s: %s" % (c, "0x%02X" % q if q > 9 else q)
            elif c and 0x70 <= op2 < 0x78:
                c = "guarda " + c
            elif c and op2 in (0x34, 0x35):
                c = "%s, uno %s" % (c, "mas" if op2 == 0x34 else "menos")
        elif op in (0xD3, 0xDB):
            c = PUERTO.get(op2)
        elif n == 2 and a in suyo:
            c = "el numero lo pone el programa sobre la marcha"
        # giros que se repiten por todo el juego
        elif seq[:5] == b"\x85\x6f\x8c\x95\x67":
            c = "HL + A"
            for q in range(1, 5):
                out[mod.ins[i + q]] = "HL + A"
        elif seq[:5] == b"\x83\x5f\x8a\x93\x57":
            c = "DE + A"
            for q in range(1, 5):
                out[mod.ins[i + q]] = "DE + A"
        elif seq[:2] in (b"\x78\xb1", b"\x7a\xb3", b"\x7c\xb5", b"\x7b\xb2"):
            c = out[mod.ins[i + 1]] = "a cero?"
        elif op == 0xD9:
            c = "los otros registros"
        elif op == 0x08:
            c = "los otros A y banderas"
        elif op == 0xC9:
            c = "vuelve"
        elif op == 0xF3:
            c = "sin interrupciones"
        elif op == 0xFB:
            c = "con interrupciones"
        elif op in (0xC5, 0xD5, 0xE5, 0xF5) or op in (0xDD, 0xFD) and op2 == 0xE5:
            c = "lo aparta"
        elif op in (0xC1, 0xD1, 0xE1, 0xF1) or op in (0xDD, 0xFD) and op2 == 0xE1:
            c = "lo recupera"
        elif op == 0xAF:
            c = "cero"
        elif op == 0xA7:
            c = "es cero?"
        elif op == 0xE3 and seq[1] == 0xE3 or op == 0xE3 and out.get(mod.ins[i - 1]) == "espera al VDP":
            c = "espera al VDP"
        elif op == 0x10:
            c = "y asi hasta acabar"
        elif seq[:2] == b"\xed\xb0":
            c = "lo copia"
        elif seq[:2] == b"\xdd\x23" or seq[:2] == b"\xfd\x23":
            c = "el siguiente"
        elif op == 0x23:
            c = "avanza en la tabla"
        elif op in (0x5E, 0x4E, 0x66) and mod.b(a, 1) == 0x23 and mod.b(a, 2) in (0x56, 0x46):
            c = "de la tabla, byte bajo"
        elif op in (0x56, 0x46) and mod.b(a, -1) == 0x23 and mod.b(a, -2) in (0x5E, 0x4E):
            c = "de la tabla, byte alto"
        elif seq[:2] in (b"\xdd\x09", b"\xdd\x19", b"\xfd\x09", b"\xfd\x19"):
            c = "la ficha siguiente"
        elif op in (0x0B, 0x1B) and seq[1:3] in (b"\x78\xb1", b"\x7a\xb3", b"\x7b\xb2"):
            c = "uno menos"
        elif (op & 0xC7) == 0xC0:
            c = "si no es, vuelve" if op == 0xC0 else "si es, vuelve" if op == 0xC8 else "si no llega, vuelve" if op == 0xD8 else "si pasa, vuelve"
        elif op == 0x37:
            c = "acarreo: asi avisa a quien llama"
        elif op == 0x3F:
            c = "al reves"
        elif op == 0xEB:
            c = "cambia DE por HL"
        elif op in (0x87, 0x0F, 0x07, 0x29) or op == 0xCB and op2 in (0x3C, 0x3D, 0x39, 0x3F, 0x23, 0x25):
            k, x, d = 1, a + n, bytes(mod.raw[a - mod.org:a - mod.org + n])
            while bytes(mod.raw[x - mod.org:x - mod.org + n]) == d:
                k, x = k + 1, x + n
            v = a
            while bytes(mod.raw[v - n - mod.org:v - mod.org]) == d and v - n in mod.k:
                k, v = k + 1, v - n
            c = "%s %d" % ("x" if op in (0x87, 0x29) or op2 in (0x23, 0x25) and op == 0xCB else "entre", 2 ** k)
            if op == 0x07:
                c = "los bits altos, abajo"
            if op == 0x0F and k == 2:
                c = "los bits bajos, arriba"
        elif op in (0x06, 0x0E, 0x16) and a not in suyo:
            x, p = a + n, 0
            while p < 60 and x in mod.k and op == 0x06:
                if mod.b(x) == 0x10 and x + 2 + mod.b(x, 1) - 256 >= a:
                    c = "%d vueltas" % op2
                    break
                p, x = p + 1, x + mod.t.ilen(x)
        elif op == 0xFE and op2 == 0xFF:
            c = "0xFF: se acaba la lista"
        elif op == 0x12:
            c = "lo escribe en DE"
        elif op == 0x77:
            c = "lo escribe en HL"
        elif op == 0x7E:
            c = "lo lee de HL"
        elif op == 0x1A:
            c = "lo lee de DE"
        elif op == 0x13:
            c = "avanza el destino"
        if c and a not in out:
            out[a] = c
    return out


def etiquetas(mod, lineas):
    con = {int(x.split()[1], 16): x.split()[2] for x in lineas if x[0] == "L"}
    usados, out, base, n = set(con.values()), [], None, 0
    for a in mod.ins:
        if a in con:
            base, n = con[a], 0
        elif a in mod.ent and base:
            n += 1
            while "%s_%d" % (base, n) in usados:
                n += 1
            out.append("L 0x%04x %s_%d" % (a, base, n))
            usados.add("%s_%d" % (base, n))
    return out


def rutinas(mod, L):
    r = {int(p[1], 16): (p[2], corta(p[3]) if len(p) > 3 else "") for p in (x.split(" ", 3) for x in L) if p[0] == "L"}
    out, base = {a: t or n for a, (n, t) in r.items()}, None
    for a in mod.ins:
        if a in r:
            base = r[a][0]
        elif a in mod.ent and base:
            out[a] = "sigue en " + base
    return out


def hereda(mod, otro, todo):
    """Comentarios de otro modulo para los tramos de ocho instrucciones o mas que son iguales, aunque esten en otra direccion."""
    def forma(m, a):
        op, n = m.b(a), m.t.ilen(a)
        return (op, n) if n == 3 and op not in (0xDD, 0xFD) else tuple(m.raw[a - m.org:a - m.org + n])
    A, B = [forma(otro, a) for a in otro.ins], [forma(mod, a) for a in mod.ins]
    idx, out = {}, {}
    for i in range(len(A) - 8):
        idx.setdefault(tuple(A[i:i + 8]), i)
    i = 0
    while i < len(B) - 8:
        j = idx.get(tuple(B[i:i + 8]))
        if j is None:
            i += 1
            continue
        while i < len(B) and j < len(A) and A[j] == B[i]:
            if otro.ins[j] in todo:
                out[mod.ins[i]] = todo[otro.ins[j]]
            i, j = i + 1, j + 1
    return out


def endereza(mod, todo, com):
    """Tras un bit que se pregunta, el salto con Z es el "no" y el salto con NZ es el "si"."""
    for i, a in enumerate(mod.ins[:-1]):
        op, op2 = mod.b(a), mod.b(a, 1)
        x = op2 if op == 0xCB else mod.b(a, 3) if op in (0xDD, 0xFD) and op2 == 0xCB else 0
        if x >> 6 != 1 or not todo.get(a, "").endswith("?"):
            continue
        for b in mod.ins[i + 1:i + 3]:
            o = mod.b(b)
            if o not in (0x20, 0x28, 0xC2, 0xCA, 0xC0, 0xC8, 0xC4, 0xCC):
                break
            bien = "no" if o in (0x28, 0xCA, 0xC8, 0xCC) else "si"
            t = todo.get(b, "")
            if b not in com and re.match(r"(si|no): ", t):
                todo[b] = bien + t[2:]


def procesa():
    va, hecho = {int(x[:4], 16): re.split(r": bit |, bit |^bit 3, ", x[5:])[0] or x[5:] for x in lee("variables.txt")}, {}
    for m in ORG:
        mod = Modulo(m)
        fuente = m + ".mano"
        L, com = reparte(lee(fuente), mod, m) if os.path.exists(os.path.join(S, fuente)) else ([], {})
        dat = {int(p[1], 16): corta(p[4]) for p in (x.split(" ", 4) for x in L) if p[0] == "D"}
        todo = automatico(mod, rutinas(mod, L), va if m == "juego" else {}, dat)
        hecho[m] = [mod, L, com, todo]
    for m, de in COPIA.items():
        t = dict(hecho[de][3])
        t.update(hecho[de][2])
        h = hereda(hecho[m][0], hecho[de][0], t)
        h.update({x: c for x, c in hecho[m][3].items() if x not in h or not generico(c)})
        hecho[m][3] = h
    for m in hecho:
        mod, L, com, todo = hecho[m]
        todo.update(com)
        r = {int(p[1], 16): (p[2], corta(p[3]) if len(p) > 3 else "") for p in (x.split(" ", 3) for x in L) if p[0] == "L"}
        fijos = {a: d for a, (_n, d) in r.items()}
        fijos.update({int(p[1], 16): corta(p[4]) for p in (x.split(" ", 4) for x in L) if p[0] == "D"})
        if m == "juego":
            fijos.update(va)
        for _ in range(2):                                    # la segunda vuelta aprovecha lo que ha dicho la primera
            todo.update(Contexto(mod, {a: n for a, (n, _d) in r.items()}, {a: d for a, (_n, d) in r.items()}, todo, com, fijos).pasa())
        if m == "juego":
            for _ in range(2):
                for a, c in Valores(mod, {a: n for a, (n, _d) in r.items()}, todo, fijos, set(FICHA.values())).pasa().items():
                    if a not in todo or generico(todo[a]):
                        todo[a] = c
    for mod, _L, com, todo in hecho.values():
        endereza(mod, todo, com)
    return hecho


def main():
    h = procesa()
    if len(sys.argv) == 3:
        mod, L, com, todo = h[sys.argv[1]]
        a, b = (int(x, 16) for x in sys.argv[2].split("-"))
        print([hex(x) for x in mod.ins if a <= x < b and x not in todo])
        return
    for m, (mod, L, com, todo) in h.items():
        if "--faltan" in sys.argv:
            print(m, len(mod.ins), "instrucciones,", len(todo), "comentadas, %.1f %%" % (100 * len(todo) / max(1, len(mod.ins))))
        L = L + ["C 0x%04x %s" % x for x in sorted(todo.items())] + etiquetas(mod, L)
        with open(os.path.join(S, m + ".notes"), "w", encoding="utf-8", newline="\n") as f:
            f.write("# Generado por tools/anota.py a partir de src/%s.mano. No se edita.\n" % m + "\n".join(L) + "\n")


if __name__ == "__main__":
    main()
