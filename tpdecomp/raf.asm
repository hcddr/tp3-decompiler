; ==========================================================================
; Assemblerlisting (Z80, CP/M-80)  -  erzeugt vom Turbo-Pascal-Decompiler
; Quelle              : rafquick.com
; Compiler            : Turbo Pascal 3.00  (Kennung "300")
; Dateigroesse        : 14208 Byte  (Ladeadresse 0100H, Dateiende 387FH)
; Runtime-Bibliothek  : 0100H..20E1H  (Sprung/Konfiguration/RTL, hier nicht aufgelistet)
; Startcode           : 20E2H
; Programmcode        : 20FFH..385CH  (5982 Byte)
; Typisierte Konst.   : 20FFH..210DH  (15 Byte)
; Hauptprogramm       : 34EAH
; Prozeduren/Funkt.   : 10
; Ende des Codes      : 385CH  (naechste freie Adresse 385DH)
; Datenbereich        : C22BH..C642H  (1048 Byte)
; Stack-Obergrenze    : C5C2H
; Speicherende (TPA)  : C642H  (Datenende; Programm belegt 0100H..C642H)
; Compilerschalter    : {$A-} in 0 Prozedur(en)
; Benutzte RTL-Routinen (32): CHKIORES x64, CLRSCR x1, DIVINT x6, ELEMTOSET x26, EMPTYSET x6, EQINT x12, FORTO x16, GEINT x2, GOTOXY x52, GTINT x3, HALTPROGRAM x3, HEXW x1, INITCHARIO x1, INITMEM x1, INSET x6, LEINT x2, LOWVIDEO x3, LSINT x2, MULTINT x18, NEINT x16, NORMVIDEO x2, PREPINPLINE x2, PREPINPTEXT x2, PREPOUTPUT x67, RANDINT x1, READBYTE x1, READCHAR x2, READINT x1, WRITECHAR x11, WRITECSTRING x46, WRITEINT x12, WRITELINE x9
; ==========================================================================

; Variablen (Adresse, Groesse, Pascal-Name, Art, Besitzer)
;   Adresse        Bytes  Name      Art      Bereich
;   C22BH-C22CH      2  var_36    Variable  proc_8  (int)
;   C22DH-C22EH      2  var_35    Variable  proc_8  (int)
;   C22FH-C22FH      1  var_34    Variable  proc_8  (b1)
;   C230H-C230H      1  var_33    Variable  proc_8  (b1)
;   C231H-C231H      1  var_32    Variable  proc_8  (b1)
;   C232H-C232H      1  var_31    Variable  proc_8  (b1)
;   C23BH-C23CH      2  var_30    Variable  func_2  (int)
;   C23DH-C23DH      1  var_29    Variable  func_2  (b1)
;   C23EH-C23EH      1  var_28    Variable  func_2  (b1)
;   C247H-C247H      1  par_8     Ergebnis  func_2  (b1)
;   C258H-C258H      1  var_27    Variable  proc_5  (b1)
;   C261H-C261H      1  var_26    Variable  proc_4  (b1)
;   C262H-C263H      2  var_25    Variable  proc_4  (int)
;   C264H-C265H      2  var_24    Variable  proc_4  (int)
;   C26EH-C26EH      1  par_7     Parameter proc_4  (b1)
;   C26FH-C26FH      1  var_23    Variable  proc_3  (b1)
;   C270H-C271H      2  var_22    Variable  proc_3  (int)
;   C272H-C273H      2  var_21    Variable  proc_3  (int)
;   C274H-C275H      2  var_20    Variable  proc_3  (int)
;   C27EH-C27FH      2  par_6     Parameter proc_3  (int)
;   C280H-C280H      1  par_5     Parameter proc_3  (b1)
;   C289H-C28AH      2  par_4     Parameter proc_2  (int)
;   C293H-C294H      2  par_3     Parameter proc_1  (int)
;   C29DH-C29EH      2  par_2     Parameter func_1  (int)
;   C29FH-C29FH      1  par_1     Ergebnis  func_1  (b1)
;   C2A0H-C2A0H      1  var_19    Variable  global  (b1)
;   C2A1H-C2A1H      1  var_18    Variable  global  (b1)
;   C2A2H-C2A2H      1  var_17    Variable  global  (b1)
;   C2A3H-C2A3H      1  var_16    Variable  global  (b1)
;   C2A5H-C2A5H      1  var_15    Variable  global  (b1)
;   C2A6H-C2A6H      1  var_14    Variable  global  (b1)
;   C2A7H-C2A7H      1  var_13    Variable  global  (b1)
;   C2A8H-C2A9H      2  var_12    Variable  global  (int)
;   C2AAH-C2ABH      2  var_11    Variable  global  (int)
;   C2ACH-C2ADH      2  var_10    Variable  global  (int)
;   C2AEH-C2AFH      2  var_9     Variable  global  (int)
;   C2B0H-C2B1H      2  var_8     Variable  global  (int)
;   C2B2H-C2B9H      8  var_7     Variable  global  (arr)
;   C2BAH-C339H    128  var_6     Variable  global  (fill)
;   C33AH-C3B9H    128  var_5     Variable  global  (fill)
;   C3BAH-C439H    128  var_4     Variable  global  (arr)
;   C43AH-C4B9H    128  var_3     Variable  global  (arr)
;   C4BAH-C539H    128  var_2     Variable  global  (arr)
;   C53AH-C5B9H    128  var_1     Variable  global  (arr)

        ORG     0100H
        ; 0100H..20E1H: Runtime-Bibliothek (nicht aufgelistet)

; --------------------------------------------------------------------------
; STARTCODE: SP setzen, INITCHARIO, INITMEM (Code-/Datengrenzen)
; --------------------------------------------------------------------------
START:
        LD SP,0100H                ; 20E2  31 00 01   
        LD HL,C5C2H                ; 20E5  21 C2 C5   
        LD BC,FF00H                ; 20E8  01 00 FF   
        CALL INITCHARIO            ; 20EB  CD 64 03    ; RTL: INITCHARIO
        LD HL,385DH                ; 20EE  21 5D 38   
        LD DE,C22BH                ; 20F1  11 2B C2    ; var_36
        LD BC,C642H                ; 20F4  01 42 C6   
        LD A,01H                   ; 20F7  3E 01      
        CALL INITMEM               ; 20F9  CD D4 04    ; RTL: INITMEM
        JP MAIN                    ; 20FC  C3 EA 34   
        DB      20H,88H,8AH,8CH,8EH,00H,00H,00H         ; 20FF  " ......."
        DB      00H,00H,00H,00H,00H,20H,00H             ; 2107  "..... ."

; --------------------------------------------------------------------------
; FUNCTION PROC_210E
;   Pascal-Name: func_1
;   Parameter : C29DH(2)
;   Ergebnis  : C29FH (1 Byte)
; --------------------------------------------------------------------------
PROC_210E:
        POP IY                     ; 210E  FD E1      
        POP HL                     ; 2110  E1         
        LD (C29DH),HL              ; 2111  22 9D C2    ; par_2
        PUSH IY                    ; 2114  FD E5      
        CALL HEXW                  ; 2116  CD AF 04    ; RTL: HEXW
        LD HL,0068H                ; 2119  21 68 00   
        LD A,L                     ; 211C  7D         
        LD (C29FH),A               ; 211D  32 9F C2    ; par_1
        LD HL,(C29FH)              ; 2120  2A 9F C2    ; par_1
        LD H,00H                   ; 2123  26 00      
        RET                        ; 2125  C9         

; --------------------------------------------------------------------------
; PROCEDURE PROC_2126
;   Pascal-Name: proc_1
;   Parameter : C293H(2)
; --------------------------------------------------------------------------
PROC_2126:
        POP IY                     ; 2126  FD E1      
        POP HL                     ; 2128  E1         
        LD (C293H),HL              ; 2129  22 93 C2    ; par_3
        PUSH IY                    ; 212C  FD E5      
        LD HL,(C2AEH)              ; 212E  2A AE C2    ; var_9
        LD A,(C2A6H)               ; 2131  3A A6 C2    ; var_14
        LD C,A                     ; 2134  4F         
        LD B,H                     ; 2135  44         
        OUT (C),L                  ; 2136  ED 69      
        LD B,7FH                   ; 2138  06 7F      
        DEC C                      ; 213A  0D         
        LD HL,(C293H)              ; 213B  2A 93 C2    ; par_3
        INI                        ; 213E  ED A2      
        INI                        ; 2140  ED A2      
        INI                        ; 2142  ED A2      
        INI                        ; 2144  ED A2      
        INI                        ; 2146  ED A2      
        INI                        ; 2148  ED A2      
        INI                        ; 214A  ED A2      
        INI                        ; 214C  ED A2      
        INI                        ; 214E  ED A2      
        INI                        ; 2150  ED A2      
        INI                        ; 2152  ED A2      
        INI                        ; 2154  ED A2      
        INI                        ; 2156  ED A2      
        INI                        ; 2158  ED A2      
        INI                        ; 215A  ED A2      
        INI                        ; 215C  ED A2      
        INI                        ; 215E  ED A2      
        INI                        ; 2160  ED A2      
        INI                        ; 2162  ED A2      
        INI                        ; 2164  ED A2      
        INI                        ; 2166  ED A2      
        INI                        ; 2168  ED A2      
        INI                        ; 216A  ED A2      
        INI                        ; 216C  ED A2      
        INI                        ; 216E  ED A2      
        INI                        ; 2170  ED A2      
        INI                        ; 2172  ED A2      
        INI                        ; 2174  ED A2      
        INI                        ; 2176  ED A2      
        INI                        ; 2178  ED A2      
        INI                        ; 217A  ED A2      
        INI                        ; 217C  ED A2      
        INI                        ; 217E  ED A2      
        INI                        ; 2180  ED A2      
        INI                        ; 2182  ED A2      
        INI                        ; 2184  ED A2      
        INI                        ; 2186  ED A2      
        INI                        ; 2188  ED A2      
        INI                        ; 218A  ED A2      
        INI                        ; 218C  ED A2      
        INI                        ; 218E  ED A2      
        INI                        ; 2190  ED A2      
        INI                        ; 2192  ED A2      
        INI                        ; 2194  ED A2      
        INI                        ; 2196  ED A2      
        INI                        ; 2198  ED A2      
        INI                        ; 219A  ED A2      
        INI                        ; 219C  ED A2      
        INI                        ; 219E  ED A2      
        INI                        ; 21A0  ED A2      
        INI                        ; 21A2  ED A2      
        INI                        ; 21A4  ED A2      
        INI                        ; 21A6  ED A2      
        INI                        ; 21A8  ED A2      
        INI                        ; 21AA  ED A2      
        INI                        ; 21AC  ED A2      
        INI                        ; 21AE  ED A2      
        INI                        ; 21B0  ED A2      
        INI                        ; 21B2  ED A2      
        INI                        ; 21B4  ED A2      
        INI                        ; 21B6  ED A2      
        INI                        ; 21B8  ED A2      
        INI                        ; 21BA  ED A2      
        INI                        ; 21BC  ED A2      
        INI                        ; 21BE  ED A2      
        INI                        ; 21C0  ED A2      
        INI                        ; 21C2  ED A2      
        INI                        ; 21C4  ED A2      
        INI                        ; 21C6  ED A2      
        INI                        ; 21C8  ED A2      
        INI                        ; 21CA  ED A2      
        INI                        ; 21CC  ED A2      
        INI                        ; 21CE  ED A2      
        INI                        ; 21D0  ED A2      
        INI                        ; 21D2  ED A2      
        INI                        ; 21D4  ED A2      
        INI                        ; 21D6  ED A2      
        INI                        ; 21D8  ED A2      
        INI                        ; 21DA  ED A2      
        INI                        ; 21DC  ED A2      
        INI                        ; 21DE  ED A2      
        INI                        ; 21E0  ED A2      
        INI                        ; 21E2  ED A2      
        INI                        ; 21E4  ED A2      
        INI                        ; 21E6  ED A2      
        INI                        ; 21E8  ED A2      
        INI                        ; 21EA  ED A2      
        INI                        ; 21EC  ED A2      
        INI                        ; 21EE  ED A2      
        INI                        ; 21F0  ED A2      
        INI                        ; 21F2  ED A2      
        INI                        ; 21F4  ED A2      
        INI                        ; 21F6  ED A2      
        INI                        ; 21F8  ED A2      
        INI                        ; 21FA  ED A2      
        INI                        ; 21FC  ED A2      
        INI                        ; 21FE  ED A2      
        INI                        ; 2200  ED A2      
        INI                        ; 2202  ED A2      
        INI                        ; 2204  ED A2      
        INI                        ; 2206  ED A2      
        INI                        ; 2208  ED A2      
        INI                        ; 220A  ED A2      
        INI                        ; 220C  ED A2      
        INI                        ; 220E  ED A2      
        INI                        ; 2210  ED A2      
        INI                        ; 2212  ED A2      
        INI                        ; 2214  ED A2      
        INI                        ; 2216  ED A2      
        INI                        ; 2218  ED A2      
        INI                        ; 221A  ED A2      
        INI                        ; 221C  ED A2      
        INI                        ; 221E  ED A2      
        INI                        ; 2220  ED A2      
        INI                        ; 2222  ED A2      
        INI                        ; 2224  ED A2      
        INI                        ; 2226  ED A2      
        INI                        ; 2228  ED A2      
        INI                        ; 222A  ED A2      
        INI                        ; 222C  ED A2      
        INI                        ; 222E  ED A2      
        INI                        ; 2230  ED A2      
        INI                        ; 2232  ED A2      
        INI                        ; 2234  ED A2      
        INI                        ; 2236  ED A2      
        INI                        ; 2238  ED A2      
        INI                        ; 223A  ED A2      
        INI                        ; 223C  ED A2      
        RET                        ; 223E  C9         

; --------------------------------------------------------------------------
; PROCEDURE PROC_223F
;   Pascal-Name: proc_2
;   Parameter : C289H(2)
; --------------------------------------------------------------------------
PROC_223F:
        POP IY                     ; 223F  FD E1      
        POP HL                     ; 2241  E1         
        LD (C289H),HL              ; 2242  22 89 C2    ; par_4
        PUSH IY                    ; 2245  FD E5      
        LD HL,(C2AEH)              ; 2247  2A AE C2    ; var_9
        LD A,(C2A6H)               ; 224A  3A A6 C2    ; var_14
        LD C,A                     ; 224D  4F         
        LD B,H                     ; 224E  44         
        OUT (C),L                  ; 224F  ED 69      
        LD B,80H                   ; 2251  06 80      
        DEC C                      ; 2253  0D         
        LD HL,(C289H)              ; 2254  2A 89 C2    ; par_4
        OUTI                       ; 2257  ED A3      
        OUTI                       ; 2259  ED A3      
        OUTI                       ; 225B  ED A3      
        OUTI                       ; 225D  ED A3      
        OUTI                       ; 225F  ED A3      
        OUTI                       ; 2261  ED A3      
        OUTI                       ; 2263  ED A3      
        OUTI                       ; 2265  ED A3      
        OUTI                       ; 2267  ED A3      
        OUTI                       ; 2269  ED A3      
        OUTI                       ; 226B  ED A3      
        OUTI                       ; 226D  ED A3      
        OUTI                       ; 226F  ED A3      
        OUTI                       ; 2271  ED A3      
        OUTI                       ; 2273  ED A3      
        OUTI                       ; 2275  ED A3      
        OUTI                       ; 2277  ED A3      
        OUTI                       ; 2279  ED A3      
        OUTI                       ; 227B  ED A3      
        OUTI                       ; 227D  ED A3      
        OUTI                       ; 227F  ED A3      
        OUTI                       ; 2281  ED A3      
        OUTI                       ; 2283  ED A3      
        OUTI                       ; 2285  ED A3      
        OUTI                       ; 2287  ED A3      
        OUTI                       ; 2289  ED A3      
        OUTI                       ; 228B  ED A3      
        OUTI                       ; 228D  ED A3      
        OUTI                       ; 228F  ED A3      
        OUTI                       ; 2291  ED A3      
        OUTI                       ; 2293  ED A3      
        OUTI                       ; 2295  ED A3      
        OUTI                       ; 2297  ED A3      
        OUTI                       ; 2299  ED A3      
        OUTI                       ; 229B  ED A3      
        OUTI                       ; 229D  ED A3      
        OUTI                       ; 229F  ED A3      
        OUTI                       ; 22A1  ED A3      
        OUTI                       ; 22A3  ED A3      
        OUTI                       ; 22A5  ED A3      
        OUTI                       ; 22A7  ED A3      
        OUTI                       ; 22A9  ED A3      
        OUTI                       ; 22AB  ED A3      
        OUTI                       ; 22AD  ED A3      
        OUTI                       ; 22AF  ED A3      
        OUTI                       ; 22B1  ED A3      
        OUTI                       ; 22B3  ED A3      
        OUTI                       ; 22B5  ED A3      
        OUTI                       ; 22B7  ED A3      
        OUTI                       ; 22B9  ED A3      
        OUTI                       ; 22BB  ED A3      
        OUTI                       ; 22BD  ED A3      
        OUTI                       ; 22BF  ED A3      
        OUTI                       ; 22C1  ED A3      
        OUTI                       ; 22C3  ED A3      
        OUTI                       ; 22C5  ED A3      
        OUTI                       ; 22C7  ED A3      
        OUTI                       ; 22C9  ED A3      
        OUTI                       ; 22CB  ED A3      
        OUTI                       ; 22CD  ED A3      
        OUTI                       ; 22CF  ED A3      
        OUTI                       ; 22D1  ED A3      
        OUTI                       ; 22D3  ED A3      
        OUTI                       ; 22D5  ED A3      
        OUTI                       ; 22D7  ED A3      
        OUTI                       ; 22D9  ED A3      
        OUTI                       ; 22DB  ED A3      
        OUTI                       ; 22DD  ED A3      
        OUTI                       ; 22DF  ED A3      
        OUTI                       ; 22E1  ED A3      
        OUTI                       ; 22E3  ED A3      
        OUTI                       ; 22E5  ED A3      
        OUTI                       ; 22E7  ED A3      
        OUTI                       ; 22E9  ED A3      
        OUTI                       ; 22EB  ED A3      
        OUTI                       ; 22ED  ED A3      
        OUTI                       ; 22EF  ED A3      
        OUTI                       ; 22F1  ED A3      
        OUTI                       ; 22F3  ED A3      
        OUTI                       ; 22F5  ED A3      
        OUTI                       ; 22F7  ED A3      
        OUTI                       ; 22F9  ED A3      
        OUTI                       ; 22FB  ED A3      
        OUTI                       ; 22FD  ED A3      
        OUTI                       ; 22FF  ED A3      
        OUTI                       ; 2301  ED A3      
        OUTI                       ; 2303  ED A3      
        OUTI                       ; 2305  ED A3      
        OUTI                       ; 2307  ED A3      
        OUTI                       ; 2309  ED A3      
        OUTI                       ; 230B  ED A3      
        OUTI                       ; 230D  ED A3      
        OUTI                       ; 230F  ED A3      
        OUTI                       ; 2311  ED A3      
        OUTI                       ; 2313  ED A3      
        OUTI                       ; 2315  ED A3      
        OUTI                       ; 2317  ED A3      
        OUTI                       ; 2319  ED A3      
        OUTI                       ; 231B  ED A3      
        OUTI                       ; 231D  ED A3      
        OUTI                       ; 231F  ED A3      
        OUTI                       ; 2321  ED A3      
        OUTI                       ; 2323  ED A3      
        OUTI                       ; 2325  ED A3      
        OUTI                       ; 2327  ED A3      
        OUTI                       ; 2329  ED A3      
        OUTI                       ; 232B  ED A3      
        OUTI                       ; 232D  ED A3      
        OUTI                       ; 232F  ED A3      
        OUTI                       ; 2331  ED A3      
        OUTI                       ; 2333  ED A3      
        OUTI                       ; 2335  ED A3      
        OUTI                       ; 2337  ED A3      
        OUTI                       ; 2339  ED A3      
        OUTI                       ; 233B  ED A3      
        OUTI                       ; 233D  ED A3      
        OUTI                       ; 233F  ED A3      
        OUTI                       ; 2341  ED A3      
        OUTI                       ; 2343  ED A3      
        OUTI                       ; 2345  ED A3      
        OUTI                       ; 2347  ED A3      
        OUTI                       ; 2349  ED A3      
        OUTI                       ; 234B  ED A3      
        OUTI                       ; 234D  ED A3      
        OUTI                       ; 234F  ED A3      
        OUTI                       ; 2351  ED A3      
        OUTI                       ; 2353  ED A3      
        OUTI                       ; 2355  ED A3      
        RET                        ; 2357  C9         

; --------------------------------------------------------------------------
; PROCEDURE PROC_2358
;   Pascal-Name: proc_3
;   Parameter : C280H(1), C27EH(2)
; --------------------------------------------------------------------------
PROC_2358:
        POP IY                     ; 2358  FD E1      
        POP HL                     ; 235A  E1         
        LD (C27EH),HL              ; 235B  22 7E C2    ; par_6
        POP HL                     ; 235E  E1         
        LD A,L                     ; 235F  7D         
        LD (C280H),A               ; 2360  32 80 C2    ; par_5
        PUSH IY                    ; 2363  FD E5      
        LD HL,0004H                ; 2365  21 04 00   
        PUSH HL                    ; 2368  E5         
        LD HL,(C280H)              ; 2369  2A 80 C2    ; par_5
        LD H,00H                   ; 236C  26 00      
        PUSH HL                    ; 236E  E5         
        LD HL,0002H                ; 236F  21 02 00   
        POP DE                     ; 2372  D1         
        CALL DIVINT                ; 2373  CD 0F 07    ; RTL: DIVINT
        POP DE                     ; 2376  D1         
        CALL MULTINT               ; 2377  CD F5 06    ; RTL: MULTINT
        PUSH HL                    ; 237A  E5         
        LD HL,0003H                ; 237B  21 03 00   
        POP DE                     ; 237E  D1         
        ADD HL,DE                  ; 237F  19         
        LD (C272H),HL              ; 2380  22 72 C2    ; var_21
        LD HL,0001H                ; 2383  21 01 00   
        LD (C270H),HL              ; 2386  22 70 C2    ; var_22
        LD HL,(C280H)              ; 2389  2A 80 C2    ; par_5
        LD H,00H                   ; 238C  26 00      
        LD DE,0000H                ; 238E  11 00 00   
        LD BC,0008H                ; 2391  01 08 00   
        OR A                       ; 2394  B7         
        SBC HL,DE                  ; 2395  ED 52      
        OR A                       ; 2397  B7         
        SBC HL,BC                  ; 2398  ED 42      
        JP NC,L_25AA               ; 239A  D2 AA 25   
        LD HL,0000H                ; 239D  21 00 00   
        PUSH HL                    ; 23A0  E5         
        LD HL,0007H                ; 23A1  21 07 00   
        POP DE                     ; 23A4  D1         
        CALL FORTO                 ; 23A5  CD 66 06    ; RTL: FORTO
