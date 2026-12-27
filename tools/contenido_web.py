#!/usr/bin/env python3
"""EL CONTENIDO de la web de este juego: lo unico que es de este juego. Las cifras las comprueba tests/test_web.py."""

NOMBRE = 'Goody'
EDITOR = 'Opera Soft'
ANIO = 1987
REPOSITORIO = 'https://github.com/antxiko/Goody-disassembly'
SHA1 = '6e5827da71e9496a2b4366d150cd0741d4de9bf1'
TAM = 49664
CODIGO = 14138
DATOS = 35526
RUTINAS = 798
INSTRUCCIONES = 6670
COMENTARIOS = 6670


def densidad(idioma):
    """El porcentaje comentado, con la coma o el punto de cada idioma."""
    d = "%.1f" % (100.0 * COMENTARIOS / INSTRUCCIONES)
    return d.replace(".", ",") if idioma == "es" else d


PIE_LEGAL = {'es': '<em>Goody</em> es un juego de Opera Soft de 1987 para MSX. Todos los derechos sobre el juego siguen siendo de sus '
       'titulares. Este trabajo es de preservaci&oacute;n, estudio y documentaci&oacute;n, y la imagen del original no se '
       'distribuye.',
 'en': '<em>Goody</em> is a 1987 Opera Soft game for the MSX. All rights in the game remain with their holders. This is '
       'preservation, study and documentation work, and the image of the original is not distributed.'}

PORTADA = {'es': {'titulo': 'Goody - desensamblado comentado',
        'claim': 'Un ladr&oacute;n, ocho herramientas y un banco. Aqu&iacute; est&aacute; <b>el mapa entero, d&oacute;nde '
                 'est&aacute;n las doce cifras de la caja fuerte y qu&eacute; herramienta abre cada puerta</b>. Y sus secretos: '
                 '<b>cuatro teclas que dan vidas para siempre</b>, una cifra que se sortea y no est&aacute; en ning&uacute;n '
                 'sitio y <b>el programa con el que Opera grababa sus cintas</b>.',
        'ficha': ['Opera Soft - <b>1987</b>',
                  '<b>82</b> salas y <b>12</b> cifras',
                  '<b>cinta</b>',
                  '<b>MSX</b>, 64 KB',
                  'Volcado <b>6e5827da...</b>'],
        'aviso': '<b>Aqu&iacute; no hay capturas de otro emulador.</b> Cada imagen sale de <b>los datos de la cinta</b> o de '
                 '<b>ejecutarla</b> en un emulador nuestro. A muchas escenas se llega escribiendo en la memoria la sala y el '
                 'sitio de Goody.'},
 'en': {'titulo': 'Goody - commented disassembly',
        'claim': "One thief, eight tools and a bank. Here is <b>the whole map, where the safe's twelve digits are and which tool "
                 'opens each door</b>. And its secrets: <b>four keys that give lives for ever</b>, a digit that is drawn but is '
                 'nowhere to be found and <b>the program Opera used to record its tapes</b>.',
        'ficha': ['Opera Soft - <b>1987</b>',
                  '<b>82</b> rooms and <b>12</b> digits',
                  '<b>tape</b>',
                  '<b>MSX</b>, 64 KB',
                  'Dump <b>6e5827da...</b>'],
        'aviso': "<b>There are no screenshots from another emulator here.</b> Every picture comes from <b>the tape's own "
                 'data</b> or from <b>running it</b> on an emulator of ours. Many scenes are reached by writing the room and '
                 "Goody's position into memory."}}

PAGINAS = [[('THE-GAME.html',
   'EL-JUEGO.html',
   'The game',
   'El juego',
   'the keys, the shop, the ladder, the safe and the ending',
   'las teclas, la ferreter&iacute;a, la escalera, la caja y el final'),
  ('THE-MAP.html',
   'EL-MAPA.html',
   'The map',
   'El mapa',
   'the 82 rooms, the twelve digits, the money and the doors',
   'las 82 salas, las doce cifras, el dinero y las puertas'),
  ('THE-DANGERS.html',
   'LOS-PELIGROS.html',
   'The dangers',
   'Los peligros',
   'the police, the thief, the blonde, the gorilla and the rest',
   'la polic&iacute;a, el ladr&oacute;n, la rubia, el gorila y los dem&aacute;s'),
  ('THE-SOUND.html',
   'EL-SONIDO.html',
   'The sound',
   'El sonido',
   'the music, twelve effects and four that never play',
   'la m&uacute;sica, doce efectos y cuatro que no suenan nunca'),
  ('THE-TEXTS.html',
   'LOS-TEXTOS.html',
   'The texts',
   'Los textos',
   'everything it writes, translated',
   'todo lo que escribe, traducido')],
 [('SECRETS-AND-BUGS.html',
   'SECRETOS-Y-FALLOS.html',
   'Secrets and bugs',
   'Secretos y fallos',
   "the cheat, the missing digit and Opera's tape recorder",
   'el truco, la cifra que falta y el grabador de cintas de Opera')],
 [('UNDER-THE-HOOD.html',
   'POR-DENTRO.html',
   'Under the hood',
   'Por dentro',
   'the tape and how the city is built',
   'la cinta y c&oacute;mo est&aacute; hecha la ciudad')]]

VIEJAS = {}

LOGOTIPO = 'pantalla_titulo.png'
