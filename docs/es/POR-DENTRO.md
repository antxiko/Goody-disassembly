# Por dentro

## Las cifras

| | |
|---|---|
| Volcado | sha1 `6e5827da71e9496a2b4366d150cd0741d4de9bf1` |
| Bytes en los listados | 49.664 |
| Código | 14.138 bytes |
| Datos, todos con nombre | 35.526 bytes |
| Instrucciones | 6.670, comentadas 6.670: el 100,0 % |

Reensamblados, los tres listados dan **la cinta original byte a byte**.

Unas 950 instrucciones están comentadas a mano. Las demás las comenta un programa nuestro a partir de los nombres puestos a mano a rutinas, variables y campos: sigue qué lleva cada registro y qué se hace con él.

## La cinta

- `cargador.asm`: lo que se carga con `BLOAD"CAS:",R`. Copia el lector a 0xF000.
- `lector.asm`: busca 64 KB de RAM y lee la pantalla y las dos mitades del juego. La primera mitad acaba en 0x0100, **donde normalmente está la BIOS**, y por eso cambia la ranura cada vez que la llama.
- `juego.asm`: el juego, de 0x0100 a 0xBFFF.
- La pantalla de carga va **en el formato del Spectrum**, y un trozo del lector la traduce.

## Cómo está hecho

Lo que se mueve son fichas de 35 bytes, y caben 12: Goody, cuatro para lo que tira y siete para los demás. Hay **47 tipos de ficha**, cada uno con su rutina (0x5F16). Los que tiran cosas comparten una y se distinguen por un **guion**: tamaño, posturas y qué lanzan.

Cada sala es una ficha de pocos bytes: cuatro salidas, decorado, quién hay y qué rutinas propias tiene. Una lleva el montacargas, otra el agua, otra los cubos de basura. Los decorados se montan con piezas que se repiten por toda la ciudad.

| En `juego.asm` | |
|---|---|
| `vuelta` (0x6E2A) | la vuelta principal |
| `mueve_a_goody` (0x6E59) | Goody |
| `pierde_vida` (0x7244) | perder una vida, y el truco |
| `cambia_de_sala` (0x74B3) | pasar de sala |
| `pon_escalera` (0x75A7) | poner la escalera |
| `sube_por_escalera` (0x765F) | subir y bajar por ella |
| `echa_combinacion` (0x77BF) | sortear la combinación |
| `t_ladron` (0x7EA0) | el que roba el dinero |
| `t_rubia` (0x7F1C) | la rubia |
| `montacargas` (0x82D2) | el montacargas |
| `tienda` (0x89BC) | la ferretería |
| `comprueba_combinacion` (0x8B45) | comprobar la combinación |
| `usa_herramienta` (0x8BFD) | usar una herramienta |
| `andador_tren` (0x8DBF) | el metro |
| `calabozo` (0x8EC6) | el calabozo |
| `monta_decorado` (0x8F1F) | montar un decorado |
| `fin_caja` (0x9874) | el final bueno |
| `mira_truco` (0xA588) | mirar el truco |

Está hecho sobre el programa de *Livingstone Supongo*, del año anterior: unas 2.900 instrucciones son las mismas.

## Comprobado

- Los decorados de las 85 salas, dibujados con los datos, contra la pantalla que pinta el juego: **0 puntos distintos**.
- La dirección de cada dibujo de los personajes, igual a la que calcula el juego.
- El truco, la caja con la combinación buena y con una cifra mal, la salida del calabozo, el metro y qué abre cada herramienta, ejecutados.

**Sin comprobar:** no lo hemos jugado de principio a fin ni en un MSX de verdad.

## Rehacerlo

Pon tu cinta en la raíz como `goody.tsx` y ejecuta `make`. Con la BIOS de un MSX1 en la variable `MSX_BIOS`, `make imagenes`, `make gif`, `make sonidos` y `make test_juego` rehacen lo demás.
