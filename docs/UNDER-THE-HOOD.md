# Under the hood

## The figures

| | |
|---|---|
| Dump | sha1 `6e5827da71e9496a2b4366d150cd0741d4de9bf1` |
| Bytes in the listings | 49,664 |
| Code | 14,293 bytes |
| Data, all of it named | 35,371 bytes |
| Instructions | 6,741, commented 6,741: 100.0% |

Reassembled, the three listings give **the original tape byte for byte**.

About 950 instructions are commented by hand. The rest are commented by a program of ours, from the names given by hand to routines, variables and fields: it follows what each register holds and what is done with it.

## The tape

- `cargador.asm`: what `BLOAD"CAS:",R` loads. It copies the reader to 0xF000.
- `lector.asm`: looks for 64 KB of RAM and reads the screen and the two halves of the game. The first half ends up at 0x0100, **where the BIOS normally is**, so it switches the slot every time it calls it.
- `juego.asm`: the game, from 0x0100 to 0xBFFF.
- The loading screen is **in the Spectrum's format**, and a piece of the reader translates it.

## How it is built

Whatever moves is a 35-byte record, and there is room for 12: Goody, four for what he throws and seven for everyone else. There are **47 types of record**, each with its routine (0x5F16). Those who throw things share one and differ in a **script**: size, poses and what they throw.

Each room is a record of a few bytes: four exits, backdrop, who is there and which routines of its own it has. One has the lift, another the water, another the dustbins. The backdrops are put together from pieces repeated all over the city.

| In `juego.asm` | |
|---|---|
| `vuelta` (0x6E2A) | the main loop |
| `mueve_a_goody` (0x6E59) | Goody |
| `pierde_vida` (0x7244) | losing a life, and the cheat |
| `cambia_de_sala` (0x74B3) | going from room to room |
| `pon_escalera` (0x75A7) | placing the ladder |
| `sube_por_escalera` (0x765F) | climbing it |
| `echa_combinacion` (0x77BF) | drawing the combination |
| `t_ladron` (0x7EA0) | the one who steals the money |
| `t_rubia` (0x7F1C) | the blonde |
| `montacargas` (0x82D2) | the lift |
| `tienda` (0x89BC) | the hardware shop |
| `comprueba_combinacion` (0x8B45) | checking the combination |
| `usa_herramienta` (0x8BFD) | using a tool |
| `andador_tren` (0x8DBF) | the subway |
| `calabozo` (0x8EC6) | the cell |
| `monta_decorado` (0x8F1F) | building a backdrop |
| `fin_caja` (0x9874) | the good ending |
| `mira_truco` (0xA588) | checking the cheat |

It is built on the previous year's *Livingstone Supongo*: about 2,900 instructions are the same.

## Checked

- The backdrops of the 85 rooms, drawn from the data, against the screen the game paints: **0 different dots**.
- The address of every character's picture, equal to the one the game works out.
- The cheat, the safe with the right combination and with one digit wrong, getting out of the cell, the subway and what each tool opens, all run.

**Not checked:** we have not played it from start to finish, nor on a real MSX.

## Rebuilding it

Put your tape in the root as `goody.tsx` and run `make`. With an MSX1 BIOS in the `MSX_BIOS` variable, `make imagenes`, `make gif`, `make sonidos` and `make test_juego` rebuild the rest.
