# Secretos y fallos

## Vidas para siempre

En el título, aprieta **G, O, D e Y a la vez**. Son las letras de GOODY. Después empieza la partida: mueres, pero siguen quedando quince.

El juego cambia un solo byte de su propio programa (0x7247 de `juego.asm`): donde pone «quita una», pasa a no poner nada. Durante la partida, la tecla **K** lo deja como estaba. Está comprobado ejecutándolo.

## La cifra número trece

El manual dice que hay que reunir **trece** cilindros. El juego sortea trece cifras (0x77BF). Pero por la ciudad solo hay **doce**, y la caja solo mira doce.

La decimotercera se guarda en la memoria y no vuelve a usarse. No te falta ninguna.

## El programa que grababa la cinta

Al final de la cinta hay unos 1.300 bytes que no se ejecutan jamás. Son restos de la memoria de Opera, que se grabaron con todo lo demás:

- **Un trozo de una versión anterior de Goody**, preparado para otro sitio de la memoria. Es casi el mismo programa.
- **Un programa para grabar el juego en cinta** (0xBD00). Lee la memoria desde 0x0100 y la escribe en **22 bloques de 2.048 bytes**, con el borde de la pantalla cambiando de color en cada byte.

La cinta que se vendió va de otra manera, en dos trozos grandes. En el cargador queda además un nombre suelto: `MASTER BIN`.

## Otros restos

- **El título, a medias.** La memoria se guardó con el juego en marcha: el mapa de la pantalla es el del título, y las vidas son quince.
- **Teclas de otro ordenador.** El título dice `BS.... DEL` y `STOP... CTRL`. Lo de la derecha coincide con **las teclas del Amstrad**: allí, según las instrucciones de la época, se vuelve al título con DEL y se para con CTRL.
- **Una sala que no se ve.** La 81 es un pozo con montacargas y un policía. Ninguna salida lleva a ella.
- **Cuatro efectos de sonido** que no suenan nunca. Se pueden oír en [El sonido](EL-SONIDO.html).
- **Tres personajes sin estrenar.** En 0x95AB hay tres maneras de moverse que no usa nadie.

## Detalles

- **Opera, dentro de Opera.** El banco que se queda sin dinero es Opera, y la primera estación de metro también.
- **El calabozo se abre una vez.** Si ya usaste la llave, la pared sigue abierta en toda la partida.
- **Se frena solo.** Con pocos personajes en pantalla, el juego pierde el tiempo a propósito (0x7440), para ir siempre parecido.

## Las ediciones

- La cinta de Opera Soft y la de *Opera Storys 1* llevan el mismo juego. Una de las copias que hay tiene un byte distinto.
- En dos recopilatorios italianos sale con otros nombres. Uno es *Il Ladrone*.
- Hay una versión para MSX2 en disco. No está aquí.
