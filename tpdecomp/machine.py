# Erstellt mit Claude Sonnet (Anthropic).
"""Symbolische Registermaschine fuer den Z80-Code des Turbo-Pascal-3.0-Compilers.

Der Compiler ist ein Schablonen-Compiler.  Wir fuehren HL, DE und den Stack symbolisch aus; dabei
entstehen Ausdrucksbaeume.  `Machine.item(pc)` liest EINE Anweisung (bzw. ein Kontrollfluss-Element)
und liefert (item, naechste_adresse).

Ausdrucksknoten (Tupel):
  ('k', n)  Konstante            ('adr', n)  Adresse einer Variablen
  ('v', a)  Wort-Variable        ('b', a)    Byte-Variable
  ('ld2', X) ('ld1', X)  Wort/Byte ueber Adresse X lesen
  ('succ', X) ('pred', X) ('adjk', X, k) ('dbl', X)   Adressrechnung / succ / pred
  ('add', L, R)  ('bin', op, L, R)  ('un', op, X)
  ('fn', name, [args])   Funktionsaufruf (name: str = Standard, int = Benutzerfunktion)
  ('sk', bytes) ('sv', X) ('scat', L, R) ('sch', X)    String-Ausdruecke
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z80dis import fmt

FIBS = {0xB8: 'trm', 0xBA: 'kbd', 0xBC: 'lst', 0xBE: 'aux', 0xC0: 'usr', 0xC2: 'con'}
FIBS2 = {0xBB: 'trm', 0xBE: 'kbd', 0xC1: 'lst', 0xC4: 'aux', 0xC7: 'usr'}          # TP 1.x/2.x (durch Probekompilierung)


def fibs_for(major):
    return FIBS2 if major < 3 else FIBS


class Fail(Exception):
    pass


CMPS = {'EQINT': '=', 'NEINT': '<>', 'LSINT': '<', 'LEINT': '<=', 'GTINT': '>', 'GEINT': '>='}
CMPS_STR = {'EQSTRING': '=', 'NESTRING': '<>', 'LSSTRING': '<', 'LESTRING': '<=', 'GTSTRING': '>', 'GESTRING': '>='}
BINCALL = {'MULTINT': '*', 'DIVINT': 'div', 'MODINT': 'mod', 'SHLEFT': 'shl', 'SHRIGHT': 'shr'}
UNHL = {'ABSOLUTEHL': 'abs', 'SQRINT': 'sqr', 'ODDINT': 'odd', 'RANDINT': 'random', 'UPCASE': 'upcase'}
NOARG = {'MEMAVAIL': 'memavail', 'MAXAVAIL': 'maxavail', 'IORESULT': 'ioresult', 'PARAMCOUNT': 'paramcount'}
STMT0 = {'CLRSCR': 'clrscr', 'CLREOL': 'clreol', 'DELLINE': 'delline', 'INSLINE': 'insline',
         'NORMVIDEO': 'normvideo', 'LOWVIDEO': 'lowvideo', 'RANDOMIZE': 'randomize',
         'CRTINIT': 'crtinit', 'CRTEXIT': 'crtexit'}


def S16(v): return v - 65536 if v >= 32768 else v


class State:
    def __init__(self, hl=('k', 0)):
        self.hl = hl
        self.de = ('k', 0)
        self.stack = []
        self.b = None
        self.bc = None
        self.blockcopy = None
        self.real = None
        self.ralt = None

    def push(self, x): self.stack.append(x)

    def pop(self):
        if not self.stack: raise Fail('stack leer')
        return self.stack.pop()


class Machine:
    def __init__(self, mem, isdata, procs, ver=None):
        if ver is None:
            from version import RTL_BY_VERSION, SYM_BY_VERSION
            class _V: pass
            ver = _V(); ver.rtl = RTL_BY_VERSION['300']; ver.halt = 0x20D4
        self.ver = ver
        self.RTL = ver.rtl
        self.HALT = ver.halt
        self.m = mem
        self.isdata = isdata        # Funktion: Adresse -> bool
        self.procs = procs          # Einsprungadresse -> Proc
        self.isspan = lambda a: False   # liegt a in einem uebersprungenen Datenbereich (Literal im Code)?
        self.extlo = None           # erste Adresse hinter dem Programmcode
        self.carry = None           # HL, das ueber PrepOutput/PrepInput erhalten bleibt

    # ---- Byte-Zugriff
    def b(self, a): return self.m[a & 0xFFFF]
    def w(self, a): return self.m[a & 0xFFFF] | self.m[(a + 1) & 0xFFFF] << 8

    def at(self, a, *bs):
        return all(self.m[(a + i) & 0xFFFF] == x for i, x in enumerate(bs))

    def rtl(self, a):
        if self.b(a) != 0xCD: return None
        return self.RTL.get(self.w(a + 1))

    # ------------------------------------------------------------------
    insn_ok = True

    def item(self, pc, limit=0xFFFF):
        st = self.carry if self.carry is not None else State()
        self.carry = None
        start = pc
        n = 0
        while pc < limit and n < 400:
            n += 1
            r = self.special(st, pc)
            if r is not None:
                it, npc = r
                if it is not None and it[0] == 'rawspan':
                    return ('raw', start, npc), npc
                if it is not None:
                    return (it[0], start, npc) + it[1:], npc
                pc = npc
                continue
            try: pc = self.generic(st, pc)
            except Fail:
                if pc != start or st.stack or self.insn_ok is False: raise
                q = pc                                                     # unbekannter Befehl am Itemanfang: handgeschriebener Block bis zum naechsten NOP
                while q < pc + 400 and q < limit and self.b(q) != 0x00 and self.b(q) != 0xC9: q += self.insn_len(q)
                if q > pc and q < limit and self.b(q) == 0x00: return ('raw', start, q + 1), q + 1
                raise
        raise Fail('kein Item bei %04X' % start)

    # ------------------------------------------------------------------
    def inline_tail(self, pos):
        """Hinter einem Aufruf ausserhalb des Programms (BIOS): Auswertung von A/Carry (LD HL,(nn); LD (HL),A; JR cc,..; LD HL,nn; LD (HL),n)
        gehoert noch zum Inline-Block.  Gibt das Ende des Blocks zurueck."""
        p = pos
        while p - pos < 24:
            op = self.b(p)
            if op in (0x2A, 0x32, 0x22, 0x3A): p += 3
            elif op in (0x77, 0x6F, 0x7D): p += 1
            elif op in (0x30, 0x38, 0x20, 0x28):
                t = p + 2 + (self.b(p + 1) - 256 if self.b(p + 1) >= 128 else self.b(p + 1))
                if p + 2 < t <= p + 14: return t
                return pos
            else: break
        return pos

    def insn_len(self, pc):
        from z80dis import dis
        return dis(self.m, pc)[0]

    def handcode(self, pc):
        """Beginnt hier handgeschriebener Code? Erkennbar an Befehlen, die der TP-Compiler nie erzeugt: IN/OUT, Blockbefehle (INI/OUTI/LDIR ohne Muster),
        LD A,(nn) / LD C,A / LD B,H hintereinander."""
        b0 = self.b(pc)
        if b0 == 0xED and self.b(pc + 1) in (0xA2, 0xA3, 0xAA, 0xAB, 0xB2, 0xB3, 0xBA, 0xBB, 0x69, 0x41, 0x49, 0x51, 0x59, 0x61, 0x79, 0x40, 0x48, 0x50, 0x58, 0x60, 0x78): return True
        if b0 in (0xDB, 0xD3): return True                                       # IN A,(n) / OUT (n),A
        if b0 == 0x3A and self.b(pc + 3) == 0x4F and self.b(pc + 4) in (0x44, 0x06, 0x47): return True      # LD A,(nn); LD C,A; LD B,..
        return False

    def special(self, st, pc):
        b0 = self.b(pc)
        if b0 == 0x21 and self.b(pc + 3) == 0xE5 and not st.stack:                    # LD HL,ret; PUSH HL; ...; JP (HL); ret: -> Inline
            t = self.w(pc + 1)
            if pc + 4 < t <= pc + 40 and self.b(t - 1) == 0xE9:
                return ('rawspan',), self.inline_tail(t)
        if b0 == 0x00 and not st.stack:                                             # NOP ... JP (HL): handgeschriebener inline-Block
            for k in range(1, 16):
                if self.b(pc + k) == 0xE9: return ('rawspan',), pc + k + 1
                if self.b(pc + k) in (0xC9, 0xCD, 0xC3): break
        if not st.stack and self.handcode(pc):                                      # handgeschriebener Code (Port-E/A, Blockbefehle): bis zum RET als Inline-Block
            q = pc
            while q < pc + 4096 and self.b(q) != 0xC9:
                if self.b(q) == 0xC3 and self.w(q + 1) > q and not self.handcode(q): break          # JP vorwaerts aus dem Block: Block endet davor
                if self.b(q) == 0xCD and self.RTL.get(self.w(q + 1)) is not None and self.RTL.get(self.w(q + 1)) not in ('HEXW', 'HEXB', 'TOUPPER'): break      # RTL-Aufruf: Block endet davor
                if self.b(q) == 0x2A and self.b(q + 3) == 0x23 and self.at(q + 4, 0xD1, 0x1B, 0xC3): break      # LD HL,(var); INC HL; POP DE; DEC DE; JP: Schleifenende (forend)
                n_ = self.insn_len(q)
                q += n_
            if q > pc and self.b(q) in (0xC9, 0xC3, 0xCD, 0xD1, 0xE1, 0x2A, 0x3A, 0x21, 0x23, 0x1B): return ('rawspan',), q
        if self.at(pc, 0xCB, 0x45, 0xCA):
            return ('cj', st.hl, self.w(pc + 3)), pc + 5
        if st.blockcopy is not None:
            src, dst, n = st.blockcopy
            return ('blockcopy', src, dst, n), pc
        if b0 == 0x22:
            return ('assign', ('var', self.w(pc + 1), 2), st.hl), pc + 3
        if self.at(pc, 0x7D, 0x32):
            return ('assign', ('var', self.w(pc + 2), 1), st.hl), pc + 4
        if self.at(pc, 0xEB, 0xE1, 0x73):
            addr = st.pop()
            if self.at(pc + 3, 0x23, 0x72):
                return ('assign', ('ind', addr, 2), st.hl), pc + 5
            return ('assign', ('ind', addr, 1), st.hl), pc + 3
        if b0 == 0x73:                                   # LD (HL),E [INC HL; LD (HL),D]  (Adresse in HL, Wert in DE)
            if self.at(pc + 1, 0x23, 0x72):
                return ('assign', ('ind', st.hl, 2), st.de), pc + 3
            return ('assign', ('ind', st.hl, 1), st.de), pc + 1
        # FOR-Kopf
        if self.rtl(pc) in ('FORTO', 'FORDOWNTO'):
            down = self.rtl(pc) == 'FORDOWNTO'
            q = pc + 3
            if not self.at(q, 0x7A, 0xB3, 0xCA): raise Fail('for')
            end = self.w(q + 3)
            top = q
            q += 5
            if not self.at(q, 0xD5): raise Fail('for')
            q += 1
            if self.b(q) == 0x22:
                var = ('var', self.w(q + 1), 2); q += 3
            elif self.at(q, 0x7D, 0x32):
                var = ('var', self.w(q + 2), 1); q += 4
            else:
                raise Fail('for var')
            return ('forhead', var, st.de, st.hl, down, top, end), q
        # FOR-Ende
        if self.b(pc) == 0x2A:
            q = pc + 3
            if self.at(q, 0x26, 0x00): q += 2
            if self.b(q) in (0x23, 0x2B) and self.at(q + 1, 0xD1, 0x1B, 0xC3):
                return ('forend', self.w(q + 4), self.b(q) == 0x2B), q + 6
        # CASE-Bereichstest lo..hi:  [ADD HL,DE; ADD HL,BC;] LD DE,lo; LD BC,n; OR A; SBC HL,DE; OR A; SBC HL,BC; JP NC,next
        rs = 2 if self.at(pc, 0x19, 0x09) else (1 if self.at(pc, 0x19, 0x11) and self.at(pc + 4, 0x01) else 0)
        q = pc + rs
        if self.at(q, 0x11) and self.at(q + 3, 0x01) and self.at(q + 6, 0xB7, 0xED, 0x52, 0xB7, 0xED, 0x42) and self.b(q + 12) in (0xD2, 0xDA):
            lo = self.w(q + 1); n = self.w(q + 4)
            return ('case', None if rs else st.hl, ('r', lo, (lo + n - 1) & 0xFFFF), self.b(q + 12) == 0xD2, self.w(q + 13), bool(rs)), q + 15
        # CASE-Tests
        if self.at(pc, 0x11) and self.at(pc + 3, 0xB7, 0xED, 0x52) and self.b(pc + 6) in (0xC2, 0xCA):
            return ('case', st.hl, S16(self.w(pc + 1)), self.b(pc + 6) == 0xC2, self.w(pc + 7), False), pc + 9
        if self.at(pc, 0x19, 0x09, 0x11) and self.at(pc + 5, 0xB7, 0xED, 0x52) and self.b(pc + 8) in (0xC2, 0xCA):
            return ('case', None, S16(self.w(pc + 3)), self.b(pc + 8) == 0xC2, self.w(pc + 9), True), pc + 11
        if self.at(pc, 0x19, 0x11) and self.at(pc + 4, 0xB7, 0xED, 0x52) and self.b(pc + 7) in (0xC2, 0xCA):
            return ('case', None, S16(self.w(pc + 2)), self.b(pc + 7) == 0xC2, self.w(pc + 8), True), pc + 10
        # Stub: POP HL ; JP t
        if b0 == 0xE1 and not st.stack:
            q = pc; k = 0
            while self.b(q) == 0xE1: q += 1; k += 1
            if self.b(q) == 0xC3:
                return ('stub', k, self.w(q + 1)), q + 3
        if b0 == 0xC3:
            t = self.w(pc + 1)
            if t == self.HALT: return ('halt',), pc + 3
            return ('jp', t), pc + 3
        if b0 == 0xC9:
            return ('ret',), pc + 1
        if b0 == 0x18 and not st.stack and (self.b(pc + 1) < 0x80) and self.b(pc + 1) > 0:   # JR vorwaerts ueber Konstanten
            return ('skip', pc + 2 + self.b(pc + 1)), pc + 2
        if b0 == 0xCD:
            return self.call(st, pc)
        return None

    # ------------------------------------------------------------------
    def generic(self, st, pc):
        b0 = self.b(pc)
        if b0 == 0x21 and self.at(pc + 3, 0x11) and self.at(pc + 6, 0x01) and self.b(pc + 9) == 0xD9:
            st.real = ('rk', self.w(pc + 1), self.w(pc + 4), self.w(pc + 7)); st.ralt = st.real
            return pc + 10
        if b0 == 0x21 and self.at(pc + 3, 0x11) and self.at(pc + 6, 0x01) and self.at(pc + 9, 0xC5, 0xD5, 0xE5):      # Real-Konstante, dann gleich gesichert (PUSH BC,DE,HL)
            st.real = ('rk', self.w(pc + 1), self.w(pc + 4), self.w(pc + 7)); st.ralt = st.real
            st.push(('rsave', st.real)); return pc + 12
        if self.at(pc, 0xC5, 0xD5, 0xE5): st.push(('rsave', st.real)); return pc + 3
        if b0 == 0x11 and self.at(pc + 3, 0x01) and self.at(pc + 6, 0xED, 0xB0):      # Blockkopie: HL=Quelle DE=Ziel BC=n
            src = st.hl
            if src[0] == 'adr' and self.isspan(src[1]):
                src = ('lit', bytes(self.m[src[1]:src[1] + self.w(pc + 4)]))        # eingebettetes Literal im Code
            st.blockcopy = (src, ('k', self.w(pc + 1)) if not self.isdata(self.w(pc + 1)) else ('adr', self.w(pc + 1)),
                            self.w(pc + 4))
            return pc + 8
        if self.at(pc, 0xD1, 0x01) and self.at(pc + 4, 0xED, 0xB0):          # POP DE ; LD BC,n ; LDIR
            st.blockcopy = (st.hl, st.pop(), self.w(pc + 2))
            return pc + 6
        if self.at(pc, 0xD9, 0xE1, 0xD1, 0xC1):
            st.ralt = st.real; x = st.pop(); st.real = x[1]; return pc + 4
        if self.at(pc, 0xE1, 0xD1, 0xC1) and st.stack and st.stack[-1][0] == 'rsave' and self.rtl(pc + 3) is not None:       # Real-Konstante rechts: erst Konstante geladen, dann links vom Stack zurueck (ohne EXX davor)
            st.ralt = st.real; x = st.pop(); st.real = x[1]; return pc + 3
        if b0 == 0xD9: st.ralt = st.real; return pc + 1
        if self.at(pc, 0x78, 0xEE, 0x80, 0x47): st.real = ('rfn', 'neg', [st.real]); return pc + 4
        if self.at(pc, 0xCB, 0xB8): st.real = ('rfn', 'abs', [st.real]); return pc + 2
        if self.at(pc, 0x6C, 0x26, 0x00): st.hl = ('fn', 'hi', [st.hl]); return pc + 3
        if self.at(pc, 0x7D, 0x6C, 0x67): st.hl = ('fn', 'swap', [st.hl]); return pc + 3
        if self.at(pc, 0x44, 0x4D): st.bc = st.hl; return pc + 2
        if b0 == 0x01: st.bc = ('k', self.w(pc + 1)); return pc + 3
        if self.at(pc, 0xED, 0x4B): st.bc = ('v', self.w(pc + 2)); return pc + 4          # LD BC,(nn)
        if b0 == 0x21:
            n = self.w(pc + 1)
            st.hl = ('adr', n) if self.isdata(n) else ('k', n)
            return pc + 3
        if b0 == 0x2A:
            a = self.w(pc + 1)
            if self.at(pc + 3, 0x26, 0x00):
                st.hl = ('b', a); return pc + 5
            st.hl = ('v', a); return pc + 3
        if b0 == 0xC1:                                                       # POP BC
            st.bc = st.pop(); st.bcpop = (pc, self.b(pc - 1) == 0xEB or self.b(pc - 1) == 0xE5); return pc + 1
        if b0 == 0xE5: st.push(st.hl); return pc + 1
        if b0 == 0xD1: st.de = st.pop(); return pc + 1
        if b0 == 0xE1: st.hl = st.pop(); return pc + 1
        if b0 == 0xEB: st.hl, st.de = st.de, st.hl; return pc + 1
        if b0 == 0x11:
            n = self.w(pc + 1)
            if self.at(pc + 3, 0x19):
                st.hl = ('adjk', st.hl, S16(n)); return pc + 4
            st.de = ('adr', n) if self.isdata(n) else ('k', n)
            return pc + 3
        if b0 == 0x23: st.hl = ('succ', st.hl); return pc + 1
        if b0 == 0x2B: st.hl = ('pred', st.hl); return pc + 1
        if b0 == 0x29: st.hl = ('dbl', st.hl); return pc + 1
        if self.at(pc, 0x5D, 0x54): st.de = st.hl; return pc + 2          # LD E,L ; LD D,H
        if b0 == 0x19: st.hl = ('add', st.de, st.hl); return pc + 1
        if self.at(pc, 0xEB, 0xB7, 0xED, 0x52):
            st.hl = ('bin', '-', st.de, st.hl); return pc + 4
        if self.at(pc, 0xB7, 0xED, 0x52):                # nach EX DE,HL: HL=links, DE=rechts
            st.hl = ('bin', '-', st.hl, st.de); return pc + 3
        if self.at(pc, 0x5E, 0x23, 0x56, 0xEB): st.hl = ('ld2', st.hl); return pc + 4
        if self.at(pc, 0x6E, 0x26, 0x00): st.hl = ('ld1', st.hl); return pc + 3
        if self.at(pc, 0x7D, 0xEE, 0x01, 0x6F): st.hl = ('un', 'not', st.hl); return pc + 4
        if self.at(pc, 0x7D, 0x2F, 0x6F, 0x7C, 0x2F, 0x67, 0x23): st.hl = ('un', 'neg', st.hl); return pc + 7
        if self.at(pc, 0x7D, 0x2F, 0x6F, 0x7C, 0x2F, 0x67): st.hl = ('un', 'not16', st.hl); return pc + 6
        for seq, op in ((bytes([0x7D, 0xA3, 0x6F]), 'and'), (bytes([0x7D, 0xB3, 0x6F]), 'or'),
                        (bytes([0x7D, 0xAB, 0x6F]), 'xor'),
                        (bytes([0x7C, 0xA2, 0x67, 0x7D, 0xA3, 0x6F]), 'and16'),
                        (bytes([0x7C, 0xB2, 0x67, 0x7D, 0xB3, 0x6F]), 'or16'),
                        (bytes([0x7C, 0xAA, 0x67, 0x7D, 0xAB, 0x6F]), 'xor16')):
            if self.at(pc, *seq):
                st.hl = ('bin', op, st.de, st.hl); return pc + len(seq)
        if self.at(pc, 0x65, 0x2E, 0x01, 0xE5):                          # Zeichen -> String (Laenge 1)
            st.push(('sch', st.hl)); return pc + 4
        if b0 == 0x06: st.b = self.b(pc + 1); return pc + 2               # LD B,n
        if b0 == 0x7D: return pc + 1                                      # LD A,L
        raise Fail('generic %04X: %s' % (pc, fmt(self.m, pc)[1]))

    # ------------------------------------------------------------------
    def call(self, st, pc):
        t = self.w(pc + 1)
        nm = self.RTL.get(t)
        npc = pc + 3
        if t == 0x00A0:
            st.hl = ('fn', 'keypressed', []); return None, npc
        if t == 0x0005 and nm is None:                                    # BDOS-Aufruf: BC=Funktion, DE=Parameter
            bargs = [st.bc, st.de] if self.b(pc - 1) == 0xC1 and self.b(pc - 2) != 0xE5 else [st.bc]      # POP BC direkt nach PUSH HL: kein 2. Argument
            if self.at(npc, 0x6F, 0x26, 0x00):
                st.hl = ('fn', 'bdos', bargs); return None, npc + 3
            if self.at(npc, 0x6F):
                st.hl = ('fn', 'bdos', bargs); return None, npc + 1
            if self.b(npc) in (0x22, 0x2A, 0xE5):          # Ergebnis (HL, 16 Bit) wird gleich weiterverwendet: bdoshl
                st.hl = ('fn', 'bdoshl', bargs); return None, npc
            return ('fcall', 'bdos', bargs, None), npc
        if nm is None:
            pr = self.procs.get(t)
            if pr is None:
                if self.extlo is not None and t >= self.extlo: return ('rawspan',), self.inline_tail(npc)   # Ziel ausserhalb des Programms (BIOS): Inline-Code
                raise Fail('call %04X' % t)
            args = [st.pop() for _ in range(len(pr.params))][::-1]
            if pr.isfunc and pr.isreal:
                st.real = ('rcall', t, args); return None, npc
            if pr.isfunc and pr.isstr:
                st.push(('sfn', t, args)); return None, npc
            if pr.isfunc:
                st.hl = ('fn', t, args); return None, npc
            return ('pcall', t, args), npc
        if nm in CMPS: st.hl = ('bin', CMPS[nm], st.de, st.hl); return None, npc
        if nm in CMPS_STR:
            r = st.pop(); l = st.pop(); st.hl = ('bin', CMPS_STR[nm], l, r); return None, npc
        if nm in BINCALL: st.hl = ('bin', BINCALL[nm], st.de, st.hl); return None, npc
        if nm in UNHL: st.hl = ('fn', UNHL[nm], [st.hl]); return None, npc
        if nm in NOARG: st.hl = ('fn', NOARG[nm], []); return None, npc
        if nm == 'LOADSTRING': st.push(('sv', st.hl)); return None, npc
        if nm == 'LOADCHARARR': st.push(('sv', st.hl, st.b)); return None, npc          # Char-Array (B Bytes) als String
        if nm == 'LOADCSTRING':
            n = self.b(npc)
            st.push(('sk', bytes(self.m[npc + 1:npc + 1 + n]))); return None, npc + 1 + n
        if nm == 'CONCAT':
            r = st.pop(); l = st.pop(); st.push(('scat', l, r)); return None, npc
        if nm == 'CHARTOSTR':
            s = st.pop(); c = st.pop(); st.push(('sch', c)); st.push(s); return None, npc
        if nm == 'STRTOCHAR':
            s = st.pop(); st.hl = ('fn', 'strtochar', [s]); return None, npc
        if nm == 'LENGTH':
            s = st.pop(); st.hl = ('fn', 'length', [s]); return None, npc
        if nm == 'POS':
            s = st.pop(); c = st.pop(); st.hl = ('fn', 'pos', [c, s]); return None, npc
        if nm == 'COPY':
            n = st.hl; a = st.pop(); s = st.pop(); st.push(('sfn', 'copy', [s, a, n])); return None, npc
        if nm in STMT0: return ('call0', STMT0[nm]), npc
        if nm == 'GOTOXY': return ('call', 'gotoxy', [st.pop(), st.hl]), npc
        if nm == 'DELAY': return ('call', 'delay', [st.hl]), npc
        if nm == 'FILLCHAR':
            c = st.hl; n = st.pop(); a = st.pop(); return ('call', 'fillchar', [a, n, c]), npc
        if nm == 'PREPOUTPUT':
            self.carry = st; return ('wbegin', 'con', None), npc
        if nm == 'PREPOUTTEXT':
            if self.at(npc, 0x21) and self.rtl(npc + 3) == 'WRITEFO': return ('fobegin', st.hl), npc          # TP 2.x: typisierte Datei schreiben (PREPOUTTEXT; LD HL,var; CALL WRITEFO)
            return ('wbegin', 'file', st.hl), npc
        if nm == 'PREPINPUT':
            self.carry = st; return ('rbegin', 'con', False, None), npc
        if nm == 'PREPINPLINE':
            if st.hl[0] == 'k' and st.hl[1] in fibs_for(self.ver.major):                      # read(kbd,..): aeltere Compilerfassung ruft PrepInpLine
                return ('rbegin', 'file', False, st.hl), npc
            self.carry = st; return ('rbegin', 'con', True, None), npc
        if nm == 'PREPINPTEXT':
            if self.at(npc, 0x21) and self.rtl(npc + 3) == 'READFO': return ('fobegin', st.hl), npc            # TP 2.x: typisierte Datei lesen
            return ('rbegin', 'file', False, st.hl), npc
        if nm == 'WRITEINT':
            w = st.hl; v = st.pop(); return ('warg', 'int', v, w), npc
        if nm == 'WRITECHAR': return ('warg', 'char', st.hl, None), npc
        if nm == 'WRITEBOOL':
            w = st.hl; v = st.pop(); return ('warg', 'bool', v, w), npc
        if nm == 'WRITESTRING':
            s = st.pop(); return ('warg', 'str', s, st.hl), npc
        if nm == 'WRITECSTRING':
            n = self.b(npc)
            return ('warg', 'cstr', ('sk', bytes(self.m[npc + 1:npc + 1 + n])), ('k', 0)), npc + 1 + n
        if nm == 'WRITELINE': return ('wline',), npc
        if nm == 'CHKIORES': return ('iochk',), npc
        if nm == 'READLINE': return ('rline',), npc
        if nm == 'READINT': return ('rarg', 'int', st.hl), npc
        if nm == 'READBYTE': return ('rarg', 'byte', st.hl), npc
        if nm == 'READCHAR': return ('rarg', 'char', st.hl), npc
        if nm == 'READSTRING': return ('rarg', 'str', st.hl, st.b), npc
        if nm == 'STORESTRING':
            s = st.pop(); return ('assign', ('str', st.hl, st.b), s), npc
        if nm == 'STORESTRINGS':
            s = st.pop(); a = st.pop(); return ('assign', ('str', a, st.b), s), npc
        if nm == 'HALTPROGRAM': return ('halt',), npc
        # ---- Reals
        if nm == 'LOADREAL': st.real = ('rv', st.hl); return None, npc
        if nm == 'STOREREAL': return ('assign', ('real', st.hl), st.real), npc
        if nm == 'INT2REAL': st.real = ('rfn', 'int2real', [st.hl]); return None, npc
        RUN = {'SQRREAL': 'sqr', 'SQRTREAL': 'sqrt', 'SINREAL': 'sin', 'COSREAL': 'cos', 'ATANREAL': 'arctan',
               'LNREAL': 'ln', 'EXPREAL': 'exp', 'INTREAL': 'int', 'FRACREAL': 'frac'}
        if nm in RUN: st.real = ('rfn', RUN[nm], [st.real]); return None, npc
        RB = {'ADDREAL': '+', 'SUBREAL': '-', 'MULTREAL': '*', 'DIVREAL': '/'}
        if nm in RB: st.real = ('rbin', RB[nm], st.real, st.ralt); return None, npc
        RC = {'EQREAL': '=', 'NEREAL': '<>', 'LSREAL': '<', 'LEREAL': '<=', 'GTREAL': '>', 'GEREAL': '>='}
        if nm in RC: st.hl = ('bin', RC[nm], st.real, st.ralt); return None, npc
        if nm in ('TRUNCREAL', 'ROUNDREAL'):
            st.hl = ('fn', 'trunc' if nm == 'TRUNCREAL' else 'round', [st.real]); return None, npc
        if nm == 'RANDREAL': st.real = ('rfn', 'random', []); return None, npc
        if nm == 'WRITEREAL':
            d = st.hl; w = st.pop(); v = st.pop(); return ('warg', 'real', v[1], (w, d)), npc
        if nm == 'READREAL': return ('rarg', 'real', st.hl), npc
        if nm == 'STRINT':
            w = st.pop(); v = st.pop(); return ('fcall', 'str', [v, w, st.hl], None), npc
        if nm == 'STRREAL':
            d = st.pop(); w = st.pop(); v = st.pop(); return ('fcall', 'strr', [v[1], w, d, st.hl], None), npc
        if nm in ('VALINT', 'VALREAL'):
            a = st.pop(); s = st.pop(); return ('fcall', 'val', [s, a, st.hl], None), npc
        if nm == 'INSERT':
            d = st.pop(); s = st.pop(); return ('fcall', 'insert', [s, d, st.hl], None), npc
        if nm == 'BIOS':
            if self.b(npc) == 0x22:          # 16-Bit-Ergebnis wird weiterverwendet
                st.hl = ('fn', 'bioshl', [st.de] + ([st.bc] if st.bc else [])); return None, npc
            if self.at(npc, 0x6F, 0x26, 0x00):
                st.hl = ('fn', 'bios', [st.de] + ([st.bc] if st.bc else [])); return None, npc + 3
            return ('fcall', 'bios', [st.de] + ([st.bc] if st.bc else []), None), npc
        # ---- Mengen
        if nm == 'EMPTYSET': st.push(('sset', ())); return None, npc
        if nm == 'ELEMTOSET':
            s = st.pop(); st.push(('sset', s[1] + (('e', st.hl),))); return None, npc
        if nm == 'RANGETOSET':
            lo = st.pop(); s = st.pop(); st.push(('sset', s[1] + (('r', lo, st.hl),))); return None, npc
        if nm == 'LOADSET': st.push(('setv', st.hl, st.bc)); return None, npc
        if nm == 'STORESET':
            s = st.pop(); return ('assign', ('set', st.hl, st.bc), s), npc
        SB = {'ADDSET': '+', 'SUBSET': '-', 'MULTSET': '*'}
        if nm in SB:
            r = st.pop(); l = st.pop(); st.push(('sbin', SB[nm], l, r)); return None, npc
        SC = {'EQSET': '=', 'NESET': '<>', 'LESET': '<=', 'GESET': '>='}
        if nm in SC:
            r = st.pop(); l = st.pop(); st.hl = ('bin', SC[nm], l, r); return None, npc
        if nm == 'INSET':
            s = st.pop(); e = st.pop(); st.hl = ('bin', 'in', e, s); return None, npc
        # ---- Dateien, Heap, Move (Argumente: Stack-Eintraege + HL zuletzt)
        if nm in ('ASSIGNF', 'ASSIGNT'):
            s = st.pop(); f = st.pop(); return ('fcall', nm.lower()[:-1] if False else 'assign', [f, s], 'T' if nm == 'ASSIGNT' else 'F'), npc
        if nm in ('RESETT', 'REWRITET', 'RESETF', 'REWRITEF', 'CLOSET', 'CLOSEF', 'CLOSEFO'):
            base = nm[:-1] if nm[-1] in 'TF' and nm != 'CLOSEFO' else nm[:-2]
            return ('fcall', base.lower(), [st.hl], nm[-1] if nm[-1] in 'TF' else 'O'), npc
        if nm in ('RESETFO', 'REWRITEFO'):
            return ('fcall', nm[:-2].lower(), [st.hl], ('O', st.de)), npc
        if nm == 'ERASE': return ('fcall', 'erase', [st.hl], None), npc
        if nm == 'RENAME':
            s = st.pop(); f = st.pop(); return ('fcall', 'rename', [f, s], None), npc
        if nm == 'SEEKFO':
            f = st.pop(); return ('fcall', 'seek', [f, st.hl], 'O'), npc
        if nm == 'SEEKF':
            f = st.pop(); return ('fcall', 'seek', [f, st.hl], 'F'), npc
        if nm == 'FILEPOS': st.hl = ('fn', 'filepos', [st.hl]); return None, npc
        if nm == 'FILESIZEHL': st.hl = ('fn', 'filesize', [st.hl]); return None, npc
        if nm == 'PREPFO': return ('fobegin', st.hl), npc
        if nm == 'READFO': return ('rarg', 'fo', st.hl), npc
        if nm == 'WRITEFO': return ('warg', 'fo', st.hl, None), npc
        if nm in ('BLOCKRD3', 'BLOCKWR3'):
            b = st.pop(); f = st.pop()
            return ('fcall', 'blockread' if nm == 'BLOCKRD3' else 'blockwrite', [f, b, st.hl], None), npc
        if nm in ('BLOCKRD4', 'BLOCKWR4'):
            n = st.pop(); b = st.pop(); f = st.pop()
            return ('fcall', 'blockread' if nm == 'BLOCKRD4' else 'blockwrite', [f, b, n, st.hl], None), npc
        if nm == 'MOVE':
            d = st.pop(); s = st.pop(); return ('fcall', 'move', [s, d, st.hl], None), npc
        if nm in ('GETMEM', 'FREEMEM'):
            p = st.pop(); return ('fcall', nm.lower(), [p, st.hl], None), npc
        if nm in ('MARK', 'RELEASE'): return ('fcall', nm.lower(), [st.hl], None), npc
        if nm in ('ENDOFFILEF', 'ENDOFFILET', 'SEEKEOF', 'SEEKEOLN', 'ENDOFLINE'):
            st.hl = ('fn', {'ENDOFFILEF': 'eof', 'ENDOFFILET': 'eof', 'SEEKEOF': 'seekeof', 'SEEKEOLN': 'seekeoln',
                            'ENDOFLINE': 'eoln'}[nm], [st.hl]); return None, npc
        if nm == 'PARAMSTR':
            st.push(('sfn', 'paramstr', [st.hl])); return None, npc
        if nm == 'DELETE':
            n = st.hl; i = st.pop(); a = st.pop(); return ('fcall', 'delete', [a, i, n], 'S'), npc
        if nm in ('HEXW', 'HEXB', 'TOUPPER', 'PRINTH', 'PRINT', 'OUTSTRING', 'NEWLINE', 'SCONOUT', 'SCONINP'):          # RTL-Hilfsroutinen, die nur ueber inline(...) erreichbar sind
            return ('rawspan',), npc
        raise Fail('rtl %s bei %04X' % (nm, pc))