L_23A8:
        LD A,D                     ; 23A8  7A         
        OR E                       ; 23A9  B3         
        JP Z,L_24F7                ; 23AA  CA F7 24   
        PUSH DE                    ; 23AD  D5         
        LD A,L                     ; 23AE  7D         
        LD (C26FH),A               ; 23AF  32 6F C2    ; var_23
        LD HL,(C280H)              ; 23B2  2A 80 C2    ; par_5
        LD H,00H                   ; 23B5  26 00      
        PUSH HL                    ; 23B7  E5         
        CALL EMPTYSET              ; 23B8  CD 81 05    ; RTL: EMPTYSET
        LD HL,0001H                ; 23BB  21 01 00   
        CALL ELEMTOSET             ; 23BE  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0003H                ; 23C1  21 03 00   
        CALL ELEMTOSET             ; 23C4  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0005H                ; 23C7  21 05 00   
        CALL ELEMTOSET             ; 23CA  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0007H                ; 23CD  21 07 00   
        CALL ELEMTOSET             ; 23D0  CD 91 05    ; RTL: ELEMTOSET
        CALL INSET                 ; 23D3  CD 4F 13    ; RTL: INSET
        BIT 0,L                    ; 23D6  CB 45      
        JP Z,L_23F7                ; 23D8  CA F7 23   
        LD HL,0049H                ; 23DB  21 49 00   
        PUSH HL                    ; 23DE  E5         
        LD HL,0004H                ; 23DF  21 04 00   
        PUSH HL                    ; 23E2  E5         
        LD HL,(C26FH)              ; 23E3  2A 6F C2    ; var_23
        LD H,00H                   ; 23E6  26 00      
        POP DE                     ; 23E8  D1         
        CALL MULTINT               ; 23E9  CD F5 06    ; RTL: MULTINT
        POP DE                     ; 23EC  D1         
        EX DE,HL                   ; 23ED  EB         
        OR A                       ; 23EE  B7         
        SBC HL,DE                  ; 23EF  ED 52      
        LD (C274H),HL              ; 23F1  22 74 C2    ; var_20
        JP L_240D                  ; 23F4  C3 0D 24   
L_23F7:
        LD HL,0004H                ; 23F7  21 04 00   
        PUSH HL                    ; 23FA  E5         
        LD HL,(C26FH)              ; 23FB  2A 6F C2    ; var_23
        LD H,00H                   ; 23FE  26 00      
        POP DE                     ; 2400  D1         
        CALL MULTINT               ; 2401  CD F5 06    ; RTL: MULTINT
        PUSH HL                    ; 2404  E5         
        LD HL,0006H                ; 2405  21 06 00   
        POP DE                     ; 2408  D1         
        ADD HL,DE                  ; 2409  19         
        LD (C274H),HL              ; 240A  22 74 C2    ; var_20
L_240D:
        LD HL,(C27EH)              ; 240D  2A 7E C2    ; par_6
        PUSH HL                    ; 2410  E5         
        LD HL,(C270H)              ; 2411  2A 70 C2    ; var_22
        POP DE                     ; 2414  D1         
        LD A,H                     ; 2415  7C         
        AND D                      ; 2416  A2         
        LD H,A                     ; 2417  67         
        LD A,L                     ; 2418  7D         
        AND E                      ; 2419  A3         
        LD L,A                     ; 241A  6F         
        PUSH HL                    ; 241B  E5         
        LD HL,0000H                ; 241C  21 00 00   
        POP DE                     ; 241F  D1         
        CALL EQINT                 ; 2420  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 2423  CB 45      
        JP Z,L_248D                ; 2425  CA 8D 24   
        LD HL,(C274H)              ; 2428  2A 74 C2    ; var_20
        PUSH HL                    ; 242B  E5         
        LD HL,(C272H)              ; 242C  2A 72 C2    ; var_21
        CALL GOTOXY                ; 242F  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2432  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2435  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 2438  03         
        LD E,E                     ; 2439  5B         
        LD A,(HL)                  ; 243A  7E         
        LD E,L                     ; 243B  5D         
        CALL CHKIORES              ; 243C  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C274H)              ; 243F  2A 74 C2    ; var_20
        PUSH HL                    ; 2442  E5         
        LD HL,(C272H)              ; 2443  2A 72 C2    ; var_21
        PUSH HL                    ; 2446  E5         
        LD HL,0001H                ; 2447  21 01 00   
        POP DE                     ; 244A  D1         
        ADD HL,DE                  ; 244B  19         
        CALL GOTOXY                ; 244C  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 244F  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,007CH                ; 2452  21 7C 00   
        CALL WRITECHAR             ; 2455  CD 22 17    ; RTL: WRITECHAR
        LD HL,(C26FH)              ; 2458  2A 6F C2    ; var_23
        LD H,00H                   ; 245B  26 00      
        PUSH HL                    ; 245D  E5         
        LD HL,0001H                ; 245E  21 01 00   
        CALL WRITEINT              ; 2461  CD 26 17    ; RTL: WRITEINT
        LD HL,007CH                ; 2464  21 7C 00   
        CALL WRITECHAR             ; 2467  CD 22 17    ; RTL: WRITECHAR
        CALL CHKIORES              ; 246A  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C274H)              ; 246D  2A 74 C2    ; var_20
        PUSH HL                    ; 2470  E5         
        LD HL,(C272H)              ; 2471  2A 72 C2    ; var_21
        PUSH HL                    ; 2474  E5         
        LD HL,0002H                ; 2475  21 02 00   
        POP DE                     ; 2478  D1         
        ADD HL,DE                  ; 2479  19         
        CALL GOTOXY                ; 247A  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 247D  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2480  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 2483  03         
        LD E,E                     ; 2484  5B         
        LD E,A                     ; 2485  5F         
        LD E,L                     ; 2486  5D         
        CALL CHKIORES              ; 2487  CD 1B 20    ; RTL: CHKIORES
        JP L_24DE                  ; 248A  C3 DE 24   
L_248D:
        LD HL,(C274H)              ; 248D  2A 74 C2    ; var_20
        PUSH HL                    ; 2490  E5         
        LD HL,(C272H)              ; 2491  2A 72 C2    ; var_21
        CALL GOTOXY                ; 2494  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2497  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 249A  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 249D  03         
        LD E,B                     ; 249E  58         
        LD E,B                     ; 249F  58         
        LD E,B                     ; 24A0  58         
        CALL CHKIORES              ; 24A1  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C274H)              ; 24A4  2A 74 C2    ; var_20
        PUSH HL                    ; 24A7  E5         
        LD HL,(C272H)              ; 24A8  2A 72 C2    ; var_21
        PUSH HL                    ; 24AB  E5         
        LD HL,0001H                ; 24AC  21 01 00   
        POP DE                     ; 24AF  D1         
        ADD HL,DE                  ; 24B0  19         
        CALL GOTOXY                ; 24B1  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 24B4  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 24B7  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 24BA  03         
        LD E,B                     ; 24BB  58         
        LD E,B                     ; 24BC  58         
        LD E,B                     ; 24BD  58         
        CALL CHKIORES              ; 24BE  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C274H)              ; 24C1  2A 74 C2    ; var_20
        PUSH HL                    ; 24C4  E5         
        LD HL,(C272H)              ; 24C5  2A 72 C2    ; var_21
        PUSH HL                    ; 24C8  E5         
        LD HL,0002H                ; 24C9  21 02 00   
        POP DE                     ; 24CC  D1         
        ADD HL,DE                  ; 24CD  19         
        CALL GOTOXY                ; 24CE  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 24D1  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 24D4  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 24D7  03         
        LD E,B                     ; 24D8  58         
        LD E,B                     ; 24D9  58         
        LD E,B                     ; 24DA  58         
        CALL CHKIORES              ; 24DB  CD 1B 20    ; RTL: CHKIORES
L_24DE:
        LD HL,0002H                ; 24DE  21 02 00   
        PUSH HL                    ; 24E1  E5         
        LD HL,(C270H)              ; 24E2  2A 70 C2    ; var_22
        POP DE                     ; 24E5  D1         
        CALL MULTINT               ; 24E6  CD F5 06    ; RTL: MULTINT
        LD (C270H),HL              ; 24E9  22 70 C2    ; var_22
        LD HL,(C26FH)              ; 24EC  2A 6F C2    ; var_23
        LD H,00H                   ; 24EF  26 00      
        INC HL                     ; 24F1  23         
        POP DE                     ; 24F2  D1         
        DEC DE                     ; 24F3  1B         
        JP L_23A8                  ; 24F4  C3 A8 23   
L_24F7:
        LD HL,(C280H)              ; 24F7  2A 80 C2    ; par_5
        LD H,00H                   ; 24FA  26 00      
        PUSH HL                    ; 24FC  E5         
        CALL EMPTYSET              ; 24FD  CD 81 05    ; RTL: EMPTYSET
        LD HL,0000H                ; 2500  21 00 00   
        CALL ELEMTOSET             ; 2503  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0002H                ; 2506  21 02 00   
        CALL ELEMTOSET             ; 2509  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0004H                ; 250C  21 04 00   
        CALL ELEMTOSET             ; 250F  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0006H                ; 2512  21 06 00   
        CALL ELEMTOSET             ; 2515  CD 91 05    ; RTL: ELEMTOSET
        CALL INSET                 ; 2518  CD 4F 13    ; RTL: INSET
        BIT 0,L                    ; 251B  CB 45      
        JP Z,L_2533                ; 251D  CA 33 25   
        LD HL,0005H                ; 2520  21 05 00   
        PUSH HL                    ; 2523  E5         
        LD HL,(C272H)              ; 2524  2A 72 C2    ; var_21
        PUSH HL                    ; 2527  E5         
        LD HL,0001H                ; 2528  21 01 00   
        POP DE                     ; 252B  D1         
        ADD HL,DE                  ; 252C  19         
        CALL GOTOXY                ; 252D  CD DB 1F    ; RTL: GOTOXY
        JP L_2543                  ; 2530  C3 43 25   
L_2533:
        LD HL,004CH                ; 2533  21 4C 00   
        PUSH HL                    ; 2536  E5         
        LD HL,(C272H)              ; 2537  2A 72 C2    ; var_21
        PUSH HL                    ; 253A  E5         
        LD HL,0001H                ; 253B  21 01 00   
        POP DE                     ; 253E  D1         
        ADD HL,DE                  ; 253F  19         
        CALL GOTOXY                ; 2540  CD DB 1F    ; RTL: GOTOXY
L_2543:
        LD HL,(C280H)              ; 2543  2A 80 C2    ; par_5
        LD H,00H                   ; 2546  26 00      
        PUSH HL                    ; 2548  E5         
        LD HL,0001H                ; 2549  21 01 00   
        POP DE                     ; 254C  D1         
        ADD HL,DE                  ; 254D  19         
        CALL PREPOUTPUT            ; 254E  CD 9B 14    ; RTL: PREPOUTPUT
        PUSH HL                    ; 2551  E5         
        LD HL,0001H                ; 2552  21 01 00   
        CALL WRITEINT              ; 2555  CD 26 17    ; RTL: WRITEINT
        CALL CHKIORES              ; 2558  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C280H)              ; 255B  2A 80 C2    ; par_5
        LD H,00H                   ; 255E  26 00      
        PUSH HL                    ; 2560  E5         
        CALL EMPTYSET              ; 2561  CD 81 05    ; RTL: EMPTYSET
        LD HL,0001H                ; 2564  21 01 00   
        CALL ELEMTOSET             ; 2567  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0003H                ; 256A  21 03 00   
        CALL ELEMTOSET             ; 256D  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0005H                ; 2570  21 05 00   
        CALL ELEMTOSET             ; 2573  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0007H                ; 2576  21 07 00   
        CALL ELEMTOSET             ; 2579  CD 91 05    ; RTL: ELEMTOSET
        CALL INSET                 ; 257C  CD 4F 13    ; RTL: INSET
        BIT 0,L                    ; 257F  CB 45      
        JP Z,L_2597                ; 2581  CA 97 25   
        LD HL,0005H                ; 2584  21 05 00   
        PUSH HL                    ; 2587  E5         
        LD HL,(C272H)              ; 2588  2A 72 C2    ; var_21
        PUSH HL                    ; 258B  E5         
        LD HL,0005H                ; 258C  21 05 00   
        POP DE                     ; 258F  D1         
        ADD HL,DE                  ; 2590  19         
        CALL GOTOXY                ; 2591  CD DB 1F    ; RTL: GOTOXY
        JP L_25A7                  ; 2594  C3 A7 25   
L_2597:
        LD HL,004CH                ; 2597  21 4C 00   
        PUSH HL                    ; 259A  E5         
        LD HL,(C272H)              ; 259B  2A 72 C2    ; var_21
        PUSH HL                    ; 259E  E5         
        LD HL,0001H                ; 259F  21 01 00   
        POP DE                     ; 25A2  D1         
        ADD HL,DE                  ; 25A3  19         
        CALL GOTOXY                ; 25A4  CD DB 1F    ; RTL: GOTOXY
L_25A7:
        JP L_2798                  ; 25A7  C3 98 27   
L_25AA:
        ADD HL,DE                  ; 25AA  19         
        ADD HL,BC                  ; 25AB  09         
        LD DE,0008H                ; 25AC  11 08 00   
        OR A                       ; 25AF  B7         
        SBC HL,DE                  ; 25B0  ED 52      
        JP NZ,L_2700               ; 25B2  C2 00 27   
        LD HL,0000H                ; 25B5  21 00 00   
        PUSH HL                    ; 25B8  E5         
        LD HL,000DH                ; 25B9  21 0D 00   
        POP DE                     ; 25BC  D1         
        CALL FORTO                 ; 25BD  CD 66 06    ; RTL: FORTO
L_25C0:
        LD A,D                     ; 25C0  7A         
        OR E                       ; 25C1  B3         
        JP Z,L_26FD                ; 25C2  CA FD 26   
        PUSH DE                    ; 25C5  D5         
        LD A,L                     ; 25C6  7D         
        LD (C26FH),A               ; 25C7  32 6F C2    ; var_23
        LD HL,0004H                ; 25CA  21 04 00   
        PUSH HL                    ; 25CD  E5         
        LD HL,(C26FH)              ; 25CE  2A 6F C2    ; var_23
        LD H,00H                   ; 25D1  26 00      
        POP DE                     ; 25D3  D1         
        CALL MULTINT               ; 25D4  CD F5 06    ; RTL: MULTINT
        PUSH HL                    ; 25D7  E5         
        LD HL,(C26FH)              ; 25D8  2A 6F C2    ; var_23
        LD H,00H                   ; 25DB  26 00      
        PUSH HL                    ; 25DD  E5         
        LD HL,0002H                ; 25DE  21 02 00   
        POP DE                     ; 25E1  D1         
        CALL DIVINT                ; 25E2  CD 0F 07    ; RTL: DIVINT
        POP DE                     ; 25E5  D1         
        ADD HL,DE                  ; 25E6  19         
        PUSH HL                    ; 25E7  E5         
        LD HL,(C26FH)              ; 25E8  2A 6F C2    ; var_23
        LD H,00H                   ; 25EB  26 00      
        PUSH HL                    ; 25ED  E5         
        LD HL,0001H                ; 25EE  21 01 00   
        POP DE                     ; 25F1  D1         
        ADD HL,DE                  ; 25F2  19         
        PUSH HL                    ; 25F3  E5         
        LD HL,0008H                ; 25F4  21 08 00   
        POP DE                     ; 25F7  D1         
        CALL DIVINT                ; 25F8  CD 0F 07    ; RTL: DIVINT
        POP DE                     ; 25FB  D1         
        ADD HL,DE                  ; 25FC  19         
        PUSH HL                    ; 25FD  E5         
        LD HL,0006H                ; 25FE  21 06 00   
        POP DE                     ; 2601  D1         
        ADD HL,DE                  ; 2602  19         
        LD (C274H),HL              ; 2603  22 74 C2    ; var_20
        LD HL,(C26FH)              ; 2606  2A 6F C2    ; var_23
        LD H,00H                   ; 2609  26 00      
        PUSH HL                    ; 260B  E5         
        LD HL,000CH                ; 260C  21 0C 00   
        POP DE                     ; 260F  D1         
        CALL GTINT                 ; 2610  CD CC 06    ; RTL: GTINT
        BIT 0,L                    ; 2613  CB 45      
        JP Z,L_2624                ; 2615  CA 24 26   
        LD HL,(C274H)              ; 2618  2A 74 C2    ; var_20
        PUSH HL                    ; 261B  E5         
        LD HL,0006H                ; 261C  21 06 00   
        POP DE                     ; 261F  D1         
        ADD HL,DE                  ; 2620  19         
        LD (C274H),HL              ; 2621  22 74 C2    ; var_20
L_2624:
        LD HL,(C27EH)              ; 2624  2A 7E C2    ; par_6
        PUSH HL                    ; 2627  E5         
        LD HL,(C270H)              ; 2628  2A 70 C2    ; var_22
        POP DE                     ; 262B  D1         
        LD A,H                     ; 262C  7C         
        AND D                      ; 262D  A2         
        LD H,A                     ; 262E  67         
        LD A,L                     ; 262F  7D         
        AND E                      ; 2630  A3         
        LD L,A                     ; 2631  6F         
        PUSH HL                    ; 2632  E5         
        LD HL,0000H                ; 2633  21 00 00   
        POP DE                     ; 2636  D1         
        CALL EQINT                 ; 2637  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 263A  CB 45      
        JP Z,L_2693                ; 263C  CA 93 26   
        LD HL,(C274H)              ; 263F  2A 74 C2    ; var_20
        PUSH HL                    ; 2642  E5         
        LD HL,(C272H)              ; 2643  2A 72 C2    ; var_21
        CALL GOTOXY                ; 2646  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2649  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 264C  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 264F  03         
        LD E,E                     ; 2650  5B         
        LD A,(HL)                  ; 2651  7E         
        LD E,L                     ; 2652  5D         
        CALL CHKIORES              ; 2653  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C274H)              ; 2656  2A 74 C2    ; var_20
        PUSH HL                    ; 2659  E5         
        LD HL,(C272H)              ; 265A  2A 72 C2    ; var_21
        PUSH HL                    ; 265D  E5         
        LD HL,0001H                ; 265E  21 01 00   
        POP DE                     ; 2661  D1         
        ADD HL,DE                  ; 2662  19         
        CALL GOTOXY                ; 2663  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2666  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2669  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 266C  03         
        LD A,H                     ; 266D  7C         
        JR NZ,L_26EC               ; 266E  20 7C      
        CALL CHKIORES              ; 2670  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C274H)              ; 2673  2A 74 C2    ; var_20
        PUSH HL                    ; 2676  E5         
        LD HL,(C272H)              ; 2677  2A 72 C2    ; var_21
        PUSH HL                    ; 267A  E5         
        LD HL,0002H                ; 267B  21 02 00   
        POP DE                     ; 267E  D1         
        ADD HL,DE                  ; 267F  19         
        CALL GOTOXY                ; 2680  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2683  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2686  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 2689  03         
        LD E,E                     ; 268A  5B         
        LD E,A                     ; 268B  5F         
        LD E,L                     ; 268C  5D         
        CALL CHKIORES              ; 268D  CD 1B 20    ; RTL: CHKIORES
        JP L_26E4                  ; 2690  C3 E4 26   
L_2693:
        LD HL,(C274H)              ; 2693  2A 74 C2    ; var_20
        PUSH HL                    ; 2696  E5         
        LD HL,(C272H)              ; 2697  2A 72 C2    ; var_21
        CALL GOTOXY                ; 269A  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 269D  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 26A0  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 26A3  03         
        LD E,B                     ; 26A4  58         
        LD E,B                     ; 26A5  58         
        LD E,B                     ; 26A6  58         
        CALL CHKIORES              ; 26A7  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C274H)              ; 26AA  2A 74 C2    ; var_20
        PUSH HL                    ; 26AD  E5         
        LD HL,(C272H)              ; 26AE  2A 72 C2    ; var_21
        PUSH HL                    ; 26B1  E5         
        LD HL,0001H                ; 26B2  21 01 00   
        POP DE                     ; 26B5  D1         
        ADD HL,DE                  ; 26B6  19         
        CALL GOTOXY                ; 26B7  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 26BA  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 26BD  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 26C0  03         
        LD E,B                     ; 26C1  58         
        LD E,B                     ; 26C2  58         
        LD E,B                     ; 26C3  58         
        CALL CHKIORES              ; 26C4  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C274H)              ; 26C7  2A 74 C2    ; var_20
        PUSH HL                    ; 26CA  E5         
        LD HL,(C272H)              ; 26CB  2A 72 C2    ; var_21
        PUSH HL                    ; 26CE  E5         
        LD HL,0002H                ; 26CF  21 02 00   
        POP DE                     ; 26D2  D1         
        ADD HL,DE                  ; 26D3  19         
        CALL GOTOXY                ; 26D4  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 26D7  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 26DA  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 26DD  03         
        LD E,B                     ; 26DE  58         
        LD E,B                     ; 26DF  58         
        LD E,B                     ; 26E0  58         
        CALL CHKIORES              ; 26E1  CD 1B 20    ; RTL: CHKIORES
