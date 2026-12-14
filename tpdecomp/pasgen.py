# Erstellt mit Claude Sonnet (Anthropic).
"""Pascal-Generator: Anweisungsbaeume (structure.py) -> Turbo-Pascal-Quelltext.

Layout-Regeln des TP3-Compilers (durch Probekompilierung ermittelt):
  TOP = datahi - 0x88 (exklusive Obergrenze der ersten Variablen), Vergabe abwaerts im Strom:
    Globale in Deklarationsreihenfolge;
    je Prozedur: Ergebnis, Parameter (Deklarationsreihenfolge), 8 Byte Reserve (WITH-Zeiger),
    lokale Variablen und verschachtelte Prozeduren in Quelltextreihenfolge.
  Nicht zugegriffene Luecken werden mit Fuellvariablen aufgefuellt.
  Typisierte Konstanten liegen aufsteigend im Code vor der ersten Prozedur.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine import Fail, S16, FIBS, Machine, State
import structure

RESERVE = 8
FILENAMES = {0xBA: 'kbd', 0xBC: 'lst', 0xB8: 'trm', 0xBE: 'aux', 0xC0: 'usr'}


def walk(e, fn):
    if isinstance(e, tuple):
        if e and isinstance(e[0], str):
            if fn(e) is False: return
        for x in e: walk(x, fn)
    elif isinstance(e, list):
        for x in e: walk(x, fn)


# ---------------------------------------------------------------- Index-Schablonen
X = ('X',)


def _shape(code):
    m = bytearray(code + b'\x00' * 8)
    mc = Machine(m, lambda a: False, {}, None)
    st = State(X)
    pc = 0
    while pc < len(code): pc = mc.generic(st, pc)
    for _ in range(code.count(b'\xe5')):
        st.de = st.pop(); st.hl = ('add', st.de, st.hl)
    return st.hl


STRIDE = {}


def load_shapes():
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools', 'index_patterns.json')
    d = json.load(open(p))
    for s, c in d['stride'].items():
        STRIDE[int(s)] = _shape(bytes.fromhex(c)) if c else X


load_shapes()


def unify(pat, tree, b):
    if pat == X:
        if 'X' in b and b['X'] != tree: return False
        b['X'] = tree; return True
    if isinstance(pat, tuple) and isinstance(tree, tuple) and pat[0] == tree[0] and len(pat) == len(tree):
        return all(unify(p, t, b) for p, t in zip(pat[1:], tree[1:]))
    return pat == tree


def split_stride(t):
    for s in sorted(STRIDE, reverse=True):
        b = {}
        if STRIDE[s] != X and unify(STRIDE[s], t, b): return s, b['X']
    return 1, t


def peel_adjust(x):
    n = 0
    if x[0] == 'succ':
        while x[0] == 'succ': n += 1; x = x[1]
        return -n, x
    if x[0] == 'pred':
        while x[0] == 'pred': n += 1; x = x[1]
        return n, x
    if x[0] == 'adjk':
        return -x[2], x[1]
    return 0, x


def flat_add(e):
    items = []
    while e[0] == 'add':
        items.append(e[2]); e = e[1]
    items.reverse()
    return e, items


def analyze_addr(e):
    """-> (basis, [skalierte Terme], offset)"""
    off = 0
    while e[0] == 'adjk':
        # adjk direkt ueber add(...) = Feldoffset;  adjk ueber Term gehoert zum Term
        inner = e[1]
        if inner[0] in ('add', 'adr', 'v', 'ld2'):
            off += e[2]; e = inner
        else:
            break
    base, terms = flat_add(e)
    kt = [t for t in terms if t[0] == 'k']                 # konstante Terme = Feldoffset
    if kt and base[0] == 'v' and len(base) == 2:
        off += sum(S(t[1]) for t in kt); terms = [t for t in terms if t[0] != 'k']
    while base[0] == 'adjk' and base[1][0] in ('adr', 'v', 'ld2'):      # Feldoffset innerhalb der Summe
        off += base[2]; base = base[1]
    if base[0] == 'adjk' and base[1][0] == 'add':                         # adjk ueber add(feste Basis, Index*n): Feldoffset + Terme der inneren Summe zusammenfuehren
        ib, it, io = analyze_addr(base)
        if ib[0] in ('k', 'adr', 'v'):
            base = ib; terms = it + terms; off += io
    return base, terms, off


def pstr(b):
    if not b: return "''"
    out = []; cur = ''
    for c in b:
        if 32 <= c < 127:
            cur += "'" * 2 if chr(c) == "'" else chr(c)
        else:
            if cur: out.append("'" + cur + "'"); cur = ''
            out.append('#%d' % c)
    if cur: out.append("'" + cur + "'")
    return ''.join(out)


def pchar(c):
    c &= 255
    if 32 <= c < 127: return "'" + ("''" if chr(c) == "'" else chr(c)) + "'"
    return '#%d' % c


class Var:
    def __init__(self, addr):
        self.addr = addr
        self.size = None
        self.name = None
        self.kind = None            # int b1 str arr fill rec
        self.maxlen = None
        self.owner = None
        self.role = 'var'
        self.isvar = False
        self.ptr = False
        self.dims = None            # [(lo, count, stride)]
        self.esize = 1
        self.ekind = None           # int b1 str rec
        self.rec = None
        self.iscon = False
        self.cvalues = None

    def __repr__(self): return 'Var(%04X %s %s)' % (self.addr, self.kind, self.size)


FILEFNS = ('seek', 'blockread', 'blockwrite', 'close', 'reset', 'rewrite', 'assign', 'erase', 'rename')


def subst_v(n, a, b):
    if isinstance(n, tuple):
        if len(n) == 2 and n[0] == 'v' and n[1] == a: return ('v', b)
        return tuple(subst_v(x, a, b) for x in n)
    if isinstance(n, list): return [subst_v(x, a, b) for x in n]
    return n


class Rec:
    def __init__(self):
        self.fields = {}            # offset -> size
        self.size = None
        self.name = None
        self.fnames = {}


class Gen:
    def __init__(self, dc):
        self.dc = dc
        self.vars = {}
        self.cnt = {}
        self.absarrs = {}; self.absarrdst = set()
        self.recs = []
        self.hints = {}
        self.withmap = {}       # tmp -> (addrexpr)
        self.lines = []
        self.labelnames = {}

    def nm(self, p):
        self.cnt[p] = self.cnt.get(p, 0) + 1
        while p == 'absarr' and '%s_%d' % (p, self.cnt[p]) in getattr(self, 'absarrs', {}).values(): self.cnt[p] += 1
        return '%s_%d' % (p, self.cnt[p])

    def isdata(self, a):
        return self.dc.datalo <= a <= self.dc.datahi

    def iscode(self, a):
        return (bool(self.dc.constlo) and self.dc.constlo <= a < self.dc.consthi) or any(lo <= a < hi for lo, hi in self.dc.topconst)

    def ismem(self, a): return self.isdata(a) or self.iscode(a)

    # ================================================================== Strukturieren
    def structure_all(self):
        dc = self.dc
        for pr in dc.proclist:
            items = [it for it in pr.items if it[0] != 'ret'] + [('end', pr.exit_addr, pr.exit_addr)]
            pr.ctx = structure.Ctx(pr.exit_addr)
            pr.stmts = structure.build(items, pr.ctx)
        items = dc.main_items
        last = items[-1]
        dc.main_ctx = structure.Ctx(last[1])
        mi = items[:-1] if last[0] == 'halt' else items
        dc.main_stmts = structure.build(mi + [('end', last[1], last[1])], dc.main_ctx)

    def blocks(self):
        yield None, self.dc.main_stmts
        for pr in self.dc.proclist:
            yield pr, pr.stmts

    # ================================================================== WITH
    def find_withs(self):
        base_use = {}
        total = {}
        asg = {}
        params = set()
        addrtaken = set()
        funcasg = set()
        for pr in self.dc.proclist:
            for (a, s) in pr.params: params.add(a)

        def visit(n):
            k = n[0]
            if k in ('ld1', 'ld2', 'ind', 'str', 'adjk'):
                inner = n[1]
                b, t, o = analyze_addr(inner) if k != 'adjk' else (n[1], [], 0)
                if b[0] == 'v' and len(b) == 2: base_use[b[1]] = base_use.get(b[1], 0) + 1
            if k == 'v' and len(n) == 2: total[n[1]] = total.get(n[1], 0) + 1
            if k == 'fcall' and n[2] in FILEFNS and n[3] and n[3][0][0] == 'v' and len(n[3][0]) == 2:      # Dateivariable = Anfang des with-Records
                base_use[n[3][0][1]] = base_use.get(n[3][0][1], 0) + 1
            if k == 'fn' and n[1] in ('filesize', 'filepos', 'eof') and n[2] and n[2][0][0] == 'v' and len(n[2][0]) == 2:
                base_use[n[2][0][1]] = base_use.get(n[2][0][1], 0) + 1
            if k == 'sv' and n[1][0] == 'v' and len(n[1]) == 2: base_use[n[1][1]] = base_use.get(n[1][1], 0) + 1          # Parameter als String (Adresse)
            if k == 'read':                                                                                     # read(kbd/f, x) mit Adresse aus Parameter: var-Parameter
                for kind_, ad_, ex_ in n[3]:
                    if kind_ in ('char', 'byte', 'int') and ad_[0] == 'v' and len(ad_) == 2:
                        base_use[ad_[1]] = base_use.get(ad_[1], 0) + 1
                        self.rdsize = getattr(self, 'rdsize', {}); self.rdsize[ad_[1]] = (2 if kind_ == 'int' else 1, kind_)
            if k == 'fcall' and n[2] == 'val' and n[3][1][0] == 'v' and len(n[3][1]) == 2: base_use[n[3][1][1]] = base_use.get(n[3][1][1], 0) + 1
            if k == 'adr': addrtaken.add(n[1])
            if k == 'assign' and n[2][0] == 'var' and n[2][2] == 2:
                if n[3][0] == 'fn' and n[3][1] in ('bdos', 'bdoshl', 'bios', 'bioshl'): funcasg.add(n[2][1])
                asg[n[2][1]] = asg.get(n[2][1], 0) + 1
        for pr, st in self.blocks(): walk(st, visit)
        self.withtmps = set()
        self.varparams = set()
        for a in base_use:
            if a in params: self.varparams.add(a)
        for a in asg:
            if a in params or a not in base_use or a in addrtaken or a in funcasg: continue
            if a in total and total[a] > base_use[a]: continue
            self.withtmps.add(a)

    def uses(self, s, tmp):
        f = []
        def v(n):
            if n[0] == 'v' and len(n) == 2 and n[1] == tmp: f.append(1)
        walk(s, v); return bool(f)

    def conv(self, stmts):
        out = []; i = 0
        while i < len(stmts):
            s = self.rec_(stmts[i])
            if s[0] == 'assign' and s[2][0] == 'var' and s[2][1] in self.withtmps and s[2][2] == 2:
                tmp = s[2][1]; j = i
                dep = {tmp}                                                              # abhaengige Temporaere (with outer.feld) verlaengern den aeusseren Bereich
                for q in range(i + 1, len(stmts)):
                    if stmts[q][0] == 'assign' and stmts[q][2] == ('var', tmp, 2): break
                    if stmts[q][0] == 'assign' and stmts[q][2][0] == 'var' and stmts[q][2][1] in self.withtmps and stmts[q][2][2] == 2 and self.uses(stmts[q][3:], tmp):
                        dep.add(stmts[q][2][1]); j = q; continue
                    if any(self.uses(stmts[q], t) for t in dep): j = q
                body = self.conv(stmts[i + 1:j + 1])
                wa = getattr(self, 'withaddr', None)
                if wa is None: wa = self.withaddr = {}; self.vtcount = 0
                if tmp in wa and wa[tmp] != s[3]:                       # dasselbe Temporaere fuer ein anderes with-Ziel: eigene virtuelle Nummer
                    self.vtcount += 1; vt = 0x20000 + self.vtcount
                    body = subst_v(body, tmp, vt); self.withtmps.add(vt); wa[vt] = s[3]; tmp = vt
                else: wa.setdefault(tmp, s[3])
                out.append(('with', s[1], s[3], tmp, body))
                i = j + 1
                continue
            out.append(s); i += 1
        return out

    def rec_(self, s):
        k = s[0]
        if k == 'if': return ('if', s[1], s[2], self.conv(s[3]), self.conv(s[4]) if s[4] is not None else None)
        if k == 'while': return ('while', s[1], s[2], self.conv(s[3]))
        if k == 'repeat': return ('repeat', s[1], self.conv(s[2]), s[3])
        if k == 'for': return ('for', s[1], s[2], s[3], s[4], s[5], self.conv(s[6]))
        if k == 'case':
            return ('case', s[1], s[2], [(l, self.conv(b)) for l, b in s[3]], self.conv(s[4]) if s[4] is not None else None)
        return s

    def prepare(self):
        self.find_withs()
        self.dc.main_stmts = self.conv(self.dc.main_stmts)
        for pr in self.dc.proclist: pr.stmts = self.conv(pr.stmts)
        # With-Zuordnung  tmp -> Adressausdruck
        for pr, st in self.blocks():
            def visit(n, pr=pr):
                if n[0] == 'with': self.withmap[n[3]] = (n[2], pr)
            walk(st, visit)

    # ================================================================== Analyse (Variablen)
    def analyse(self):
        self.sizes = {}; self.scopes = {}
        self.arracc = {}           # base -> [(terms[(stride,lo,idx)], size, off)]
        self.stracc = {}           # base -> maxlen
        self.recfields = {}        # (var addr, 'e'|'s') -> {off: size}
        self.ptrs = set()
        for pr, stmts in self.blocks():
            def visit(n, pr=pr):
                k = n[0]
                if k == 'v' and len(n) == 2 and isinstance(n[1], int): self.touch(n[1], 2, pr)
                elif k == 'b' and len(n) == 2 and isinstance(n[1], int): self.touch(n[1], 1, pr)
                elif k == 'var': self.touch(n[1], n[2], pr)
                elif k == 'fcall':
                    self.notefile(n, pr)
                elif k == 'fio':
                    self.notefile(('fcall', 0, 'rw', [n[2]], 'FIO'), pr)
                elif k == 'blockcopy':
                    for ad in (n[2], n[3]):
                        if ad[0] == 'lit': continue
                        if ad[0] == 'adr': self.touch(ad[1], 0, pr)
                    self.copies.append((n[2], n[3], n[4]))
                elif k == 'rv': self.noteobj(n[1], 'real', 6, pr)
                elif k == 'real': self.noteobj(n[1], 'real', 6, pr)
                elif k == 'setv': self.noteobj(n[1], 'set', (n[2][1] & 0xFF) if n[2] and n[2][0] == 'k' else 0, pr); self.setoff = getattr(self, 'setoff', {}); self.setoff[n[1][1] if n[1][0] == 'adr' else None] = (n[2][1] >> 8) if n[2] and n[2][0] == 'k' else 0
                elif k == 'set': self.noteobj(n[1], 'set', (n[2][1] & 0xFF) if n[2] and n[2][0] == 'k' else 0, pr); self.setoff = getattr(self, 'setoff', {}); self.setoff[n[1][1] if n[1][0] == 'adr' else None] = (n[2][1] >> 8) if n[2] and n[2][0] == 'k' else 0
                elif k == 'adr': self.touch(n[1], 0, pr)
                elif k in ('ld1', 'ld2'): self.noteref(n[1], 1 if k == 'ld1' else 2, pr)
                elif k == 'ind': self.noteref(n[1], n[2], pr)
                elif k == 'str': self.noteref(n[1], 0, pr, strmax=n[2])
                elif k == 'sv' and len(n) > 2: self.noteref(n[1], n[2], pr); self.chararrs.setdefault(n[1], n[2])
                elif k == 'sv': self.noteref(n[1], 0, pr, strmax=-1)
            walk(stmts, visit)

    def noteobj(self, adr, kind, size, scope):
        if adr[0] == 'adr' and self.ismem(adr[1]):
            self.objkind[adr[1]] = (kind, size)
            self.touch(adr[1], 0, scope)
        else:
            self.noteref(adr, 0, scope)

    objkind = {}
    varsz = {}
    strfield = {}
    vrecs = {}

    def notefile(self, n, pr):
        name, args, mode = n[2], n[3], n[4]
        if not args or args[0][0] != 'adr': return
        a = args[0][1]
        if not self.ismem(a): return
        # Dateityp: 'T' text, 'F' untypisiert (assign/reset/blockread), 'O' typisiert
        kind = None
        if mode == 'T': kind = 'text'
        elif mode == 'F': kind = 'file'
        elif isinstance(mode, tuple) or mode == 'O' or name in ('seek', 'filepos', 'filesize') or mode == 'FIO': kind = 'ofile'
        if name in ('blockread', 'blockwrite'): kind = 'file'
        if kind:
            prev = self.objkind.get(a)
            if prev is None or prev[0] != 'text' or kind == 'text':
                self.objkind[a] = (prev[0] if prev and prev[0] in ('text', 'ofile') and kind == 'file' and False else kind, 0)
            self.fileinfo.setdefault(a, set()).add((name, mode if not isinstance(mode, tuple) else mode[0], mode[1] if isinstance(mode, tuple) else None))
        self.touch(a, 0, pr)

    fileinfo = {}

    def touch(self, a, size, scope):
        if not self.ismem(a): return
        self.sizes.setdefault(a, set()).add(size)
        self.scopes.setdefault(a, set()).add(scope)

    svwhole = set()
    withstr = {}
    iarrlo = {}

    def noteref(self, addr, size, scope, strmax=None):
        b, terms, off = analyze_addr(addr)
        if b[0] == 'adr' and self.ismem(b[1]):
            a = b[1]
            tl = []
            for t in terms:
                s, x = split_stride(t)
                lo, idx = peel_adjust(x)
                tl.append((s, lo, idx))
            if tl or off:
                self.arracc.setdefault(a, []).append((tl, size, off, strmax))
            if strmax is not None and strmax >= 0 and not tl:
                self.stracc[a] = min(self.stracc.get(a, 999), strmax)
            if strmax == -1 and not tl and not off: self.svwhole.add(a)
            self.touch(a, 0, scope)
        elif b[0] == 'v' and isinstance(b[1], int):
            self.touch(b[1], 2, scope)
            if b[1] in self.varparams:
                d = self.varsz.setdefault(b[1], {})
                d[off] = max(d.get(off, 0), size if size else (strmax + 1 if strmax and strmax > 0 else 0))
                if strmax is not None: self.strfield.setdefault(b[1], {})[off] = max(strmax, self.strfield.get(b[1], {}).get(off, 0))
            if b[1] in self.withtmps:
                self.withacc.setdefault(b[1], {})[off] = max(self.withacc.get(b[1], {}).get(off, 0), size)
                if strmax is not None: self.withstr.setdefault(b[1], {})[off] = max(strmax, self.withstr.get(b[1], {}).get(off, -1))

    withacc = None
    chararrs = {}
    bufpar = set()
    bufptr = set()
    arrpar = {}
    arrconsts = {}
    absscal = {}
    iostate = True
    strargs = set()
    embedded = {}
    hidden = set()
    ptrvar = {}
    ptrfield = {}

    def varrec(self, a):
        if a not in self.vrecs:
            fl = self.varsz.get(a)
            if not fl: return None
            if list(fl) == [0] and a in self.strfield and 0 in self.strfield[a]:
                self.scalarpar = getattr(self, 'scalarpar', {}); self.scalarpar[a] = 'str'
                return None
            if 0 in fl and 0 in self.strfield.get(a, {}) and self.strfield[a][0] == 0 and all(sz in (0, 1) for sz in fl.values()) and len(fl) >= 2                     and set(self.strfield[a]) == {0}:                         # [0] als String (Laenge/length) + Einzelzeichen [k]: String-Parameter
                self.scalarpar = getattr(self, 'scalarpar', {}); self.scalarpar[a] = 'str'
                return None
            if list(fl) == [0] and fl[0] == 1 and a in self.strargs and not self.strfield.get(a):
                self.scalarpar = getattr(self, 'scalarpar', {}); self.scalarpar[a] = 'str'
                self.strfield.setdefault(a, {})[0] = 0
                return None
            if list(fl) == [0] and fl[0] in (1, 2) and not self.strfield.get(a):
                self.scalarpar = getattr(self, 'scalarpar', {}); self.scalarpar[a] = fl[0]
                return None
            if all(sz == 1 for sz in fl.values()) and len(fl) >= 2 and not self.strfield.get(a) and min(fl) > 0:
                self.scalarpar = getattr(self, 'scalarpar', {})
                self.scalarpar[a] = 'str' if a in self.strargs else ('bytes', max(fl) + 1)
                if a in self.strargs: self.strfield.setdefault(a, {})[0] = max(self.strfield.get(a, {}).get(0, 0), max(fl))
                return None
            r = Rec(); r.size = None
            for off, sz in fl.items(): r.fields[off] = sz if sz else 1
            r.sfields = self.strfield.get(a, {})
            r.name = self.nm('rec')
            self.vrecs[a] = r
            self.recs.append(r)
        return self.vrecs[a]
    nofield = False

    def run_analysis(self):
        self.withacc = {}
        self.objkind = {}
        self.copies = []; self.svwhole = set(); self.withstr = {}
        self.varsz = {}
        self.strfield = {}
        self.vrecs = {}
        self.fileinfo = {}
        self.analyse()
        for a_, (sz_, kd_) in getattr(self, 'rdsize', {}).items():                                              # gelesene var-Parameter: Groesse/Typ aus read(...)
            if a_ in self.varparams:
                self.noteref(a_ if False else ('v', a_), sz_, None) if False else None
                d_ = self.varsz.setdefault(a_, {}); d_[0] = max(d_.get(0, 0), sz_)
        for tmp, (addr, scope) in self.withmap.items():
            for off, size in self.withacc.get(tmp, {}).items():
                self.noteref(('adjk', addr, off) if off else addr, size, scope)

    # ================================================================== Besitzer & Variablen
    def chain(self, p):
        while p is not None:
            yield p; p = p.parent

    def owner_of(self, scopes):
        if None in scopes: return None
        ss = list(scopes)
        for c in self.chain(ss[0]):
            if all(c in list(self.chain(s)) for s in ss[1:]): return c
        return None

    def build_vars(self):
        dc = self.dc
        anchors = {}
        for pr in dc.proclist:
            if pr.isfunc: anchors[pr.resaddr] = (pr, 'res', pr.ressize)
            for (a, s) in pr.params: anchors[a] = (pr, 'par', s)
        addrs = set(self.sizes) - self.withtmps
        for a in anchors:                                                              # Parameter/Ergebnisse immer, auch wenn der Rumpf sie nicht benutzt
            addrs.add(a); self.scopes.setdefault(a, {anchors[a][0]}); self.sizes.setdefault(a, set())
        owner = {}
        for a in addrs:
            owner[a] = anchors[a][0] if a in anchors else self.owner_of(self.scopes[a])
        for pr in dc.proclist:
            if pr.frame:
                lo, sz = pr.frame
                for a in addrs:
                    if lo <= a < lo + sz and a not in anchors: owner[a] = pr
        for a in addrs:                                                                    # Lokale liegen immer unter den Parametern ihrer Prozedur: darueber = global
            pr = owner[a]
            if pr is not None and a not in anchors and not pr.frame:
                hdr = [x for x, _ in pr.params] + ([pr.resaddr] if pr.isfunc else [])
                if hdr and a > min(hdr) and not any(x <= a < x + sz for x, sz in pr.params):      # nicht innerhalb eines Parameters (Record-Parameter)
                    o2 = pr.parent                                                               # Lokale einer aeusseren Prozedur, nur in der inneren benutzt
                    while o2 is not None:
                        h2 = [x for x, _ in o2.params] + ([o2.resaddr] if o2.isfunc else [])
                        if not o2.frame and h2 and a < min(h2) and a not in [x for x, _ in o2.params]: break
                        if not o2.frame and not h2 and o2.parent is not None and any(owner.get(x) is o2 and abs(x - a) <= 8 for x in addrs): break      # verschachtelt ohne Kopf: Nachbar-Lokale
                        o2 = o2.parent
                    owner[a] = o2
        for a in addrs:                                                                    # Lokale einer parameterlosen verschachtelten Prozedur mitten im Variablenbereich der aeusseren = Variable der aeusseren
            pr = owner[a]
            if pr is None or pr.frame or pr.params or pr.isfunc or pr.parent is None or a in anchors: continue
            par = pr.parent
            if par.frame or not (par.params or par.isfunc): continue
            pv_ = [x for x in addrs if owner[x] is par and x not in anchors and self.isdata(x)]
            if pv_ and min(pv_) < a < max(pv_): owner[a] = par
        dataaddrs = [a for a in addrs if self.isdata(a)]
        glob = [a for a in dataaddrs if owner[a] is None]
        if glob:
            gmin = min(glob)
            # Prozeduren belegen oberhalb der Globalen: wer in einem Prozedurbereich [niedrigster Parameter - 0x40, hoechster Parameter] liegt,
            # und dessen Besitzer die Prozedur oder ein Vorfahr ist, bleibt lokal.
            owner0 = dict(owner)
            def inproc(a, pr):
                if pr is None or pr.frame: return False
                hdr = [x for x, _ in pr.params] + ([pr.resaddr] if pr.isfunc else [])
                if not hdr and pr.parent is not None:      # verschachtelte Prozedur ohne Kopfdaten: ihre Lokalen liegen zusammenhaengend, ohne echte Globale dazwischen
                    own = [x for x in dataaddrs if owner0[x] is pr]
                    if not own: return False
                    lo, hi = min(own), max(own)
                    return lo <= a <= hi and not any(lo <= x <= hi + 8 for x in glob)
                return bool(hdr) and a < min(hdr)
            for a in dataaddrs:
                if a >= gmin and a not in anchors and owner[a] is not None and not self.inframe(a) and not inproc(a, owner[a]):
                    owner[a] = None
        for a in addrs:
            v = Var(a)
            v.owner = owner[a]
            v.iscon = self.iscode(a)
            if v.iscon: v.owner = None
            if a in anchors:
                v.role = anchors[a][1]; v.size = anchors[a][2]
            self.vars[a] = v
        for pr in dc.proclist:
            for (a, s) in pr.params:
                if a in self.varparams: self.vars[a].isvar = True
        self.size_vars()

    def inframe(self, a):
        return any(p.frame and p.frame[0] <= a < p.frame[0] + p.frame[1] for p in self.dc.proclist)

    def size_vars(self):
        order = sorted(self.vars)
        for a in order:
            v = self.vars[a]
            sz = self.sizes.get(a, set()) - {0}
            if v.role in ('par', 'res'):
                v.kind = 'real' if v.size == 6 and self.objkind.get(a, ('',))[0] == 'real' else 'set' if self.objkind.get(a, ('',))[0] == 'set' else 'int' if v.size == 2 else 'b1'
                continue
            if a in self.objkind:
                v.kind = self.objkind[a][0]
                v.size = 6 if v.kind == 'real' else self.objkind[a][1]
                if v.kind in ('text', 'file', 'ofile'): v.size = 48 if v.kind == 'file' else 176
                continue
            if a in self.arracc or a in self.stracc:
                v.kind = 'blob'
            elif sz == {1}: v.kind = 'b1'; v.size = 1
            elif sz == {2}: v.kind = 'int'; v.size = 2
            elif sz: v.kind = 'int'; v.size = 2
            else: v.kind = 'blob'

    top = 0

    def unify_copies(self):
        """Blockkopien: Quelle und Ziel haben denselben Typ (Typ des genauer bekannten uebernehmen)."""
        for src, dst, n in self.copies:
            if src[0] != 'adr' or dst[0] != 'adr': continue
            a, b = self.vars.get(src[1]), self.vars.get(dst[1])
            if a is None or b is None: continue
            for x, y in ((a, b), (b, a)):
                if x.kind == 'str' and y.kind in ('fill', 'arr') and y.size == x.size:
                    y.kind = 'str'; y.maxlen = x.maxlen
                elif x.kind == 'str' and y.kind == 'str':
                    m = max(x.maxlen, y.maxlen); x.maxlen = y.maxlen = m
            if a.kind == 'fill' and b.kind != 'fill': a.kind, a.dims, a.maxlen = b.kind, b.dims, b.maxlen
            elif b.kind == 'fill' and a.kind != 'fill': b.kind, b.dims, b.maxlen = a.kind, a.dims, a.maxlen

    def classify_blob(self, v):
        a = v.addr
        acc = self.arracc.get(a, [])
        ml = self.stracc.get(a)
        # Feldzugriffe analysieren
        strides = None; los = None; maxoff = 0; sizes = set(); fields = {}
        strmax = None
        for tl, size, off, sm in acc:
            sig = tuple(s for s, lo, i in tl)
            if tl:
                if strides is None or len(sig) > len(strides): strides = sig
                if los is None or len(tl) > len(los): los = tuple(lo for s, lo, i in tl)
            if sm is not None and sm >= 0: strmax = sm
            if off or (tl and size and size != (tl[-1][0])): fields[off] = max(fields.get(off, 0), size)
            elif size: sizes.add(size)
        if not acc and ml is not None:
            v.kind = 'str'; v.maxlen = ml; v.size = max(v.size, ml + 1) if False else ml + 1
            self.gapfix(v); return
        zero = any(isinstance(i, tuple) and i[0] == 'k' and i[1] == 0 for tl, size, off, sm in acc for s_, lo_, i in tl)                 # Laengenbyte [0] wird benutzt
        idx0 = zero and any(i[0] == 'v' or i[0] == 'fn' for tl, size, off, sm in acc for s_, lo_, i in tl) or             all(isinstance(i, tuple) and i[0] == 'k' and i[1] == 0 for tl, size, off, sm in acc for s_, lo_, i in tl)
        if strides and (idx0 or (ml is not None and ml == v.size - 1)) and (ml is None or ml == v.size - 1) and (a in self.svwhole or (ml is not None and ml == v.size - 1 and len(strides) == 1 and strides[0] == 1 and v.size > 2)) and len(strides) == 1 and strides[0] == 1 and v.size and 2 < v.size <= 256:
            v.kind = 'str'; v.maxlen = v.size - 1; v.dims = None; return                # ganzer String-Zugriff (sv) auf Byte-Feld: string
        if not strides:
            if ml is not None:
                v.kind = 'str'; v.maxlen = ml; v.size = ml + 1; return
            v.kind = 'fill'; return
        # Feld
        if len(strides) == 2 and strides[1] == 1 and any(sm is not None and sm != 0 and len(tl) == 1 and not off for tl, size, off, sm in acc)                 and any(len(tl) == 2 and isinstance(tl[1][2], tuple) and tl[1][2][0] == 'k' and tl[1][2][1] == 0 for tl, size, off, sm in acc):
            # Zeilenweise als ganzer String benutzt, Index [0] = Laengenbyte: array[..] of string[stride-1]
            strides = (strides[0],)
            los = (los[0],) if los else None
            acc = [(tl[:1], size, off, sm) for tl, size, off, sm in acc if len(tl) == 1] + [(tl[:1], size, off, strmax if strmax is not None else strides[0] - 1) for tl, size, off, sm in acc if len(tl) == 2]
            strmax = strides[0] - 1
        esize = strides[-1]
        v.kind = 'arr'
        v.esize = esize
        dims = []
        total = v.size
        n = len(strides)
        for d in range(n):
            lo = (los[d] if los and d < len(los) else 0)
            stride = strides[d]
            if d == 0: cnt = max(1, total // stride)
            else: cnt = max(1, strides[d - 1] // stride)
            dims.append((lo, cnt, stride))
        v.dims = dims
        if fields:
            r = Rec(); r.size = esize
            for off, sz in fields.items(): r.fields[off] = sz
            sfl = {}
            for tl, size, off, sm in acc:
                if tl and sm is not None and len(tl) == len(strides) and off not in fields: sfl[off] = max(sfl.get(off, 0), sm if sm > 0 else 0)
            if sfl:
                r.sfields = dict(getattr(r, 'sfields', {}))
                for off, sm in sfl.items(): r.fields.setdefault(off, 1); r.sfields[off] = sm
            v.rec = r; v.ekind = 'rec'
            self.recs.append(r)
        elif strmax is None and esize > 2 and len(strides) == 1 and any(sm == -1 and not off and tl for tl, size, off, sm in acc):
            v.ekind = 'str'; v.maxlen = esize - 1                                  # ganzer String je Element (sv-Zugriff)
        elif strmax is not None and esize == strmax + 1:
            v.ekind = 'str'; v.maxlen = strmax
        elif esize == 1: v.ekind = 'b1'
        elif esize == 2: v.ekind = 'int'
        elif esize > 2 and sizes == {1}:
            v.ekind = 'str'; v.maxlen = esize - 1
        else: v.ekind = 'int'
        # tatsaechliche Groesse des Feldes
        cnt0 = dims[0][1]
        v.size = cnt0 * dims[0][2]

    def gapfix(self, v): pass


# =====================================================================================
#  Teil 2: Typen, Layout, Ausdruecke, Anweisungen, Ausgabe
# =====================================================================================
CMPOPS = {'=', '<>', '<', '<=', '>', '>='}
BYTEBOOL = {'and', 'or', 'xor'}
PREC = {'or': 4, 'xor': 4, 'or16': 4, 'xor16': 4, 'add': 4, '-': 4,
        'and': 5, 'and16': 5, '*': 5, 'div': 5, 'mod': 5, 'shl': 5, 'shr': 5}
PASOP = {'add': '+', 'and16': 'and', 'or16': 'or', 'xor16': 'xor'}


def S(v): return v - 65536 if v >= 32768 else v


def key_of(self, e):
    """Typ-Schluessel fuer 1-Byte-Speicher."""
    if e[0] == 'b' and len(e) == 2: return e[1]
    if e[0] in ('ld1',):
        try:
            b, terms, off = analyze_addr(e[1])
            if b[0] == 'k' and terms and self.is_elemidx(terms[0]) and not self.ismem(b[1]):          # Feld eines absoluten Record-Arrays
                rr_ = [r_ for r_ in getattr(self, 'mergedrec', {}).values() if r_.size == split_stride(terms[0])[0]]
                if rr_ and getattr(rr_[0], 'absarrlayout', False):                                  # Feld = Feldanfang im Layout (alle Offsets desselben Feldes teilen den Typ)
                    fo_ = max([o_ for o_ in sorted(rr_[0].fields) if o_ <= off] or [0])
                    return ('ae', b[1], fo_)
                return ('ae', b[1], off)
            if b[0] == 'adr': return ('e', b[1], off)
            if b[0] == 'v' and (b[1] in self.withtmps or b[1] in self.vrecs) and (not terms or len(terms) == 1): return ('w', b[1], off)      # Feld eines with/var-Records (auch Array-Element)
        except Exception: pass
    return None


Gen.key_of = key_of


def tyof(self, e):
    k = e[0]
    if k == 'k': return None
    if k in ('v', 'ld2'): return 'i'
    if k == 'b': return self.sub.get(e[1])
    if k == 'ld1':
        b9, t9, o9 = analyze_addr(e[1])
        if b9[0] == 'k' and t9 and self.is_elemidx(t9[0]) and not self.ismem(b9[1]):                  # Byte in einem Feld eines absoluten Record-Arrays
            for rr_ in getattr(self, 'mergedrec', {}).values():
                if rr_.size == split_stride(t9[0])[0]:
                    fo_ = max([o_ for o_ in sorted(rr_.fields) if o_ <= o9] or [0])
                    if getattr(rr_, 'absarrlayout', False):                                   # Feldlayout aus den Zugriffen: Typ = Zeichen, wenn der Feldanfang aus einem Zeichen-Array stammt
                        for o2_, aa_ in getattr(rr_, 'srcaddrs', {}).items():
                            if o2_ <= fo_ < min([o3_ for o3_ in rr_.srcaddrs if o3_ > o2_] + [rr_.size]) and any(self.sub.get(('e', a_, 0)) == 'c' for a_ in aa_): return 'c'
                        if rr_.fields.get(fo_, 1) == 1 and len(t9) == 1: return None
                    for a_ in getattr(rr_, 'srcaddrs', {}).get(fo_, ()):
                        if self.sub.get(('e', a_, 0)) == 'c' or self.sub.get(a_) == 'c': return 'c'
        if b9[0] in ('k', 'adr') and len(t9) == 1 and not o9 and t9[0][0] == 'pred' and not self.ismem(b9[1]): return 'c'      # absolute char-Array (feste Adresse im CP/M-Bereich)
        kk = self.key_of(e)
        if kk is not None and kk in self.sub: return self.sub[kk]
        if kk is not None and kk[0] == 'w':                                              # Feldtyp gilt fuer alle Zugriffe auf dasselbe Record-Feld
            rec = self.withrec.get(kk[1]) or self.vrecs.get(kk[1])
            for k2, t2 in self.sub.items():
                if isinstance(k2, tuple) and k2[0] == 'w' and k2[2] == kk[2] and rec is not None and (self.withrec.get(k2[1]) or self.vrecs.get(k2[1])) is rec: return t2
        if self.strchar(e[1]): return 'c'
        return None
    if k == 'un':
        return 'b' if e[1] == 'not' else 'i'
    if k == 'bin':
        op = e[1]
        if op in CMPOPS or op in BYTEBOOL: return 'b'
        return 'i'
    if k == 'adjk' or k in ('succ', 'pred', 'dbl', 'add'): return 'i'
    if k == 'fn':
        n = e[1]
        if n in ('odd', 'keypressed'): return 'b'
        if n in ('upcase', 'strtochar'): return 'c'
        if isinstance(n, int):
            p = self.dc.procs[n]
            return self.sub.get(p.resaddr) if p.resaddr else None
        return 'i'
    if k in ('sk', 'sv', 'scat', 'sfn', 'sch'): return 's'
    return None


Gen.tyof = tyof


def setsub(self, key, t):
    if key is None or t not in ('c', 'b'): return False
    if self.sub.get(key) == t: return False
    if key in self.sub and self.sub[key] in ('c', 'b') and self.sub[key] != t: return False
    self.sub[key] = t
    return True


Gen.setsub = setsub


def strchar(self, addr):
    """Adresse eines Zeichens in einem String/Char-Array (nicht Byte-Array)?"""
    b, t, o = analyze_addr(addr)
    if b[0] == 'v' and (t or o) and getattr(self, 'scalarpar', {}).get(b[1]) == 'str': return True
    if b[0] == 'v' and t and b[1] in self.withtmps:
        rec = self.withrec.get(b[1])
        if rec is not None and o in getattr(rec, 'arrfields', {}) and len(t) >= 2: return True       # with rec do arr[i][k]
        return rec is not None and o in getattr(rec, 'sfields', {})
    if b[0] in ('k', 'adr') and len(t) == 1 and not o and t[0][0] == 'pred' and not self.ismem(b[1]): return True      # absolute char-Array
    if b[0] != 'adr' or not t: return False
    vv = self.vars.get(b[1])
    if vv is not None and vv.kind == 'arr' and vv.ekind == 'str' and (o >= 1 or len(t) >= 2 or any(x[0] == 'k' for x in t)): return True        # a[i][k]: Zeichen im String-Array-Element
    if b[1] in self.embedded and getattr(self.embedded[b[1]][0].rec, 'arrfields', None) is not None and len(t) >= 2: return True      # [i][k] im Array von Strings
    return any(b[1] in pr.strparams for pr in self.dc.proclist) or self.stracc.get(b[1]) is not None


Gen.strchar = strchar


def infer_types(self):
    self.sub = dict(getattr(self, 'forcesub', {}))
    for a_, (sz_, kd_) in getattr(self, 'rdsize', {}).items():
        if kd_ == 'char' and a_ in self.varparams: self.sub[('vp', a_)] = 'c'
    for _ in range(6):
        ch = [False]
        for src_, dst_, n_ in getattr(self, 'copies', []):                                   # Blockkopie zwischen Arrays: gleicher Elementtyp
            bs_ = analyze_addr(src_)[0] if src_[0] not in ('lit', 'adr') else src_
            bd_ = analyze_addr(dst_)[0] if dst_[0] not in ('lit', 'adr') else dst_
            if bs_[0] == 'adr' and bd_[0] == 'adr':
                k1, k2 = ('e', bs_[1], 0), ('e', bd_[1], 0)
                if k1 in self.sub and k2 not in self.sub: self.sub[k2] = self.sub[k1]; ch[0] = True
                elif k2 in self.sub and k1 not in self.sub: self.sub[k1] = self.sub[k2]; ch[0] = True

        def hint(e, t):
            if e[0] in ('b', 'ld1'):
                if self.setsub(self.key_of(e), t): ch[0] = True
            elif e[0] == 'fn' and isinstance(e[1], int) and t in ('c', 'b'):
                p = self.dc.procs[e[1]]
                if p.isfunc and p.ressize == 1 and self.setsub(p.resaddr, t): ch[0] = True

        def vis(n):
            k = n[0]
            if k == 'bin':
                op, l, r = n[1], n[2], n[3]
                if op in BYTEBOOL:
                    hint(l, 'b'); hint(r, 'b')
                elif op in CMPOPS:
                    tl, tr = self.tyof(l), self.tyof(r)
                    if tl in ('c', 'b'): hint(r, tl)
                    if tr in ('c', 'b'): hint(l, tr)
            elif k == 'un' and n[1] == 'not':
                hint(n[2], 'b')
            elif k == 'sch':
                hint(n[1], 'c')
            elif k == 'assign':
                lhs, rhs = n[2], n[3]
                key = None
                if lhs[0] == 'var' and lhs[2] == 1: key = lhs[1]
                elif lhs[0] == 'ind' and lhs[2] == 1:
                    key = self.key_of(('ld1', lhs[1]))
                    if key is None and lhs[1][0] == 'v' and len(lhs[1]) == 2 and lhs[1][1] in self.varparams and getattr(self, 'scalarpar', {}).get(lhs[1][1]) == 1:
                        key = ('vp', lhs[1][1])                                           # var-Byte-Parameter: Typ aus den Zuweisungen
                if key is not None:
                    t = self.tyof(rhs)
                    if self.setsub(key, t): ch[0] = True
                    if rhs[0] == 'fn' and self.sub.get(key) in ('c', 'b'): hint(rhs, self.sub[key])
                    if rhs[0] in ('b', 'ld1'):
                        rk = self.key_of(rhs)
                        if rk is not None and key in self.sub and rk not in self.sub:
                            self.sub[rk] = self.sub[key]; ch[0] = True
                        if rk is not None and rk in self.sub and key not in self.sub:
                            self.sub[key] = self.sub[rk]; ch[0] = True
            elif k == 'if' or k == 'while':
                hint(n[2], 'b')
            elif k == 'repeat':
                hint(n[3], 'b')
            elif k == 'write':
                for kind, val, w in n[3]:
                    if kind == 'char': hint(val, 'c')
                    elif kind == 'bool': hint(val, 'b')
            elif k == 'read':
                for kind, ad, ex in n[3]:
                    if kind == 'char':
                        kk = None
                        b, t, o = analyze_addr(ad)
                        if b[0] == 'adr' and not t: kk = b[1]
                        elif b[0] == 'adr': kk = ('e', b[1], o)
                        elif b[0] == 'v' and len(b) == 2 and not t and not o and b[1] in self.varparams and getattr(self, 'scalarpar', {}).get(b[1]) == 1: kk = ('vp', b[1])      # var-Byte-Parameter als Zeichen gelesen
                        if kk is not None and self.setsub(kk, 'c'): ch[0] = True
            elif k == 'fn' and isinstance(n[1], int):
                pr = self.dc.procs[n[1]]
                for (pa, ps), arg in zip(pr.params, n[2]):
                    if ps == 1:
                        t = self.tyof(arg)
                        if t in ('c', 'b') and self.setsub(pa, t): ch[0] = True
                        elif pa in self.sub and arg[0] in ('b', 'ld1'): hint(arg, self.sub[pa])
                        elif arg[0] == 'ld1' and self.strchar(arg[1]) and self.setsub(pa, 'c'): ch[0] = True
            elif k == 'pcall':
                pr = self.dc.procs[n[2]]
                for (pa, ps), arg in zip(pr.params, n[3]):
                    if pa in self.varparams and getattr(self, 'scalarpar', {}).get(pa) == 1 and arg[0] in ('adr', 'adjk'):       # var-Byte-Parameter <-> Argumentvariable / with-Feld
                        vk = ('vp', pa)
                        if arg[0] == 'adjk':
                            if arg[1][0] != 'v' or len(arg[1]) != 2 or arg[1][1] not in self.withtmps: continue
                            ak = ('w', arg[1][1], arg[2])
                        else: ak = arg[1]
                        if ak in self.sub and vk not in self.sub: self.sub[vk] = self.sub[ak]; ch[0] = True
                        elif vk in self.sub and ak not in self.sub and self.sub[vk] in ('c', 'b'): self.sub[ak] = self.sub[vk]; ch[0] = True
                    if ps == 1:
                        t = self.tyof(arg)
                        if self.setsub(pa, t): ch[0] = True
                        if arg[0] in ('b', 'ld1') and pa in self.sub:
                            rk = self.key_of(arg)
                            if rk is not None and rk not in self.sub:
                                self.sub[rk] = self.sub[pa]; ch[0] = True
            elif k == 'case':
                pass
        for pr, st in self.blocks(): walk(st, vis)
        for pr in self.dc.proclist:
            if pr.isfunc and pr.ressize == 1:
                pass
        if not ch[0]: break


Gen.infer_types = infer_types


# =====================================================================================
#  Teil 3: Layout-Simulation, Ausgabe
# =====================================================================================
def size_blobs(self):
    """Groessen der nur ueber Adresse benutzten Variablen (Felder/Strings) aus Nachbarschaft."""
    self.top = self.dc.datahi - self.dc.topoff
    vs = sorted(self.vars.values(), key=lambda v: v.addr)
    glob = [v for v in vs if self.isdata(v.addr)]
    for v in glob:
        if v.kind != 'blob': continue
        higher = [w for w in glob if w.addr > v.addr]
        nxt = higher[0].addr if higher else self.top
        if higher and v.owner is not None:
            # hoechste Variable der Prozedur? dann liegt der Reserve-Bereich darueber
            same = [w for w in higher if w.owner is v.owner and w.role == 'var']
            if not same:
                o_ = v.owner
                nxt -= (8 if (not o_.isfunc and not o_.params and o_ not in getattr(self, 'procres', {})) else self.res(o_))
        v.size = max(1, nxt - v.addr)
        sm = self.stracc.get(v.addr)
        if sm is not None and sm >= 0 and v.size < sm + 1 and v.addr not in self.arracc: v.size = sm + 1          # laenger als die Luecke: String bekannter Maximallaenge
        elif sm is not None and sm >= 0 and v.size < sm + 1 and v.addr in self.svwhole and all(tl and not off for tl, sz_, off, sm_ in self.arracc[v.addr]) and                 all(isinstance(i, tuple) and i[0] == 'k' and i[1] == 0 for tl, sz_, off, sm_ in self.arracc[v.addr] for s_, lo_, i in tl): v.size = sm + 1
        self.classify_blob(v)
    for v in vs:
        if v.iscon and v.kind == 'blob':
            higher = [w for w in vs if w.iscon and w.addr > v.addr]
            reg = [hi for lo, hi in ([(self.dc.constlo, self.dc.consthi)] if self.dc.constlo else []) + list(self.dc.topconst) if lo <= v.addr < hi]
            end = reg[0] if reg else self.dc.consthi
            v.size = min(higher[0].addr if higher else end, end) - v.addr
            m_ = self.dc.m
            if v.addr in self.svwhole and 0 < m_[v.addr] and v.addr not in self.arracc and 1 + m_[v.addr] <= v.size + 1 and 1 + m_[v.addr] <= end - v.addr:
                ml_ = m_[v.addr]; sm_ = self.stracc.get(v.addr)
                if sm_ is not None and sm_ > ml_ and 1 + sm_ <= end - v.addr: ml_ = sm_          # Zielvariable laenger als der Inhalt (STORESTRING-Laenge)
                v.kind = 'str'; v.maxlen = ml_; v.size = 1 + ml_; v.dims = None; continue          # Pascal-String-Konstante
            self.classify_blob(v)


Gen.size_blobs = size_blobs


def build_tree(self):
    dc = self.dc
    self.children = {None: []}
    for pr in dc.proclist:
        self.children.setdefault(pr, [])
    for pr in sorted(dc.proclist, key=lambda p: p.entry):
        self.children[pr.parent].append(pr)
    self.byown = {}
    for v in self.vars.values():
        if v.iscon or v.role != 'var': continue
        if v.addr in self.hidden: continue                                          # Teil eines Record-Parameters/-Arguments
        self.byown.setdefault(v.owner, []).append(v)


Gen.build_tree = build_tree


def subtree_vars(self, pr):
    res = list(self.byown.get(pr, []))
    for c in self.children[pr]: res += self.subtree_vars(c)
    return res


Gen.subtree_vars = subtree_vars


def proc_header_vars(self, pr):
    hv = []
    if pr.isfunc and pr.resaddr in self.vars: hv.append(self.vars[pr.resaddr])
    for (a, s) in pr.params:
        if a in self.vars: hv.append(self.vars[a])
    return hv


Gen.proc_header_vars = proc_header_vars


def proc_high(self, pr):
    if pr.frame and not pr.isfunc and not pr.params and not self.subtree_vars(pr):
        return pr.frame[0] + pr.frame[1]
    hv = self.proc_header_vars(pr)
    if pr.isfunc or pr.params:
        # Ergebnis/Parameter: Obergrenze = hoechste Adresse+Groesse
        allv = [pr.resaddr + pr.ressize] if pr.isfunc else []
        allv += [a + s for (a, s) in pr.params]
        return max(allv)
    sv = self.subtree_vars(pr)
    if sv: return max(v.addr + v.size for v in sv) + self.res(pr)
    return None


Gen.proc_high = proc_high
Gen.reserve = 8
Gen.procres = {}


def res(self, pr):
    """Reserve (Bytes) unter dem Kopf einer Prozedur: 2 * {$W n}; ohne Angabe 8."""
    if pr is None: return self.reserve
    if pr in self.procres: return self.procres[pr]
    return max(self.reserve, 2 * self.withdepth(pr))


def withdepth(self, pr):
    """Anzahl der with-Variablen der Prozedur (je 2 Byte Reserve)."""
    return sum(1 for t, (a, sc) in self.withmap.items() if sc is pr)


Gen.withdepth = withdepth


Gen.res = res


def infer_procres(self):
    """Reserve je Prozedur aus dem Abstand zwischen Kopf (niedrigste Parameteradresse) und der obersten darunter liegenden Variablen."""
    self.procres = {}
    for pr in self.dc.proclist:
        hdr = ([pr.resaddr] if pr.isfunc else []) + [a for (a, s) in pr.params]
        if not hdr: continue
        below = [v.addr + (v.size or 1) for v in self.byown.get(pr, []) if v.addr not in self.hidden]
        for c in self.children[pr]:
            ch = ([(c.resaddr, c.ressize)] if c.isfunc else []) + list(c.params)
            if ch: below.append(max(a + s for a, s in ch))
            elif not c.isfunc and not self.children[c]:
                ov_ = [v.addr + (v.size or 1) for v in self.byown.get(c, []) if v.addr not in self.hidden]
                if ov_: below.append(max(ov_))
        if below:
            r = min(hdr) - max(below)
            if r in (0, 2, 4, 6, 8): self.procres[pr] = r
    # Prozeduren ohne Kopfdaten, aber mit Lokalen: oberste Lokale bekannter Groesse -> Luecke zur naechsthoeheren Variablen; sonst 8
    for pr in self.dc.proclist:
        if pr in self.procres or pr.isfunc or pr.params: continue
        own = [v for v in self.byown.get(pr, []) if v.addr not in self.hidden]
        if not own: continue
        top = max(own, key=lambda v: v.addr)
        if not top.size: continue
        hi = [v.addr - (self.res(v.owner) if v.role in ('par', 'res') and v.owner is not None and v.addr == min([a_ for a_, s_ in ([(v.owner.resaddr, 0)] if v.owner.isfunc else []) + list(v.owner.params)]) else 0)
              for v in self.vars.values() if v.addr >= top.addr + top.size and not v.iscon and v.owner is not pr and self.isdata(v.addr)]
        if hi:
            r = min(hi) - (top.addr + top.size)
            if r in (0, 2, 4, 6, 8): self.procres[pr] = r
    # Prozeduren ohne eigene Variablen: Abstand zum Kopf der naechsten Prozedur derselben Ebene (ohne Variable dazwischen)
    for owner in [None] + list(self.dc.proclist):
        sib = self.children[owner]
        for i, pr in enumerate(sib[:-1]):
            if pr in self.procres or self.byown.get(pr) or self.children[pr]: continue
            hdr = ([pr.resaddr] if pr.isfunc else []) + [a for (a, s) in pr.params]
            if not hdr: continue
            nx = sib[i + 1]
            nh = ([(nx.resaddr, nx.ressize)] if nx.isfunc else []) + list(nx.params)
            if not nh: continue
            r = min(hdr) - max(a + s for a, s in nh)
            if r in (0, 2, 4, 6, 8) and not any(max(a + s for a, s in nh) <= v.addr < min(hdr) for v in self.vars.values() if v.role == 'var'): self.procres[pr] = r


Gen.infer_procres = infer_procres


def proc_low(self, pr):
    sv = self.subtree_vars(pr)
    cands = [v.addr for v in sv]
    h = self.proc_high(pr)
    if h is not None:
        hdr = [pr.resaddr] if pr.isfunc else []
        hdr += [a for (a, s) in pr.params]
        low_hdr = min(hdr) if hdr else h
        cands.append(low_hdr - self.res(pr))
    if not cands and pr.frame: return pr.frame[0]
    return min(cands) if cands else None


Gen.proc_low = proc_low


def scope_stream(self, owner, cursor):
    """Liefert (items, cursor).  items: ('var',v) ('fill',n) ('proc',pr)."""
    vs = sorted(self.byown.get(owner, []), key=lambda v: -v.addr)
    vi = 0
    items = []

    def put_var():
        nonlocal vi, cursor
        v = vs[vi]; vi += 1
        if cursor > v.addr + v.size:
            items.append(('fill', cursor - (v.addr + v.size)))
        items.append(('var', v)); cursor = v.addr

    for pr in self.children[owner]:
        high = self.proc_high(pr)
        if high is not None:
            while vi < len(vs) and vs[vi].addr >= high: put_var()
            if cursor > high: items.append(('fill', cursor - high)); cursor = high
            items.append(('proc', pr))
            low = self.proc_low(pr)
            cursor = low if low is not None else cursor - self.res(pr)
        else:
            while vi < len(vs) and vs[vi].addr + vs[vi].size == cursor: put_var()
            items.append(('proc', pr)); cursor -= self.res(pr)
    while vi < len(vs): put_var()
    return items, cursor


Gen.scope_stream = scope_stream


def build_decls(self):
    self.top = self.dc.datahi - self.dc.topoff
    self.decl = {}
    items, cur = self.scope_stream(None, self.top)
    self.decl[None] = items
    for pr in self.dc.proclist:
        hi = self.proc_high(pr)
        # Innen: Cursor nach Header = (niedrigste Parameter) - self.reserve
        hdr = ([pr.resaddr] if pr.isfunc else []) + [a for (a, s) in pr.params]
        base = (min(hdr) if hdr else (hi if hi is not None else 0)) - self.res(pr)
        if hi is None: base = 0
        self.decl[pr] = self.scope_stream(pr, base)[0]


Gen.build_decls = build_decls


# ---------------------------------------------------------------- Namen
def assign_names(self):
    dc = self.dc
    for pr in sorted(dc.proclist, key=lambda p: p.entry):
        pr.name = self.nm('func' if pr.isfunc else 'proc')
    self.lab = {}
    for a in sorted(self.vars):
        pass
    order = []

    def visit(owner):
        for kind, x in self.decl.get(owner, []):
            pass
    # Variablennamen in Deklarationsreihenfolge
    def rec(owner):
        if owner is not None:
            for v in self.proc_header_vars(owner):
                v.name = self.nm('par_' if v.role == 'par' else 'res_') if False else self.nm('par')
            for (a, s) in owner.params: pass
        for kind, x in self.decl.get(owner, []):
            if kind == 'var': x.name = self.nm('var')
            elif kind == 'proc': rec(x)
    rec(None)
    for pr in dc.proclist:
        for (a, s) in pr.params:
            if a in self.vars and self.vars[a].name is None: self.vars[a].name = self.nm('par')
    for v in self.vars.values():
        if v.name is None: v.name = self.nm('var')


Gen.assign_names = assign_names


# =====================================================================================
#  Teil 4: Ausdruecke
# =====================================================================================
def vname(self, a, size=2):
    if a in self.embedded: return '%s.%s' % (self.embedded[a][0].name, self.fieldname(self.embedded[a][0].rec, self.embedded[a][1]))
    v = self.vars.get(a)
    if v is None and not self.ismem(a):                                              # feste Speicheradresse (CP/M-Bereich): absolute-Variable
        key = (a, 'b' if size == 1 else 'i')
        if key not in self.absscal: self.absscal[key] = self.nm('abs')
        return self.absscal[key]
    if v is None: raise Fail('unbekannte Variable %04X' % a)
    if v.role == 'res': return self.resname[a]
    return v.name


Gen.vname = vname


def subname(self, key):
    s = self.sub.get(key)
    return {'c': 'char', 'b': 'boolean'}.get(s, 'byte')


Gen.subname = subname


def idxexpr(self, ix):
    """Index-Ausdruck: Boolean/Char-Bytes brauchen ord(..) (TP 3 erlaubt keinen Boolean-Index)."""
    t = self.pe(ix, 'i')
    ty = None
    try: ty = self.tyof(ix)
    except Exception: pass
    if ix[0] == 'ld1' and ix[1][0] == 'v' and len(ix[1]) == 2 and ix[1][1] in self.vars and self.vars[ix[1][1]].isvar:
        ty = self.sub.get(('vp', ix[1][1])) or ty                                       # var-Byte-Parameter
    if ty in ('b', 'c') and ix[0] in ('b', 'ld1'): return 'ord(%s)' % self.pe(ix, ty)
    return t


Gen.idxexpr = idxexpr


def is_elemidx(self, t):
    sz, ix = split_stride(t)
    return sz in (16, 32, 64, 128) and ix[0] in ('pred', 'v', 'add', 'b')


Gen.is_elemidx = is_elemidx


def lval(self, addr, size, want=None):
    """Adressausdruck -> Pascal-Lvalue."""
    if addr[0] == 'bin' and addr[1] == '-' and addr[3][0] == 'k':                    # Zeiger - k  ->  mem[ptr - k]
        k = S(addr[3][1])
        base = self.pe(addr[2], 'i', 4)
        return ('mem[%s - %d]' % (base, k)) if size != 2 else ('mem[%s - %d] + mem[%s - %d] * 256' % (base, k, base, k - 1))
    b, terms, off = analyze_addr(addr)
    if b[0] == 'adr' and b[1] in self.embedded and not terms and not off: return self.vname(b[1])
    if b[0] == 'k' and not terms:                      # absolute Speicheradresse: mem[...] / memw[...]
        a = (b[1] + off) & 0xFFFF
        if size == 2:                                                                 # memw gibt es in TP 3 nicht: absolute Integer-Variable
            key = (a, 'i')
            if key not in self.absscal: self.absscal[key] = self.nm('abs')
            return self.absscal[key]
        return 'mem[$%X]' % a
    if b[0] == 'adr' and self.dc.isspan(b[1]) and b[1] not in self.vars and terms:           # indiziertes Literal im Code: typisierte Konstante
        span = [(lo, hi) for lo, hi in self.dc.skipspans if lo <= b[1] < hi][0]
        key = (span[0], span[1])
        if key not in self.arrconsts: self.arrconsts[key] = self.nm('lit')
        idx = ','.join(self.pe(peel_adjust(split_stride(t)[1])[1], 'i') for t in terms)
        lo = b[1] - span[0]
        return '%s[%s]' % (self.arrconsts[key], idx if not lo else '%s + %d' % (idx, lo))
    if b[0] in ('k', 'adr') and terms and len(terms) == 1 and not off and size == 1 and terms[0][0] == 'pred' and (b[0] == 'k' or not self.ismem(b[1])):
        key = (b[1], 'arr')                                                              # absolute-Array: a[i] statt mem[adr + pred(i)]
        if key not in self.absscal: self.absscal[key] = self.nm('abs')
        return '%s[%s]' % (self.absscal[key], self.pe(terms[0][1], 'i'))
    if b[0] == 'k' and terms and size in (0, 1) and self.dc.ver.major < 4 and not self.ismem(b[1]) and self.is_elemidx(terms[0]):          # absolutes Array von Elementen: arr[i].feld[k]
        sz0, ix0 = split_stride(terms[0])
        lo0, ix1 = peel_adjust(ix0)
        key = (b[1], sz0)
        if key not in self.absarrs: self.absarrs[key] = self.nm('absarr')
        el = '%s[%s]' % (self.absarrs[key], self.pe(ix1, 'i'))
        rr = [r_ for r_ in getattr(self, 'mergedrec', {}).values() if r_.size == sz0]
        if len(terms) == 1 and off == 0 and size == 1 and not rr:                            # einzelnes Byte am Elementanfang: arr[i][1]
            return '%s[1]' % el
        if rr:
            fo = max([o_ for o_ in sorted(rr[0].fields) if o_ <= off] or [0])
            fld = self.fieldname(rr[0], fo)
            sub_ = off - fo
            if len(terms) >= 2:
                lo2, ix2 = peel_adjust(split_stride(terms[1])[1])
                return '%s.%s[%s]' % (el, fld, self.pe(ix2, 'i') if not sub_ else '%s + %d' % (self.pe(ix2, 'i'), sub_))
            fsz_ = rr[0].fields.get(fo, 1)
            if (fsz_ > 1 or fo in getattr(rr[0], 'varidx', ())) and size == 1: return '%s.%s[%d]' % (el, fld, sub_ + 1)                 # ein Byte in einem Feld
            return '%s.%s' % (el, fld) if not sub_ else '%s.%s[%d]' % (el, fld, sub_ + 1)
    if b[0] in ('k', 'adr') and terms and (b[0] == 'k' or not self.ismem(b[1])):
        base = '$%X' % ((b[1] + off) & 0xFFFF)
        if size == 2 and len(terms) == 1:                                            # memw[basis + 2*i] = absolutes Integer-Array an basis
            sz_, ix_ = split_stride(terms[0])
            if sz_ == 2:
                lo_, ix2_ = peel_adjust(ix_)
                key = ((b[1] + off) & 0xFFFF, 'iarr')
                self.iarrlo[key[0]] = min(self.iarrlo.get(key[0], lo_), lo_)
                if key not in self.absscal: self.absscal[key] = self.nm('abs')
                return '%s[%s]' % (self.absscal[key], self.pe(ix2_, 'i'))
        idx = ' + '.join(self.pe(x, 'i') for x in terms)
        return ('memw[%s + %s]' if size == 2 else 'mem[%s + %s]') % (base, idx)
    if b[0] == 'adr':
        v = self.vars.get(b[1])
        if v is None: raise Fail('Adresse %04X' % b[1])
        if b[1] in self.hidden and b[1] in self.embedded:                                    # Feld eines Record-Parameters/-Arguments
            ov, off0 = self.embedded[b[1]]
            idx = [self.pe(peel_adjust(split_stride(t)[1])[1], 'i') for t in terms]
            fn0 = self.ovname(ov.rec, off0) if (idx and off0 in getattr(ov.rec, 'overlay', {})) else self.fieldname(ov.rec, off0)
            return '%s.%s%s' % (ov.name, fn0, ''.join('[%s]' % i for i in idx))
        if not terms and not off: return self.vname(b[1])
        if v.kind == 'recvar' and v.rec is not None and (terms or off):                           # Zugriff in einen Record: Feld waehlen, Index innerhalb des Feldes
            offs_ = sorted(v.rec.fields)
            tot_ = off
            fo = max([o_ for o_ in offs_ if o_ <= tot_] or [0])
            sub_ = tot_ - fo
            fld = '%s.%s' % (v.name, self.fieldname(v.rec, fo))
            if terms and not sub_ and fo in getattr(v.rec, 'overlay', {}): fld = '%s.%s' % (v.name, self.ovname(v.rec, fo))
            if terms:
                ixs = [self.idxexpr(peel_adjust(split_stride(t)[1])[1]) for t in terms]
                if sub_: ixs = ['%s + %d' % (ixs[0], sub_)] + ixs[1:]
                return '%s[%s]' % (fld, ','.join(ixs))
            return fld if not sub_ else '%s[%d]' % (fld, sub_ + 1)
        idx = []
        for t in terms:
            s, x = split_stride(t)
            lo, ix = peel_adjust(x)
            if v.kind == 'str': idx.append(self.pe(x, 'i'))
            else: idx.append(self.idxexpr(ix))
        if v.kind == 'arr' and v.dims is not None:
            if v.ekind == 'str' and len(idx) == 2 and len(v.dims) == 1: s = '%s[%s][%s]' % (v.name, idx[0], idx[1])        # array of string: a[i][k]
            else: s = '%s[%s]' % (v.name, ','.join(idx))
        else:
            s = '%s[%s]' % (v.name, ','.join(idx))
        if v.kind == 'arr' and v.rec is not None:
            if not self.nofield and not (off == 0 and 0 not in v.rec.fields): s += '.' + self.fieldname(v.rec, off)
        elif off and v.kind != 'str':
            s = '%s[%d]' % (v.name, off) if not terms else s
        return s
    if b[0] == 'v':
        a = b[1]
        if a in self.withtmps:
            rec = self.withrec.get(a)
            if rec is None: raise Fail('with ohne Record')
            fn = self.fieldname(rec, off)
            if terms: fn += ''.join('[%s]' % self.pe(peel_adjust(split_stride(t)[1])[1], 'i') for t in terms)
            return fn
        v = self.vars.get(a)
        sp = getattr(self, 'scalarpar', {}).get(a)
        if v is not None and v.isvar and sp == 'str' and not terms and off:
            return '%s[%d]' % (v.name, off)
        if v is not None and v.isvar and sp == 'str' and not terms and not off and size == 1:
            return '%s[0]' % v.name                                          # Laengenbyte des String-Parameters
        if v is not None and v.isvar and isinstance(sp, tuple) and not terms:
            return '%s[%d]' % (v.name, off) if off else v.name
        if v is not None and v.isvar and terms and len(terms) == 1 and sp == 1 and not off:                          # var-Parameter als Byte-Puffer: p[idx]
            self.bufpar.add(a)
            return '%s[%s]' % (v.name, self.pe(terms[0], 'i'))
        if v is not None and v.isvar and terms and sp == 'str':
            def sidx(x):
                t = self.pe(x, 'i')
                return 'ord(%s)' % t if x[0] == 'ld1' and t.endswith('[0]') else t              # Laengenbyte als Index: ord(s[0])
            return '%s[%s]' % (v.name, ','.join(sidx(x) for x in terms))
        if v is not None and v.isvar and not terms and off == 0 and size != 0 and self.varsz.get(a, {}).get(0) is None and not self.varsz.get(a):
            return v.name
        if v is not None and v.isvar:
            r = self.varrec(a)
            if r is not None and terms and a in self.vrecs and off in getattr(self.vrecs[a], 'arrfields', {}):       # Element eines Array-Feldes
                idx = [self.pe(peel_adjust(split_stride(t)[1])[1], 'i') for t in terms]
                return '%s.%s%s' % (v.name, self.fieldname(r, off), ''.join('[%s]' % i for i in idx))
            if r is not None and terms and a in getattr(self, 'arrpar', {}):                       # var-Parameter ist ein Array von Records: par[i].feld
                idx = ','.join(self.pe(peel_adjust(split_stride(t)[1])[1], 'i') for t in terms)
                return '%s[%s].%s' % (v.name, idx, self.fieldname(r, off))
            if r is not None:
                if size == 0 and off in self.strfield.get(a, {}): pass
                return '%s.%s' % (v.name, self.fieldname(r, off))
            return v.name
        if v is not None and not v.isvar and a not in self.ptrvar and v.kind == 'int' and (terms or off):
            idx = ' + '.join([v.name] + [self.pe(peel_adjust(split_stride(t)[1])[1] if False else t, 'i', 4) for t in terms] + (['%d' % off] if off else []))
            if size == 2:
                lo = idx; hi = idx + ' + 1'
                return 'mem[%s] + mem[%s] * 256' % (lo, hi)
            return 'mem[%s]' % idx
        if a in self.ptrvar and not terms:
            return '%s^.%s' % (v.name, self.fieldname(self.ptrvar[a], off))
        if v is not None and a in getattr(self, 'bufptr', set()) and not terms and not off: return '%s^' % v.name                      # Puffer-Zeiger: p^
        if v is not None and v.kind == 'int' and not v.isvar: return 'mem[%s]' % v.name                 # Wert als Speicheradresse
        if v is not None: return '%s^' % v.name
    if size == 1 and addr[0] in ('add', 'bin', 'ld1', 'ld2'): return 'mem[%s]' % self.pe(addr, 'i')       # berechnete Adresse
    raise Fail('lval %s' % (addr,))


Gen.lval = lval


def fieldname(self, rec, off):
    if off not in rec.fnames:
        for o in sorted(rec.fields):
            if o not in rec.fnames: rec.fnames[o] = self.nm('field')
        if off not in rec.fnames: rec.fnames[off] = self.nm('field')
    return rec.fnames[off]


Gen.fieldname = fieldname


def pe(self, e, want='i', prec=0):
    """Ausdruck drucken.  want: 'i' Integer, 'c' Char, 'b' Boolean, 's' String."""
    k = e[0]
    if k == 'k':
        if want != 'p' and e[1] in self.dc.procs and e[1] > 0x100 and not self.ismem(e[1]) and getattr(self.dc.procs[e[1]], 'name', None): return 'addr(%s)' % self.dc.procs[e[1]].name
        v = e[1]
        if want == 'p' and v == 0: return 'nil'
        if want == 'c': return pchar(v)
        if want == 'b': return 'true' if v == 1 else ('false' if v == 0 else str(S(v)))
        return str(S(v))
    if k in ('v', 'b') and len(e) == 2 and e[1] not in self.vars and e[1] not in self.embedded and not self.ismem(e[1]):
        key = (e[1], 'b' if k == 'b' else 'i')                                          # absolute Speicheradresse: absolute-Variable
        if key not in self.absscal: self.absscal[key] = self.nm('abs')
        return self.absscal[key]
    if k == 'adr': return self.vname(e[1])
    if k == 'addrof': return 'addr(%s)' % self.vname(e[1])
    if k == 'v' and len(e) == 2 and e[1] in self.vars and self.vars[e[1]].kind == 'recvar' and self.vars[e[1]].rec is not None:
        v = self.vars[e[1]]
        return '%s.%s' % (v.name, self.fieldname(v.rec, 0))                          # erstes Feld des Records
    if k == 'v':
        if want == 'c' and e[1] in self.vars and self.vars[e[1]].kind == 'int' and self.vars[e[1]].size == 2 and not self.vars[e[1]].isvar:
            return 'chr(%s)' % self.vname(e[1])                                       # 16-Bit-Integer als Zeichen
        return self.vname(e[1])
    if k == 'b':
        v = self.vars.get(e[1])
        if v is not None and v.kind == 'int': return 'lo(%s)' % v.name
        if want == 'i' and prec >= 1 and self.sub.get(e[1]) == 'c': return 'ord(%s)' % self.vname(e[1])
        return self.vname(e[1])
    if k == 'ld1' and want == 'i' and prec >= 1 and self.tyof(e) == 'c': return 'ord(%s)' % self.lval(e[1], 1)
    if k == 'ld1' and want == 'i' and self.tyof(e) == 'c' and self.strchar(e[1]): return 'ord(%s)' % self.lval(e[1], 1)
    if k in ('ld1', 'ld2'): return self.lval(e[1], 1 if k == 'ld1' else 2)
    if k == 'succ': return 'succ(%s)' % self.pe(e[1], want)
    if k == 'pred': return 'pred(%s)' % self.pe(e[1], want)
    if k == 'un':
        op = e[1]
        if op == 'not' or op == 'not16':
            s = 'not ' + self.pe(e[2], 'b' if op == 'not' else 'i', 9)
            return '(%s)' % s if prec > 5 else s
        if op == 'neg': return '-' + self.pe(e[2], 'i', 9)
    if k in ('add', 'adjk', 'succ', 'pred') and want == 'c':
        return 'chr(%s)' % self.pe(e, 'i')
    if k == 'bin' and want == 'c' and e[1] in ('and', 'and16', 'or', 'or16', 'xor', 'xor16', '+', '-', '*'):
        return 'chr(%s)' % self.pe(e, 'i')
    if k == 'bin':
        op = e[1]
        if op in CMPOPS:
            tl, tr = self.tyof(e[2]), self.tyof(e[3])
            w = 'c' if 'c' in (tl, tr) else ('b' if 'b' in (tl, tr) else ('s' if 's' in (tl, tr) else 'i'))
            if self.isptr(e[2]) or self.isptr(e[3]): w = 'p'
            if w == 'c':                                                              # mem[...] (Byte) gegen Zeichen: ord() um das Zeichen
                for i_, o_ in ((2, 3), (3, 2)):
                    if e[i_][0] == 'ld1' and self.pe(e[i_], 'i', 4).startswith('mem[') and self.tyof(e[o_]) == 'c':
                        a_ = self.pe(e[i_], 'i', 4); b_ = 'ord(%s)' % self.pe(e[o_], 'c', 4)
                        s = ('%s %s %s' % (a_, op, b_)) if i_ == 2 else ('%s %s %s' % (b_, op, a_))
                        return '(%s)' % s if prec > 3 else s
            s = '%s %s %s' % (self.pe(e[2], w, 4), op, self.pe(e[3], w, 4))
            return '(%s)' % s if prec > 3 else s
        sop = PASOP.get(op, op)
        for i_ in (2, 3):                                                          # Adresse einer strukturierten Variablen im Rechenausdruck: addr(x)
            x_ = e[i_]
            if x_[0] == 'adr' and x_[1] in self.vars and self.vars[x_[1]].kind in ('str', 'arr', 'fill', 'blob', 'recvar', 'text', 'file', 'ofile', 'real', 'set') and op not in CMPOPS:
                e = e[:i_] + (('addrof', x_[1]),) + e[i_ + 1:]
        if op in BYTEBOOL:
            w = 'b'
        else:
            w = 'i'
        p = {'and': 5, 'and16': 5, '*': 5, 'div': 5, 'mod': 5, 'shl': 5, 'shr': 5}.get(op, 4)
        s = '%s %s %s' % (self.pe(e[2], w, p), sop, self.pe(e[3], w, p + 1))
        return '(%s)' % s if prec > p else s
    if k == 'fn':
        n = e[1]; args = e[2]
        if isinstance(n, int):
            pr = self.dc.procs[n]
            pa = []
            for (a, s), ar in zip(pr.params, args): pa.append(self.parg(a, s, ar))
            txt = pr.name + ('(%s)' % ','.join(pa) if pa else '')
            if want == 'c' and pr.isfunc and pr.ressize == 1 and self.sub.get(pr.resaddr) not in ('c', 'b'): return 'chr(%s)' % txt      # Byte-Funktion als Zeichen
            return txt
        if n == 'keypressed': return 'keypressed'
        if n == 'upcase': return ('ord(upcase(%s))' if want == 'i' and prec >= 1 else 'upcase(%s)') % self.pe(args[0], 'c')
        if n == 'odd': return 'odd(%s)' % self.pe(args[0])
        if n == 'strtochar' and args[0][0] == 'sfn' and args[0][1] == 'copy' and args[0][2][2] == ('k', 1):                    # strtochar(copy(s,i,1)) = s[i]
            r_ = '%s[%s]' % (self.pe(args[0][2][0], 's'), self.pe(args[0][2][1]))
            return 'ord(%s)' % r_ if want == 'i' else r_
        if n == 'strtochar': return self.pe(args[0], 's')
        if n == 'length': return 'length(%s)' % self.pe(args[0], 's')
        if n == 'pos': return 'pos(%s,%s)' % (self.pe(args[0], 's'), self.pe(args[1], 's'))
        if not args: return n
        return '%s(%s)' % (n, ','.join(self.pe(a) for a in args))
    if k == 'sk':
        return pstr(e[1]) if want != 'c' else pchar(e[1][0])
    if k == 'sv' and e[1][0] == 'k' and not self.ismem(e[1][1]):
        key = (e[1][1], 127)
        if key not in self.absvars: self.absvars[key] = self.nm('abs')
        return self.absvars[key]
    if k == 'sv':
        if e[1][0] == 'adr' and e[1][1] in self.vars and self.vars[e[1][1]].kind == 'recvar' and self.vars[e[1][1]].rec is not None:
            v = self.vars[e[1][1]]
            if 0 in v.rec.fields: return '%s.%s' % (v.name, self.fieldname(v.rec, 0))
        return self.lval(e[1], 0)
    if k == 'sch':
        if e[1][0] in ('bin',) and e[1][1] in ('mod', 'div', 'and16', 'add', '-', '*', 'shr', 'shl', 'or16', 'xor16') or e[1][0] in ('succ', 'pred', 'adjk'):      # Zahlenausdruck als Zeichen: chr(...)
            return 'chr(%s)' % self.pe(e[1], 'i')
        return self.pe(e[1], 'c')
    if k == 'scat':
        a_ = e[1]
        if a_[0] == 'scat' and a_[1][0] == 'sch' and a_[2][0] == 'sch' and a_[1][1][0] == 'k' and a_[2][1][0] == 'k' and e[2][0] == 'sk':      # #a+#b+'text': TP ruft CONCAT je Zeichenpaar vor dem Text (concat(#a,#b) + 'text')
            return 'concat(%s,%s) + %s' % (self.pe(a_[1], 's'), self.pe(a_[2], 's'), self.pe(e[2], 's'))
        return '%s + %s' % (self.pe(e[1], 's'), self.pe(e[2], 's'))
    if k == 'sfn':
        n, args = e[1], e[2]
        if isinstance(n, int):
            pr = self.dc.procs[n]
            pa = [self.parg(a, sz, ar) for (a, sz), ar in zip(pr.params, args)]
            return pr.name + ('(%s)' % ','.join(pa) if pa else '')
        if n == 'copy': return 'copy(%s,%s,%s)' % (self.pe(args[0], 's'), self.pe(args[1]), self.pe(args[2]))
    if k in ('add', 'adjk', 'dbl'):
        t = self.pe_lin(e)
        return '(%s)' % t if prec > 4 else t
    raise Fail('pe %s' % (e,))


Gen.pe = pe


def isptr(self, e):
    if e[0] == 'v' and len(e) == 2: return e[1] in self.ptrvar
    if e[0] == 'ld2':
        from ptrs import match
        m = match(e[1])
        return bool(m and m[0] in self.ptrvar and (id(self.ptrvar[m[0]]), m[1]) in self.ptrfield)
    return False


Gen.isptr = isptr


def pe_lin(self, e):
    """Additionsausdruck (nicht als Adresse): a + b"""
    k = e[0]
    if k == 'add':
        return '%s + %s' % (self.pe(e[1], 'i', 4), self.pe(e[2], 'i', 5))
    if k == 'adjk':
        return '%s + %d' % (self.pe(e[1], 'i', 4), e[2])
    if k == 'dbl':
        return '%s + %s' % (self.pe(e[1], 'i', 4), self.pe(e[1], 'i', 5))
    raise Fail('pe_lin')


Gen.pe_lin = pe_lin


def parg(self, a, s, ar):
    v = self.vars.get(a)
    if ar[0] == 'rsave': return self.rexpr(ar[1])
    if ar[0] == 'k' and v is not None and v.isvar and (getattr(self, 'scalarpar', {}).get(a) == 'str' or a in self.strargs) and not self.ismem(ar[1]):
        key = (ar[1], 127)                                                              # fester Speicherplatz (z.B. $80): absolute-String
        if key not in self.absvars: self.absvars[key] = self.nm('abs')
        return self.absvars[key]
    if a in getattr(self, 'ptrparam', ()): return self.ptrtarget(ar)
    if ar[0] == 'v' and len(ar) == 2 and ar[1] in self.vars and self.vars[ar[1]].isvar and not (v is not None and v.isvar):      # Wert eines var-Parameters (Adresse) weitergeben
        return 'addr(%s)' % self.vname(ar[1])
    if v is not None and v.isvar and ar[0] == 'adr' and ar[1] in self.vars and self.vars[ar[1]].kind == 'recvar' and getattr(self, 'bufrec', None) is self.vars[ar[1]].rec and getattr(self, 'fileparam', {}).get(a) == 'file':
        return '%s.%s' % (self.vname(ar[1]), self.fieldname(self.bufrec, 0))                 # Datei-Parameter <- Datei im Puffer-Record
    if v is not None and v.isvar:
        if ar[0] == 'v' and len(ar) == 2 and ar[1] in self.vars and self.vars[ar[1]].isvar and getattr(self, 'bufrec', None) is v.rec: return self.vname(ar[1])
        if ar[0] == 'adr' and a in self.strargs and ar[1] in self.vars and self.vars[ar[1]].kind == 'recvar' and self.vars[ar[1]].rec is not None and 0 in self.vars[ar[1]].rec.fields: return '%s.%s' % (self.vname(ar[1]), self.fieldname(self.vars[ar[1]].rec, 0))      # String-Feld am Anfang eines Records
        if ar[0] == 'adr': return self.vname(ar[1])
        if a in self.vrecs:
            self.nofield = True
            try: return self.lval(ar, 0)
            finally: self.nofield = False
        return self.lval(ar, 0)
    if v is not None and v.kind == 'recvar' and getattr(self, 'bufrec', None) is v.rec and ar[0] == 'adr': return self.vname(ar[1])
    if ar[0] == 'adr' and v is not None and v.kind == 'int' and not v.isvar and not v.ptr and s == 2 and ar[1] in self.vars and self.vars[ar[1]].kind == 'recvar':
        return 'addr(%s)' % self.vname(ar[1])                                           # Adresse eines Records an Integer-Wertparameter
    if v is not None and v.kind == 'recvar' and ar[0] != 'sv':
        self.nofield = True
        try: return self.lval(ar, 0)
        finally: self.nofield = False
    if ar[0] == 'adr' and v is not None and v.ptr and v.rec is not None and not v.isvar and ar[1] in self.vars and self.vars[ar[1]].kind == 'recvar' and self.vars[ar[1]].rec is v.rec:
        return 'addr(%s)' % self.vname(ar[1])                                           # Zeiger-Wertparameter <- Adresse der Record-Variablen
    if ar[0] == 'adr' and ar[1] in self.vars and self.vars[ar[1]].kind == 'recvar' and self.vars[ar[1]].rec is not None and s <= 2:
        v2 = self.vars[ar[1]]
        return '%s.%s' % (v2.name, self.fieldname(v2.rec, 0))                       # Wertparameter: erstes Feld des Records
    if ar[0] == 'sset' and v is not None and v.kind == 'set': return self.setexpr(ar, 'c' if self.setchar.get(a) or self.setchar.get(v.addr) else 'i')
    if ar[0] == 'adr' and ar[1] in self.vars and v is not None and not v.isvar and s == 2 and self.vars[ar[1]].kind in ('arr', 'fill', 'blob', 'b1', 'int', 'str', 'recvar', 'real', 'set', 'text', 'file', 'ofile')             and not (self.vars[ar[1]].kind == 'recvar' and v.kind == 'recvar'):
        return 'addr(%s)' % self.vname(ar[1])                                           # Adresse einer strukturierten Variablen an Integer-Wertparameter
    if ar[0] == 'add' and v is not None and not v.isvar and s == 2:                              # Adresse eines Array-Elements (strukturiert) an Integer-Parameter
        bb, tt, oo = analyze_addr(ar)
        av = self.vars.get(bb[1]) if bb[0] == 'adr' else None
        if av is not None and av.kind == 'arr' and av.dims is not None and tt and len(tt) <= len(av.dims):
            return 'addr(%s)' % self.lval(ar, 0)
    if ar[0] == 'v' and len(ar) == 2 and v is not None and v.kind == 'int' and not v.isvar and not v.ptr and s == 2 and ar[1] in self.vars and (self.vars[ar[1]].ptr or ar[1] in getattr(self, 'bufptr', set())) and not self.vars[ar[1]].isvar:
        return 'ord(%s)' % self.vname(ar[1])                                            # Zeiger an Integer-Wertparameter
    want = 'i'
    t = self.sub.get(a)
    if s == 1 and t in ('c', 'b'): want = t
    if ar[0] == 'sk' or want == 'i' and False: pass
    return self.pe(ar, want)


Gen.parg = parg


# =====================================================================================
#  Teil 5: Anweisungen
# =====================================================================================
def ps(self, stmts, ind, labels):
    out = []
    pad = '  ' * ind
    for s in stmts:
        a = s[1]
        if a in labels and s[0] != 'with':
            out.append(pad[:-2] + self.labname(a) + ':' if ind else self.labname(a) + ':')
            self.placed.add(a)
        if s[0] in ('fio', 'write', 'read') and len(s) > 5 and isinstance(s[-1], bool) and self.iostate != s[-1]:
            self.iostate = s[-1]
            out.append(pad + ('{$I+}' if s[-1] else '{$I-}'))
        if s[0] == 'fcall' and len(s) > 5 and (s[2] in ('reset', 'rewrite', 'close', 'erase', 'rename', 'seek', 'blockread', 'blockwrite') or (s[2] == 'assign' and s[4] == 'T')) and self.iostate != s[5]:        # {$I-}: kein CHKIORES nach dem Aufruf
            self.iostate = s[5]
            out.append(pad + ('{$I+}' if s[5] else '{$I-}'))
        out += self.pstmt(s, ind, labels)
    return out


Gen.ps = ps


def labname(self, a):
    if a not in self.labmap: self.labmap[a] = self.nm('lab')
    return self.labmap[a]


Gen.labname = labname


