# Secrets and bugs

## Lives for ever

On the title, hold **G, O, D and Y together**: the letters of GOODY. Then start the game: you die, but there are always fifteen left.

The game changes a single byte of its own program (0x7247 in `juego.asm`): where it says "take one away", it now says nothing. During the game, the **K** key puts it back. We have checked it by running it.

## Digit number thirteen

The manual says you must gather **thirteen** cylinders. The game draws thirteen digits (0x77BF). But there are only **twelve** around the city, and the safe only looks at twelve.

The thirteenth is stored in memory and never used again. You are not missing one.

## The program that recorded the tape

At the end of the tape there are about 1,300 bytes that are never run. They are leftovers from Opera's memory, recorded along with everything else:

- **A piece of an earlier version of Goody**, built for another place in memory. It is almost the same program.
- **A program for recording the game onto tape** (0xBD00). It reads memory from 0x0100 and writes it in **22 blocks of 2,048 bytes**, with the screen border changing colour on every byte.

The tape that was sold is laid out differently, in two big chunks. There is also a stray name in the loader: `MASTER BIN`.

## Other leftovers

- **The title, caught halfway.** The memory was saved with the game running: the screen map is the title's, and there are fifteen lives.
- **Another computer's keys.** The title says `BS.... DEL` and `STOP... CTRL`. The ones on the right match **the Amstrad's keys**: there, according to the instructions of the time, DEL goes back to the title and CTRL pauses.
- **A room nobody sees.** Room 81 is a shaft with a lift and a policeman. No exit leads to it.
- **Four sound effects** that never play. You can hear them in [The sound](THE-SOUND.html).
- **Three characters never used.** At 0x95AB there are three ways of moving that nobody uses.

## Details

- **Opera inside Opera.** The bank that runs out of money is Opera, and so is the first subway station.
- **The cell opens once.** If you have already used the key, the wall stays open for the rest of the game.
- **It slows itself down.** With few characters on screen, the game wastes time on purpose (0x7440), so that it always runs at much the same pace.

## The editions

- Opera Soft's tape and the *Opera Storys 1* one carry the same game. One of the copies around has a single different byte.
- On two Italian compilations it appears under other names. One of them is *Il Ladrone* (The Thief).
- There is an MSX2 version on disk. It is not covered here.