L_26E4:
        LD HL,0002H                ; 26E4  21 02 00   
        PUSH HL                    ; 26E7  E5         
        LD HL,(C270H)              ; 26E8  2A 70 C2    ; var_22
        POP DE                     ; 26EB  D1         
L_26EC:
        CALL MULTINT               ; 26EC  CD F5 06    ; RTL: MULTINT
        LD (C270H),HL              ; 26EF  22 70 C2    ; var_22
        LD HL,(C26FH)              ; 26F2  2A 6F C2    ; var_23
        LD H,00H                   ; 26F5  26 00      
        INC HL                     ; 26F7  23         
        POP DE                     ; 26F8  D1         
        DEC DE                     ; 26F9  1B         
        JP L_25C0                  ; 26FA  C3 C0 25   
L_26FD:
        JP L_2798                  ; 26FD  C3 98 27   
L_2700:
        ADD HL,DE                  ; 2700  19         
        LD DE,0009H                ; 2701  11 09 00   
        OR A                       ; 2704  B7         
        SBC HL,DE                  ; 2705  ED 52      
        JP NZ,L_2798               ; 2707  C2 98 27   
        LD HL,0000H                ; 270A  21 00 00   
        PUSH HL                    ; 270D  E5         
        LD HL,0001H                ; 270E  21 01 00   
        POP DE                     ; 2711  D1         
        CALL FORTO                 ; 2712  CD 66 06    ; RTL: FORTO
L_2715:
        LD A,D                     ; 2715  7A         
        OR E                       ; 2716  B3         
        JP Z,L_2798                ; 2717  CA 98 27   
        PUSH DE                    ; 271A  D5         
        LD A,L                     ; 271B  7D         
        LD (C26FH),A               ; 271C  32 6F C2    ; var_23
        LD HL,000CH                ; 271F  21 0C 00   
        PUSH HL                    ; 2722  E5         
        LD HL,(C26FH)              ; 2723  2A 6F C2    ; var_23
        LD H,00H                   ; 2726  26 00      
        POP DE                     ; 2728  D1         
        CALL MULTINT               ; 2729  CD F5 06    ; RTL: MULTINT
        PUSH HL                    ; 272C  E5         
        LD HL,0034H                ; 272D  21 34 00   
        POP DE                     ; 2730  D1         
        ADD HL,DE                  ; 2731  19         
        LD (C274H),HL              ; 2732  22 74 C2    ; var_20
        LD HL,(C274H)              ; 2735  2A 74 C2    ; var_20
        PUSH HL                    ; 2738  E5         
        LD HL,0017H                ; 2739  21 17 00   
        CALL GOTOXY                ; 273C  CD DB 1F    ; RTL: GOTOXY
        LD HL,(C27EH)              ; 273F  2A 7E C2    ; par_6
        PUSH HL                    ; 2742  E5         
        LD HL,(C270H)              ; 2743  2A 70 C2    ; var_22
        POP DE                     ; 2746  D1         
        LD A,H                     ; 2747  7C         
        AND D                      ; 2748  A2         
        LD H,A                     ; 2749  67         
        LD A,L                     ; 274A  7D         
        AND E                      ; 274B  A3         
        LD L,A                     ; 274C  6F         
        PUSH HL                    ; 274D  E5         
        LD HL,0000H                ; 274E  21 00 00   
        POP DE                     ; 2751  D1         
        CALL EQINT                 ; 2752  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 2755  CB 45      
        JP Z,L_276E                ; 2757  CA 6E 27   
        CALL PREPOUTPUT            ; 275A  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 275D  CD BA 17    ; RTL: WRITECSTRING
        RLCA                       ; 2760  07         
        LD E,E                     ; 2761  5B         
        LD A,H                     ; 2762  7C         
        LD A,H                     ; 2763  7C         
        LD A,H                     ; 2764  7C         
        LD A,H                     ; 2765  7C         
        LD A,H                     ; 2766  7C         
        LD E,L                     ; 2767  5D         
        CALL CHKIORES              ; 2768  CD 1B 20    ; RTL: CHKIORES
        JP L_277F                  ; 276B  C3 7F 27   
L_276E:
        CALL PREPOUTPUT            ; 276E  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2771  CD BA 17    ; RTL: WRITECSTRING
        RLCA                       ; 2774  07         
        LD E,B                     ; 2775  58         
        LD E,B                     ; 2776  58         
        LD E,B                     ; 2777  58         
        LD E,B                     ; 2778  58         
        LD E,B                     ; 2779  58         
        LD E,B                     ; 277A  58         
        LD E,B                     ; 277B  58         
        CALL CHKIORES              ; 277C  CD 1B 20    ; RTL: CHKIORES
L_277F:
        LD HL,0002H                ; 277F  21 02 00   
        PUSH HL                    ; 2782  E5         
        LD HL,(C270H)              ; 2783  2A 70 C2    ; var_22
        POP DE                     ; 2786  D1         
        CALL MULTINT               ; 2787  CD F5 06    ; RTL: MULTINT
        LD (C270H),HL              ; 278A  22 70 C2    ; var_22
        LD HL,(C26FH)              ; 278D  2A 6F C2    ; var_23
        LD H,00H                   ; 2790  26 00      
        INC HL                     ; 2792  23         
        POP DE                     ; 2793  D1         
        DEC DE                     ; 2794  1B         
        JP L_2715                  ; 2795  C3 15 27   
L_2798:
        RET                        ; 2798  C9         

; --------------------------------------------------------------------------
; PROCEDURE PROC_2799
;   Pascal-Name: proc_4
;   Parameter : C26EH(1)
; --------------------------------------------------------------------------
PROC_2799:
        POP IY                     ; 2799  FD E1      
        POP HL                     ; 279B  E1         
        LD A,L                     ; 279C  7D         
        LD (C26EH),A               ; 279D  32 6E C2    ; par_7
        PUSH IY                    ; 27A0  FD E5      
        LD HL,0004H                ; 27A2  21 04 00   
        PUSH HL                    ; 27A5  E5         
        LD HL,(C26EH)              ; 27A6  2A 6E C2    ; par_7
        LD H,00H                   ; 27A9  26 00      
        PUSH HL                    ; 27AB  E5         
        LD HL,0002H                ; 27AC  21 02 00   
        POP DE                     ; 27AF  D1         
        CALL DIVINT                ; 27B0  CD 0F 07    ; RTL: DIVINT
        POP DE                     ; 27B3  D1         
        CALL MULTINT               ; 27B4  CD F5 06    ; RTL: MULTINT
        PUSH HL                    ; 27B7  E5         
        LD HL,0003H                ; 27B8  21 03 00   
        POP DE                     ; 27BB  D1         
        ADD HL,DE                  ; 27BC  19         
        LD (C262H),HL              ; 27BD  22 62 C2    ; var_25
        LD HL,(C26EH)              ; 27C0  2A 6E C2    ; par_7
        LD H,00H                   ; 27C3  26 00      
        LD DE,0000H                ; 27C5  11 00 00   
        LD BC,0008H                ; 27C8  01 08 00   
        OR A                       ; 27CB  B7         
        SBC HL,DE                  ; 27CC  ED 52      
        OR A                       ; 27CE  B7         
        SBC HL,BC                  ; 27CF  ED 42      
        JP NC,L_28A0               ; 27D1  D2 A0 28   
        LD HL,0000H                ; 27D4  21 00 00   
        PUSH HL                    ; 27D7  E5         
        LD HL,0007H                ; 27D8  21 07 00   
        POP DE                     ; 27DB  D1         
        CALL FORTO                 ; 27DC  CD 66 06    ; RTL: FORTO
L_27DF:
        LD A,D                     ; 27DF  7A         
        OR E                       ; 27E0  B3         
        JP Z,L_28A0                ; 27E1  CA A0 28   
        PUSH DE                    ; 27E4  D5         
        LD A,L                     ; 27E5  7D         
        LD (C261H),A               ; 27E6  32 61 C2    ; var_26
        LD HL,(C26EH)              ; 27E9  2A 6E C2    ; par_7
        LD H,00H                   ; 27EC  26 00      
        PUSH HL                    ; 27EE  E5         
        CALL EMPTYSET              ; 27EF  CD 81 05    ; RTL: EMPTYSET
        LD HL,0001H                ; 27F2  21 01 00   
        CALL ELEMTOSET             ; 27F5  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0003H                ; 27F8  21 03 00   
        CALL ELEMTOSET             ; 27FB  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0005H                ; 27FE  21 05 00   
        CALL ELEMTOSET             ; 2801  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0007H                ; 2804  21 07 00   
        CALL ELEMTOSET             ; 2807  CD 91 05    ; RTL: ELEMTOSET
        CALL INSET                 ; 280A  CD 4F 13    ; RTL: INSET
        BIT 0,L                    ; 280D  CB 45      
        JP Z,L_282E                ; 280F  CA 2E 28   
        LD HL,0049H                ; 2812  21 49 00   
        PUSH HL                    ; 2815  E5         
        LD HL,0004H                ; 2816  21 04 00   
        PUSH HL                    ; 2819  E5         
        LD HL,(C261H)              ; 281A  2A 61 C2    ; var_26
        LD H,00H                   ; 281D  26 00      
        POP DE                     ; 281F  D1         
        CALL MULTINT               ; 2820  CD F5 06    ; RTL: MULTINT
        POP DE                     ; 2823  D1         
        EX DE,HL                   ; 2824  EB         
        OR A                       ; 2825  B7         
        SBC HL,DE                  ; 2826  ED 52      
        LD (C264H),HL              ; 2828  22 64 C2    ; var_24
        JP L_2844                  ; 282B  C3 44 28   
L_282E:
        LD HL,0004H                ; 282E  21 04 00   
        PUSH HL                    ; 2831  E5         
        LD HL,(C261H)              ; 2832  2A 61 C2    ; var_26
        LD H,00H                   ; 2835  26 00      
        POP DE                     ; 2837  D1         
        CALL MULTINT               ; 2838  CD F5 06    ; RTL: MULTINT
        PUSH HL                    ; 283B  E5         
        LD HL,0006H                ; 283C  21 06 00   
        POP DE                     ; 283F  D1         
        ADD HL,DE                  ; 2840  19         
        LD (C264H),HL              ; 2841  22 64 C2    ; var_24
L_2844:
        LD HL,(C264H)              ; 2844  2A 64 C2    ; var_24
        PUSH HL                    ; 2847  E5         
        LD HL,(C262H)              ; 2848  2A 62 C2    ; var_25
        CALL GOTOXY                ; 284B  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 284E  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2851  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 2854  03         
        LD A,(3A3AH)               ; 2855  3A 3A 3A   
        CALL CHKIORES              ; 2858  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C264H)              ; 285B  2A 64 C2    ; var_24
        PUSH HL                    ; 285E  E5         
        LD HL,(C262H)              ; 285F  2A 62 C2    ; var_25
        PUSH HL                    ; 2862  E5         
        LD HL,0001H                ; 2863  21 01 00   
        POP DE                     ; 2866  D1         
        ADD HL,DE                  ; 2867  19         
        CALL GOTOXY                ; 2868  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 286B  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 286E  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 2871  03         
        LD A,(3A20H)               ; 2872  3A 20 3A   
        CALL CHKIORES              ; 2875  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C264H)              ; 2878  2A 64 C2    ; var_24
        PUSH HL                    ; 287B  E5         
        LD HL,(C262H)              ; 287C  2A 62 C2    ; var_25
        PUSH HL                    ; 287F  E5         
        LD HL,0002H                ; 2880  21 02 00   
        POP DE                     ; 2883  D1         
        ADD HL,DE                  ; 2884  19         
        CALL GOTOXY                ; 2885  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2888  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 288B  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 288E  03         
        LD A,(3A3AH)               ; 288F  3A 3A 3A   
        CALL CHKIORES              ; 2892  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C261H)              ; 2895  2A 61 C2    ; var_26
        LD H,00H                   ; 2898  26 00      
        INC HL                     ; 289A  23         
        POP DE                     ; 289B  D1         
        DEC DE                     ; 289C  1B         
        JP L_27DF                  ; 289D  C3 DF 27   
L_28A0:
        RET                        ; 28A0  C9         

; --------------------------------------------------------------------------
; PROCEDURE PROC_28A1
;   Pascal-Name: proc_5
; --------------------------------------------------------------------------
PROC_28A1:
        CALL CLRSCR                ; 28A1  CD 3E 02    ; RTL: CLRSCR
        CALL PREPOUTPUT            ; 28A4  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 28A7  CD BA 17    ; RTL: WRITECSTRING
        LD C,A                     ; 28AA  4F         
        JR NZ,L_28DA               ; 28AB  20 2D      
        DEC L                      ; 28AD  2D         
        DEC L                      ; 28AE  2D         
        DEC L                      ; 28AF  2D         
        DEC L                      ; 28B0  2D         
        DEC L                      ; 28B1  2D         
        DEC L                      ; 28B2  2D         
        DEC L                      ; 28B3  2D         
        DEC L                      ; 28B4  2D         
        DEC L                      ; 28B5  2D         
        DEC L                      ; 28B6  2D         
        DEC L                      ; 28B7  2D         
        DEC L                      ; 28B8  2D         
        DEC L                      ; 28B9  2D         
        DEC L                      ; 28BA  2D         
        DEC L                      ; 28BB  2D         
        DEC L                      ; 28BC  2D         
        DEC L                      ; 28BD  2D         
        DEC L                      ; 28BE  2D         
        DEC L                      ; 28BF  2D         
        DEC L                      ; 28C0  2D         
        DEC L                      ; 28C1  2D         
        DEC L                      ; 28C2  2D         
        DEC L                      ; 28C3  2D         
        DEC L                      ; 28C4  2D         
        DEC L                      ; 28C5  2D         
        DEC L                      ; 28C6  2D         
        DEC L                      ; 28C7  2D         
        DEC L                      ; 28C8  2D         
        DEC L                      ; 28C9  2D         
        DEC L                      ; 28CA  2D         
        DEC L                      ; 28CB  2D         
        DEC L                      ; 28CC  2D         
        DEC L                      ; 28CD  2D         
        DEC L                      ; 28CE  2D         
        DEC L                      ; 28CF  2D         
        DEC L                      ; 28D0  2D         
        DEC L                      ; 28D1  2D         
        DEC L                      ; 28D2  2D         
        DEC L                      ; 28D3  2D         
        DEC L                      ; 28D4  2D         
        DEC L                      ; 28D5  2D         
        DEC L                      ; 28D6  2D         
        DEC L                      ; 28D7  2D         
        DEC L                      ; 28D8  2D         
        DEC L                      ; 28D9  2D         
L_28DA:
        DEC L                      ; 28DA  2D         
        DEC L                      ; 28DB  2D         
        DEC L                      ; 28DC  2D         
        DEC L                      ; 28DD  2D         
        DEC L                      ; 28DE  2D         
        DEC L                      ; 28DF  2D         
        DEC L                      ; 28E0  2D         
        DEC L                      ; 28E1  2D         
        DEC L                      ; 28E2  2D         
        DEC L                      ; 28E3  2D         
        DEC L                      ; 28E4  2D         
        DEC L                      ; 28E5  2D         
        DEC L                      ; 28E6  2D         
        DEC L                      ; 28E7  2D         
        DEC L                      ; 28E8  2D         
        DEC L                      ; 28E9  2D         
        DEC L                      ; 28EA  2D         
        DEC L                      ; 28EB  2D         
        DEC L                      ; 28EC  2D         
        DEC L                      ; 28ED  2D         
        DEC L                      ; 28EE  2D         
        DEC L                      ; 28EF  2D         
        DEC L                      ; 28F0  2D         
        DEC L                      ; 28F1  2D         
        DEC L                      ; 28F2  2D         
        DEC L                      ; 28F3  2D         
        DEC L                      ; 28F4  2D         
        DEC L                      ; 28F5  2D         
        DEC L                      ; 28F6  2D         
        DEC L                      ; 28F7  2D         
        DEC L                      ; 28F8  2D         
        DEC L                      ; 28F9  2D         
        CALL CHKIORES              ; 28FA  CD 1B 20    ; RTL: CHKIORES
        LD HL,0002H                ; 28FD  21 02 00   
        PUSH HL                    ; 2900  E5         
        LD HL,0017H                ; 2901  21 17 00   
        POP DE                     ; 2904  D1         
        CALL FORTO                 ; 2905  CD 66 06    ; RTL: FORTO
L_2908:
        LD A,D                     ; 2908  7A         
        OR E                       ; 2909  B3         
        JP Z,L_294D                ; 290A  CA 4D 29   
        PUSH DE                    ; 290D  D5         
        LD A,L                     ; 290E  7D         
        LD (C258H),A               ; 290F  32 58 C2    ; var_27
        LD HL,0001H                ; 2912  21 01 00   
        PUSH HL                    ; 2915  E5         
        LD HL,(C258H)              ; 2916  2A 58 C2    ; var_27
        LD H,00H                   ; 2919  26 00      
        CALL GOTOXY                ; 291B  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 291E  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,007CH                ; 2921  21 7C 00   
        CALL WRITECHAR             ; 2924  CD 22 17    ; RTL: WRITECHAR
        CALL CHKIORES              ; 2927  CD 1B 20    ; RTL: CHKIORES
        LD HL,0050H                ; 292A  21 50 00   
        PUSH HL                    ; 292D  E5         
        LD HL,(C258H)              ; 292E  2A 58 C2    ; var_27
        LD H,00H                   ; 2931  26 00      
        CALL GOTOXY                ; 2933  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2936  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,007CH                ; 2939  21 7C 00   
        CALL WRITECHAR             ; 293C  CD 22 17    ; RTL: WRITECHAR
        CALL CHKIORES              ; 293F  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C258H)              ; 2942  2A 58 C2    ; var_27
        LD H,00H                   ; 2945  26 00      
        INC HL                     ; 2947  23         
        POP DE                     ; 2948  D1         
        DEC DE                     ; 2949  1B         
        JP L_2908                  ; 294A  C3 08 29   
L_294D:
        CALL PREPOUTPUT            ; 294D  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2950  CD BA 17    ; RTL: WRITECSTRING
        LD C,A                     ; 2953  4F         
        JR NZ,L_29B5               ; 2954  20 5F      
        LD E,A                     ; 2956  5F         
        LD E,A                     ; 2957  5F         
        LD HL,2121H                ; 2958  21 21 21   
        LD HL,2121H                ; 295B  21 21 21   
        LD HL,2121H                ; 295E  21 21 21   
        LD HL,2121H                ; 2961  21 21 21   
        LD HL,2121H                ; 2964  21 21 21   
        LD HL,2121H                ; 2967  21 21 21   
        LD HL,2121H                ; 296A  21 21 21   
        LD HL,2121H                ; 296D  21 21 21   
        LD HL,2121H                ; 2970  21 21 21   
        LD E,A                     ; 2973  5F         
        LD E,A                     ; 2974  5F         
        LD E,A                     ; 2975  5F         
        LD E,A                     ; 2976  5F         
        LD E,A                     ; 2977  5F         
        LD E,(HL)                  ; 2978  5E         
        LD E,(HL)                  ; 2979  5E         
        LD E,(HL)                  ; 297A  5E         
        LD E,(HL)                  ; 297B  5E         
        LD E,(HL)                  ; 297C  5E         
        LD E,(HL)                  ; 297D  5E         
        LD E,(HL)                  ; 297E  5E         
        LD E,(HL)                  ; 297F  5E         
        LD E,A                     ; 2980  5F         
        LD E,A                     ; 2981  5F         
        LD E,A                     ; 2982  5F         
        LD E,A                     ; 2983  5F         
        LD E,A                     ; 2984  5F         
        LD E,A                     ; 2985  5F         
        LD E,A                     ; 2986  5F         
        LD E,A                     ; 2987  5F         
        LD E,A                     ; 2988  5F         
        LD E,A                     ; 2989  5F         
        LD E,A                     ; 298A  5F         
        LD E,A                     ; 298B  5F         
        LD E,A                     ; 298C  5F         
        LD E,A                     ; 298D  5F         
        LD E,A                     ; 298E  5F         
        LD E,A                     ; 298F  5F         
        LD E,A                     ; 2990  5F         
        LD E,A                     ; 2991  5F         
        LD E,A                     ; 2992  5F         
        LD E,A                     ; 2993  5F         
        LD E,A                     ; 2994  5F         
        LD E,A                     ; 2995  5F         
        LD E,A                     ; 2996  5F         
        LD E,A                     ; 2997  5F         
        LD E,A                     ; 2998  5F         
        LD E,A                     ; 2999  5F         
        LD E,A                     ; 299A  5F         
        LD E,A                     ; 299B  5F         
        LD E,A                     ; 299C  5F         
        LD E,A                     ; 299D  5F         
        LD E,A                     ; 299E  5F         
        LD E,A                     ; 299F  5F         
        LD E,A                     ; 29A0  5F         
        LD E,A                     ; 29A1  5F         
        LD E,A                     ; 29A2  5F         
        CALL CHKIORES              ; 29A3  CD 1B 20    ; RTL: CHKIORES
        LD HL,0000H                ; 29A6  21 00 00   
        PUSH HL                    ; 29A9  E5         
        LD HL,0007H                ; 29AA  21 07 00   
        POP DE                     ; 29AD  D1         
        CALL FORTO                 ; 29AE  CD 66 06    ; RTL: FORTO
L_29B1:
        LD A,D                     ; 29B1  7A         
        OR E                       ; 29B2  B3         
        JP Z,L_29F1                ; 29B3  CA F1 29   
        PUSH DE                    ; 29B6  D5         
        LD A,L                     ; 29B7  7D         
        LD (C258H),A               ; 29B8  32 58 C2    ; var_27
        LD HL,(C258H)              ; 29BB  2A 58 C2    ; var_27
        LD H,00H                   ; 29BE  26 00      
        PUSH HL                    ; 29C0  E5         
        LD HL,(C2B0H)              ; 29C1  2A B0 C2    ; var_8
        POP DE                     ; 29C4  D1         
        CALL GTINT                 ; 29C5  CD CC 06    ; RTL: GTINT
        BIT 0,L                    ; 29C8  CB 45      
        JP Z,L_29D9                ; 29CA  CA D9 29   
        LD HL,(C258H)              ; 29CD  2A 58 C2    ; var_27
        LD H,00H                   ; 29D0  26 00      
        PUSH HL                    ; 29D2  E5         
        CALL PROC_2799             ; 29D3  CD 99 27   
        JP L_29E6                  ; 29D6  C3 E6 29   
