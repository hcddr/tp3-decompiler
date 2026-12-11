# Erstellt mit Claude Sonnet (Anthropic).
"""Kommentiertes Z80-Assemblerlisting eines Turbo-Pascal-COM-Programms (optionale Ausgabe, Option -a/--asm)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z80dis import dis

VERSIONSNAMEN = {'100': 'Turbo Pascal 1.00', '200': 'Turbo Pascal 2.00 (oder 2.01, nicht unterscheidbar)',
                 '201': 'Turbo Pascal 2.01', '300': 'Turbo Pascal 3.00', '301': 'Turbo Pascal 3.01'}


def _const_data_end(dc):
    """Ende der echten Konstantendaten: fuehrende Pascal-Strings (Laengenbyte + druckbare Zeichen) ueberspringen;
    endet der Rest des Bereichs mit RET und beginnt mit einem Code-Opcode, ist er (nicht aufgerufene) Prozedur."""
    m = dc.m; lo, hi = dc.constlo, dc.consthi
    t = lo
    while t < hi and 0 < m[t] and t + 1 + m[t] <= hi and all(32 <= b < 127 for b in m[t + 1:t + 1 + m[t]]):
        t += 1 + m[t]
    if t > lo and t < hi and m[hi - 1] == 0xC9 and m[t] in (0xCD, 0x21, 0x2A, 0x3A, 0x01, 0x11, 0xFD, 0xE1, 0xC5, 0xD5, 0xE5, 0xAF, 0x3E, 0x06):
        return t
    return hi


def _spans(dc):
    """Datenbereiche im Programmteil (typisierte Konstanten, eingebettete Literale), zusammengefasst."""
    sp = [tuple(s) for s in dc.skipspans]
    if dc.consthi > dc.constlo: sp.append((dc.constlo, _const_data_end(dc)))
    sp.sort()
    res = []
    for lo, hi in sp:
        if hi <= lo: continue
        if res and lo <= res[-1][1]: res[-1] = (res[-1][0], max(res[-1][1], hi))
        else: res.append((lo, hi))
    return res


def _db_lines(m, lo, hi, per=8):
    out = []
    for a in range(lo, hi, per):
        ch = m[a:min(a + per, hi)]
        txt = ''.join(chr(b) if 32 <= b < 127 else '.' for b in ch)
        out.append('        DB      %-*s ; %04X  "%s"' % (per * 5 - 1, ','.join('%02XH' % b for b in ch), a, txt))
    return out


def make_listing(dc, filesize, progname='PROG.COM', g=None):
    m = dc.m
    import re
    gv = sorted(g.vars.values(), key=lambda v: v.addr) if g is not None else []
    hidden = getattr(g, 'hidden', set()) if g is not None else set()
    def varat(ad):
        for v in gv:
            if v.addr <= ad < v.addr + max(v.size or 1, 1) and v.addr not in hidden and not getattr(v, 'iscon', False): return v
        return None
    v = dc.ver
    rtl = dc.RTL
    end_file = 0x100 + filesize
    spans = _spans(dc)
    names = {}
    for a, n in rtl.items(): names[a] = n
    for i, pr in enumerate(dc.proclist):
        names[pr.entry] = 'PROC_%04X' % pr.entry
    names[dc.main_start] = 'MAIN'
    names[dc.initstart] = 'START'
    # Erster Durchlauf: Befehle und Sprungziele
    insns = []                       # (addr, kind, payload)
    pc = dc.initstart
    labels = set()
    def inspan(a):
        for lo, hi in spans:
            if lo <= a < hi: return (lo, hi)
        return None
    while pc < dc.codeend:
        s = inspan(pc)
        if s:
            hi = min(s[1], dc.codeend)
            insns.append((pc, 'data', hi)); pc = hi; continue
        n, t, tg, k = dis(m, pc)
        nxt = inspan(pc + 1)
        if nxt and pc + n > nxt[0]:        # Befehl ragt in Datenbereich
            n = nxt[0] - pc; insns.append((pc, 'data', pc + n)); pc += n; continue
        insns.append((pc, 'code', (n, t, tg, k)))
        if tg is not None and dc.initstart <= tg < dc.codeend and tg not in names: labels.add(tg)
        pc += n
    for a in labels: names[a] = 'L_%04X' % a
    # Statistik
    used_rtl = {}
    for a, kind, p in insns:
        if kind == 'code' and p[2] in rtl and p[3] in ('call', 'callc', 'jp'): used_rtl[rtl[p[2]]] = used_rtl.get(rtl[p[2]], 0) + 1
    codesz = dc.codeend - dc.initstart
    datasz = dc.datahi - dc.datalo + 1
    L = []
    A = L.append
    A('; ' + '=' * 74)
    A('; Assemblerlisting (Z80, CP/M-80)  -  erzeugt vom Turbo-Pascal-Decompiler')
    A('; Quelle              : %s' % progname)
    A('; Compiler            : %s  (Kennung "%s")' % (VERSIONSNAMEN.get(v.name, v.name), v.name))
    A('; Dateigroesse        : %d Byte  (Ladeadresse 0100H, Dateiende %04XH)' % (filesize, end_file - 1))
    A('; Runtime-Bibliothek  : 0100H..%04XH  (Sprung/Konfiguration/RTL, hier nicht aufgelistet)' % (dc.initstart - 1))
    A('; Startcode           : %04XH' % dc.initstart)
    A('; Programmcode        : %04XH..%04XH  (%d Byte)' % (dc.code_first, dc.codeend - 1, dc.codeend - dc.code_first))
    if dc.consthi > dc.constlo:
        A('; Typisierte Konst.   : %04XH..%04XH  (%d Byte)' % (dc.constlo, dc.consthi - 1, dc.consthi - dc.constlo))
    A('; Hauptprogramm       : %04XH' % dc.main_start)
    A('; Prozeduren/Funkt.   : %d' % len(dc.proclist))
    A('; Ende des Codes      : %04XH  (naechste freie Adresse %04XH)' % (dc.codeend - 1, dc.codeend))
    A('; Datenbereich        : %04XH..%04XH  (%d Byte)' % (dc.datalo, dc.datahi, datasz))
    A('; Stack-Obergrenze    : %04XH' % dc.stackhi)
    A('; Speicherende (TPA)  : %04XH  (Datenende; Programm belegt %04XH..%04XH)' % (dc.datahi, 0x100, dc.datahi))
    A('; Compilerschalter    : {$A-} in %d Prozedur(en)' % sum(1 for p in dc.proclist if p.aminus))
    if used_rtl:
        A('; Benutzte RTL-Routinen (%d): %s' % (len(used_rtl), ', '.join('%s x%d' % kv for kv in sorted(used_rtl.items()))))
    A('; ' + '=' * 74)
    if gv:
        A('')
        A('; Variablen (Adresse, Groesse, Pascal-Name, Art, Besitzer)')
        A(';   Adresse        Bytes  Name      Art      Bereich')
        for v in gv:
            if v.addr in hidden or getattr(v, 'iscon', False): continue
            sz = v.size or 1
            kind = {'par': 'Parameter', 'res': 'Ergebnis'}.get(v.role, 'Variable')
            own = 'global' if v.owner is None else (v.owner.name or 'PROC_%04X' % v.owner.entry)
            A(';   %04XH-%04XH  %5d  %-9s %-9s %s%s' % (v.addr, v.addr + sz - 1, sz, v.name, kind, own,
                  ('  (%s%s)' % (v.kind, ' VAR' if v.isvar else '')) if v.kind else ''))
    A('')
    A('        ORG     0100H')
    A('        ; 0100H..%04XH: Runtime-Bibliothek (nicht aufgelistet)' % (dc.initstart - 1))
    A('')
    procs = dc.procs
    for a, kind, p in insns:
        if a in procs:
            pr = procs[a]
            A('')
            A('; ' + '-' * 74)
            kindtxt = 'FUNCTION' if pr.isfunc else 'PROCEDURE'
            A('; %s PROC_%04X%s' % (kindtxt, a, '' if pr.parent is None else '   (verschachtelt in PROC_%04X)' % pr.parent.entry))
            if pr.name: A(';   Pascal-Name: %s' % pr.name)
            if pr.params: A(';   Parameter : ' + ', '.join('%04XH(%d)' % ps for ps in pr.params))
            if pr.isfunc: A(';   Ergebnis  : %04XH (%d Byte)' % (pr.resaddr, pr.ressize))
            if pr.aminus: A(';   {$A-}     : PUSHVARS-Rahmen %04XH, %d Byte' % (pr.frame[0], pr.frame[1]) if pr.frame else ';   {$A-}')
            A('; ' + '-' * 74)
        elif a == dc.main_start:
            A(''); A('; ' + '-' * 74); A('; HAUPTPROGRAMM'); A('; ' + '-' * 74)
        elif a == dc.initstart:
            A('; ' + '-' * 74); A('; STARTCODE: SP setzen, INITCHARIO, INITMEM (Code-/Datengrenzen)'); A('; ' + '-' * 74)
        if a in names and (a in labels or a in procs or a in (dc.main_start, dc.initstart)):
            A('%s:' % names[a])
        if kind == 'data':
            L.extend(_db_lines(m, a, p))
        else:
            n, t, tg, k = p
            if tg is not None:
                t = t + (' ' if not t.endswith(',') and t else '') + names.get(tg, '%04XH' % tg)
            hexb = ' '.join('%02X' % m[a + i] for i in range(n))
            cm = ''
            if tg in rtl and k in ('call', 'callc', 'jp'): cm = ' ; RTL: ' + rtl[tg]
            elif tg == 5 and k in ('call', 'callc'): cm = ' ; CP/M BDOS'
            elif tg is not None and tg not in names and not (dc.initstart <= tg < dc.codeend): cm = ' ; extern'
            if gv:
                seen = []
                for h in re.findall(r'(?<![0-9A-Z])([0-9A-F]{4})H', t):
                    v = varat(int(h, 16))
                    if v is not None and v.name not in seen:
                        seen.append(v.name)
                        if int(h, 16) != v.addr: seen[-1] = '%s+%d' % (v.name, int(h, 16) - v.addr)
                if seen: cm += ' ; ' + ', '.join(seen)
            A('        %-26s ; %04X  %-11s%s' % (t, a, hexb, cm))
    if dc.codeend < end_file:
        A('')
        A('; ' + '-' * 74)
        A('; Rest hinter dem Code (%04XH..%04XH, %d Byte): Datenpuffer/Padding' % (dc.codeend, end_file - 1, end_file - dc.codeend))
        A('; ' + '-' * 74)
        A('        ; (nicht aufgelistet)')
    A('')
    A('        ; Datenbereich der Variablen: %04XH..%04XH, Stack bis %04XH' % (dc.datalo, dc.datahi, dc.stackhi))
    A('        END')
    return '\n'.join(L) + '\n'
