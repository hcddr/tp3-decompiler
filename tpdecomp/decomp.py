# Erstellt mit Claude Sonnet (Anthropic).
"""Decompiler fuer Turbo-Pascal-3.0-COM-Dateien (CP/M-80).

Aufruf:  python decomp.py PROG.COM [PROG.PAS]

Vorgehen
  1. Kopf (Startcode, INITMEM) lesen -> Code-/Datenbereich
  2. Prozeduren finden (Aufrufziele, Prolog, Parameter, Epilog)
  3. Jeden Rumpf mit der symbolischen Maschine (machine.py) in "Items" zerlegen
  4. Items zu Pascal-Anweisungen strukturieren (if/while/repeat/for/case/goto)
  5. Variablen, Typen und Speicherlayout rekonstruieren (die Datenadressen sind
     nach den Deklarationen absteigend vergeben -> Groessen aus den Luecken)
  6. Pascal-Quelltext ausgeben
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine import Machine, Fail, S16, FIBS
from z80dis import fmt
from version import detect

BASE = 0x8F77            # obere Grenze (exklusiv) des Variablenbereichs bei Datenende 8FFF
WITHBASE = 0x8F77


class Proc:
    def __init__(self, entry, parent):
        self.entry = entry
        self.parent = parent
        self.children = []
        self.params = []         # [(addr, size)]  in Deklarationsreihenfolge
        self.isfunc = False
        self.isstr = False
        self.isreal = False
        self.strmax = 255
        self.strparams = set()
        self.resaddr = None
        self.ressize = 0
        self.aminus = False
        self.body_start = entry
        self.frame = None        # (low, size) aus PUSHVARS
        self.items = []
        self.end = 0
        self.stmts = None
        self.exit_addr = None
        self.stubs = set()
        self.name = None
        self.locals = {}


class Decompiler:
    def __init__(self, data):
        self.m = bytearray(65536)
        self.m[0x100:0x100 + len(data)] = data
        self.procs = {}
        self.proclist = []
        self.top = []
        self.ver = detect(data)
        self.RTL = self.ver.rtl
        self.topconst = []
        self.analyse_header()

    def w(self, a): return self.m[a] | self.m[a + 1] << 8

    def at(self, a, *bs): return all(self.m[a + i] == x for i, x in enumerate(bs))

    # ------------------------------------------------------------------
    def analyse_header(self):
        """Startcode.
        3.x:     LD SP; LD HL,x; LD BC,FF00; CALL INITCHARIO; LD HL,codeend; LD DE,datalo; LD BC,datahi; LD A,1; CALL INITMEM
        1.x/2.x: LD SP; LD HL,x; LD DE,00B8; LD BC,FF00; CALL INITCHARIO; LD HL,codeend; LD DE,datalo; LD BC,0; CALL INITMEM"""
        m = self.m
        pc = self.w(0x101)
        if m[pc] != 0x31: raise Fail('Startcode unbekannt')
        self.initstart = pc
        if self.ver.old_start:
            if not (m[pc + 3] == 0x21 and m[pc + 6] == 0x11 and m[pc + 9] == 0x01): raise Fail('Startcode 2.x unbekannt')
            self.stackhi = self.w(pc + 4)
            self.codeend = self.w(pc + 16)
            self.datalo = self.w(pc + 19)
            self.datahi = self.stackhi + 0x80
            self.first = pc + 27
        else:
            if not (m[pc + 3] == 0x21 and m[pc + 6] == 0x01): raise Fail('Startcode 3.x unbekannt')
            self.stackhi = self.w(pc + 4)
            self.codeend = self.w(pc + 13)
            self.datalo = self.w(pc + 16)
            self.datahi = self.w(pc + 19)
            self.first = pc + 0x1A

    def isspan(self, a):
        return any(lo <= a < hi for lo, hi in self.skipspans)

    def isdata(self, a):
        return self.datalo <= a <= self.datahi or self.constlo <= a < self.consthi or any(lo <= a < hi for lo, hi in self.skipspans)

    constlo = 0
    topconst = None

    @property
    def topoff(self):
        """Abstand der ersten Variablen unter dem Datenende: TP 1.x/2.x 0x84, TP 3.x 0x88 (durch Probekompilierung ermittelt)."""
        return 0x84 if self.ver.major < 3 else 0x80 + self.reserve
    skipspans = ()
    reserve = 8                                                                    # Reserve je Prozedur (TP 3: 2 * {$W n})
    consthi = 0

    # ------------------------------------------------------------------
    def run(self):
        m = self.m
        pc = self.first
        if m[pc] == 0xC3:
            self.main_start = self.w(pc + 1)
            pc += 3
        else:
            self.main_start = pc
        self.code_first = pc
        self.find_consts(pc)
        self.mach = Machine(m, self.isdata, self.procs, self.ver); self.mach.extlo = self.datahi; self.mach.isspan = self.isspan
        p = self.const_end
        while p < self.main_start:
            d = self.data_jump(p)
            if d is not None:
                self.skipspans = tuple(self.skipspans) + ((p + 3, d),); p = d; continue
            if p not in self.calltargets and self.is_dead_proc(p):          # nicht aufgerufene Prozedur (beginnt mit Code, endet mit RET vor der naechsten Prozedur)
                self.calltargets = set(self.calltargets) | {p}
            if m[p] == 0xC9 and p not in self.calltargets and self.procs and any(q.end == p for q in self.proclist) and self.is_item_boundary(self.proclist[-1].items, p - 1) is False:
                self.calltargets = set(self.calltargets) | {p}                   # nicht aufgerufene leere Prozedur (ein einzelnes RET hinter einer Prozedur)
            if p not in self.calltargets:                       # eingebettete Konstanten bis zur naechsten Prozedur
                nx = min([c for c in self.calltargets if p < c < self.main_start] or [self.main_start])
                self.skipspans = tuple(self.skipspans) + ((p, nx),); self.topconst.append((p, nx)); p = nx; continue
            pr = self.parse_proc(p, None)
            self.top.append(pr)
            p = pr.end
        self.parse_main()
        self.aminus_any = any(p.aminus for p in self.proclist)
        return self

    def rtl_at(self, a):
        return self.RTL.get(self.w(a + 1)) if self.m[a] == 0xCD else None

    def is_dead_proc(self, p):
        """Nicht aufgerufene Prozedur/Funktion (Unterprogramm, das der Quelltext nie benutzt).  Erkennung ohne Aufrufer:
        * Prozedur mit Parametern:  POP IY (FD E1) ... und bis zur naechsten bekannten Prozedur steht als letzter Befehl ein RET
        * Funktion ohne Parameter, deren Rumpf mit CALL <RTL> / LD HL,nn beginnt, auf RET endet
        Eingebettete Daten beginnen dagegen nicht mit einem plausiblen Prozedurprolog."""
        m = self.m
        nx = min([c for c in self.calltargets if p < c < self.main_start] or [self.main_start])
        if nx - p < 4 or m[nx - 1] != 0xC9: return False
        if self.at(p, 0xFD, 0xE1): return self.plausible_code(p, nx)           # Parameterprolog
        if m[p] == 0xCD and self.w(p + 1) in self.RTL and self.RTL[self.w(p + 1)] in ('MEMAVAIL', 'MAXAVAIL'): return True
        if m[p] == 0x21 and self.plausible_code(p, nx): return True             # LD HL,nn ...: Funktion ohne Parameter (z.B. Real-Ergebnis)
        return False

    def addr_use(self, t):
        """Wird t als Prozedurzeiger benutzt, also LD HL,t gefolgt von LD (var),HL oder PUSH HL (nicht Teil eines String-/Datenliterals)?"""
        m = self.m
        for a in range(self.first, self.codeend - 3):
            if m[a] == 0x21 and self.w(a + 1) == t and (m[a + 3] == 0x22 or m[a + 3] == 0xE5) and self.isdata_ref(a):
                return True
        return False

    def isdata_ref(self, a):
        return not any(lo <= a < hi for lo, hi in self.skipspans)

    def plausible_code(self, p, end):
        """Laesst sich [p, end) linear als Z80-Code zerlegen, ohne dass undefinierte Befehle vorkommen, und endet auf RET?"""
        from z80dis import dis
        a = p
        while a < end:
            n, t, tg, k = dis(self.m, a)
            if t.startswith('DB ') or n <= 0: return False
            a += n
        return a == end

    def data_jump(self, p):
        """JP vorwaerts, hinter dem keine aufgerufene Prozedur beginnt: eingebettete Daten."""
        m = self.m
        if m[p] == 0xC3 and self.w(p + 1) > p + 3 and p not in self.calltargets:
            t = self.w(p + 1)
            if not any(p + 3 <= c < t for c in self.calltargets):
                return t
        return None

    def find_consts(self, pc):
        """Typisierte Konstanten liegen vor der ersten Prozedur im Code."""
        m = self.m
        targets = set()
        p = pc
        # Alle CALL-Ziele im Bereich [pc, codeend) die vor main_start liegen
        q = self.main_start
        # Konstantenende = kleinstes Aufrufziel im Bereich
        for a in range(pc, self.codeend):
            if m[a] == 0xCD:
                t = self.w(a + 1)
                if pc <= t < self.main_start and t not in self.RTL:
                    targets.add(t)
        self.calltargets = set(t for a in range(pc, self.codeend) if m[a] == 0xCD
                               for t in [self.w(a + 1)] if pc <= t < self.codeend)
        self.const_end = min(targets) if targets else self.main_start
        # Prozeduren, die nur ueber ihre Adresse benutzt werden (addr(p), Prozedurzeiger): LD HL,nn auf einen Code-Anfang hinter einem RET
        cand = set()
        for a_ in range(pc, self.codeend - 2):
            if m[a_] == 0x21 and ((m[a_ + 3] == 0x22 and self.w(a_ + 4) >= self.datalo) or (m[a_ + 3] == 0xE5 and self.w(a_ + 1) > self.const_end and self.w(a_ + 1) < self.main_start and (m[self.w(a_ + 1) - 1] in (0xC9, 0x3A) or (self.w(a_ + 1) - 3 >= self.first and m[self.w(a_ + 1) - 3] == 0xC3 and self.w(self.w(a_ + 1) - 2) > self.w(a_ + 1) and m[self.w(self.w(a_ + 1) - 2) - 1] == 0xC9))) or (m[a_ + 3] == 0x22 and self.w(a_ + 4) >= self.datalo)):
                t_ = self.w(a_ + 1)
                if self.const_end < t_ < self.main_start and t_ not in self.calltargets and t_ not in self.RTL and (m[t_ - 1] == 0xC9 or (m[t_ - 3] == 0xC3 and self.w(t_ - 2) > t_) or self.at(t_ - 3, 0xC3)) and t_ not in self.RTL:
                    cand.add(t_)
        cand = set(c for c in cand if c in self.calltargets or m[c - 1] == 0xC9 or self.at(c - 3, 0xC3))
        if cand:
            allt = sorted(self.calltargets | cand | {self.main_start})
            for t_ in sorted(cand):
                nx_ = min(c for c in allt if c > t_)
                if nx_ - t_ >= 2 and m[nx_ - 1] == 0xC9 and self.plausible_code(t_, nx_) and self.addr_use(t_):
                    self.calltargets = set(self.calltargets) | {t_}
        # Aufrufe aus Prozeduren heraus auf noch spaetere Prozeduren: nur Mindestwert zaehlt
        if self.const_end > pc:
            self.constlo = pc
            self.consthi = self.const_end
            # Am Ende des Konstantenbereichs kann Code stehen (Prozedur, die nicht aufgerufen wird): hinter fuehrenden Pascal-Strings abschneiden
            t = pc
            while t < self.consthi and 0 < m[t] and t + 1 + m[t] <= self.consthi and all(32 <= b < 127 for b in m[t + 1:t + 1 + m[t]]): t += 1 + m[t]
            if pc < t < self.consthi and m[self.consthi - 1] == 0xC9 and m[t] in (0xCD, 0x21, 0x2A, 0x3A, 0x01, 0x11, 0xFD, 0xE1, 0xC5, 0xD5, 0xE5, 0xAF, 0x3E, 0x06):
                self.consthi = t
                self.const_end = t                                  # ab hier beginnt (nicht aufgerufener) Code: als Prozedur parsen
            else:
                # Nicht aufgerufene MEMAVAIL-/MAXAVAIL-Hilfen (CALL MEMAVAIL; LD (nn),HL; LD HL,(nn); RET) am Ende des Bereichs: Konstanten enden davor
                st = None
                for a in range(self.consthi - 1, pc, -1):
                    if m[a] == 0xCD and self.RTL.get(self.w(a + 1)) in ('MEMAVAIL', 'MAXAVAIL') and m[a + 3] == 0x22 and m[a + 6] == 0x2A and m[a + 9] == 0xC9:
                        st = a
                    elif st is not None and m[a] != 0xC9: break
                    elif st is not None and m[a] == 0xC9: continue
                if st is not None and st > pc:
                    # Funktionen enden teils mit zwei RET (Real-Ergebnis); ein einzelnes C9 direkt vor dem Code gehoert nicht zu den Konstanten
                    self.consthi = st
                    self.const_end = st
        else:
            self.constlo = self.consthi = 0

    # ------------------------------------------------------------------
    def parse_proc(self, pc, parent):
        m = self.m
        pr = Proc(pc, parent)
        self.procs[pc] = pr
        self.proclist.append(pr)
        if parent: parent.children.append(pr)
        q = pc
        body = pc
        if m[pc] == 0xC3 and self.w(pc + 1) > pc:       # JP body  -> verschachtelte Prozeduren
            body = self.w(pc + 1)
            q = pc + 3
            while q < body:
                d = self.data_jump(q)
                if d is not None:
                    self.skipspans = tuple(self.skipspans) + ((q + 3, d),); q = d; continue
                if q not in self.calltargets:               # eingebettete Konstanten bis zur naechsten Unterprozedur
                    nx = min([c for c in self.calltargets if q < c < body] or [body])
                    self.skipspans = tuple(self.skipspans) + ((q, nx),); q = nx; continue
                c = self.parse_proc(q, pr)
                q = c.end
        pr.body_start = body
        p = body
        # PUSHVARS-Prolog ({$A-})
        if m[p] == 0x01 and m[p + 3] == 0x21 and self.at(p + 6, 0xCD, 0x08, 0x05):
            pr.aminus = True
            pr.frame = (self.w(p + 4), self.w(p + 1))
            p += 9
        # Parameter
        if self.at(p, 0xFD, 0xE1):
            p += 2
            while not self.at(p, 0xFD, 0xE5):
                if self.at(p, 0xE1, 0x7D, 0x32):
                    pr.params.append((self.w(p + 3), 1)); p += 5
                elif self.at(p, 0xE1, 0xD1, 0xC1, 0xD9, 0x21) and self.rtl_at(p + 7) == 'STOREREAL':
                    pr.params.append((self.w(p + 5), 6)); p += 10                    # Real-Wertparameter
                elif self.at(p, 0x01) and self.at(p + 3, 0x21) and self.rtl_at(p + 6) == 'STORESET':
                    pr.params.append((self.w(p + 4), self.w(p + 1))); p += 9              # Set-Wertparameter
                elif self.at(p, 0xE1, 0x22):
                    pr.params.append((self.w(p + 2), 2)); p += 4
                elif self.at(p, 0x06) and self.at(p + 2, 0x21) and self.rtl_at(p + 5) == 'STORESTRING':
                    pr.params.append((self.w(p + 3), m[p + 1] + 1)); pr.strparams.add(self.w(p + 3)); p += 8      # String-Wertparameter
                elif self.at(p, 0xE1, 0x11) and self.at(p + 4, 0x01) and self.at(p + 7, 0xED, 0xB0):
                    pr.params.append((self.w(p + 2), self.w(p + 5))); p += 9      # Blockparameter (Wert), Groesse = n
                else:
                    raise Fail('Parameter bei %04X' % p)
            p += 2
            pr.params.reverse()
        pr.items_start = p
        # Items bis zum Ende; Funktionsergebnis wird spaeter anhand des Epilogs erkannt
        items = []
        mach = Machine(m, self.isdata, self.procs, self.ver); mach.extlo = self.datahi; mach.isspan = self.isspan
        # Handgeschriebener Maschinencode als ganzer Prozedurrumpf (inline(...) mit eigenen RET): Rumpf = Bytes bis zum RET vor der naechsten Prozedur
        if m[p] == 0x00 and m[p + 1] in (0x00, 0xF5, 0xC5) and not self.at(p, 0x00, 0xC9):
            nxs = [c for c in self.calltargets if p < c <= self.main_start]
            nx_ = min(nxs) if nxs else self.main_start
            if nx_ - 1 > p + 4 and m[nx_ - 1] == 0xC9 and any(m[q_] == 0xC9 for q_ in range(p, nx_ - 1)):
                items.append(('raw', p, nx_ - 1)); p = nx_ - 1
        while True:
            if self.is_epilog(p, pr):
                break
            if self.at(p, 0xFD, 0xE1, 0x21) and self.rtl_at(p + 5) == 'LOADSTRING' and self.at(p + 8, 0xFD, 0xE5, 0xC9):
                pr.isfunc = True; pr.resaddr = self.w(p + 3); pr.ressize = 256; pr.isstr = True
                # Laenge des Ergebnisstrings: vorangehendes  LD B,n ; LD HL,res ; CALL STORESTRING
                q = p - 8
                if q >= 0 and self.m[q] == 0x06 and self.m[q + 2] == 0x21 and self.w(q + 3) == pr.resaddr and self.rtl_at(q + 5) == 'STORESTRING':
                    pr.strmax = self.m[q + 1]; pr.ressize = pr.strmax + 1
                items.append(('ret', p, p + 11)); p += 11
                break
            it, np_ = mach.item(p)
            if it[0] == 'skip':                       # JR ueber eingebettete Konstanten
                self.skipspans = tuple(self.skipspans) + ((np_, it[3]),)
                items.append(('skip', it[1], it[3]))
                p = it[3]
                continue
            items.append(it)
            p = np_
            if it[0] == 'ret': break
        pr.items = items
        pr.end = p
        # Epilog
        if pr.aminus:
            pr.end = p + 9
        self.finish_epilog(pr, items, p)
        return pr

    def is_epilog(self, p, pr):
        m = self.m
        if not pr.aminus: return False
        if self.at(p, 0x2A) and m[p + 3] == 0xD9 and m[p + 4] == 0x01:
            return True
        if self.at(p, 0x2A) and m[p + 3] == 0x26 and m[p + 4] == 0 and m[p + 5] == 0xD9:
            return True
        return m[p] == 0x01 and m[p + 3] == 0x11 and self.at(p + 6, 0xC3, 0x22, 0x05)

    def finish_epilog(self, pr, items, p):
        m = self.m
        # Funktion?  letzte Befehle vor RET:  LD HL,(res) [LD H,0]
        if pr.aminus:
            q = p
            if m[q] == 0x2A:
                pr.isfunc = True
                pr.resaddr = self.w(q + 1)
                pr.ressize = 1 if m[q + 3] == 0x26 else 2
                pr.exit_addr = q
                pr.end = q + (6 if pr.ressize == 1 else 4) + 9
            else:
                pr.exit_addr = q
                pr.end = q + 9
        else:
            # A+: letztes Item ist 'ret' (Start = Beginn des Epilogs)
            ret = items[-1]
            q = ret[1]
            if m[q] == 0x2A and m[q + 3] == 0xC9:
                pr.isfunc = True; pr.resaddr = self.w(q + 1); pr.ressize = 2
            elif m[q] == 0x2A and m[q + 3] == 0x26 and m[q + 4] == 0 and m[q + 5] == 0xC9:
                pr.isfunc = True; pr.resaddr = self.w(q + 1); pr.ressize = 1
            elif m[q] == 0x21 and self.rtl_at(q + 3) == 'LOADREAL' and m[q + 6] == 0xC9:
                pr.isfunc = True; pr.resaddr = self.w(q + 1); pr.ressize = 6; pr.isreal = True
            pr.exit_addr = q
        return

    def is_item_boundary(self, items, a):
        return any(it[1] == a for it in items)

    # ------------------------------------------------------------------
    def parse_main(self):
        m = self.m
        p = self.main_start
        mach = Machine(m, self.isdata, self.procs, self.ver); mach.extlo = self.datahi; mach.isspan = self.isspan
        items = []
        while p < self.codeend:
            it, np_ = mach.item(p, self.codeend)
            if it[0] == 'skip':
                self.skipspans = tuple(self.skipspans) + ((np_, it[3]),)
                items.append(('skip', it[1], it[3]))
                p = it[3]
                continue
            items.append(it)
            p = np_
        self.main_items = items


def main():
    d = open(sys.argv[1], 'rb').read()
    dc = Decompiler(d).run()
    print('code %04X..%04X data %04X..%04X main %04X' % (dc.code_first, dc.codeend, dc.datalo, dc.datahi, dc.main_start))
    for pr in dc.proclist:
        print('proc %04X params=%s func=%s res=%s A-=%s end=%04X items=%d' % (
            pr.entry, pr.params, pr.isfunc, pr.resaddr, pr.aminus, pr.end, len(pr.items)))
    for it in dc.main_items[:15]:
        print(it)


if __name__ == '__main__':
    main()