L_29D9:
        LD HL,(C258H)              ; 29D9  2A 58 C2    ; var_27
        LD H,00H                   ; 29DC  26 00      
        PUSH HL                    ; 29DE  E5         
        LD HL,0000H                ; 29DF  21 00 00   
        PUSH HL                    ; 29E2  E5         
        CALL PROC_2358             ; 29E3  CD 58 23   
L_29E6:
        LD HL,(C258H)              ; 29E6  2A 58 C2    ; var_27
        LD H,00H                   ; 29E9  26 00      
        INC HL                     ; 29EB  23         
        POP DE                     ; 29EC  D1         
        DEC DE                     ; 29ED  1B         
        JP L_29B1                  ; 29EE  C3 B1 29   
L_29F1:
        LD HL,0008H                ; 29F1  21 08 00   
        PUSH HL                    ; 29F4  E5         
        LD HL,0000H                ; 29F5  21 00 00   
        PUSH HL                    ; 29F8  E5         
        CALL PROC_2358             ; 29F9  CD 58 23   
        LD HL,0009H                ; 29FC  21 09 00   
        PUSH HL                    ; 29FF  E5         
        LD HL,0000H                ; 2A00  21 00 00   
        PUSH HL                    ; 2A03  E5         
        CALL PROC_2358             ; 2A04  CD 58 23   
        LD HL,0027H                ; 2A07  21 27 00   
        PUSH HL                    ; 2A0A  E5         
        LD HL,0004H                ; 2A0B  21 04 00   
        CALL GOTOXY                ; 2A0E  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2A11  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2A14  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 2A17  03         
        JR Z,L_2A5D                ; 2A18  28 43      
        ADD HL,HL                  ; 2A1A  29         
        CALL CHKIORES              ; 2A1B  CD 1B 20    ; RTL: CHKIORES
        LD HL,0027H                ; 2A1E  21 27 00   
        PUSH HL                    ; 2A21  E5         
        LD HL,0005H                ; 2A22  21 05 00   
        CALL GOTOXY                ; 2A25  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2A28  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2A2B  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 2A2E  03         
        LD C,D                     ; 2A2F  4A         
        LD D,A                     ; 2A30  57         
        LD B,A                     ; 2A31  47         
        CALL CHKIORES              ; 2A32  CD 1B 20    ; RTL: CHKIORES
        LD HL,0026H                ; 2A35  21 26 00   
        PUSH HL                    ; 2A38  E5         
        LD HL,0006H                ; 2A39  21 06 00   
        CALL GOTOXY                ; 2A3C  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2A3F  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2A42  CD BA 17    ; RTL: WRITECSTRING
        DEC B                      ; 2A45  05         
        JR NC,L_2A7B               ; 2A46  30 33      
        CPL                        ; 2A48  2F         
        JR C,L_2A81                ; 2A49  38 36      
        CALL CHKIORES              ; 2A4B  CD 1B 20    ; RTL: CHKIORES
        CALL LOWVIDEO              ; 2A4E  CD 6B 02    ; RTL: LOWVIDEO
        LD HL,0025H                ; 2A51  21 25 00   
        PUSH HL                    ; 2A54  E5         
        LD HL,0002H                ; 2A55  21 02 00   
        CALL GOTOXY                ; 2A58  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2A5B  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2A5E  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 2A61  03         
        LD D,D                     ; 2A62  52         
        LD B,C                     ; 2A63  41         
        LD B,(HL)                  ; 2A64  46         
        LD HL,0200H                ; 2A65  21 00 02   
        PUSH HL                    ; 2A68  E5         
        LD HL,0005H                ; 2A69  21 05 00   
        CALL WRITEINT              ; 2A6C  CD 26 17    ; RTL: WRITEINT
        CALL CHKIORES              ; 2A6F  CD 1B 20    ; RTL: CHKIORES
        LD HL,0036H                ; 2A72  21 36 00   
        PUSH HL                    ; 2A75  E5         
        LD HL,0002H                ; 2A76  21 02 00   
        CALL GOTOXY                ; 2A79  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2A7C  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,0200H                ; 2A7F  21 00 02   
        PUSH HL                    ; 2A82  E5         
        LD HL,0008H                ; 2A83  21 08 00   
        POP DE                     ; 2A86  D1         
        CALL DIVINT                ; 2A87  CD 0F 07    ; RTL: DIVINT
        PUSH HL                    ; 2A8A  E5         
        LD HL,0002H                ; 2A8B  21 02 00   
        CALL WRITEINT              ; 2A8E  CD 26 17    ; RTL: WRITEINT
        CALL WRITECSTRING          ; 2A91  CD BA 17    ; RTL: WRITECSTRING
        LD A,(BC)                  ; 2A94  0A         
        JR NZ,L_2AE2               ; 2A95  20 4B      
        JR NZ,L_2AC6               ; 2A97  20 2D      
        JR NZ,L_2AFE               ; 2A99  20 63      
        LD L,B                     ; 2A9B  68         
        LD L,C                     ; 2A9C  69         
        LD (HL),B                  ; 2A9D  70         
        LD (HL),E                  ; 2A9E  73         
        CALL CHKIORES              ; 2A9F  CD 1B 20    ; RTL: CHKIORES
        LD HL,0026H                ; 2AA2  21 26 00   
        PUSH HL                    ; 2AA5  E5         
        LD HL,0008H                ; 2AA6  21 08 00   
        CALL GOTOXY                ; 2AA9  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2AAC  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2AAF  CD BA 17    ; RTL: WRITECSTRING
        LD B,44H                   ; 2AB2  06 44      
        DEC L                      ; 2AB4  2D         
        LD C,H                     ; 2AB5  4C         
        LD H,C                     ; 2AB6  61         
        LD (HL),L                  ; 2AB7  75         
        LD H,(HL)                  ; 2AB8  66         
        CALL CHKIORES              ; 2AB9  CD 1B 20    ; RTL: CHKIORES
        LD HL,0026H                ; 2ABC  21 26 00   
        PUSH HL                    ; 2ABF  E5         
        LD HL,000AH                ; 2AC0  21 0A 00   
        CALL GOTOXY                ; 2AC3  CD DB 1F    ; RTL: GOTOXY
L_2AC6:
        CALL PREPOUTPUT            ; 2AC6  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2AC9  CD BA 17    ; RTL: WRITECSTRING
        LD B,46H                   ; 2ACC  06 46      
        LD H,L                     ; 2ACE  65         
        LD L,B                     ; 2ACF  68         
        LD L,H                     ; 2AD0  6C         
        LD H,L                     ; 2AD1  65         
        LD (HL),D                  ; 2AD2  72         
        CALL CHKIORES              ; 2AD3  CD 1B 20    ; RTL: CHKIORES
        LD HL,0026H                ; 2AD6  21 26 00   
        PUSH HL                    ; 2AD9  E5         
        LD HL,000DH                ; 2ADA  21 0D 00   
        CALL GOTOXY                ; 2ADD  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2AE0  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2AE3  CD BA 17    ; RTL: WRITECSTRING
        LD B,41H                   ; 2AE6  06 41      
        DEC L                      ; 2AE8  2D         
        LD C,H                     ; 2AE9  4C         
        LD H,C                     ; 2AEA  61         
        LD (HL),L                  ; 2AEB  75         
        LD H,(HL)                  ; 2AEC  66         
        CALL CHKIORES              ; 2AED  CD 1B 20    ; RTL: CHKIORES
        LD HL,0026H                ; 2AF0  21 26 00   
        PUSH HL                    ; 2AF3  E5         
        LD HL,000FH                ; 2AF4  21 0F 00   
        CALL GOTOXY                ; 2AF7  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2AFA  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2AFD  CD BA 17    ; RTL: WRITECSTRING
        LD B,46H                   ; 2B00  06 46      
        LD H,L                     ; 2B02  65         
        LD L,B                     ; 2B03  68         
        LD L,H                     ; 2B04  6C         
        LD H,L                     ; 2B05  65         
        LD (HL),D                  ; 2B06  72         
        CALL CHKIORES              ; 2B07  CD 1B 20    ; RTL: CHKIORES
        LD HL,0013H                ; 2B0A  21 13 00   
        PUSH HL                    ; 2B0D  E5         
        LD HL,0016H                ; 2B0E  21 16 00   
        CALL GOTOXY                ; 2B11  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2B14  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,(C2A6H)              ; 2B17  2A A6 C2    ; var_14
        LD H,00H                   ; 2B1A  26 00      
        PUSH HL                    ; 2B1C  E5         
        CALL PROC_210E             ; 2B1D  CD 0E 21   
        CALL WRITECHAR             ; 2B20  CD 22 17    ; RTL: WRITECHAR
        CALL CHKIORES              ; 2B23  CD 1B 20    ; RTL: CHKIORES
        LD HL,0010H                ; 2B26  21 10 00   
        PUSH HL                    ; 2B29  E5         
        LD HL,0016H                ; 2B2A  21 16 00   
        CALL GOTOXY                ; 2B2D  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2B30  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,(C2A7H)              ; 2B33  2A A7 C2    ; var_13
        LD H,00H                   ; 2B36  26 00      
        PUSH HL                    ; 2B38  E5         
        CALL PROC_210E             ; 2B39  CD 0E 21   
        CALL WRITECHAR             ; 2B3C  CD 22 17    ; RTL: WRITECHAR
        CALL CHKIORES              ; 2B3F  CD 1B 20    ; RTL: CHKIORES
        LD HL,0013H                ; 2B42  21 13 00   
        PUSH HL                    ; 2B45  E5         
        LD HL,0017H                ; 2B46  21 17 00   
        CALL GOTOXY                ; 2B49  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2B4C  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2B4F  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 2B52  03         
        LD C,C                     ; 2B53  49         
        CPL                        ; 2B54  2F         
        LD C,A                     ; 2B55  4F         
        CALL CHKIORES              ; 2B56  CD 1B 20    ; RTL: CHKIORES
        CALL NORMVIDEO             ; 2B59  CD 84 02    ; RTL: NORMVIDEO
        LD HL,0010H                ; 2B5C  21 10 00   
        PUSH HL                    ; 2B5F  E5         
        LD HL,0016H                ; 2B60  21 16 00   
        CALL GOTOXY                ; 2B63  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2B66  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2B69  CD BA 17    ; RTL: WRITECSTRING
        LD (BC),A                  ; 2B6C  02         
        JR NZ,L_2B8F               ; 2B6D  20 20      
        CALL CHKIORES              ; 2B6F  CD 1B 20    ; RTL: CHKIORES
        LD HL,0014H                ; 2B72  21 14 00   
        PUSH HL                    ; 2B75  E5         
        LD HL,0016H                ; 2B76  21 16 00   
        CALL GOTOXY                ; 2B79  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2B7C  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,002CH                ; 2B7F  21 2C 00   
        CALL WRITECHAR             ; 2B82  CD 22 17    ; RTL: WRITECHAR
        CALL CHKIORES              ; 2B85  CD 1B 20    ; RTL: CHKIORES
        RET                        ; 2B88  C9         

; --------------------------------------------------------------------------
; PROCEDURE PROC_2B89
;   Pascal-Name: proc_6
; --------------------------------------------------------------------------
PROC_2B89:
        CALL 00A0H                 ; 2B89  CD A0 00    ; extern
        BIT 0,L                    ; 2B8C  CB 45      
        JP Z,L_2BBD                ; 2B8E  CA BD 2B   
        LD HL,00BAH                ; 2B91  21 BA 00   
        CALL PREPINPTEXT           ; 2B94  CD A9 14    ; RTL: PREPINPTEXT
        LD HL,210CH                ; 2B97  21 0C 21   
        CALL READCHAR              ; 2B9A  CD 44 16    ; RTL: READCHAR
        CALL CHKIORES              ; 2B9D  CD 1B 20    ; RTL: CHKIORES
        LD HL,0001H                ; 2BA0  21 01 00   
        LD A,L                     ; 2BA3  7D         
        LD (210DH),A               ; 2BA4  32 0D 21   
        LD HL,0001H                ; 2BA7  21 01 00   
        PUSH HL                    ; 2BAA  E5         
        LD HL,0001H                ; 2BAB  21 01 00   
        CALL GOTOXY                ; 2BAE  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 2BB1  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,0023H                ; 2BB4  21 23 00   
        CALL WRITECHAR             ; 2BB7  CD 22 17    ; RTL: WRITECHAR
        CALL CHKIORES              ; 2BBA  CD 1B 20    ; RTL: CHKIORES
L_2BBD:
        RET                        ; 2BBD  C9         

; --------------------------------------------------------------------------
; PROCEDURE PROC_2BBE
;   Pascal-Name: proc_7
; --------------------------------------------------------------------------
PROC_2BBE:
        LD HL,(210CH)              ; 2BBE  2A 0C 21   
        LD H,00H                   ; 2BC1  26 00      
        PUSH HL                    ; 2BC3  E5         
        CALL EMPTYSET              ; 2BC4  CD 81 05    ; RTL: EMPTYSET
        LD HL,0078H                ; 2BC7  21 78 00   
        CALL ELEMTOSET             ; 2BCA  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0058H                ; 2BCD  21 58 00   
        CALL ELEMTOSET             ; 2BD0  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0071H                ; 2BD3  21 71 00   
        CALL ELEMTOSET             ; 2BD6  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0051H                ; 2BD9  21 51 00   
        CALL ELEMTOSET             ; 2BDC  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0003H                ; 2BDF  21 03 00   
        CALL ELEMTOSET             ; 2BE2  CD 91 05    ; RTL: ELEMTOSET
        CALL INSET                 ; 2BE5  CD 4F 13    ; RTL: INSET
        BIT 0,L                    ; 2BE8  CB 45      
        JP Z,L_2BFA                ; 2BEA  CA FA 2B   
        LD HL,0001H                ; 2BED  21 01 00   
        PUSH HL                    ; 2BF0  E5         
        LD HL,0018H                ; 2BF1  21 18 00   
        CALL GOTOXY                ; 2BF4  CD DB 1F    ; RTL: GOTOXY
        JP HALTPROGRAM             ; 2BF7  C3 D4 20    ; RTL: HALTPROGRAM
L_2BFA:
        LD HL,(210DH)              ; 2BFA  2A 0D 21   
        LD H,00H                   ; 2BFD  26 00      
        BIT 0,L                    ; 2BFF  CB 45      
        JP Z,L_2C74                ; 2C01  CA 74 2C   
        LD HL,0001H                ; 2C04  21 01 00   
        PUSH HL                    ; 2C07  E5         
        LD HL,0001H                ; 2C08  21 01 00   
        CALL GOTOXY                ; 2C0B  CD DB 1F    ; RTL: GOTOXY
L_2C0E:
        CALL 00A0H                 ; 2C0E  CD A0 00    ; extern
        BIT 0,L                    ; 2C11  CB 45      
        JP Z,L_2C0E                ; 2C13  CA 0E 2C   
        LD HL,00BAH                ; 2C16  21 BA 00   
        CALL PREPINPTEXT           ; 2C19  CD A9 14    ; RTL: PREPINPTEXT
        LD HL,210CH                ; 2C1C  21 0C 21   
        CALL READCHAR              ; 2C1F  CD 44 16    ; RTL: READCHAR
        CALL CHKIORES              ; 2C22  CD 1B 20    ; RTL: CHKIORES
        LD HL,(210CH)              ; 2C25  2A 0C 21   
        LD H,00H                   ; 2C28  26 00      
        PUSH HL                    ; 2C2A  E5         
        CALL EMPTYSET              ; 2C2B  CD 81 05    ; RTL: EMPTYSET
        LD HL,0078H                ; 2C2E  21 78 00   
        CALL ELEMTOSET             ; 2C31  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0058H                ; 2C34  21 58 00   
        CALL ELEMTOSET             ; 2C37  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0071H                ; 2C3A  21 71 00   
        CALL ELEMTOSET             ; 2C3D  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0051H                ; 2C40  21 51 00   
        CALL ELEMTOSET             ; 2C43  CD 91 05    ; RTL: ELEMTOSET
        LD HL,0003H                ; 2C46  21 03 00   
        CALL ELEMTOSET             ; 2C49  CD 91 05    ; RTL: ELEMTOSET
        CALL INSET                 ; 2C4C  CD 4F 13    ; RTL: INSET
        BIT 0,L                    ; 2C4F  CB 45      
        JP Z,L_2C61                ; 2C51  CA 61 2C   
        LD HL,0001H                ; 2C54  21 01 00   
        PUSH HL                    ; 2C57  E5         
        LD HL,0018H                ; 2C58  21 18 00   
        CALL GOTOXY                ; 2C5B  CD DB 1F    ; RTL: GOTOXY
        JP HALTPROGRAM             ; 2C5E  C3 D4 20    ; RTL: HALTPROGRAM
L_2C61:
        LD HL,0000H                ; 2C61  21 00 00   
        LD A,L                     ; 2C64  7D         
        LD (210DH),A               ; 2C65  32 0D 21   
        CALL PREPOUTPUT            ; 2C68  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,0020H                ; 2C6B  21 20 00   
        CALL WRITECHAR             ; 2C6E  CD 22 17    ; RTL: WRITECHAR
        CALL CHKIORES              ; 2C71  CD 1B 20    ; RTL: CHKIORES
L_2C74:
        RET                        ; 2C74  C9         

; --------------------------------------------------------------------------
; FUNCTION PROC_2C75
;   Pascal-Name: func_2
;   Ergebnis  : C247H (1 Byte)
; --------------------------------------------------------------------------
PROC_2C75:
        LD HL,0024H                ; 2C75  21 24 00   
        PUSH HL                    ; 2C78  E5         
        LD HL,0017H                ; 2C79  21 17 00   
        CALL GOTOXY                ; 2C7C  CD DB 1F    ; RTL: GOTOXY
        CALL LOWVIDEO              ; 2C7F  CD 6B 02    ; RTL: LOWVIDEO
        CALL PREPOUTPUT            ; 2C82  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 2C85  CD BA 17    ; RTL: WRITECSTRING
        LD A,(BC)                  ; 2C88  0A         
        LD B,H                     ; 2C89  44         
        LD H,C                     ; 2C8A  61         
        LD (HL),H                  ; 2C8B  74         
        LD H,C                     ; 2C8C  61         
        JR NZ,L_2CD2               ; 2C8D  20 43      
        LD L,B                     ; 2C8F  68         
        LD H,L                     ; 2C90  65         
        LD H,E                     ; 2C91  63         
        LD L,E                     ; 2C92  6B         
        CALL CHKIORES              ; 2C93  CD 1B 20    ; RTL: CHKIORES
        CALL NORMVIDEO             ; 2C96  CD 84 02    ; RTL: NORMVIDEO
        LD HL,(2108H)              ; 2C99  2A 08 21   
        PUSH HL                    ; 2C9C  E5         
        LD HL,0001H                ; 2C9D  21 01 00   
        POP DE                     ; 2CA0  D1         
        ADD HL,DE                  ; 2CA1  19         
        LD (2108H),HL              ; 2CA2  22 08 21   
        LD HL,0027H                ; 2CA5  21 27 00   
        PUSH HL                    ; 2CA8  E5         
        LD HL,0009H                ; 2CA9  21 09 00   
        CALL GOTOXY                ; 2CAC  CD DB 1F    ; RTL: GOTOXY
        LD HL,(2108H)              ; 2CAF  2A 08 21   
        CALL PREPOUTPUT            ; 2CB2  CD 9B 14    ; RTL: PREPOUTPUT
        PUSH HL                    ; 2CB5  E5         
        LD HL,0004H                ; 2CB6  21 04 00   
        CALL WRITEINT              ; 2CB9  CD 26 17    ; RTL: WRITEINT
        CALL CHKIORES              ; 2CBC  CD 1B 20    ; RTL: CHKIORES
        LD HL,0005H                ; 2CBF  21 05 00   
        PUSH HL                    ; 2CC2  E5         
        LD HL,0004H                ; 2CC3  21 04 00   
        CALL GOTOXY                ; 2CC6  CD DB 1F    ; RTL: GOTOXY
        LD HL,0000H                ; 2CC9  21 00 00   
        PUSH HL                    ; 2CCC  E5         
        LD HL,(C2B0H)              ; 2CCD  2A B0 C2    ; var_8
        POP DE                     ; 2CD0  D1         
        CALL FORTO                 ; 2CD1  CD 66 06    ; RTL: FORTO
L_2CD4:
        LD A,D                     ; 2CD4  7A         
        OR E                       ; 2CD5  B3         
        JP Z,L_2D9D                ; 2CD6  CA 9D 2D   
        PUSH DE                    ; 2CD9  D5         
        LD A,L                     ; 2CDA  7D         
        LD (C23EH),A               ; 2CDB  32 3E C2    ; var_28
        LD HL,0000H                ; 2CDE  21 00 00   
        LD A,L                     ; 2CE1  7D         
        LD (C2A3H),A               ; 2CE2  32 A3 C2    ; var_16
        LD HL,(C23EH)              ; 2CE5  2A 3E C2    ; var_28
        LD H,00H                   ; 2CE8  26 00      
        PUSH HL                    ; 2CEA  E5         
        LD HL,0200H                ; 2CEB  21 00 02   
        POP DE                     ; 2CEE  D1         
        CALL MULTINT               ; 2CEF  CD F5 06    ; RTL: MULTINT
        LD (C23BH),HL              ; 2CF2  22 3B C2    ; var_30
        LD HL,(C23BH)              ; 2CF5  2A 3B C2    ; var_30
        PUSH HL                    ; 2CF8  E5         
        LD HL,(C23BH)              ; 2CF9  2A 3B C2    ; var_30
        PUSH HL                    ; 2CFC  E5         
        LD HL,0200H                ; 2CFD  21 00 02   
        POP DE                     ; 2D00  D1         
        ADD HL,DE                  ; 2D01  19         
        PUSH HL                    ; 2D02  E5         
        LD HL,0001H                ; 2D03  21 01 00   
        POP DE                     ; 2D06  D1         
        EX DE,HL                   ; 2D07  EB         
        OR A                       ; 2D08  B7         
        SBC HL,DE                  ; 2D09  ED 52      
        POP DE                     ; 2D0B  D1         
        CALL FORTO                 ; 2D0C  CD 66 06    ; RTL: FORTO
