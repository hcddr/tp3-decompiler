# Erstellt mit Claude Sonnet (Anthropic).
"""Pascal-Ausgabe: Variablen/Typen/Layout rekonstruieren, Ausdruecke und Anweisungen drucken.

Layout-Regeln des TP3-Compilers (durch Probekompilierung ermittelt):
  * Variablen werden ab TOP (= datahi - 0x88) abwaerts vergeben, in Deklarationsreihenfolge:
        addr = naechste_Obergrenze - Groesse
  * Jede Prozedur: erst Ergebnis (Funktion), dann Parameter, dann 8 Byte "with"-Reserve, dann
    (verschachtelte Prozeduren und lokale Variablen in Quelltextreihenfolge).
  * Das Hauptprogramm hat 8 Byte with-Reserve direkt ab TOP (TOP..TOP+7).
  * Typisierte Konstanten liegen aufsteigend im Codebereich vor der ersten Prozedur.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine import Fail, S16, FIBS
import structure

# --------------------------------------------------------------------------------------------
# Ausdrucksmuster fuer Feldindizes (Index-Skalierung des Compilers)
# --------------------------------------------------------------------------------------------
X = ('X',)


def _shape(code):
    """Symbolisch den Stride-Code (mit abschliessenden Pops) auswerten: Ergebnis-Baum mit Platzhalter X."""
    from machine import Machine, State
    m = bytearray(code + b'\x00' * 8)
    mc = Machine(m, lambda a: False, {})
    st = State(X)
    pc = 0
    pushes = code.count(b'\xe5')
    while pc < len(code):
        pc = mc.generic(st, pc)
    for _ in range(pushes):
        st.de = st.pop(); st.hl = ('add', st.de, st.hl)
    return st.hl


STRIDE_SHAPES = {}


def load_shapes():
    import json
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools', 'index_patterns.json')
    d = json.load(open(p))
    for s, c in d['stride'].items():
        s = int(s)
        STRIDE_SHAPES[s] = _shape(bytes.fromhex(c)) if c else X


load_shapes()


def unify(pat, tree, b):
    if pat == X:
        if 'X' in b and b['X'] != tree: return False
        b['X'] = tree
        return True
    if isinstance(pat, tuple) and isinstance(tree, tuple) and pat[0] == tree[0] and len(pat) == len(tree):
        return all(unify(p, t, b) for p, t in zip(pat[1:], tree[1:]))
    return pat == tree


def split_stride(tree):
    """tree = skalierter Index.  -> (stride, X) oder None"""
    best = None
    for s in sorted(STRIDE_SHAPES, reverse=True):
        b = {}
        if unify(STRIDE_SHAPES[s], tree, b):
            if best is None: best = (s, b['X'])
            break
    return best


def peel_adjust(x):
    """Entfernt die Untergrenzen-Korrektur.  -> (lo, ausdruck)"""
    n = 0
    t = x
    if t[0] == 'succ':
        while t[0] == 'succ': n += 1; t = t[1]
        return -n, t
    if t[0] == 'pred':
        while t[0] == 'pred': n += 1; t = t[1]
        return n, t
    if t[0] == 'adjk':
        return -t[2], t[1]
    return 0, t


# --------------------------------------------------------------------------------------------
class Var:
    def __init__(self, addr):
        self.addr = addr
        self.size = None
        self.kind = None          # int byte char bool str arr rec
        self.name = None
        self.proc = None
        self.words = 0
        self.bytes_ = 0
        self.isarr = False
        self.maxlen = None
        self.dims = None          # [(lo, count, stride)]
        self.elem = None          # Elementtyp 'int','byte','char','bool' oder Record
        self.isptr = False
        self.hints = set()


class Emitter:
    def __init__(self, dc):
        self.dc = dc
        self.top = dc.datahi - dc.topoff
        self.vars = {}
        self.names = {}
        self.cnt = {}
        self.lines = []
        self.protos = {}

    def newname(self, pfx):
        self.cnt[pfx] = self.cnt.get(pfx, 0) + 1
        return '%s_%d' % (pfx, self.cnt[pfx])
