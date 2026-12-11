# Erstellt mit Claude Sonnet (Anthropic).
"""Erkennung der Turbo-Pascal-Version (nach terminal_info2.pl) und versionsabhaengige Parameter.

Erkennung (Offsets in der COM-Datei, Basisadresse 0100h):
  0103h: 34h,12h        -> TP 1.00
         CDh,ABh        -> TP 2.x/3.x  (Jahr-Ziffer bei 0116h: '4' = 2.x, '5' = 3.x)
  0126h: 82h,41h = 2.00 ; 23h,41h = 2.01 ; A1h,42h = 3.00 ; 83h,42h / A2h,42h = 3.01
Die Unterscheidung 2.00/2.01 ist in COM-Dateien nicht moeglich (gleiche Signatur); 2.01 aendert
nur Mark/Release, MOD und Editor.  Bei 2.x wird deshalb '200' angenommen (Code identisch).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rtl_tables import RTL_BY_VERSION, SYM_BY_VERSION


class Version:
    pass


def detect(data):
    m = bytearray(65536); m[0x100:0x100 + len(data)] = data
    sig = bytes(m[0x103:0x105])
    year = chr(m[0x116])
    e = bytes(m[0x126:0x128])
    if m[0x100] != 0xC3: raise ValueError('kein CP/M-Turbo-Pascal-Programm')
    if sig == b'\x34\x12': name = '100'
    elif sig == b'\xcd\xab':
        name = {b'\x82\x41': '200', b'\x23\x41': '201', b'\xa1\x42': '300', b'\x83\x42': '301', b'\xa2\x42': '301'}.get(e)
        if name is None:
            name = '200' if year == '4' else '300'
    else:
        # Fallback: ueber Startcode gegen RTL-Tabellen pruefen
        name = None
        for v in ('300', '301', '200', '100'):
            if m[int.from_bytes(m[0x101:0x103], 'little')] == 0x31 and \
               RTL_BY_VERSION[v].get(int.from_bytes(m[int.from_bytes(m[0x101:0x103], 'little') + 0x0D:][:2], 'little')) == 'INITCHARIO':
                name = v; break
        if name is None: raise ValueError('unbekannte Turbo-Pascal-Version')
    v = Version()
    v.name = name
    v.rtl = RTL_BY_VERSION[name]
    v.sym = SYM_BY_VERSION[name]
    v.entry = v.sym['PASCALPROGRAM']
    v.halt = v.sym['HALTPROGRAM']
    v.major = int(name[0])
    # Startcode-Layout: 1.x/2.x:  LD SP,0100; LD HL,x; LD DE,00B8; LD BC,FF00; CALL INITCHARIO;
    #                             LD HL,codeend; LD DE,datalo; LD BC,0; CALL INITMEM
    #  3.x:                       LD SP,0100; LD HL,x; LD BC,FF00; CALL INITCHARIO;
    #                             LD HL,codeend; LD DE,datalo; LD BC,datahi; LD A,1; CALL INITMEM
    v.old_start = v.major < 3
    return v