L_2D0F:
        LD A,D                     ; 2D0F  7A         
        OR E                       ; 2D10  B3         
        JP Z,L_2D53                ; 2D11  CA 53 2D   
        PUSH DE                    ; 2D14  D5         
        LD (C2AEH),HL              ; 2D15  22 AE C2    ; var_9
        LD HL,(C2AEH)              ; 2D18  2A AE C2    ; var_9
        LD A,(C2A6H)               ; 2D1B  3A A6 C2    ; var_14
        LD C,A                     ; 2D1E  4F         
        LD B,H                     ; 2D1F  44         
        OUT (C),L                  ; 2D20  ED 69      
        LD B,7FH                   ; 2D22  06 7F      
        DEC C                      ; 2D24  0D         
        XOR A                      ; 2D25  AF         
        LD E,A                     ; 2D26  5F         
L_2D27:
        IN A,(C)                   ; 2D27  ED 78      
        LD H,A                     ; 2D29  67         
        CPL                        ; 2D2A  2F         
        OUT (C),A                  ; 2D2B  ED 79      
        IN D,(C)                   ; 2D2D  ED 50      
        XOR D                      ; 2D2F  AA         
        OR E                       ; 2D30  B3         
        LD E,A                     ; 2D31  5F         
        OUT (C),H                  ; 2D32  ED 61      
        DJNZ L_2D27                ; 2D34  10 F1      
        IN A,(C)                   ; 2D36  ED 78      
        LD H,A                     ; 2D38  67         
        CPL                        ; 2D39  2F         
        OUT (C),A                  ; 2D3A  ED 79      
        IN D,(C)                   ; 2D3C  ED 50      
        XOR D                      ; 2D3E  AA         
        OR E                       ; 2D3F  B3         
        LD E,A                     ; 2D40  5F         
        OUT (C),H                  ; 2D41  ED 61      
        LD A,(C2A3H)               ; 2D43  3A A3 C2    ; var_16
        OR E                       ; 2D46  B3         
        LD (C2A3H),A               ; 2D47  32 A3 C2    ; var_16
        LD HL,(C2AEH)              ; 2D4A  2A AE C2    ; var_9
        INC HL                     ; 2D4D  23         
        POP DE                     ; 2D4E  D1         
        DEC DE                     ; 2D4F  1B         
        JP L_2D0F                  ; 2D50  C3 0F 2D   
L_2D53:
        LD HL,C2B2H                ; 2D53  21 B2 C2    ; var_7
        PUSH HL                    ; 2D56  E5         
        LD HL,(C23EH)              ; 2D57  2A 3E C2    ; var_28
        LD H,00H                   ; 2D5A  26 00      
        POP DE                     ; 2D5C  D1         
        ADD HL,DE                  ; 2D5D  19         
        PUSH HL                    ; 2D5E  E5         
        LD HL,(C2A3H)              ; 2D5F  2A A3 C2    ; var_16
        LD H,00H                   ; 2D62  26 00      
        EX DE,HL                   ; 2D64  EB         
        POP HL                     ; 2D65  E1         
        LD (HL),E                  ; 2D66  73         
        LD HL,(C2A5H)              ; 2D67  2A A5 C2    ; var_15
        LD H,00H                   ; 2D6A  26 00      
        PUSH HL                    ; 2D6C  E5         
        LD HL,(C2A3H)              ; 2D6D  2A A3 C2    ; var_16
        LD H,00H                   ; 2D70  26 00      
        POP DE                     ; 2D72  D1         
        LD A,H                     ; 2D73  7C         
        OR D                       ; 2D74  B2         
        LD H,A                     ; 2D75  67         
        LD A,L                     ; 2D76  7D         
        OR E                       ; 2D77  B3         
        LD L,A                     ; 2D78  6F         
        LD A,L                     ; 2D79  7D         
        LD (C2A5H),A               ; 2D7A  32 A5 C2    ; var_15
        CALL PROC_2B89             ; 2D7D  CD 89 2B   
        CALL PROC_2BBE             ; 2D80  CD BE 2B   
        LD HL,(C23EH)              ; 2D83  2A 3E C2    ; var_28
        LD H,00H                   ; 2D86  26 00      
        PUSH HL                    ; 2D88  E5         
        LD HL,(C2A3H)              ; 2D89  2A A3 C2    ; var_16
        LD H,00H                   ; 2D8C  26 00      
        PUSH HL                    ; 2D8E  E5         
        CALL PROC_2358             ; 2D8F  CD 58 23   
        LD HL,(C23EH)              ; 2D92  2A 3E C2    ; var_28
        LD H,00H                   ; 2D95  26 00      
        INC HL                     ; 2D97  23         
        POP DE                     ; 2D98  D1         
        DEC DE                     ; 2D99  1B         
        JP L_2CD4                  ; 2D9A  C3 D4 2C   
L_2D9D:
        LD HL,00FFH                ; 2D9D  21 FF 00   
        LD A,L                     ; 2DA0  7D         
        LD (C2A2H),A               ; 2DA1  32 A2 C2    ; var_17
        LD HL,0000H                ; 2DA4  21 00 00   
        PUSH HL                    ; 2DA7  E5         
        LD HL,(C2B0H)              ; 2DA8  2A B0 C2    ; var_8
        POP DE                     ; 2DAB  D1         
        CALL FORTO                 ; 2DAC  CD 66 06    ; RTL: FORTO
L_2DAF:
        LD A,D                     ; 2DAF  7A         
        OR E                       ; 2DB0  B3         
        JP Z,L_2DE3                ; 2DB1  CA E3 2D   
        PUSH DE                    ; 2DB4  D5         
        LD A,L                     ; 2DB5  7D         
        LD (C23DH),A               ; 2DB6  32 3D C2    ; var_29
        LD HL,(C2A2H)              ; 2DB9  2A A2 C2    ; var_17
        LD H,00H                   ; 2DBC  26 00      
        PUSH HL                    ; 2DBE  E5         
        LD HL,C2B2H                ; 2DBF  21 B2 C2    ; var_7
        PUSH HL                    ; 2DC2  E5         
        LD HL,(C23DH)              ; 2DC3  2A 3D C2    ; var_29
        LD H,00H                   ; 2DC6  26 00      
        POP DE                     ; 2DC8  D1         
        ADD HL,DE                  ; 2DC9  19         
        LD L,(HL)                  ; 2DCA  6E         
        LD H,00H                   ; 2DCB  26 00      
        POP DE                     ; 2DCD  D1         
        LD A,H                     ; 2DCE  7C         
        AND D                      ; 2DCF  A2         
        LD H,A                     ; 2DD0  67         
        LD A,L                     ; 2DD1  7D         
        AND E                      ; 2DD2  A3         
        LD L,A                     ; 2DD3  6F         
        LD A,L                     ; 2DD4  7D         
        LD (C2A2H),A               ; 2DD5  32 A2 C2    ; var_17
        LD HL,(C23DH)              ; 2DD8  2A 3D C2    ; var_29
        LD H,00H                   ; 2DDB  26 00      
        INC HL                     ; 2DDD  23         
        POP DE                     ; 2DDE  D1         
        DEC DE                     ; 2DDF  1B         
        JP L_2DAF                  ; 2DE0  C3 AF 2D   
L_2DE3:
        LD HL,(C2A2H)              ; 2DE3  2A A2 C2    ; var_17
        LD H,00H                   ; 2DE6  26 00      
        PUSH HL                    ; 2DE8  E5         
        LD HL,000FH                ; 2DE9  21 0F 00   
        POP DE                     ; 2DEC  D1         
        LD A,H                     ; 2DED  7C         
        AND D                      ; 2DEE  A2         
        LD H,A                     ; 2DEF  67         
        LD A,L                     ; 2DF0  7D         
        AND E                      ; 2DF1  A3         
        LD L,A                     ; 2DF2  6F         
        PUSH HL                    ; 2DF3  E5         
        LD HL,0000H                ; 2DF4  21 00 00   
        POP DE                     ; 2DF7  D1         
        CALL NEINT                 ; 2DF8  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 2DFB  CB 45      
        JP Z,L_2E11                ; 2DFD  CA 11 2E   
        LD HL,(C2AAH)              ; 2E00  2A AA C2    ; var_11
        PUSH HL                    ; 2E03  E5         
        LD HL,0002H                ; 2E04  21 02 00   
        POP DE                     ; 2E07  D1         
        LD A,H                     ; 2E08  7C         
        OR D                       ; 2E09  B2         
        LD H,A                     ; 2E0A  67         
        LD A,L                     ; 2E0B  7D         
        OR E                       ; 2E0C  B3         
        LD L,A                     ; 2E0D  6F         
        LD (C2AAH),HL              ; 2E0E  22 AA C2    ; var_11
L_2E11:
        LD HL,(C2A2H)              ; 2E11  2A A2 C2    ; var_17
        LD H,00H                   ; 2E14  26 00      
        PUSH HL                    ; 2E16  E5         
        LD HL,00F0H                ; 2E17  21 F0 00   
        POP DE                     ; 2E1A  D1         
        LD A,H                     ; 2E1B  7C         
        AND D                      ; 2E1C  A2         
        LD H,A                     ; 2E1D  67         
        LD A,L                     ; 2E1E  7D         
        AND E                      ; 2E1F  A3         
        LD L,A                     ; 2E20  6F         
        PUSH HL                    ; 2E21  E5         
        LD HL,0000H                ; 2E22  21 00 00   
        POP DE                     ; 2E25  D1         
        CALL NEINT                 ; 2E26  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 2E29  CB 45      
        JP Z,L_2E3F                ; 2E2B  CA 3F 2E   
        LD HL,(C2AAH)              ; 2E2E  2A AA C2    ; var_11
        PUSH HL                    ; 2E31  E5         
        LD HL,0004H                ; 2E32  21 04 00   
        POP DE                     ; 2E35  D1         
        LD A,H                     ; 2E36  7C         
        OR D                       ; 2E37  B2         
        LD H,A                     ; 2E38  67         
        LD A,L                     ; 2E39  7D         
        OR E                       ; 2E3A  B3         
        LD L,A                     ; 2E3B  6F         
        LD (C2AAH),HL              ; 2E3C  22 AA C2    ; var_11
L_2E3F:
        LD HL,0008H                ; 2E3F  21 08 00   
        PUSH HL                    ; 2E42  E5         
        LD HL,(C2AAH)              ; 2E43  2A AA C2    ; var_11
        PUSH HL                    ; 2E46  E5         
        CALL PROC_2358             ; 2E47  CD 58 23   
        LD HL,(C2A5H)              ; 2E4A  2A A5 C2    ; var_15
        LD H,00H                   ; 2E4D  26 00      
        LD A,L                     ; 2E4F  7D         
        LD (C247H),A               ; 2E50  32 47 C2    ; par_8
        LD HL,(C2A5H)              ; 2E53  2A A5 C2    ; var_15
        LD H,00H                   ; 2E56  26 00      
        PUSH HL                    ; 2E58  E5         
        LD HL,0000H                ; 2E59  21 00 00   
        POP DE                     ; 2E5C  D1         
        CALL NEINT                 ; 2E5D  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 2E60  CB 45      
        JP Z,L_2E71                ; 2E62  CA 71 2E   
        LD HL,(2104H)              ; 2E65  2A 04 21   
        PUSH HL                    ; 2E68  E5         
        LD HL,0001H                ; 2E69  21 01 00   
        POP DE                     ; 2E6C  D1         
        ADD HL,DE                  ; 2E6D  19         
        LD (2104H),HL              ; 2E6E  22 04 21   
L_2E71:
        LD HL,0027H                ; 2E71  21 27 00   
        PUSH HL                    ; 2E74  E5         
        LD HL,000BH                ; 2E75  21 0B 00   
        CALL GOTOXY                ; 2E78  CD DB 1F    ; RTL: GOTOXY
        LD HL,(2104H)              ; 2E7B  2A 04 21   
        CALL PREPOUTPUT            ; 2E7E  CD 9B 14    ; RTL: PREPOUTPUT
        PUSH HL                    ; 2E81  E5         
        LD HL,0004H                ; 2E82  21 04 00   
        CALL WRITEINT              ; 2E85  CD 26 17    ; RTL: WRITEINT
        CALL CHKIORES              ; 2E88  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C247H)              ; 2E8B  2A 47 C2    ; par_8
        LD H,00H                   ; 2E8E  26 00      
        RET                        ; 2E90  C9         

; --------------------------------------------------------------------------
; PROCEDURE PROC_2E91
;   Pascal-Name: proc_8
; --------------------------------------------------------------------------
PROC_2E91:
        LD HL,(210AH)              ; 2E91  2A 0A 21   
        PUSH HL                    ; 2E94  E5         
        LD HL,0001H                ; 2E95  21 01 00   
        POP DE                     ; 2E98  D1         
        ADD HL,DE                  ; 2E99  19         
        LD (210AH),HL              ; 2E9A  22 0A 21   
        LD HL,0027H                ; 2E9D  21 27 00   
        PUSH HL                    ; 2EA0  E5         
        LD HL,000EH                ; 2EA1  21 0E 00   
        CALL GOTOXY                ; 2EA4  CD DB 1F    ; RTL: GOTOXY
        LD HL,(210AH)              ; 2EA7  2A 0A 21   
        CALL PREPOUTPUT            ; 2EAA  CD 9B 14    ; RTL: PREPOUTPUT
        PUSH HL                    ; 2EAD  E5         
        LD HL,0004H                ; 2EAE  21 04 00   
        CALL WRITEINT              ; 2EB1  CD 26 17    ; RTL: WRITEINT
        CALL CHKIORES              ; 2EB4  CD 1B 20    ; RTL: CHKIORES
        LD HL,0000H                ; 2EB7  21 00 00   
        LD A,L                     ; 2EBA  7D         
        LD (C2A1H),A               ; 2EBB  32 A1 C2    ; var_18
        LD HL,0000H                ; 2EBE  21 00 00   
        LD (C2A8H),HL              ; 2EC1  22 A8 C2    ; var_12
        LD HL,0000H                ; 2EC4  21 00 00   
        LD (C2AAH),HL              ; 2EC7  22 AA C2    ; var_11
        LD HL,0000H                ; 2ECA  21 00 00   
        PUSH HL                    ; 2ECD  E5         
        LD HL,007FH                ; 2ECE  21 7F 00   
        POP DE                     ; 2ED1  D1         
        CALL FORTO                 ; 2ED2  CD 66 06    ; RTL: FORTO
L_2ED5:
        LD A,D                     ; 2ED5  7A         
        OR E                       ; 2ED6  B3         
        JP Z,L_2F13                ; 2ED7  CA 13 2F   
        PUSH DE                    ; 2EDA  D5         
        LD A,L                     ; 2EDB  7D         
        LD (C232H),A               ; 2EDC  32 32 C2    ; var_31
        LD HL,C4BAH                ; 2EDF  21 BA C4    ; var_2
        PUSH HL                    ; 2EE2  E5         
        LD HL,(C232H)              ; 2EE3  2A 32 C2    ; var_31
        LD H,00H                   ; 2EE6  26 00      
        POP DE                     ; 2EE8  D1         
        ADD HL,DE                  ; 2EE9  19         
        PUSH HL                    ; 2EEA  E5         
        LD HL,0080H                ; 2EEB  21 80 00   
        CALL RANDINT               ; 2EEE  CD 3B 07    ; RTL: RANDINT
        EX DE,HL                   ; 2EF1  EB         
        POP HL                     ; 2EF2  E1         
        LD (HL),E                  ; 2EF3  73         
        LD HL,C3BAH                ; 2EF4  21 BA C3    ; var_4
        PUSH HL                    ; 2EF7  E5         
        LD HL,(C232H)              ; 2EF8  2A 32 C2    ; var_31
        LD H,00H                   ; 2EFB  26 00      
        POP DE                     ; 2EFD  D1         
        ADD HL,DE                  ; 2EFE  19         
        PUSH HL                    ; 2EFF  E5         
        LD HL,(C232H)              ; 2F00  2A 32 C2    ; var_31
        LD H,00H                   ; 2F03  26 00      
        EX DE,HL                   ; 2F05  EB         
        POP HL                     ; 2F06  E1         
        LD (HL),E                  ; 2F07  73         
        LD HL,(C232H)              ; 2F08  2A 32 C2    ; var_31
        LD H,00H                   ; 2F0B  26 00      
        INC HL                     ; 2F0D  23         
        POP DE                     ; 2F0E  D1         
        DEC DE                     ; 2F0F  1B         
        JP L_2ED5                  ; 2F10  C3 D5 2E   
L_2F13:
        LD HL,0000H                ; 2F13  21 00 00   
        LD (C2AEH),HL              ; 2F16  22 AE C2    ; var_9
        LD HL,C33AH                ; 2F19  21 3A C3    ; var_5
        PUSH HL                    ; 2F1C  E5         
        CALL PROC_2126             ; 2F1D  CD 26 21   
        LD HL,C3BAH                ; 2F20  21 BA C3    ; var_4
        PUSH HL                    ; 2F23  E5         
        CALL PROC_223F             ; 2F24  CD 3F 22   
        LD HL,C43AH                ; 2F27  21 3A C4    ; var_3
        PUSH HL                    ; 2F2A  E5         
        CALL PROC_2126             ; 2F2B  CD 26 21   
        LD HL,0001H                ; 2F2E  21 01 00   
        LD A,L                     ; 2F31  7D         
        LD (C22FH),A               ; 2F32  32 2F C2    ; var_34
        LD HL,C43AH                ; 2F35  21 3A C4    ; var_3
        PUSH HL                    ; 2F38  E5         
        LD HL,0000H                ; 2F39  21 00 00   
        POP DE                     ; 2F3C  D1         
        ADD HL,DE                  ; 2F3D  19         
        LD L,(HL)                  ; 2F3E  6E         
        LD H,00H                   ; 2F3F  26 00      
        PUSH HL                    ; 2F41  E5         
        LD HL,0001H                ; 2F42  21 01 00   
        POP DE                     ; 2F45  D1         
        ADD HL,DE                  ; 2F46  19         
        LD A,L                     ; 2F47  7D         
        LD (C230H),A               ; 2F48  32 30 C2    ; var_33
        LD HL,0001H                ; 2F4B  21 01 00   
        PUSH HL                    ; 2F4E  E5         
        LD HL,007FH                ; 2F4F  21 7F 00   
        POP DE                     ; 2F52  D1         
        CALL FORTO                 ; 2F53  CD 66 06    ; RTL: FORTO
L_2F56:
        LD A,D                     ; 2F56  7A         
        OR E                       ; 2F57  B3         
        JP Z,L_2FCF                ; 2F58  CA CF 2F   
        PUSH DE                    ; 2F5B  D5         
        LD A,L                     ; 2F5C  7D         
        LD (C232H),A               ; 2F5D  32 32 C2    ; var_31
        LD HL,C43AH                ; 2F60  21 3A C4    ; var_3
        PUSH HL                    ; 2F63  E5         
        LD HL,(C232H)              ; 2F64  2A 32 C2    ; var_31
        LD H,00H                   ; 2F67  26 00      
        POP DE                     ; 2F69  D1         
        ADD HL,DE                  ; 2F6A  19         
        LD L,(HL)                  ; 2F6B  6E         
        LD H,00H                   ; 2F6C  26 00      
        LD A,L                     ; 2F6E  7D         
        LD (C231H),A               ; 2F6F  32 31 C2    ; var_32
        LD HL,(C231H)              ; 2F72  2A 31 C2    ; var_32
        LD H,00H                   ; 2F75  26 00      
        PUSH HL                    ; 2F77  E5         
        LD HL,(C230H)              ; 2F78  2A 30 C2    ; var_33
        LD H,00H                   ; 2F7B  26 00      
        POP DE                     ; 2F7D  D1         
        CALL EQINT                 ; 2F7E  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 2F81  CB 45      
        JP Z,L_2F98                ; 2F83  CA 98 2F   
        LD HL,(C22FH)              ; 2F86  2A 2F C2    ; var_34
        LD H,00H                   ; 2F89  26 00      
        PUSH HL                    ; 2F8B  E5         
        LD HL,0001H                ; 2F8C  21 01 00   
        POP DE                     ; 2F8F  D1         
        ADD HL,DE                  ; 2F90  19         
        LD A,L                     ; 2F91  7D         
        LD (C22FH),A               ; 2F92  32 2F C2    ; var_34
        JP L_2FB5                  ; 2F95  C3 B5 2F   
L_2F98:
        LD HL,(C2A1H)              ; 2F98  2A A1 C2    ; var_18
        LD H,00H                   ; 2F9B  26 00      
        PUSH HL                    ; 2F9D  E5         
        LD HL,(C22FH)              ; 2F9E  2A 2F C2    ; var_34
        LD H,00H                   ; 2FA1  26 00      
        POP DE                     ; 2FA3  D1         
        LD A,H                     ; 2FA4  7C         
        OR D                       ; 2FA5  B2         
        LD H,A                     ; 2FA6  67         
        LD A,L                     ; 2FA7  7D         
        OR E                       ; 2FA8  B3         
        LD L,A                     ; 2FA9  6F         
        LD A,L                     ; 2FAA  7D         
        LD (C2A1H),A               ; 2FAB  32 A1 C2    ; var_18
        LD HL,0001H                ; 2FAE  21 01 00   
        LD A,L                     ; 2FB1  7D         
        LD (C22FH),A               ; 2FB2  32 2F C2    ; var_34
L_2FB5:
        LD HL,(C231H)              ; 2FB5  2A 31 C2    ; var_32
        LD H,00H                   ; 2FB8  26 00      
        PUSH HL                    ; 2FBA  E5         
        LD HL,0001H                ; 2FBB  21 01 00   
        POP DE                     ; 2FBE  D1         
        ADD HL,DE                  ; 2FBF  19         
        LD A,L                     ; 2FC0  7D         
        LD (C230H),A               ; 2FC1  32 30 C2    ; var_33
        LD HL,(C232H)              ; 2FC4  2A 32 C2    ; var_31
        LD H,00H                   ; 2FC7  26 00      
        INC HL                     ; 2FC9  23         
        POP DE                     ; 2FCA  D1         
        DEC DE                     ; 2FCB  1B         
        JP L_2F56                  ; 2FCC  C3 56 2F   
