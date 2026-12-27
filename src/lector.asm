; ==========================================================================
; GOODY - MSX (Opera Soft) - el lector de la cinta
; ==========================================================================
; Generado por tools/mkasm.py a partir del trazado de flujo real.
; Los comentarios provienen de tools/../src/*.notes y estan anclados a
; direccion, de modo que sobreviven a un retrazado.
; ==========================================================================

	org 0x0f000


; ======================================================================
; CODIGO 0xf000..0xf0ab  (171 bytes)
; ======================================================================


arranque:		; Busca 64 KB de RAM y prepara la ranura de la BIOS
	ld sp,arranque		;f000   ; la rutina: busca 64 KB de RAM y prepara la ranura de la BIOS
	ld h,040h		;f003   ; la pagina 1, en 0x4000
	call busca_ram		;f005   ; A, la ranura con RAM en la pagina de H
	jp c,00000h		;f008   ; BIOS CHKRAM - Tests RAM and sets RAM slot for the system  [alias: STARTUP, RESET, BOOT] | sin RAM en la pagina 1, reinicia el ordenador
	ld h,040h		;f00b   ; la pagina 1
	call cambia_pagina		;f00d   ; pone la ranura A en la pagina de HL
	ld h,000h		;f010   ; la pagina 0
	call busca_ram		;f012   ; A, la ranura con RAM en la pagina de H
	jp c,00000h		;f015   ; BIOS CHKRAM - Tests RAM and sets RAM slot for the system  [alias: STARTUP, RESET, BOOT] | sin RAM en la pagina 0, reinicia
	ld (0f19eh),a		;f018   ; la ranura con RAM en la pagina 0
	call pone_ram		;f01b   ; RAM en la pagina 0
	ld a,0c3h		;f01e   ; el codigo de jp
	ld hl,calslt		;f020   ; la rutina: llama a la rutina IX de la BIOS con la RAM puesta en la pagina 0
	ld (0001ch),a		;f023   ; en 0x001C, donde la BIOS tiene CALSLT
	ld (0001dh),hl		;f026   ; y su direccion
	ld a,0c9h		;f029   ; el codigo de ret
	ld (00038h),a		;f02b   ; la interrupcion, en 0x0038, no hace nada
	jp carga		;f02e   ; lee los cuatro trozos de la cinta y entra en el juego
busca_ram:		; A, la ranura con RAM en la pagina de H; acarreo si no hay
	ld b,010h		;f031   ; 16 vueltas
busca_ram_1:
	push bc			;f033   ; guarda BC mientras llama a la BIOS
	ld a,b			;f034   ; de 15 a 0
	dec a			;f035   ; cuatro ranuras, con cuatro secundarias
	cp 004h		;f036   ; las cuatro primeras, sin secundaria
	jr c,busca_ram_2		;f038   ; si: adelante, a 0xF03C: la ranura que se esta probando
	set 7,a		;f03a   ; ranura expandida
busca_ram_2:
	ld (0f19fh),a		;f03c   ; la ranura que se esta probando
	ld e,0aah		;f03f   ; el byte de prueba
	call 00014h		;f041   ; BIOS WRSLT - Writes a value to an address in another slot | escribe un byte en otra ranura
	ld a,(0f19fh)		;f044   ; la ranura que se esta probando
	call 0000ch		;f047   ; BIOS RDSLT - Reads the value of an address in another slot | lee un byte de otra ranura
	cp 0aah		;f04a   ; se ha escrito?
	pop bc			;f04c   ; BC otra vez, como en 0xF033
	jr z,busca_ram_3		;f04d   ; si: adelante, a 0xF053: la ranura que se esta probando
	djnz busca_ram_1		;f04f   ; repite desde 0xF033, 16 vueltas: de 15 a 0
	scf			;f051   ; acarreo: busca_ram dice que no
	ret			;f052   ; sale con acarreo de busca_ram
busca_ram_3:
	ld a,(0f19fh)		;f053   ; la ranura que se esta probando
	or a			;f056   ; sin acarreo: hay RAM
	ret			;f057   ; fin de busca_ram
calslt:		; Llama a la rutina IX de la BIOS con la RAM puesta en la pagina 0
	call pone_bios		;f058   ; la BIOS en la pagina 0
	call salta_ix		;f05b   ; jp
	call pone_ram		;f05e   ; RAM en la pagina 0
	ei			;f061   ; vuelven las interrupciones, y con ellas la musica
	ret			;f062   ; fin de calslt
salta_ix:		; jp (ix)
	jp (ix)		;f063   ; la rutina de la BIOS que se ha pedido
pone_ram:		; RAM en la pagina 0
	di			;f065   ; sin interrupciones mientras: la pagina 0
	push hl			;f066   ; guarda HL mientras llama a cambia_pagina
	push de			;f067   ; guarda DE mientras llama a cambia_pagina
	push bc			;f068   ; guarda BC mientras llama a cambia_pagina
	push af			;f069   ; guarda A y banderas mientras llama a cambia_pagina
	ld hl,00000h		;f06a   ; la pagina 0
	ld a,(0f19eh)		;f06d   ; la ranura con RAM en la pagina 0
	call cambia_pagina		;f070   ; pone la ranura A en la pagina de HL
	pop af			;f073   ; A y banderas otra vez, como en 0xF069
	pop bc			;f074   ; BC otra vez, como en 0xF068
	pop de			;f075   ; DE otra vez, como en 0xF067
	pop hl			;f076   ; HL otra vez, como en 0xF066
	ret			;f077   ; fin de pone_ram
pone_bios:		; La BIOS en la pagina 0
	di			;f078   ; sin interrupciones mientras: la pagina 0
	push hl			;f079   ; guarda HL mientras llama a cambia_pagina
	push bc			;f07a   ; guarda BC mientras llama a cambia_pagina
	push de			;f07b   ; guarda DE mientras llama a cambia_pagina
	push af			;f07c   ; guarda A y banderas mientras llama a cambia_pagina
	ld hl,00000h		;f07d   ; la pagina 0
	ld a,(0fcc1h)		;f080   ; la ranura de la BIOS
	call cambia_pagina		;f083   ; pone la ranura A en la pagina de HL
	pop af			;f086   ; A y banderas otra vez, como en 0xF07C
	pop de			;f087   ; DE otra vez, como en 0xF07B
	pop bc			;f088   ; BC otra vez, como en 0xF07A
	pop hl			;f089   ; HL otra vez, como en 0xF079
	ret			;f08a   ; fin de pone_bios
cambia_pagina:		; Pone la ranura A en la pagina de HL
	call mascaras		;f08b   ; B, C, D y E
	jp m,cambia_pagina_1		;f08e   ; expandida: hay que cambiar tambien la secundaria
	in a,(0a8h)		;f091   ; las ranuras de las cuatro paginas
	and c			;f093   ; quita la pagina que cambia
	or b			;f094   ; y pone la ranura nueva
	out (0a8h),a		;f095   ; las ranuras de las cuatro paginas
	ret			;f097   ; fin de cambia_pagina
cambia_pagina_1:
	push hl			;f098   ; guarda HL mientras llama a subranura
	call subranura		;f099   ; cambia la ranura secundaria, en 0xFFFF
	ld c,a			;f09c   ; C, la ranura primaria
	ld b,000h		;f09d   ; BC, para sumarlo
	ld a,l			;f09f   ; lo que habia en las demas paginas
	and h			;f0a0   ; sin tocarlas
	or d			;f0a1   ; mas la secundaria nueva
	ld hl,0fcc5h		;f0a2   ; SLTTBL: la copia de las ranuras secundarias
	add hl,bc			;f0a5   ; la de esta ranura
	ld (hl),a			;f0a6   ; lo guarda en SLTTBL: la copia de las ranuras secundarias
	pop hl			;f0a7   ; HL otra vez: A, la primaria, ya sin el bit 7
	ld a,c			;f0a8   ; A, la primaria, ya sin el bit 7
	jr cambia_pagina		;f0a9   ; pone la ranura A en la pagina de HL

; ----------------------------------------------------------------------
; DATOS restos_1: Codigo que nadie llama: el principio de una llamada entre
;   ranuras como la de la BIOS; acaba en jp 0xF38C, fuera de este trozo
;   0xf0ab..0xf0c2  (23 bytes)
DATA_restos_1:
	defb 0d9h,008h,0fdh,0e5h,0f1h,0ddh,0e5h,0e1h,0cdh,0c2h,0f0h,0fah,0e7h,0f0h,0dbh,0a8h	; f0ab  ................
	defb 0f5h,0a1h,0b0h,0d9h,0c3h,08ch,0f3h	; f0bb

; ======================================================================
; CODIGO 0xf0c2..0xf0e7  (37 bytes)
; ======================================================================


mascaras:		; B, C, D y E: los bits de la ranura y de la pagina; S si es expandida
	di			;f0c2   ; sin interrupciones mientras: la direccion
	push af			;f0c3   ; guarda A y banderas: hace falta para otra cosa (la direccion)
	ld a,h			;f0c4   ; la direccion
	rlca			;f0c5   ; los bits altos, abajo: la direccion
	rlca			;f0c6   ; los bits altos, abajo: la direccion
	and 003h		;f0c7   ; la pagina, de 0 a 3
	ld e,a			;f0c9   ; E, la pagina
	ld a,0c0h		;f0ca   ; los dos bits de la pagina 3
mascaras_1:
	rlca			;f0cc   ; los dos bits de la pagina siguiente
	rlca			;f0cd   ; ya en su sitio
	dec e			;f0ce   ; una pagina menos
	jp p,mascaras_1		;f0cf   ; hasta la pagina pedida
	ld e,a			;f0d2   ; E, los dos bits de esa pagina
	cpl			;f0d3   ; los de las demas
	ld c,a			;f0d4   ; C, la mascara para conservarlas
	pop af			;f0d5   ; A y banderas otra vez: la ranura primaria
	push af			;f0d6   ; guarda A y banderas: el bucle lo gasta
	and 003h		;f0d7   ; la ranura primaria
	inc a			;f0d9   ; de 1 a 4
	ld b,a			;f0da   ; B, las vueltas
	ld a,0abh		;f0db   ; 0xAB + 0x55 = 0: la ranura 0 en las cuatro paginas
mascaras_2:
	add a,055h		;f0dd   ; la ranura siguiente en las cuatro paginas
	djnz mascaras_2		;f0df   ; repite desde 0xF0DD, B vueltas: la ranura siguiente en las cuatro
	ld d,a			;f0e1   ; D, la ranura repetida
	and e			;f0e2   ; solo en la pagina que cambia
	ld b,a			;f0e3   ; B, los bits que hay que poner
	pop af			;f0e4   ; A y banderas otra vez, como en 0xF0D6
	and a			;f0e5   ; sale sin acarreo, y con Z si A es cero
	ret			;f0e6   ; sale con Z si A es cero, y sin acarreo de mascaras

; ----------------------------------------------------------------------
; DATOS restos_2: Codigo que nadie llama: la misma llamada, cuando la ranura
;   es expandida
;   0xf0e7..0xf12b  (68 bytes)
DATA_restos_2:
	defb 0f5h,0e6h,003h,020h,006h,07ch,0e6h,0c0h,0cah,05fh,0f1h,0f1h,0cdh,02bh,0f1h,0f5h	; f0e7  ... .|..._...+..
	defb 0fdh,0e1h,0e5h,0c5h,04fh,006h,000h,07dh,0a4h,0b2h,021h,0c5h,0fch,009h,077h,0e5h	; f0f7  ....O..}..!...w.
	defb 008h,0d9h,0cdh,0abh,0f0h,0d9h,008h,0e1h,0c1h,0d1h,0edh,057h,0f5h,078h,0e6h,03fh	; f107  ...........W.x.?
	defb 0b1h,0f3h,0d3h,0a8h,07bh,032h,0ffh,0ffh,078h,0d3h,0a8h,073h,0f1h,0e2h,028h,0f1h	; f117  ....{2..x..s..(.
	defb 0fbh,008h,0d9h,0c9h	; f127

; ======================================================================
; CODIGO 0xf12b..0xf15f  (52 bytes)
; ======================================================================


subranura:		; Cambia la ranura secundaria, en 0xFFFF
	push af			;f12b   ; guarda A y banderas: hace falta para otra cosa (la ranura repetida)
	ld a,d			;f12c   ; la ranura repetida
	and 0c0h		;f12d   ; solo la pagina 3
	ld c,a			;f12f   ; C, esos dos bits
	pop af			;f130   ; A y banderas otra vez: D, la ranura pedida, con su secundaria
	push af			;f131   ; guarda A y banderas: hace falta para otra cosa (D, la ranura pedida, con su secundaria)
	ld d,a			;f132   ; D, la ranura pedida, con su secundaria
	in a,(0a8h)		;f133   ; las ranuras de las cuatro paginas
	ld b,a			;f135   ; B, lo que habia
	and 03fh		;f136   ; quita la pagina 3
	or c			;f138   ; la ranura que se cambia, en la pagina 3: alli se ve 0xFFFF
	out (0a8h),a		;f139   ; las ranuras de las cuatro paginas
	ld a,d			;f13b   ; la ranura pedida
	rrca			;f13c   ; los bits bajos, arriba: la ranura pedida
	rrca			;f13d   ; los bits bajos, arriba: la ranura pedida
	and 003h		;f13e   ; la secundaria: bits 2 y 3
	ld d,a			;f140   ; D, las vueltas
	ld a,0abh		;f141   ; 0xAB + 0x55 = 0: la secundaria 0 en las cuatro paginas
subranura_1:
	add a,055h		;f143   ; la secundaria siguiente en las cuatro paginas
	dec d			;f145   ; una vuelta menos
	jp p,subranura_1		;f146   ; hasta la secundaria pedida
	and e			;f149   ; solo en la pagina que cambia
	ld d,a			;f14a   ; D, los bits que hay que poner
	ld a,e			;f14b   ; la mascara de la pagina
	cpl			;f14c   ; al reves: las demas
	ld h,a			;f14d   ; H, la mascara para conservarlas
	ld a,(0ffffh)		;f14e   ; el registro de la secundaria
	cpl			;f151   ; se lee al reves
	ld l,a			;f152   ; L, lo que habia
	and h			;f153   ; sin la pagina que cambia
	or d			;f154   ; con la secundaria nueva
	ld (0ffffh),a		;f155   ; la pone
	ld a,b			;f158   ; las ranuras de antes
	out (0a8h),a		;f159   ; las ranuras de las cuatro paginas
	pop af			;f15b   ; A y banderas otra vez: solo la primaria
	and 003h		;f15c   ; solo la primaria
	ret			;f15e   ; fin de subranura

; ----------------------------------------------------------------------
; DATOS restos_3: Codigo que nadie llama: el final de esa llamada, que repone
;   las ranuras
;   0xf15f..0xf19e  (63 bytes)
DATA_restos_3:
	defb 0f1h,016h,0fch,0e6h,00ch,00fh,00fh,067h,0dbh,0a8h,047h,0e6h,03fh,0d3h,0a8h,03ah	; f15f  .......g..G.?..:
	defb 0ffh,0ffh,02fh,04fh,0a2h,0b4h,05fh,032h,0ffh,0ffh,078h,0a2h,0d3h,0a8h,078h,032h	; f16f  ../O.._2..x...x2
	defb 0c5h,0ffh,0c5h,0d9h,008h,0cdh,098h,0f3h,0f3h,008h,0d9h,0c1h,078h,0e6h,03fh,0d3h	; f17f  ............x.?.
	defb 0a8h,079h,032h,0ffh,0ffh,078h,0d3h,0a8h,079h,032h,0c5h,0fch,008h,0d9h,0c9h	; f18f  .y2..x..y2.....

; ----------------------------------------------------------------------
; DATOS ranura_ram: La ranura con RAM en la pagina 0
;   0xf19e..0xf19f  (1 bytes)
DATA_ranura_ram:
	defb 000h	; f19e

; ----------------------------------------------------------------------
; DATOS ranura_prueba: La ranura que se esta probando
;   0xf19f..0xf1a0  (1 bytes)
DATA_ranura_prueba:
	defb 000h	; f19f

; ======================================================================
; CODIGO 0xf1a0..0xf1fc  (92 bytes)
; ======================================================================


carga:		; Lee los cuatro trozos de la cinta y entra en el juego
	di			;f1a0   ; sin interrupciones mientras: la rutina
	ld sp,0f000h		;f1a1   ; la rutina: busca 64 KB de RAM y prepara la ranura de la BIOS
	call pone_bios		;f1a4   ; la BIOS en la pagina 0
	call lee_pantalla		;f1a7   ; 6912 bytes en 0xA000
	call pinta_pantalla		;f1aa   ; pinta la pantalla de carga
	call lee_juego_bajo		;f1ad   ; 16128 bytes en 0x8000, que luego bajan a 0x0100
	call baja_el_juego		;f1b0   ; copia a 0x0100 lo leido en 0x8000
	call lee_juego_alto		;f1b3   ; 32768 bytes en 0x4000
	call para_motor		;f1b6   ; apaga el motor de la cinta
	call pone_ram		;f1b9   ; RAM en la pagina 0
	jp 00103h		;f1bc   ; el juego: su entrada, en 0x0103
lee_pantalla:		; 6912 bytes en 0xA000: la pantalla, en el formato del Spectrum
	ld hl,0a000h		;f1bf   ; la pantalla, en 0xA000
	ld bc,01b00h		;f1c2   ; 6912 bytes
	jr lee_bloque		;f1c5   ; busca la cabecera y lee BC bytes en HL
lee_juego_bajo:		; 16128 bytes en 0x8000, que luego bajan a 0x0100
	ld hl,08000h		;f1c7   ; en 0x8000
	ld bc,03f00h		;f1ca   ; 16128 bytes
	jr lee_bloque		;f1cd   ; busca la cabecera y lee BC bytes en HL
lee_juego_alto:		; 32768 bytes en 0x4000: el resto del juego
	ld hl,04000h		;f1cf   ; en 0x4000
	ld bc,08000h		;f1d2   ; 32768 bytes
lee_bloque:		; Busca la cabecera y lee BC bytes en HL
	push hl			;f1d5   ; guarda HL mientras llama a la BIOS
	push bc			;f1d6   ; guarda BC mientras llama a la BIOS
	call 000e1h		;f1d7   ; BIOS TAPION - Reads the header block after turning the cassette motor on | arranca la cinta y busca la cabecera
	pop bc			;f1da   ; BC otra vez, como en 0xF1D6
	pop hl			;f1db   ; HL otra vez, como en 0xF1D5
lee_bloque_1:
	push bc			;f1dc   ; guarda BC mientras llama a la BIOS
	push hl			;f1dd   ; guarda HL mientras llama a la BIOS
	call 000e4h		;f1de   ; BIOS TAPIN - Reads data from the tape | lee un byte de la cinta
	pop hl			;f1e1   ; HL otra vez, como en 0xF1DD
	ld (hl),a			;f1e2   ; lo guarda donde apunta HL
	pop bc			;f1e3   ; BC otra vez, como en 0xF1DC
	inc hl			;f1e4   ; HL al byte siguiente, para la proxima
	dec bc			;f1e5   ; BC, una vuelta menos
	ld a,b			;f1e6   ; queda algo en BC?
	or c			;f1e7   ; cero si los dos bytes de BC lo son
	jr nz,lee_bloque_1		;f1e8   ; no: atras, a 0xF1DC
	ret			;f1ea   ; fin de lee_bloque
baja_el_juego:		; Copia a 0x0100 lo leido en 0x8000
	call pone_ram		;f1eb   ; RAM en la pagina 0
	ld hl,08000h		;f1ee   ; lo que se ha leido
	ld de,00100h		;f1f1   ; su sitio
	ld bc,03f00h		;f1f4   ; 16128 bytes
	ldir		;f1f7   ; copia lo que se ha leido en: su sitio
	jp pone_bios		;f1f9   ; la BIOS en la pagina 0

; ----------------------------------------------------------------------
; DATOS restos_motor: Codigo que nadie llama: enciende el motor de la cinta
;   0xf1fc..0xf201  (5 bytes)
DATA_restos_motor:
	defb 03eh,008h,0d3h,0abh,0c9h	; f1fc

; ======================================================================
; CODIGO 0xf201..0xf206  (5 bytes)
; ======================================================================


para_motor:		; Apaga el motor de la cinta
	ld a,009h		;f201   ; PC4 a uno: motor parado
	out (0abh),a		;f203   ; al 8255
	ret			;f205   ; fin de para_motor

; ----------------------------------------------------------------------
; DATOS restos_vdp: Codigo que nadie llama: escribe A en el registro 7 del
;   VDP, el color del borde
;   0xf206..0xf20d  (7 bytes)
DATA_restos_vdp:
	defb 0d3h,099h,03eh,087h,0d3h,099h,0c9h	; f206

; ======================================================================
; CODIGO 0xf20d..0xf250  (67 bytes)
; ======================================================================


pinta_pantalla:		; Pinta la pantalla de carga: dibujos de Spectrum y colores de cada celda
	xor a			;f20d   ; A a cero, para BORDCLR: borde negro
	ld (0f3ebh),a		;f20e   ; BORDCLR: borde negro
	call 00062h		;f211   ; BIOS CHGCLR - Changes the screen colors | cambia los colores
	ld a,002h		;f214   ; SCREEN 2
	call 0005fh		;f216   ; BIOS CHGMOD - Switches to given screen mode | cambia de pantalla
	call 00041h		;f219   ; BIOS DISSCR - Inhibits the screen display | DISSCR: apaga la pantalla mientras pinta
	ld hl,0a000h		;f21c   ; los dibujos de la pantalla
	ld de,00000h		;f21f   ; el principio de la VRAM
	ld bc,01800h		;f222   ; 6144 bytes
	call 0005ch		;f225   ; BIOS LDIRVM - Block transfers to VRAM from memory | LDIRVM: a la VRAM
	ld bc,003ffh		;f228   ; 768 celdas, contadas con dec bc, inc b y djnz
	ld iy,0b800h		;f22b   ; los colores de la pantalla
	ld hl,02000h		;f22f   ; la tabla de colores de la VRAM
pinta_pantalla_1:
	push bc			;f232   ; guarda BC mientras llama a la BIOS
	push iy		;f233   ; guarda IY mientras llama a la BIOS
	push hl			;f235   ; guarda HL mientras llama a la BIOS
	ld bc,00008h		;f236   ; una celda: ocho bytes
	ld a,(iy+000h)		;f239   ; el color de la celda
	call 00056h		;f23c   ; BIOS FILVRM - Fills VRAM with value | FILVRM: las ocho lineas, del mismo color
	pop hl			;f23f   ; HL otra vez: ocho bytes
	ld bc,00008h		;f240   ; ocho bytes
	add hl,bc			;f243   ; la celda siguiente
	pop iy		;f244   ; IY otra vez: una celda menos
	inc iy		;f246   ; IY al byte siguiente
	pop bc			;f248   ; BC otra vez: una celda menos
	dec bc			;f249   ; una celda menos
	inc b			;f24a   ; para que djnz mire B a cero
	djnz pinta_pantalla_1		;f24b   ; repite desde 0xF232, B vueltas: una celda: ocho bytes
	jp 00044h		;f24d   ; BIOS ENASCR - Displays the screen | ENASCR: enciende la pantalla

; ----------------------------------------------------------------------
; DATOS relleno: Codigos de ret, 0xC9
;   0xf250..0xf2b9  (105 bytes)
DATA_relleno:
	defb 0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h	; f250  ................
	defb 0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h	; f260  ................
	defb 0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h	; f270  ................
	defb 0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h	; f280  ................
	defb 0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h	; f290  ................
	defb 0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h	; f2a0  ................
	defb 0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,0c9h,006h	; f2b0  .........

; ----------------------------------------------------------------------
; DATOS nombre_viejo: Un resto: "MASTER  BIN"
;   0xf2b9..0xf2c5  (12 bytes)
DATA_nombre_viejo:
	defb 04dh,041h,053h,054h,045h,052h,020h,020h,042h,049h,04eh,000h	; f2b9  MASTER  BIN.

; ----------------------------------------------------------------------
; DATOS relleno_2: Ceros y tres unos
;   0xf2c5..0xf2e0  (27 bytes)
DATA_relleno_2:
	defb 000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h	; f2c5  ................
	defb 000h,000h,000h,000h,000h,000h,000h,000h,001h,000h,001h	; f2d5  ...........
