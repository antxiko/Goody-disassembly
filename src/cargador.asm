; ==========================================================================
; GOODY - MSX (Opera Soft) - el cargador
; ==========================================================================
; Generado por tools/mkasm.py a partir del trazado de flujo real.
; Los comentarios provienen de tools/../src/*.notes y estan anclados a
; direccion, de modo que sobreviven a un retrazado.
; ==========================================================================

	org 0x09000


; ======================================================================
; CODIGO 0x9000..0x9014  (20 bytes)
; ======================================================================


cargador:		; Copia el lector a 0xF000 y salta a el
	di			;9000   ; nadie debe interrumpir mientras se copia
	ld hl,09020h		;9001   ; detras de este trozo va el lector
	ld de,0f000h		;9004   ; su sitio, por encima del juego
	ld bc,00300h		;9007   ; 768 bytes
	ldir		;900a   ; el lector, a su sitio
	ld a,0c9h		;900c   ; el codigo de ret
	ld (0fd9fh),a		;900e   ; el gancho de la interrupcion, vacio
	jp 0f000h		;9011   ; al lector

; ----------------------------------------------------------------------
; DATOS hueco: Doce ceros hasta el lector
;   0x9014..0x9020  (12 bytes)
DATA_hueco:
	defb 000h,040h,0cdh,03bh,0f0h,0dah,000h,000h,032h,0d2h,0f0h,021h	; 9014  .@.;....2..!