L_2FCF:
        LD HL,(C22FH)              ; 2FCF  2A 2F C2    ; var_34
        LD H,00H                   ; 2FD2  26 00      
        PUSH HL                    ; 2FD4  E5         
        LD HL,007FH                ; 2FD5  21 7F 00   
        POP DE                     ; 2FD8  D1         
        LD A,H                     ; 2FD9  7C         
        AND D                      ; 2FDA  A2         
        LD H,A                     ; 2FDB  67         
        LD A,L                     ; 2FDC  7D         
        AND E                      ; 2FDD  A3         
        LD L,A                     ; 2FDE  6F         
        LD A,L                     ; 2FDF  7D         
        LD (C22FH),A               ; 2FE0  32 2F C2    ; var_34
        LD HL,(C2A1H)              ; 2FE3  2A A1 C2    ; var_18
        LD H,00H                   ; 2FE6  26 00      
        PUSH HL                    ; 2FE8  E5         
        LD HL,(C22FH)              ; 2FE9  2A 2F C2    ; var_34
        LD H,00H                   ; 2FEC  26 00      
        POP DE                     ; 2FEE  D1         
        LD A,H                     ; 2FEF  7C         
        OR D                       ; 2FF0  B2         
        LD H,A                     ; 2FF1  67         
        LD A,L                     ; 2FF2  7D         
        OR E                       ; 2FF3  B3         
        LD L,A                     ; 2FF4  6F         
        LD A,L                     ; 2FF5  7D         
        LD (C2A1H),A               ; 2FF6  32 A1 C2    ; var_18
        LD HL,(C2A1H)              ; 2FF9  2A A1 C2    ; var_18
        LD H,00H                   ; 2FFC  26 00      
        LD A,L                     ; 2FFE  7D         
        LD (C2A5H),A               ; 2FFF  32 A5 C2    ; var_15
        LD HL,C33AH                ; 3002  21 3A C3    ; var_5
        PUSH HL                    ; 3005  E5         
        CALL PROC_223F             ; 3006  CD 3F 22   
        CALL PROC_2B89             ; 3009  CD 89 2B   
        LD HL,0013H                ; 300C  21 13 00   
        PUSH HL                    ; 300F  E5         
        LD HL,0012H                ; 3010  21 12 00   
        CALL GOTOXY                ; 3013  CD DB 1F    ; RTL: GOTOXY
        LD HL,0001H                ; 3016  21 01 00   
        LD (C22DH),HL              ; 3019  22 2D C2    ; var_35
        LD HL,0000H                ; 301C  21 00 00   
        PUSH HL                    ; 301F  E5         
        LD HL,0006H                ; 3020  21 06 00   
        POP DE                     ; 3023  D1         
        CALL FORTO                 ; 3024  CD 66 06    ; RTL: FORTO
L_3027:
        LD A,D                     ; 3027  7A         
        OR E                       ; 3028  B3         
        JP Z,L_3089                ; 3029  CA 89 30   
        PUSH DE                    ; 302C  D5         
        LD A,L                     ; 302D  7D         
        LD (C232H),A               ; 302E  32 32 C2    ; var_31
        LD HL,(C2A1H)              ; 3031  2A A1 C2    ; var_18
        LD H,00H                   ; 3034  26 00      
        PUSH HL                    ; 3036  E5         
        LD HL,(C22DH)              ; 3037  2A 2D C2    ; var_35
        POP DE                     ; 303A  D1         
L_303B:
        LD A,H                     ; 303B  7C         
        AND D                      ; 303C  A2         
        LD H,A                     ; 303D  67         
        LD A,L                     ; 303E  7D         
        AND E                      ; 303F  A3         
        LD L,A                     ; 3040  6F         
        PUSH HL                    ; 3041  E5         
        LD HL,0000H                ; 3042  21 00 00   
        POP DE                     ; 3045  D1         
        CALL NEINT                 ; 3046  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 3049  CB 45      
        JP Z,L_3063                ; 304B  CA 63 30   
        LD HL,(C232H)              ; 304E  2A 32 C2    ; var_31
        LD H,00H                   ; 3051  26 00      
        CALL PREPOUTPUT            ; 3053  CD 9B 14    ; RTL: PREPOUTPUT
        PUSH HL                    ; 3056  E5         
        LD HL,0003H                ; 3057  21 03 00   
        CALL WRITEINT              ; 305A  CD 26 17    ; RTL: WRITEINT
        CALL CHKIORES              ; 305D  CD 1B 20    ; RTL: CHKIORES
        JP L_3070                  ; 3060  C3 70 30   
L_3063:
        CALL PREPOUTPUT            ; 3063  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 3066  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 3069  03         
        JR NZ,L_308C               ; 306A  20 20      
        JR NZ,L_303B               ; 306C  20 CD      
        DEC DE                     ; 306E  1B         
        JR NZ,L_3092               ; 306F  20 21      
        LD (BC),A                  ; 3071  02         
        NOP                        ; 3072  00         
        PUSH HL                    ; 3073  E5         
        LD HL,(C22DH)              ; 3074  2A 2D C2    ; var_35
        POP DE                     ; 3077  D1         
        CALL MULTINT               ; 3078  CD F5 06    ; RTL: MULTINT
        LD (C22DH),HL              ; 307B  22 2D C2    ; var_35
        LD HL,(C232H)              ; 307E  2A 32 C2    ; var_31
        LD H,00H                   ; 3081  26 00      
        INC HL                     ; 3083  23         
        POP DE                     ; 3084  D1         
        DEC DE                     ; 3085  1B         
        JP L_3027                  ; 3086  C3 27 30   
L_3089:
        LD HL,0000H                ; 3089  21 00 00   
L_308C:
        LD (C22BH),HL              ; 308C  22 2B C2    ; var_36
        LD HL,0001H                ; 308F  21 01 00   
L_3092:
        LD (C22DH),HL              ; 3092  22 2D C2    ; var_35
L_3095:
        LD HL,(C22BH)              ; 3095  2A 2B C2    ; var_36
        PUSH HL                    ; 3098  E5         
        LD HL,(C2ACH)              ; 3099  2A AC C2    ; var_10
        POP DE                     ; 309C  D1         
        CALL LEINT                 ; 309D  CD B8 06    ; RTL: LEINT
        BIT 0,L                    ; 30A0  CB 45      
        JP Z,L_31B2                ; 30A2  CA B2 31   
        LD HL,(C22BH)              ; 30A5  2A 2B C2    ; var_36
        LD (C2AEH),HL              ; 30A8  22 AE C2    ; var_9
        LD HL,C2BAH                ; 30AB  21 BA C2    ; var_6
        PUSH HL                    ; 30AE  E5         
        CALL PROC_2126             ; 30AF  CD 26 21   
        LD HL,C3BAH                ; 30B2  21 BA C3    ; var_4
        PUSH HL                    ; 30B5  E5         
        CALL PROC_223F             ; 30B6  CD 3F 22   
        LD HL,C43AH                ; 30B9  21 3A C4    ; var_3
        PUSH HL                    ; 30BC  E5         
        CALL PROC_2126             ; 30BD  CD 26 21   
L_30C0:
        LD HL,(C22DH)              ; 30C0  2A 2D C2    ; var_35
        PUSH HL                    ; 30C3  E5         
        LD HL,(C2ACH)              ; 30C4  2A AC C2    ; var_10
        POP DE                     ; 30C7  D1         
        CALL LEINT                 ; 30C8  CD B8 06    ; RTL: LEINT
        BIT 0,L                    ; 30CB  CB 45      
        JP Z,L_316D                ; 30CD  CA 6D 31   
        LD HL,(C22DH)              ; 30D0  2A 2D C2    ; var_35
        LD (C2AEH),HL              ; 30D3  22 AE C2    ; var_9
        LD HL,C33AH                ; 30D6  21 3A C3    ; var_5
        PUSH HL                    ; 30D9  E5         
        CALL PROC_2126             ; 30DA  CD 26 21   
        LD HL,C4BAH                ; 30DD  21 BA C4    ; var_2
        PUSH HL                    ; 30E0  E5         
        CALL PROC_223F             ; 30E1  CD 3F 22   
        LD HL,(C22BH)              ; 30E4  2A 2B C2    ; var_36
        LD (C2AEH),HL              ; 30E7  22 AE C2    ; var_9
        LD HL,C53AH                ; 30EA  21 3A C5    ; var_1
        PUSH HL                    ; 30ED  E5         
        CALL PROC_2126             ; 30EE  CD 26 21   
        LD HL,C3BAH                ; 30F1  21 BA C3    ; var_4
        PUSH HL                    ; 30F4  E5         
        CALL PROC_223F             ; 30F5  CD 3F 22   
        LD HL,(C22DH)              ; 30F8  2A 2D C2    ; var_35
        LD (C2AEH),HL              ; 30FB  22 AE C2    ; var_9
        LD HL,C33AH                ; 30FE  21 3A C3    ; var_5
        PUSH HL                    ; 3101  E5         
        CALL PROC_223F             ; 3102  CD 3F 22   
        LD HL,0000H                ; 3105  21 00 00   
        PUSH HL                    ; 3108  E5         
        LD HL,007FH                ; 3109  21 7F 00   
        POP DE                     ; 310C  D1         
        CALL FORTO                 ; 310D  CD 66 06    ; RTL: FORTO
L_3110:
        LD A,D                     ; 3110  7A         
        OR E                       ; 3111  B3         
        JP Z,L_315C                ; 3112  CA 5C 31   
        PUSH DE                    ; 3115  D5         
        LD A,L                     ; 3116  7D         
        LD (C232H),A               ; 3117  32 32 C2    ; var_31
        LD HL,C43AH                ; 311A  21 3A C4    ; var_3
        PUSH HL                    ; 311D  E5         
        LD HL,(C232H)              ; 311E  2A 32 C2    ; var_31
        LD H,00H                   ; 3121  26 00      
        POP DE                     ; 3123  D1         
        ADD HL,DE                  ; 3124  19         
        LD L,(HL)                  ; 3125  6E         
        LD H,00H                   ; 3126  26 00      
        PUSH HL                    ; 3128  E5         
        LD HL,C53AH                ; 3129  21 3A C5    ; var_1
        PUSH HL                    ; 312C  E5         
        LD HL,(C232H)              ; 312D  2A 32 C2    ; var_31
        LD H,00H                   ; 3130  26 00      
        POP DE                     ; 3132  D1         
        ADD HL,DE                  ; 3133  19         
        LD L,(HL)                  ; 3134  6E         
        LD H,00H                   ; 3135  26 00      
        POP DE                     ; 3137  D1         
        CALL NEINT                 ; 3138  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 313B  CB 45      
        JP Z,L_3151                ; 313D  CA 51 31   
        LD HL,(C2A8H)              ; 3140  2A A8 C2    ; var_12
        PUSH HL                    ; 3143  E5         
        LD HL,(C22DH)              ; 3144  2A 2D C2    ; var_35
        POP DE                     ; 3147  D1         
        LD A,H                     ; 3148  7C         
        OR D                       ; 3149  B2         
        LD H,A                     ; 314A  67         
        LD A,L                     ; 314B  7D         
        OR E                       ; 314C  B3         
        LD L,A                     ; 314D  6F         
        LD (C2A8H),HL              ; 314E  22 A8 C2    ; var_12
L_3151:
        LD HL,(C232H)              ; 3151  2A 32 C2    ; var_31
        LD H,00H                   ; 3154  26 00      
        INC HL                     ; 3156  23         
        POP DE                     ; 3157  D1         
        DEC DE                     ; 3158  1B         
        JP L_3110                  ; 3159  C3 10 31   
L_315C:
        LD HL,0002H                ; 315C  21 02 00   
        PUSH HL                    ; 315F  E5         
        LD HL,(C22DH)              ; 3160  2A 2D C2    ; var_35
        POP DE                     ; 3163  D1         
        CALL MULTINT               ; 3164  CD F5 06    ; RTL: MULTINT
        LD (C22DH),HL              ; 3167  22 2D C2    ; var_35
        JP L_30C0                  ; 316A  C3 C0 30   
L_316D:
        LD HL,(C22BH)              ; 316D  2A 2B C2    ; var_36
        LD (C2AEH),HL              ; 3170  22 AE C2    ; var_9
        LD HL,C2BAH                ; 3173  21 BA C2    ; var_6
        PUSH HL                    ; 3176  E5         
        CALL PROC_223F             ; 3177  CD 3F 22   
        LD HL,(C22BH)              ; 317A  2A 2B C2    ; var_36
        PUSH HL                    ; 317D  E5         
        LD HL,0000H                ; 317E  21 00 00   
        POP DE                     ; 3181  D1         
        CALL EQINT                 ; 3182  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 3185  CB 45      
        JP Z,L_3193                ; 3187  CA 93 31   
        LD HL,0001H                ; 318A  21 01 00   
        LD (C22BH),HL              ; 318D  22 2B C2    ; var_36
        JP L_31A1                  ; 3190  C3 A1 31   
L_3193:
        LD HL,0002H                ; 3193  21 02 00   
        PUSH HL                    ; 3196  E5         
        LD HL,(C22BH)              ; 3197  2A 2B C2    ; var_36
        POP DE                     ; 319A  D1         
        CALL MULTINT               ; 319B  CD F5 06    ; RTL: MULTINT
        LD (C22BH),HL              ; 319E  22 2B C2    ; var_36
L_31A1:
        LD HL,0002H                ; 31A1  21 02 00   
        PUSH HL                    ; 31A4  E5         
        LD HL,(C22BH)              ; 31A5  2A 2B C2    ; var_36
        POP DE                     ; 31A8  D1         
        CALL MULTINT               ; 31A9  CD F5 06    ; RTL: MULTINT
        LD (C22DH),HL              ; 31AC  22 2D C2    ; var_35
        JP L_3095                  ; 31AF  C3 95 30   
L_31B2:
        LD HL,(C2A8H)              ; 31B2  2A A8 C2    ; var_12
        PUSH HL                    ; 31B5  E5         
        LD HL,0000H                ; 31B6  21 00 00   
        POP DE                     ; 31B9  D1         
        CALL NEINT                 ; 31BA  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 31BD  CB 45      
        JP Z,L_31C9                ; 31BF  CA C9 31   
        LD HL,00FFH                ; 31C2  21 FF 00   
        LD A,L                     ; 31C5  7D         
        LD (C2A5H),A               ; 31C6  32 A5 C2    ; var_15
L_31C9:
        CALL PROC_2B89             ; 31C9  CD 89 2B   
        LD HL,0028H                ; 31CC  21 28 00   
        PUSH HL                    ; 31CF  E5         
        LD HL,0012H                ; 31D0  21 12 00   
        CALL GOTOXY                ; 31D3  CD DB 1F    ; RTL: GOTOXY
        LD HL,0001H                ; 31D6  21 01 00   
        LD (C22DH),HL              ; 31D9  22 2D C2    ; var_35
        LD HL,0007H                ; 31DC  21 07 00   
        PUSH HL                    ; 31DF  E5         
        LD HL,0012H                ; 31E0  21 12 00   
        POP DE                     ; 31E3  D1         
        CALL FORTO                 ; 31E4  CD 66 06    ; RTL: FORTO
L_31E7:
        LD A,D                     ; 31E7  7A         
        OR E                       ; 31E8  B3         
        JP Z,L_3247                ; 31E9  CA 47 32   
        PUSH DE                    ; 31EC  D5         
        LD A,L                     ; 31ED  7D         
        LD (C232H),A               ; 31EE  32 32 C2    ; var_31
        LD HL,(C2A8H)              ; 31F1  2A A8 C2    ; var_12
        PUSH HL                    ; 31F4  E5         
        LD HL,(C22DH)              ; 31F5  2A 2D C2    ; var_35
        POP DE                     ; 31F8  D1         
L_31F9:
        LD A,H                     ; 31F9  7C         
        AND D                      ; 31FA  A2         
        LD H,A                     ; 31FB  67         
        LD A,L                     ; 31FC  7D         
        AND E                      ; 31FD  A3         
        LD L,A                     ; 31FE  6F         
        PUSH HL                    ; 31FF  E5         
        LD HL,0000H                ; 3200  21 00 00   
        POP DE                     ; 3203  D1         
        CALL NEINT                 ; 3204  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 3207  CB 45      
        JP Z,L_3221                ; 3209  CA 21 32   
        LD HL,(C232H)              ; 320C  2A 32 C2    ; var_31
        LD H,00H                   ; 320F  26 00      
        CALL PREPOUTPUT            ; 3211  CD 9B 14    ; RTL: PREPOUTPUT
        PUSH HL                    ; 3214  E5         
        LD HL,0003H                ; 3215  21 03 00   
        CALL WRITEINT              ; 3218  CD 26 17    ; RTL: WRITEINT
        CALL CHKIORES              ; 321B  CD 1B 20    ; RTL: CHKIORES
        JP L_322E                  ; 321E  C3 2E 32   
L_3221:
        CALL PREPOUTPUT            ; 3221  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 3224  CD BA 17    ; RTL: WRITECSTRING
        INC BC                     ; 3227  03         
        JR NZ,L_324A               ; 3228  20 20      
        JR NZ,L_31F9               ; 322A  20 CD      
        DEC DE                     ; 322C  1B         
        JR NZ,L_3250               ; 322D  20 21      
        LD (BC),A                  ; 322F  02         
        NOP                        ; 3230  00         
        PUSH HL                    ; 3231  E5         
        LD HL,(C22DH)              ; 3232  2A 2D C2    ; var_35
        POP DE                     ; 3235  D1         
        CALL MULTINT               ; 3236  CD F5 06    ; RTL: MULTINT
        LD (C22DH),HL              ; 3239  22 2D C2    ; var_35
        LD HL,(C232H)              ; 323C  2A 32 C2    ; var_31
        LD H,00H                   ; 323F  26 00      
        INC HL                     ; 3241  23         
        POP DE                     ; 3242  D1         
        DEC DE                     ; 3243  1B         
        JP L_31E7                  ; 3244  C3 E7 31   
L_3247:
        LD HL,(C2A1H)              ; 3247  2A A1 C2    ; var_18
L_324A:
        LD H,00H                   ; 324A  26 00      
        PUSH HL                    ; 324C  E5         
        LD HL,0003H                ; 324D  21 03 00   
L_3250:
        POP DE                     ; 3250  D1         
        LD A,H                     ; 3251  7C         
        AND D                      ; 3252  A2         
        LD H,A                     ; 3253  67         
        LD A,L                     ; 3254  7D         
        AND E                      ; 3255  A3         
        LD L,A                     ; 3256  6F         
        PUSH HL                    ; 3257  E5         
        LD HL,0000H                ; 3258  21 00 00   
        POP DE                     ; 325B  D1         
        CALL NEINT                 ; 325C  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 325F  CB 45      
        JP Z,L_3275                ; 3261  CA 75 32   
        LD HL,(C2AAH)              ; 3264  2A AA C2    ; var_11
        PUSH HL                    ; 3267  E5         
        LD HL,0010H                ; 3268  21 10 00   
        POP DE                     ; 326B  D1         
        LD A,H                     ; 326C  7C         
        OR D                       ; 326D  B2         
        LD H,A                     ; 326E  67         
        LD A,L                     ; 326F  7D         
        OR E                       ; 3270  B3         
        LD L,A                     ; 3271  6F         
        LD (C2AAH),HL              ; 3272  22 AA C2    ; var_11
L_3275:
        LD HL,(C2A1H)              ; 3275  2A A1 C2    ; var_18
        LD H,00H                   ; 3278  26 00      
        PUSH HL                    ; 327A  E5         
        LD HL,000CH                ; 327B  21 0C 00   
        POP DE                     ; 327E  D1         
        LD A,H                     ; 327F  7C         
        AND D                      ; 3280  A2         
        LD H,A                     ; 3281  67         
        LD A,L                     ; 3282  7D         
        AND E                      ; 3283  A3         
        LD L,A                     ; 3284  6F         
        PUSH HL                    ; 3285  E5         
        LD HL,0000H                ; 3286  21 00 00   
        POP DE                     ; 3289  D1         
        CALL NEINT                 ; 328A  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 328D  CB 45      
        JP Z,L_32A3                ; 328F  CA A3 32   
        LD HL,(C2AAH)              ; 3292  2A AA C2    ; var_11
        PUSH HL                    ; 3295  E5         
        LD HL,0020H                ; 3296  21 20 00   
        POP DE                     ; 3299  D1         
        LD A,H                     ; 329A  7C         
        OR D                       ; 329B  B2         
        LD H,A                     ; 329C  67         
        LD A,L                     ; 329D  7D         
        OR E                       ; 329E  B3         
        LD L,A                     ; 329F  6F         
        LD (C2AAH),HL              ; 32A0  22 AA C2    ; var_11
L_32A3:
        LD HL,(C2A1H)              ; 32A3  2A A1 C2    ; var_18
        LD H,00H                   ; 32A6  26 00      
        PUSH HL                    ; 32A8  E5         
        LD HL,0030H                ; 32A9  21 30 00   
        POP DE                     ; 32AC  D1         
        LD A,H                     ; 32AD  7C         
        AND D                      ; 32AE  A2         
        LD H,A                     ; 32AF  67         
        LD A,L                     ; 32B0  7D         
        AND E                      ; 32B1  A3         
        LD L,A                     ; 32B2  6F         
        PUSH HL                    ; 32B3  E5         
        LD HL,0000H                ; 32B4  21 00 00   
        POP DE                     ; 32B7  D1         
        CALL NEINT                 ; 32B8  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 32BB  CB 45      
        JP Z,L_32D1                ; 32BD  CA D1 32   
        LD HL,(C2AAH)              ; 32C0  2A AA C2    ; var_11
        PUSH HL                    ; 32C3  E5         
        LD HL,0100H                ; 32C4  21 00 01   
        POP DE                     ; 32C7  D1         
        LD A,H                     ; 32C8  7C         
        OR D                       ; 32C9  B2         
        LD H,A                     ; 32CA  67         
        LD A,L                     ; 32CB  7D         
        OR E                       ; 32CC  B3         
        LD L,A                     ; 32CD  6F         
        LD (C2AAH),HL              ; 32CE  22 AA C2    ; var_11
L_32D1:
        LD HL,(C2A1H)              ; 32D1  2A A1 C2    ; var_18
        LD H,00H                   ; 32D4  26 00      
        PUSH HL                    ; 32D6  E5         
        LD HL,0040H                ; 32D7  21 40 00   
        POP DE                     ; 32DA  D1         
        LD A,H                     ; 32DB  7C         
        AND D                      ; 32DC  A2         
        LD H,A                     ; 32DD  67         
        LD A,L                     ; 32DE  7D         
        AND E                      ; 32DF  A3         
        LD L,A                     ; 32E0  6F         
        PUSH HL                    ; 32E1  E5         
        LD HL,0000H                ; 32E2  21 00 00   
        POP DE                     ; 32E5  D1         
        CALL NEINT                 ; 32E6  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 32E9  CB 45      
        JP Z,L_32FF                ; 32EB  CA FF 32   
        LD HL,(C2AAH)              ; 32EE  2A AA C2    ; var_11
        PUSH HL                    ; 32F1  E5         
        LD HL,0200H                ; 32F2  21 00 02   
        POP DE                     ; 32F5  D1         
        LD A,H                     ; 32F6  7C         
        OR D                       ; 32F7  B2         
        LD H,A                     ; 32F8  67         
        LD A,L                     ; 32F9  7D         
        OR E                       ; 32FA  B3         
        LD L,A                     ; 32FB  6F         
        LD (C2AAH),HL              ; 32FC  22 AA C2    ; var_11
L_32FF:
        LD HL,0200H                ; 32FF  21 00 02   
        PUSH HL                    ; 3302  E5         
        LD HL,0200H                ; 3303  21 00 02   
        POP DE                     ; 3306  D1         
        CALL EQINT                 ; 3307  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 330A  CB 45      
        JP Z,L_3320                ; 330C  CA 20 33   
        LD HL,(C2A8H)              ; 330F  2A A8 C2    ; var_12
        PUSH HL                    ; 3312  E5         
        LD HL,0002H                ; 3313  21 02 00   
        POP DE                     ; 3316  D1         
        CALL DIVINT                ; 3317  CD 0F 07    ; RTL: DIVINT
        LD (C22DH),HL              ; 331A  22 2D C2    ; var_35
        JP L_3326                  ; 331D  C3 26 33   
L_3320:
        LD HL,(C2A8H)              ; 3320  2A A8 C2    ; var_12
        LD (C22DH),HL              ; 3323  22 2D C2    ; var_35
L_3326:
        LD HL,(C22DH)              ; 3326  2A 2D C2    ; var_35
        PUSH HL                    ; 3329  E5         
        LD HL,(C2A1H)              ; 332A  2A A1 C2    ; var_18
        LD H,00H                   ; 332D  26 00      
        POP DE                     ; 332F  D1         
        LD A,H                     ; 3330  7C         
        XOR D                      ; 3331  AA         
        LD H,A                     ; 3332  67         
        LD A,L                     ; 3333  7D         
        XOR E                      ; 3334  AB         
        LD L,A                     ; 3335  6F         
        PUSH HL                    ; 3336  E5         
        LD HL,(C22DH)              ; 3337  2A 2D C2    ; var_35
        POP DE                     ; 333A  D1         
        LD A,H                     ; 333B  7C         
        AND D                      ; 333C  A2         
        LD H,A                     ; 333D  67         
        LD A,L                     ; 333E  7D         
        AND E                      ; 333F  A3         
        LD L,A                     ; 3340  6F         
        PUSH HL                    ; 3341  E5         
        LD HL,007FH                ; 3342  21 7F 00   
        POP DE                     ; 3345  D1         
        LD A,H                     ; 3346  7C         
        AND D                      ; 3347  A2         
        LD H,A                     ; 3348  67         
        LD A,L                     ; 3349  7D         
        AND E                      ; 334A  A3         
        LD L,A                     ; 334B  6F         
        PUSH HL                    ; 334C  E5         
        LD HL,0000H                ; 334D  21 00 00   
        POP DE                     ; 3350  D1         
        CALL NEINT                 ; 3351  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 3354  CB 45      
        JP Z,L_336A                ; 3356  CA 6A 33   
        LD HL,(C2AAH)              ; 3359  2A AA C2    ; var_11
        PUSH HL                    ; 335C  E5         
        LD HL,0001H                ; 335D  21 01 00   
        POP DE                     ; 3360  D1         
        LD A,H                     ; 3361  7C         
        OR D                       ; 3362  B2         
        LD H,A                     ; 3363  67         
        LD A,L                     ; 3364  7D         
        OR E                       ; 3365  B3         
        LD L,A                     ; 3366  6F         
        LD (C2AAH),HL              ; 3367  22 AA C2    ; var_11
L_336A:
        LD HL,0200H                ; 336A  21 00 02   
        PUSH HL                    ; 336D  E5         
        LD HL,0200H                ; 336E  21 00 02   
        POP DE                     ; 3371  D1         
        CALL EQINT                 ; 3372  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 3375  CB 45      
        JP Z,L_3425                ; 3377  CA 25 34   
        LD HL,(C2A8H)              ; 337A  2A A8 C2    ; var_12
        PUSH HL                    ; 337D  E5         
        LD HL,0101H                ; 337E  21 01 01   
        POP DE                     ; 3381  D1         
        LD A,H                     ; 3382  7C         
        AND D                      ; 3383  A2         
        LD H,A                     ; 3384  67         
        LD A,L                     ; 3385  7D         
        AND E                      ; 3386  A3         
        LD L,A                     ; 3387  6F         
        LD (C22DH),HL              ; 3388  22 2D C2    ; var_35
        LD HL,(C22DH)              ; 338B  2A 2D C2    ; var_35
        PUSH HL                    ; 338E  E5         
        LD HL,0101H                ; 338F  21 01 01   
        POP DE                     ; 3392  D1         
        CALL EQINT                 ; 3393  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 3396  CB 45      
        JP Z,L_33AC                ; 3398  CA AC 33   
        LD HL,(C2AAH)              ; 339B  2A AA C2    ; var_11
        PUSH HL                    ; 339E  E5         
        LD HL,0200H                ; 339F  21 00 02   
        POP DE                     ; 33A2  D1         
        LD A,H                     ; 33A3  7C         
        OR D                       ; 33A4  B2         
        LD H,A                     ; 33A5  67         
        LD A,L                     ; 33A6  7D         
        OR E                       ; 33A7  B3         
        LD L,A                     ; 33A8  6F         
        LD (C2AAH),HL              ; 33A9  22 AA C2    ; var_11
L_33AC:
        LD HL,(C22DH)              ; 33AC  2A 2D C2    ; var_35
        PUSH HL                    ; 33AF  E5         
        LD HL,0001H                ; 33B0  21 01 00   
        POP DE                     ; 33B3  D1         
        CALL EQINT                 ; 33B4  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 33B7  CB 45      
        JP Z,L_33CD                ; 33B9  CA CD 33   
        LD HL,(C2AAH)              ; 33BC  2A AA C2    ; var_11
        PUSH HL                    ; 33BF  E5         
        LD HL,0001H                ; 33C0  21 01 00   
        POP DE                     ; 33C3  D1         
        LD A,H                     ; 33C4  7C         
        OR D                       ; 33C5  B2         
        LD H,A                     ; 33C6  67         
        LD A,L                     ; 33C7  7D         
        OR E                       ; 33C8  B3         
        LD L,A                     ; 33C9  6F         
        LD (C2AAH),HL              ; 33CA  22 AA C2    ; var_11
L_33CD:
        LD HL,(C22DH)              ; 33CD  2A 2D C2    ; var_35
        PUSH HL                    ; 33D0  E5         
        LD HL,0100H                ; 33D1  21 00 01   
        POP DE                     ; 33D4  D1         
        CALL EQINT                 ; 33D5  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 33D8  CB 45      
        JP Z,L_33EE                ; 33DA  CA EE 33   
        LD HL,(C2AAH)              ; 33DD  2A AA C2    ; var_11
        PUSH HL                    ; 33E0  E5         
        LD HL,0040H                ; 33E1  21 40 00   
        POP DE                     ; 33E4  D1         
        LD A,H                     ; 33E5  7C         
        OR D                       ; 33E6  B2         
        LD H,A                     ; 33E7  67         
        LD A,L                     ; 33E8  7D         
        OR E                       ; 33E9  B3         
        LD L,A                     ; 33EA  6F         
        LD (C2AAH),HL              ; 33EB  22 AA C2    ; var_11
L_33EE:
        LD HL,(C2A8H)              ; 33EE  2A A8 C2    ; var_12
        PUSH HL                    ; 33F1  E5         
        LD HL,0E00H                ; 33F2  21 00 0E   
        POP DE                     ; 33F5  D1         
        LD A,H                     ; 33F6  7C         
        AND D                      ; 33F7  A2         
        LD H,A                     ; 33F8  67         
        LD A,L                     ; 33F9  7D         
        AND E                      ; 33FA  A3         
        LD L,A                     ; 33FB  6F         
        PUSH HL                    ; 33FC  E5         
        LD HL,0000H                ; 33FD  21 00 00   
        POP DE                     ; 3400  D1         
        CALL NEINT                 ; 3401  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 3404  CB 45      
        JP Z,L_3425                ; 3406  CA 25 34   
        LD HL,(C2AAH)              ; 3409  2A AA C2    ; var_11
        PUSH HL                    ; 340C  E5         
        LD HL,0040H                ; 340D  21 40 00   
        POP DE                     ; 3410  D1         
        LD A,H                     ; 3411  7C         
        OR D                       ; 3412  B2         
        LD H,A                     ; 3413  67         
        LD A,L                     ; 3414  7D         
        OR E                       ; 3415  B3         
        LD L,A                     ; 3416  6F         
        PUSH HL                    ; 3417  E5         
        LD HL,0080H                ; 3418  21 80 00   
        POP DE                     ; 341B  D1         
        LD A,H                     ; 341C  7C         
        OR D                       ; 341D  B2         
        LD H,A                     ; 341E  67         
        LD A,L                     ; 341F  7D         
        OR E                       ; 3420  B3         
        LD L,A                     ; 3421  6F         
        LD (C2AAH),HL              ; 3422  22 AA C2    ; var_11
L_3425:
        LD HL,0200H                ; 3425  21 00 02   
        PUSH HL                    ; 3428  E5         
        LD HL,0080H                ; 3429  21 80 00   
        POP DE                     ; 342C  D1         
        CALL EQINT                 ; 342D  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 3430  CB 45      
        JP Z,L_34A3                ; 3432  CA A3 34   
        LD HL,(C2A8H)              ; 3435  2A A8 C2    ; var_12
        PUSH HL                    ; 3438  E5         
        LD HL,0080H                ; 3439  21 80 00   
        POP DE                     ; 343C  D1         
        LD A,H                     ; 343D  7C         
        AND D                      ; 343E  A2         
        LD H,A                     ; 343F  67         
        LD A,L                     ; 3440  7D         
        AND E                      ; 3441  A3         
        LD L,A                     ; 3442  6F         
        PUSH HL                    ; 3443  E5         
        LD HL,0000H                ; 3444  21 00 00   
        POP DE                     ; 3447  D1         
        CALL NEINT                 ; 3448  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 344B  CB 45      
        JP Z,L_346C                ; 344D  CA 6C 34   
        LD HL,(C2AAH)              ; 3450  2A AA C2    ; var_11
        PUSH HL                    ; 3453  E5         
        LD HL,0001H                ; 3454  21 01 00   
        POP DE                     ; 3457  D1         
        LD A,H                     ; 3458  7C         
        OR D                       ; 3459  B2         
        LD H,A                     ; 345A  67         
        LD A,L                     ; 345B  7D         
        OR E                       ; 345C  B3         
        LD L,A                     ; 345D  6F         
        PUSH HL                    ; 345E  E5         
        LD HL,0080H                ; 345F  21 80 00   
        POP DE                     ; 3462  D1         
        LD A,H                     ; 3463  7C         
        OR D                       ; 3464  B2         
        LD H,A                     ; 3465  67         
        LD A,L                     ; 3466  7D         
        OR E                       ; 3467  B3         
        LD L,A                     ; 3468  6F         
        LD (C2AAH),HL              ; 3469  22 AA C2    ; var_11
L_346C:
        LD HL,(C2A8H)              ; 346C  2A A8 C2    ; var_12
        PUSH HL                    ; 346F  E5         
        LD HL,0300H                ; 3470  21 00 03   
        POP DE                     ; 3473  D1         
        LD A,H                     ; 3474  7C         
        AND D                      ; 3475  A2         
        LD H,A                     ; 3476  67         
        LD A,L                     ; 3477  7D         
        AND E                      ; 3478  A3         
        LD L,A                     ; 3479  6F         
        PUSH HL                    ; 347A  E5         
        LD HL,0000H                ; 347B  21 00 00   
        POP DE                     ; 347E  D1         
        CALL NEINT                 ; 347F  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 3482  CB 45      
        JP Z,L_34A3                ; 3484  CA A3 34   
        LD HL,(C2AAH)              ; 3487  2A AA C2    ; var_11
        PUSH HL                    ; 348A  E5         
        LD HL,0040H                ; 348B  21 40 00   
        POP DE                     ; 348E  D1         
        LD A,H                     ; 348F  7C         
        OR D                       ; 3490  B2         
        LD H,A                     ; 3491  67         
        LD A,L                     ; 3492  7D         
        OR E                       ; 3493  B3         
        LD L,A                     ; 3494  6F         
        PUSH HL                    ; 3495  E5         
        LD HL,0080H                ; 3496  21 80 00   
        POP DE                     ; 3499  D1         
        LD A,H                     ; 349A  7C         
        OR D                       ; 349B  B2         
        LD H,A                     ; 349C  67         
        LD A,L                     ; 349D  7D         
        OR E                       ; 349E  B3         
        LD L,A                     ; 349F  6F         
        LD (C2AAH),HL              ; 34A0  22 AA C2    ; var_11
L_34A3:
        LD HL,0008H                ; 34A3  21 08 00   
        PUSH HL                    ; 34A6  E5         
        LD HL,(C2AAH)              ; 34A7  2A AA C2    ; var_11
        PUSH HL                    ; 34AA  E5         
        CALL PROC_2358             ; 34AB  CD 58 23   
        LD HL,(C2A5H)              ; 34AE  2A A5 C2    ; var_15
        LD H,00H                   ; 34B1  26 00      
        PUSH HL                    ; 34B3  E5         
        LD HL,0000H                ; 34B4  21 00 00   
        POP DE                     ; 34B7  D1         
        CALL NEINT                 ; 34B8  CD 92 06    ; RTL: NEINT
        BIT 0,L                    ; 34BB  CB 45      
        JP Z,L_34CC                ; 34BD  CA CC 34   
        LD HL,(2106H)              ; 34C0  2A 06 21   
        PUSH HL                    ; 34C3  E5         
        LD HL,0001H                ; 34C4  21 01 00   
        POP DE                     ; 34C7  D1         
        ADD HL,DE                  ; 34C8  19         
        LD (2106H),HL              ; 34C9  22 06 21   
L_34CC:
        LD HL,0027H                ; 34CC  21 27 00   
        PUSH HL                    ; 34CF  E5         
        LD HL,0010H                ; 34D0  21 10 00   
        CALL GOTOXY                ; 34D3  CD DB 1F    ; RTL: GOTOXY
        LD HL,(2106H)              ; 34D6  2A 06 21   
        CALL PREPOUTPUT            ; 34D9  CD 9B 14    ; RTL: PREPOUTPUT
        PUSH HL                    ; 34DC  E5         
        LD HL,0004H                ; 34DD  21 04 00   
        CALL WRITEINT              ; 34E0  CD 26 17    ; RTL: WRITEINT
        CALL CHKIORES              ; 34E3  CD 1B 20    ; RTL: CHKIORES
        CALL PROC_2BBE             ; 34E6  CD BE 2B   
        RET                        ; 34E9  C9         

; --------------------------------------------------------------------------
; HAUPTPROGRAMM
; --------------------------------------------------------------------------
MAIN:
        CALL PREPOUTPUT            ; 34EA  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITELINE             ; 34ED  CD CD 17    ; RTL: WRITELINE
        CALL CHKIORES              ; 34F0  CD 1B 20    ; RTL: CHKIORES
        CALL PREPOUTPUT            ; 34F3  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITELINE             ; 34F6  CD CD 17    ; RTL: WRITELINE
        CALL CHKIORES              ; 34F9  CD 1B 20    ; RTL: CHKIORES
        CALL PREPOUTPUT            ; 34FC  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITELINE             ; 34FF  CD CD 17    ; RTL: WRITELINE
        CALL CHKIORES              ; 3502  CD 1B 20    ; RTL: CHKIORES
        CALL PREPOUTPUT            ; 3505  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 3508  CD BA 17    ; RTL: WRITECSTRING
        LD D,20H                   ; 350B  16 20      
        JR NZ,L_352F               ; 350D  20 20      
        JR NZ,L_3531               ; 350F  20 20      
        JR NZ,L_3533               ; 3511  20 20      
        JR NZ,L_3535               ; 3513  20 20      
        JR NZ,L_3537               ; 3515  20 20      
        JR NZ,L_3539               ; 3517  20 20      
        JR NZ,L_353B               ; 3519  20 20      
        JR NZ,L_353D               ; 351B  20 20      
        JR NZ,L_353F               ; 351D  20 20      
        LD D,D                     ; 351F  52         
        LD B,C                     ; 3520  41         
        LD B,(HL)                  ; 3521  46         
        CALL CHKIORES              ; 3522  CD 1B 20    ; RTL: CHKIORES
        CALL PREPOUTPUT            ; 3525  CD 9B 14    ; RTL: PREPOUTPUT
        LD HL,0200H                ; 3528  21 00 02   
        PUSH HL                    ; 352B  E5         
        LD HL,0004H                ; 352C  21 04 00   
L_352F:
        CALL WRITEINT              ; 352F  CD 26 17    ; RTL: WRITEINT
        CALL CHKIORES              ; 3532  CD 1B 20    ; RTL: CHKIORES
L_3535:
        CALL PREPOUTPUT            ; 3535  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 3538  CD BA 17    ; RTL: WRITECSTRING
L_353B:
        INC E                      ; 353B  1C         
        JR NZ,L_356B               ; 353C  20 2D      
        JR NZ,L_3594               ; 353E  20 54      
        LD H,L                     ; 3540  65         
        LD (HL),E                  ; 3541  73         
        LD (HL),H                  ; 3542  74         
        JR NZ,L_357F               ; 3543  20 3A      
        JR NZ,L_35C1               ; 3545  20 7A      
        LD H,L                     ; 3547  65         
        LD (HL),D                  ; 3548  72         
        LD (HL),E                  ; 3549  73         
        LD (HL),H                  ; 354A  74         
        LD L,A                     ; 354B  6F         
        LD H,L                     ; 354C  65         
        LD (HL),D                  ; 354D  72         
        LD (HL),L                  ; 354E  75         
        LD L,(HL)                  ; 354F  6E         
        LD H,A                     ; 3550  67         
        LD (HL),E                  ; 3551  73         
        LD H,(HL)                  ; 3552  66         
        LD (HL),D                  ; 3553  72         
        LD H,L                     ; 3554  65         
        LD L,C                     ; 3555  69         
        JR NZ,L_3579               ; 3556  20 21      
        CALL WRITELINE             ; 3558  CD CD 17    ; RTL: WRITELINE
        CALL CHKIORES              ; 355B  CD 1B 20    ; RTL: CHKIORES
        CALL PREPOUTPUT            ; 355E  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 3561  CD BA 17    ; RTL: WRITECSTRING
        LD (HL),20H                ; 3564  36 20      
        JR NZ,L_3588               ; 3566  20 20      
        JR NZ,L_358A               ; 3568  20 20      
        JR NZ,L_358C               ; 356A  20 20      
        JR NZ,L_358E               ; 356C  20 20      
        JR NZ,L_3590               ; 356E  20 20      
        JR NZ,L_3592               ; 3570  20 20      
        JR NZ,L_3594               ; 3572  20 20      
        JR NZ,L_3596               ; 3574  20 20      
        JR NZ,L_3598               ; 3576  20 20      
        DEC L                      ; 3578  2D         
L_3579:
        DEC L                      ; 3579  2D         
        DEC L                      ; 357A  2D         
        DEC L                      ; 357B  2D         
        DEC L                      ; 357C  2D         
        DEC L                      ; 357D  2D         
        DEC L                      ; 357E  2D         
L_357F:
        DEC L                      ; 357F  2D         
        DEC L                      ; 3580  2D         
        DEC L                      ; 3581  2D         
        DEC L                      ; 3582  2D         
        DEC L                      ; 3583  2D         
        DEC L                      ; 3584  2D         
        DEC L                      ; 3585  2D         
        DEC L                      ; 3586  2D         
        DEC L                      ; 3587  2D         
L_3588:
        DEC L                      ; 3588  2D         
        DEC L                      ; 3589  2D         
L_358A:
        DEC L                      ; 358A  2D         
        DEC L                      ; 358B  2D         
L_358C:
        DEC L                      ; 358C  2D         
        DEC L                      ; 358D  2D         
L_358E:
        DEC L                      ; 358E  2D         
        DEC L                      ; 358F  2D         
L_3590:
        DEC L                      ; 3590  2D         
        DEC L                      ; 3591  2D         
L_3592:
        DEC L                      ; 3592  2D         
        DEC L                      ; 3593  2D         
L_3594:
        DEC L                      ; 3594  2D         
        DEC L                      ; 3595  2D         
L_3596:
        DEC L                      ; 3596  2D         
        DEC L                      ; 3597  2D         
L_3598:
        DEC L                      ; 3598  2D         
        DEC L                      ; 3599  2D         
        DEC L                      ; 359A  2D         
        CALL WRITELINE             ; 359B  CD CD 17    ; RTL: WRITELINE
        CALL CHKIORES              ; 359E  CD 1B 20    ; RTL: CHKIORES
        LD HL,0008H                ; 35A1  21 08 00   
        LD (C2B0H),HL              ; 35A4  22 B0 C2    ; var_8
L_35A7:
        LD HL,0008H                ; 35A7  21 08 00   
        LD (C2B0H),HL              ; 35AA  22 B0 C2    ; var_8
        CALL PREPOUTPUT            ; 35AD  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITELINE             ; 35B0  CD CD 17    ; RTL: WRITELINE
        CALL CHKIORES              ; 35B3  CD 1B 20    ; RTL: CHKIORES
        CALL PREPOUTPUT            ; 35B6  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 35B9  CD BA 17    ; RTL: WRITECSTRING
        LD (HL),57H                ; 35BC  36 57      
        LD L,C                     ; 35BE  69         
        LD H,L                     ; 35BF  65         
        HALT                       ; 35C0  76         
L_35C1:
        LD L,C                     ; 35C1  69         
        LD H,L                     ; 35C2  65         
        LD L,H                     ; 35C3  6C         
        JR NZ,L_3608               ; 35C4  20 42      
        LD H,C                     ; 35C6  61         
        LD H,L                     ; 35C7  65         
        LD L,(HL)                  ; 35C8  6E         
        LD L,E                     ; 35C9  6B         
        LD H,L                     ; 35CA  65         
        JR NZ,L_3640               ; 35CB  20 73      
        LD L,C                     ; 35CD  69         
        LD L,(HL)                  ; 35CE  6E         
        LD H,H                     ; 35CF  64         
        JR NZ,L_364C               ; 35D0  20 7A      
        LD (HL),L                  ; 35D2  75         
        JR NZ,L_3649               ; 35D3  20 74      
        LD H,L                     ; 35D5  65         
        LD (HL),E                  ; 35D6  73         
        LD (HL),H                  ; 35D7  74         
        LD H,L                     ; 35D8  65         
        LD L,(HL)                  ; 35D9  6E         
        JR NZ,L_361B               ; 35DA  20 3F      
        JR NZ,L_3606               ; 35DC  20 28      
        LD SP,2E20H                ; 35DE  31 20 2E   
        LD L,20H                   ; 35E1  2E 20      
        JR C,L_360E                ; 35E3  38 29      
        INC L                      ; 35E5  2C         
        JR NZ,L_3643               ; 35E6  20 5B      
        INC A                      ; 35E8  3C         
        LD H,E                     ; 35E9  63         
        LD (HL),D                  ; 35EA  72         
        LD A,20H                   ; 35EB  3E 20      
        DEC A                      ; 35ED  3D         
        JR NZ,L_3628               ; 35EE  20 38      
        LD E,L                     ; 35F0  5D         
        JR NZ,L_3613               ; 35F1  20 20      
        CALL CHKIORES              ; 35F3  CD 1B 20    ; RTL: CHKIORES
        LD HL,C2B0H                ; 35F6  21 B0 C2    ; var_8
        CALL PREPINPLINE           ; 35F9  CD CB 14    ; RTL: PREPINPLINE
        CALL READINT               ; 35FC  CD 4E 16    ; RTL: READINT
        CALL CHKIORES              ; 35FF  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C2B0H)              ; 3602  2A B0 C2    ; var_8
        PUSH HL                    ; 3605  E5         
L_3606:
        LD HL,0000H                ; 3606  21 00 00   
        POP DE                     ; 3609  D1         
        CALL GTINT                 ; 360A  CD CC 06    ; RTL: GTINT
        PUSH HL                    ; 360D  E5         
L_360E:
        LD HL,(C2B0H)              ; 360E  2A B0 C2    ; var_8
        PUSH HL                    ; 3611  E5         
        LD HL,0009H                ; 3612  21 09 00   
        POP DE                     ; 3615  D1         
        CALL LSINT                 ; 3616  CD E0 06    ; RTL: LSINT
        POP DE                     ; 3619  D1         
        LD A,L                     ; 361A  7D         
L_361B:
        AND E                      ; 361B  A3         
        LD L,A                     ; 361C  6F         
        BIT 0,L                    ; 361D  CB 45      
        JP Z,L_35A7                ; 361F  CA A7 35   
L_3622:
        CALL PREPOUTPUT            ; 3622  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITELINE             ; 3625  CD CD 17    ; RTL: WRITELINE
L_3628:
        CALL CHKIORES              ; 3628  CD 1B 20    ; RTL: CHKIORES
        CALL PREPOUTPUT            ; 362B  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 362E  CD BA 17    ; RTL: WRITECSTRING
        INC D                      ; 3631  14         
        LD B,H                     ; 3632  44         
        LD H,C                     ; 3633  61         
        LD (HL),H                  ; 3634  74         
        LD H,L                     ; 3635  65         
        LD L,(HL)                  ; 3636  6E         
        DEC L                      ; 3637  2D         
        LD D,B                     ; 3638  50         
        LD L,A                     ; 3639  6F         
        LD (HL),D                  ; 363A  72         
        LD (HL),H                  ; 363B  74         
        JR NZ,L_367F               ; 363C  20 41      
        LD H,H                     ; 363E  64         
        LD (HL),D                  ; 363F  72         
L_3640:
        LD H,L                     ; 3640  65         
        LD (HL),E                  ; 3641  73         
L_3642:
        LD (HL),E                  ; 3642  73         
L_3643:
        LD H,L                     ; 3643  65         
L_3644:
        LD L,(HL)                  ; 3644  6E         
        LD A,(CDCDH)               ; 3645  3A CD CD   
        RLA                        ; 3648  17         
L_3649:
        CALL CHKIORES              ; 3649  CD 1B 20    ; RTL: CHKIORES
L_364C:
        CALL PREPOUTPUT            ; 364C  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 364F  CD BA 17    ; RTL: WRITECSTRING
        LD B,3CH                   ; 3652  06 3C      
        LD H,E                     ; 3654  63         
        LD (HL),D                  ; 3655  72         
        LD A,3AH                   ; 3656  3E 3A      
        JR NZ,L_367B               ; 3658  20 21      
        RST 38H                    ; 365A  FF         
        JR NZ,L_3642               ; 365B  20 E5      
        LD HL,0001H                ; 365D  21 01 00   
        DEC HL                     ; 3660  2B         
        POP DE                     ; 3661  D1         
        ADD HL,DE                  ; 3662  19         
        LD L,(HL)                  ; 3663  6E         
        LD H,00H                   ; 3664  26 00      
        PUSH HL                    ; 3666  E5         
        CALL PROC_210E             ; 3667  CD 0E 21   
        CALL WRITECHAR             ; 366A  CD 22 17    ; RTL: WRITECHAR
        CALL WRITECSTRING          ; 366D  CD BA 17    ; RTL: WRITECSTRING
        DEC B                      ; 3670  05         
        JR NZ,L_3693               ; 3671  20 20      
        JR NZ,L_3695               ; 3673  20 20      
        JR NZ,L_3644               ; 3675  20 CD      
        DEC DE                     ; 3677  1B         
        JR NZ,L_369B               ; 3678  20 21      
        LD (BC),A                  ; 367A  02         
L_367B:
        NOP                        ; 367B  00         
        PUSH HL                    ; 367C  E5         
        LD HL,0005H                ; 367D  21 05 00   
        POP DE                     ; 3680  D1         
        CALL FORTO                 ; 3681  CD 66 06    ; RTL: FORTO
L_3684:
        LD A,D                     ; 3684  7A         
        OR E                       ; 3685  B3         
        JP Z,L_36D9                ; 3686  CA D9 36   
        PUSH DE                    ; 3689  D5         
        LD A,L                     ; 368A  7D         
        LD (C2A0H),A               ; 368B  32 A0 C2    ; var_19
        LD HL,(C2A0H)              ; 368E  2A A0 C2    ; var_19
        LD H,00H                   ; 3691  26 00      
L_3693:
        PUSH HL                    ; 3693  E5         
        LD HL,0001H                ; 3694  21 01 00   
        POP DE                     ; 3697  D1         
        EX DE,HL                   ; 3698  EB         
L_3699:
        OR A                       ; 3699  B7         
        SBC HL,DE                  ; 369A  ED 52      
        CALL PREPOUTPUT            ; 369C  CD 9B 14    ; RTL: PREPOUTPUT
        PUSH HL                    ; 369F  E5         
        LD HL,0001H                ; 36A0  21 01 00   
        CALL WRITEINT              ; 36A3  CD 26 17    ; RTL: WRITEINT
        CALL WRITECSTRING          ; 36A6  CD BA 17    ; RTL: WRITECSTRING
        LD (BC),A                  ; 36A9  02         
        LD A,(2120H)               ; 36AA  3A 20 21   
        RST 38H                    ; 36AD  FF         
        JR NZ,L_3695               ; 36AE  20 E5      
        LD HL,(C2A0H)              ; 36B0  2A A0 C2    ; var_19
        LD H,00H                   ; 36B3  26 00      
        DEC HL                     ; 36B5  2B         
        POP DE                     ; 36B6  D1         
        ADD HL,DE                  ; 36B7  19         
        LD L,(HL)                  ; 36B8  6E         
        LD H,00H                   ; 36B9  26 00      
        PUSH HL                    ; 36BB  E5         
        CALL PROC_210E             ; 36BC  CD 0E 21   
        CALL WRITECHAR             ; 36BF  CD 22 17    ; RTL: WRITECHAR
        CALL WRITECSTRING          ; 36C2  CD BA 17    ; RTL: WRITECSTRING
        DEC B                      ; 36C5  05         
        JR NZ,L_36E8               ; 36C6  20 20      
        JR NZ,L_36EA               ; 36C8  20 20      
        JR NZ,L_3699               ; 36CA  20 CD      
        DEC DE                     ; 36CC  1B         
        JR NZ,L_36F9               ; 36CD  20 2A      
        AND B                      ; 36CF  A0         
        JP NZ,0026H                ; 36D0  C2 26 00    ; extern
        INC HL                     ; 36D3  23         
        POP DE                     ; 36D4  D1         
        DEC DE                     ; 36D5  1B         
        JP L_3684                  ; 36D6  C3 84 36   
L_36D9:
        CALL PREPOUTPUT            ; 36D9  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITELINE             ; 36DC  CD CD 17    ; RTL: WRITELINE
        CALL CHKIORES              ; 36DF  CD 1B 20    ; RTL: CHKIORES
        CALL PREPOUTPUT            ; 36E2  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITELINE             ; 36E5  CD CD 17    ; RTL: WRITELINE
L_36E8:
        CALL CHKIORES              ; 36E8  CD 1B 20    ; RTL: CHKIORES
        CALL PREPOUTPUT            ; 36EB  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 36EE  CD BA 17    ; RTL: WRITECSTRING
        EX AF,AF'                  ; 36F1  08         
        LD (HL),E                  ; 36F2  73         
        LD H,L                     ; 36F3  65         
        LD L,H                     ; 36F4  6C         
        LD H,L                     ; 36F5  65         
        LD H,E                     ; 36F6  63         
        LD (HL),H                  ; 36F7  74         
        LD A,(CD20H)               ; 36F8  3A 20 CD   
        DEC DE                     ; 36FB  1B         
        JR NZ,L_371F               ; 36FC  20 21      
        NOP                        ; 36FE  00         
        NOP                        ; 36FF  00         
        LD A,L                     ; 3700  7D         
        LD (C2A0H),A               ; 3701  32 A0 C2    ; var_19
        LD HL,C2A0H                ; 3704  21 A0 C2    ; var_19
        CALL PREPINPLINE           ; 3707  CD CB 14    ; RTL: PREPINPLINE
        CALL READBYTE              ; 370A  CD 4D 16    ; RTL: READBYTE
        CALL CHKIORES              ; 370D  CD 1B 20    ; RTL: CHKIORES
        LD HL,(C2A0H)              ; 3710  2A A0 C2    ; var_19
        LD H,00H                   ; 3713  26 00      
        PUSH HL                    ; 3715  E5         
        LD HL,0000H                ; 3716  21 00 00   
        POP DE                     ; 3719  D1         
        CALL GEINT                 ; 371A  CD A5 06    ; RTL: GEINT
        PUSH HL                    ; 371D  E5         
        LD HL,(C2A0H)              ; 371E  2A A0 C2    ; var_19
        LD H,00H                   ; 3721  26 00      
        PUSH HL                    ; 3723  E5         
        LD HL,0005H                ; 3724  21 05 00   
        POP DE                     ; 3727  D1         
        CALL LSINT                 ; 3728  CD E0 06    ; RTL: LSINT
        POP DE                     ; 372B  D1         
        LD A,L                     ; 372C  7D         
        AND E                      ; 372D  A3         
        LD L,A                     ; 372E  6F         
        BIT 0,L                    ; 372F  CB 45      
        JP Z,L_3622                ; 3731  CA 22 36   
        LD HL,20FFH                ; 3734  21 FF 20   
        PUSH HL                    ; 3737  E5         
        LD HL,(C2A0H)              ; 3738  2A A0 C2    ; var_19
        LD H,00H                   ; 373B  26 00      
        PUSH HL                    ; 373D  E5         
        LD HL,0001H                ; 373E  21 01 00   
        POP DE                     ; 3741  D1         
        ADD HL,DE                  ; 3742  19         
        DEC HL                     ; 3743  2B         
        POP DE                     ; 3744  D1         
        ADD HL,DE                  ; 3745  19         
        LD L,(HL)                  ; 3746  6E         
        LD H,00H                   ; 3747  26 00      
        LD A,L                     ; 3749  7D         
        LD (C2A7H),A               ; 374A  32 A7 C2    ; var_13
        LD HL,(C2A7H)              ; 374D  2A A7 C2    ; var_13
        LD H,00H                   ; 3750  26 00      
        PUSH HL                    ; 3752  E5         
        LD HL,0001H                ; 3753  21 01 00   
        POP DE                     ; 3756  D1         
        ADD HL,DE                  ; 3757  19         
        LD A,L                     ; 3758  7D         
        LD (C2A6H),A               ; 3759  32 A6 C2    ; var_14
        LD HL,(C2B0H)              ; 375C  2A B0 C2    ; var_8
        PUSH HL                    ; 375F  E5         
        LD HL,0200H                ; 3760  21 00 02   
        POP DE                     ; 3763  D1         
        CALL MULTINT               ; 3764  CD F5 06    ; RTL: MULTINT
        PUSH HL                    ; 3767  E5         
        LD HL,0001H                ; 3768  21 01 00   
        POP DE                     ; 376B  D1         
        EX DE,HL                   ; 376C  EB         
        OR A                       ; 376D  B7         
        SBC HL,DE                  ; 376E  ED 52      
        LD (C2ACH),HL              ; 3770  22 AC C2    ; var_10
        LD HL,(C2B0H)              ; 3773  2A B0 C2    ; var_8
        PUSH HL                    ; 3776  E5         
        LD HL,0001H                ; 3777  21 01 00   
        POP DE                     ; 377A  D1         
        EX DE,HL                   ; 377B  EB         
        OR A                       ; 377C  B7         
        SBC HL,DE                  ; 377D  ED 52      
        LD (C2B0H),HL              ; 377F  22 B0 C2    ; var_8
        CALL PROC_28A1             ; 3782  CD A1 28   
        CALL LOWVIDEO              ; 3785  CD 6B 02    ; RTL: LOWVIDEO
        LD HL,0004H                ; 3788  21 04 00   
        PUSH HL                    ; 378B  E5         
        LD HL,0012H                ; 378C  21 12 00   
        CALL GOTOXY                ; 378F  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 3792  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 3795  CD BA 17    ; RTL: WRITECSTRING
        RRCA                       ; 3798  0F         
        LD B,C                     ; 3799  41         
        LD H,H                     ; 379A  64         
        LD (HL),D                  ; 379B  72         
        DEC L                      ; 379C  2D         
        LD B,(HL)                  ; 379D  46         
        LD H,L                     ; 379E  65         
        LD L,B                     ; 379F  68         
        LD L,H                     ; 37A0  6C         
        LD H,L                     ; 37A1  65         
        LD (HL),D                  ; 37A2  72         
        LD H,D                     ; 37A3  62         
        LD L,C                     ; 37A4  69         
        LD (HL),H                  ; 37A5  74         
        LD (HL),E                  ; 37A6  73         
        LD A,(1BCDH)               ; 37A7  3A CD 1B   
        JR NZ,L_3779               ; 37AA  20 CD      
        ADD A,H                    ; 37AC  84         
        LD (BC),A                  ; 37AD  02         
        LD HL,0012H                ; 37AE  21 12 00   
        PUSH HL                    ; 37B1  E5         
        LD HL,0002H                ; 37B2  21 02 00   
        CALL GOTOXY                ; 37B5  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 37B8  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 37BB  CD BA 17    ; RTL: WRITECSTRING
        LD (DE),A                  ; 37BE  12         
        LD A,D                     ; 37BF  7A         
        LD H,L                     ; 37C0  65         
        LD (HL),D                  ; 37C1  72         
        LD (HL),E                  ; 37C2  73         
        LD (HL),H                  ; 37C3  74         
        LD L,A                     ; 37C4  6F         
        LD H,L                     ; 37C5  65         
        LD (HL),D                  ; 37C6  72         
        LD (HL),L                  ; 37C7  75         
        LD L,(HL)                  ; 37C8  6E         
        LD H,A                     ; 37C9  67         
        LD (HL),E                  ; 37CA  73         
        LD H,(HL)                  ; 37CB  66         
        LD (HL),D                  ; 37CC  72         
        LD H,L                     ; 37CD  65         
        LD L,C                     ; 37CE  69         
        LD H,L                     ; 37CF  65         
        LD (HL),D                  ; 37D0  72         
        CALL CHKIORES              ; 37D1  CD 1B 20    ; RTL: CHKIORES
        LD HL,002EH                ; 37D4  21 2E 00   
        PUSH HL                    ; 37D7  E5         
        LD HL,0002H                ; 37D8  21 02 00   
        CALL GOTOXY                ; 37DB  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 37DE  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 37E1  CD BA 17    ; RTL: WRITECSTRING
        INC B                      ; 37E4  04         
        LD D,H                     ; 37E5  54         
        LD H,L                     ; 37E6  65         
        LD (HL),E                  ; 37E7  73         
        LD (HL),H                  ; 37E8  74         
        CALL CHKIORES              ; 37E9  CD 1B 20    ; RTL: CHKIORES
L_37EC:
        LD HL,0000H                ; 37EC  21 00 00   
        LD (C2AAH),HL              ; 37EF  22 AA C2    ; var_11
L_37F2:
        LD HL,0000H                ; 37F2  21 00 00   
        LD A,L                     ; 37F5  7D         
        LD (C2A5H),A               ; 37F6  32 A5 C2    ; var_15
        CALL PROC_2C75             ; 37F9  CD 75 2C   
        PUSH HL                    ; 37FC  E5         
        LD HL,0000H                ; 37FD  21 00 00   
        POP DE                     ; 3800  D1         
        CALL EQINT                 ; 3801  CD 7F 06    ; RTL: EQINT
        BIT 0,L                    ; 3804  CB 45      
        JP Z,L_384A                ; 3806  CA 4A 38   
        LD HL,0024H                ; 3809  21 24 00   
        PUSH HL                    ; 380C  E5         
        LD HL,0017H                ; 380D  21 17 00   
        CALL GOTOXY                ; 3810  CD DB 1F    ; RTL: GOTOXY
        CALL PREPOUTPUT            ; 3813  CD 9B 14    ; RTL: PREPOUTPUT
        CALL WRITECSTRING          ; 3816  CD BA 17    ; RTL: WRITECSTRING
        LD A,(BC)                  ; 3819  0A         
        JR NZ,3870H                ; 381A  20 54       ; extern
        LD H,L                     ; 381C  65         
        LD (HL),E                  ; 381D  73         
        LD (HL),H                  ; 381E  74         
        JR NZ,3862H                ; 381F  20 41       ; extern
        LD B,H                     ; 3821  44         
        LD D,D                     ; 3822  52         
        JR NZ,L_37F2               ; 3823  20 CD      
        DEC DE                     ; 3825  1B         
        JR NZ,L_3849               ; 3826  20 21      
        LD BC,E500H                ; 3828  01 00 E5   
        LD HL,0001H                ; 382B  21 01 00   
        POP DE                     ; 382E  D1         
        CALL FORTO                 ; 382F  CD 66 06    ; RTL: FORTO
L_3832:
        LD A,D                     ; 3832  7A         
        OR E                       ; 3833  B3         
        JP Z,L_384A                ; 3834  CA 4A 38   
        PUSH DE                    ; 3837  D5         
        LD A,L                     ; 3838  7D         
        LD (C2A0H),A               ; 3839  32 A0 C2    ; var_19
        CALL PROC_2E91             ; 383C  CD 91 2E   
        LD HL,(C2A0H)              ; 383F  2A A0 C2    ; var_19
        LD H,00H                   ; 3842  26 00      
        INC HL                     ; 3844  23         
        POP DE                     ; 3845  D1         
        DEC DE                     ; 3846  1B         
        JP L_3832                  ; 3847  C3 32 38   
L_384A:
        LD HL,(2108H)              ; 384A  2A 08 21   
        PUSH HL                    ; 384D  E5         
        LD HL,270FH                ; 384E  21 0F 27   
        POP DE                     ; 3851  D1         
        CALL GEINT                 ; 3852  CD A5 06    ; RTL: GEINT
        BIT 0,L                    ; 3855  CB 45      
        JP Z,L_37EC                ; 3857  CA EC 37   
        JP HALTPROGRAM             ; 385A  C3 D4 20    ; RTL: HALTPROGRAM

; --------------------------------------------------------------------------
; Rest hinter dem Code (385DH..387FH, 35 Byte): Datenpuffer/Padding
; --------------------------------------------------------------------------
        ; (nicht aufgelistet)

        ; Datenbereich der Variablen: C22BH..C642H, Stack bis C5C2H
        END
