# Erstellt mit Claude Sonnet (Anthropic).
from z80dis import fmt
"""Anweisungsausgabe (wird in pasgen.Gen eingehaengt)."""
import re
from pasgen import *
from pasgen import Gen


def blk(self, stmts, ind, labels):
    pad = '  ' * ind
    body = self.ps(stmts, ind + 1, labels)
    return [pad + 'begin'] + body + [pad + 'end']


Gen.blk = blk


Gen.absvars = {}
Gen.arrpar = {}
Gen.moveparam = {}
Gen.litconsts = {}
Gen.litowner = {}
Gen.idxtop = {}
Gen.littop = {}
Gen.curproc = None


def bdosarg(self, x, i):
    """Argument von bdos/bios: Adresse einer Variablen -> addr(var) bzw. addr(var[idx])."""
    if i == 1 and x[0] == 'adr': return 'addr(%s)' % self.vname(x[1])
    if i == 1 and x[0] == 'add' and x[1][0] == 'adr':
        b, t, o = analyze_addr(x)
        if b[0] == 'adr' and b[1] in self.vars and len(t) == 1 and t[0][0] == 'k' and not o:
            v = self.vars[b[1]]
            return 'addr(%s[%d])' % (v.name, t[0][1])
    if i == 1 and x[0] == 'k' and x[1] in self.absvarsat: return 'addr(%s)' % self.absvarsat[x[1]]
    return self.pe(x)


Gen.bdosarg = bdosarg
Gen.absvarsat = {}


def uses_tmp_directly(self, tmp, inner):
    """Greift der Rumpf des inneren with (oder ein Geschwister) auf Felder des aeusseren Temporaeren zu?"""
    found = []
    def v(n):
        if n[0] in ('ld1', 'ind', 'st1', 'st2') or n[0] == 'adjk':
            pass
        if len(n) >= 2 and n[0] == 'adjk' and n[1] == ('v', tmp) and n is not inner[2]: found.append(1)
        if n[0] == 'v' and len(n) == 2 and n[1] == tmp: found.append(1)
    from pasgen import walk
    for st in inner[4]: walk(st, v)
    return bool(found)


Gen.uses_tmp_directly = uses_tmp_directly


def pstmt(self, s, ind, labels):
    pad = '  ' * ind
    k = s[0]
    if k == 'assign':
        lhs, rhs = s[2], s[3]
        if lhs[0] == 'var':
            a = lhs[1]
            want = 'i'
            if lhs[2] == 1: want = self.sub.get(a, 'i')
            if a in self.ptrvar:
                want = 'p'
                if rhs[0] == 'fn' and rhs[1] == 'bdoshl':
                    return [pad + '%s := ptr(%s);' % (self.vname(a), self.pe(rhs))]
            return [pad + '%s := %s;' % (self.vname(a, lhs[2]), self.pe(rhs, want))]
        if lhs[0] == 'ind' and lhs[2] == 1 and lhs[1][0] == 'adr' and lhs[1][1] in self.vars and self.vars[lhs[1][1]].kind == 'str':
            return [pad + 'mem[$%X] := %s;' % (lhs[1][1], self.pe(rhs))]                       # Laengenbyte (Adresse des Strings)
        if lhs[0] == 'ind':
            want = 'i'
            if lhs[2] == 1:
                kk = self.key_of(('ld1', lhs[1]))
                want = self.tyof(('ld1', lhs[1])) or 'i' if kk is not None else 'i'
                if want not in ('c', 'b'): want = 'i'
                if want == 'i' and self.strchar(lhs[1]): want = 'c'
                if want == 'i' and lhs[1][0] == 'v' and len(lhs[1]) == 2 and ('vp', lhs[1][1]) in self.sub: want = self.sub[('vp', lhs[1][1])]      # var-Byte-Parameter
                if want == 'i':                                                       # Record-Feld mit gleichem Typ in anderen Zugriffen (with/var)
                    bb, tt, oo = analyze_addr(lhs[1])
                    if bb[0] == 'v' and (bb[1] in self.withtmps or bb[1] in self.vrecs) and len(tt) <= 1:
                        rec = self.withrec.get(bb[1]) or self.vrecs.get(bb[1])
                        for k2, t2 in self.sub.items():
                            if isinstance(k2, tuple) and k2[0] == 'w' and k2[2] == oo and rec is not None and (self.withrec.get(k2[1]) or self.vrecs.get(k2[1])) is rec and t2 in ('c', 'b'): want = t2; break
            if lhs[2] == 2:
                from ptrs import match
                m = match(lhs[1])
                if m and m[0] in self.ptrvar and (id(self.ptrvar[m[0]]), m[1]) in self.ptrfield: want = 'p'
            if lhs[2] == 1 and rhs[0] == 'fn' and rhs[1] == 'strtochar' and rhs[2][0][0] == 'sfn' and rhs[2][0][1] == 'copy':        # mem[b+i] := Zeichen eines Strings: absolutes Char-Array
                bb_, tt_, oo_ = analyze_addr(lhs[1])
                if bb_[0] == 'k' and len(tt_) == 1 and not self.ismem(bb_[1]):
                    sz_, ix_ = split_stride(tt_[0]); lo_, ix2_ = peel_adjust(ix_)
                    key_ = ((bb_[1] + oo_) & 0xFFFF, 'carr')
                    self.carrlo[key_[0]] = min(self.carrlo.get(key_[0], lo_), lo_)
                    if key_ not in self.absscal: self.absscal[key_] = self.nm('abs')
                    return [pad + '%s[%s] := %s;' % (self.absscal[key_], self.pe(ix2_, 'i'), self.pe(rhs[2][0], 's'))]
            lv = self.lval(lhs[1], lhs[2])
            if lv.endswith('[0]') and lhs[2] == 1 and lv[:-3] in {w.name for w in self.vars.values() if w.kind == 'str' or (w.isvar and getattr(self, 'scalarpar', {}).get(w.addr) == 'str')}:
                want = 'c'                                                              # Laengenbyte eines Strings: char
                if rhs[0] in ('fn', 'add', 'bin', 'v', 'adjk', 'dbl', 'un') and rhs[0] != 'succ': return [pad + '%s := chr(%s);' % (lv, self.pe(rhs, 'i'))]
            return [pad + '%s := %s;' % (lv, self.pe(rhs, want))]
        if lhs[0] == 'str':
            if lhs[1][0] == 'adr' and lhs[1][1] in self.vars and self.vars[lhs[1][1]].kind == 'recvar' and self.vars[lhs[1][1]].rec is not None:      # String-Feld am Recordanfang
                v_ = self.vars[lhs[1][1]]
                return [pad + '%s.%s := %s;' % (v_.name, self.fieldname(v_.rec, 0), self.pe(rhs, 's'))]
            return [pad + '%s := %s;' % (self.lval(lhs[1], 0), self.pe(rhs, 's'))]
    if k == 'pcall':
        pr = self.dc.procs[s[2]]
        pa = [self.parg(a, sz, ar) for (a, sz), ar in zip(pr.params, s[3])]
        return [pad + pr.name + ('(%s)' % ','.join(pa) if pa else '') + ';']
    if k == 'call':
        n = s[2]; args = s[3]
        if n == 'fillchar' and args[0][0] == 'k':                               # fillchar(mem[adr],n,c)
            return [pad + 'fillchar(mem[$%X],%s,%s);' % (args[0][1], self.pe(args[1]), self.pe(args[2], 'c' if args[2][0] == 'k' and False else 'i'))]
        return [pad + '%s(%s);' % (n, ','.join(self.pe(x) for x in args))]
    if k == 'call0': return [pad + s[2] + ';']
    if k == 'raw':
        m = self.dc.m; pc = s[1]; out = [pad + 'inline(']
        first = True
        while pc < s[2]:
            k, t = fmt(m, pc, self.dc.RTL)[:2]
            parts = ['$%02X' % b for b in m[pc:pc + k]]
            ref = self.inline_ref(pc, k)
            if ref is not None:                                                       # Adressoperand ist eine Variable: Name statt $lo/$hi
                at, nm = ref
                parts = parts[:at] + [nm] + parts[at + 2:]
                t = re.sub(r'[0-9A-F]{4}H', lambda mo: nm, t, count=1)                 # Kommentar zeigt ebenfalls den Namen
            bs = '/'.join(parts)
            out.append(pad + ('    ' if first else '   /') + ('%-20s' % bs) + ' (* %s *)' % t)
            first = False; pc += k
        out.append(pad + ');')
        return out
    if k == 'halt': return [pad + 'halt;']
    if k == 'exit':
        if self.dc.ver.major < 3:                                                                # TP 1.x/2.x kennt kein exit: goto auf Marke am Prozedurende
            self.exitused.add(id(self.curproc))
            return [pad + 'goto %s;' % self.exitlabel(self.curproc)]
        return [pad + 'exit;']
    if k == 'goto': return [pad + 'goto %s;' % self.labname(s[2])]
    if k == 'write':
        parts = []
        if s[2] is not None: parts.append(self.filename(s[2]))
        for kind, val, w in s[3]:
            if kind == 'int':
                x = self.pe(val)
                if val[0] == 'add' and val[1][0] == 'b' and isinstance(val[1][1], int) and val[2][0] == 'k' and getattr(self.vars.get(val[1][1]), 'role', '') == 'par' and w is not None and w != ('k', 1):        # Byte-Variable + Konstante: TP wertet erst nach PREPOUTPUT aus, wenn ord() davor steht
                    b_ = self.pe(val[1])
                    if x.startswith(b_ + ' '): x = 'ord(%s)%s' % (b_, x[len(b_):])
            elif kind == 'real':
                x = self.rexpr(val)
                if not (w[1][0] == 'k' and w[1][1] == 0xFFFF):
                    x += ':' + self.pe(w[0]) + ':' + self.pe(w[1])
                elif not (w[0][0] == 'k' and w[0][1] == 0x12):
                    x += ':' + self.pe(w[0])
            elif kind == 'char':
                x = self.pe(val, 'c')
                if val[0] == 'ld1' and (x.startswith('mem[') or (x.endswith(']') and x.split('[')[0] in {self.vars[b].name for b in self.bufpar})): x = 'chr(%s)' % x        # Byte aus Speicher/Puffer: chr(..)
            elif kind == 'bool': x = self.pe(val, 'b')
            elif kind == 'cstr': x = pstr(val[1])
            elif kind == 'str': x = self.pe(val, 's')
            else: raise Fail('warg %s' % kind)
            if w is not None and kind not in ('cstr', 'real') and not (w[0] == 'k' and w[1] == 0):
                x += ':' + self.pe(w)
            parts.append(x)
        nm = 'writeln' if s[4] else 'write'
        return [pad + (nm + '(%s);' % ','.join(parts) if parts else nm + ';')]
    if k == 'read':
        parts = []
        if s[2] is not None: parts.append(self.filename(s[2]))
        for kind, ad, ex in s[3]:
            if kind == 'str' and ad[0] == 'k':                       # Zeichenkette an absoluter Adresse: absolute-Variable
                ml = ex if isinstance(ex, int) else 255
                key = (ad[1], ml)
                if key not in self.absvars: self.absvars[key] = self.nm('abs')
                parts.append(self.absvars[key])
            else:
                parts.append(self.lval(ad, 0))
        nm = 'readln' if s[4] else 'read'
        return [pad + (nm + '(%s);' % ','.join(parts) if parts else nm + ';')]
    if k == 'if':
        out = [pad + 'if %s then' % self.pe(s[2], 'b')] + self.blk(s[3], ind, labels)
        if s[4] is not None:
            out.append(pad + 'else')
            out += self.blk(s[4], ind, labels)
        out[-1] += ';'
        return out
    if k == 'while':
        out = [pad + 'while %s do' % self.pe(s[2], 'b')] + self.blk(s[3], ind, labels)
        out[-1] += ';'; return out
    if k == 'repeat':
        return [pad + 'repeat'] + self.ps(s[2], ind + 1, labels) + [pad + 'until %s;' % self.pe(s[3], 'b')]
    if k == 'for':
        out = [pad + 'for %s := %s %s %s do' % (self.vname(s[2][1]), self.pe(s[3]),
                                                'downto' if s[5] else 'to', self.pe(s[4]))]
        out += self.blk(s[6], ind, labels)
        out[-1] += ';'; return out
    if k == 'case':
        w = 'c' if self.tyof(s[2]) == 'c' else 'i'
        out = [pad + 'case %s of' % self.pe(s[2], w)]
        for labs, body in s[3]:
            def lab1(x):
                if isinstance(x, tuple): return lab1(x[1]) + '..' + lab1(x[2])
                return pchar(x) if w == 'c' else str(S(x))
            ls = ','.join(lab1(x) for x in labs)
            out.append(pad + '  %s:' % ls)
            out += self.blk(body, ind + 2, labels)
            out[-1] += ';'
        if s[4] is not None:
            out.append(pad + '  else')
            out += self.ps(s[4], ind + 2, labels)
        out.append(pad + 'end;')
        return out
    if k == 'with':
        head = self.lval_with(s[2], s[3])
        body = s[4]
        # TP 1.x/2.x erlaubt hoechstens zwei verschachtelte with: with a do with b do  ->  with a.b do, wenn b ein Feld von a ist (Kette moeglich)
        if self.dc.ver.major < 3:
            tmp = s[3]
            while len(body) == 1 and body[0][0] == 'with' and body[0][2][0] == 'adjk' and body[0][2][1] == ('v', tmp) and not self.uses_tmp_directly(tmp, body[0]):
                inner = body[0]
                head = '%s.%s' % (head, self.lval_with(inner[2], inner[3]))
                tmp = inner[3]; body = inner[4]
        out = [pad + 'with %s do' % head] + self.blk(body, ind, labels)
        out[-1] += ';'; return out
    raise Fail('pstmt %s' % (s[0],))


Gen.pstmt = pstmt


# Befehle mit 16-Bit-Speicheradresse als Operand: (Praefixlaenge, Opcodes)
_ADR_OPS = {0x22, 0x2A, 0x32, 0x3A, 0x01, 0x11, 0x21, 0x31}
_ED_ADR_OPS = {0x43, 0x4B, 0x53, 0x5B, 0x63, 0x6B, 0x73, 0x7B}


def inline_ref(self, pc, k):
    """Hat der Befehl bei pc einen Adressoperanden, der auf eine Variable zeigt?  Rueckgabe (Operandposition, Name) oder None."""
    m = self.dc.m
    b0 = m[pc]
    if b0 in (0xDD, 0xFD):
        at = 2 if m[pc + 1] in _ADR_OPS and k == 4 else None
    elif b0 == 0xED:
        at = 2 if m[pc + 1] in _ED_ADR_OPS and k == 4 else None
    elif b0 in _ADR_OPS and k == 3:
        at = 1
    else:
        return None
    if at is None: return None
    adr = m[pc + at] | m[pc + at + 1] << 8
    if b0 in (0x01, 0x11, 0x21, 0x31) and not self.isdata(adr): return None        # LD rp,nn: nur wenn nn eine Datenadresse ist
    nm = self.inline_name(adr)
    return (at, nm) if nm else None


def inline_name(self, adr):
    """Pascal-Ausdruck (Variable oder Variable+Offset) fuer eine Datenadresse, sonst None."""
    if not self.isdata(adr): return None
    best = None
    for a, v in self.vars.items():
        if a in getattr(self, 'hidden', ()) or getattr(v, 'iscon', False): continue
        sz = max(v.size or 1, 1)
        if a <= adr < a + sz and (best is None or a > best[0]): best = (a, v)
    if best is None: return None
    a, v = best
    nm = self.vname(a)
    if v.kind == 'recvar' and getattr(v, 'rec', None) is not None and adr != a:
        return nm + '+%d' % (adr - a)
    return nm if adr == a else '%s+%d' % (nm, adr - a)


Gen.inline_ref = inline_ref
Gen.inline_name = inline_name


def ptrtarget(self, x):
    """Ziel von getmem/freemem/Zeiger-var-Parameter: Zeigervariable (Alias) statt Integer."""
    if x[0] == 'v' and len(x) == 2 and x[1] in getattr(self, 'ptrparam', ()): return self.vname(x[1])
    b, t, o = analyze_addr(x)
    if b[0] == 'adr' and b[1] in getattr(self, 'ptralias', {}):
        s = self.lval(x, 0); v = self.vars[b[1]]; nm = self.ptralias[b[1]][0]
        return nm + s[len(v.name):] if s.startswith(v.name) else nm
    return self.lval(x, 0)


Gen.ptrtarget = ptrtarget


FILENAMES2 = {True: {0xBE: 'kbd', 0xC1: 'lst', 0xBB: 'trm', 0xC4: 'aux', 0xC7: 'usr'}, False: FILENAMES}


def filename(self, f):
    if f[0] == 'k' and f[1] in FILENAMES2.get(self.dc.ver.major < 3, FILENAMES): return FILENAMES2.get(self.dc.ver.major < 3, FILENAMES)[f[1]]
    return self.pe(f)


Gen.filename = filename


def lval_with(self, addr, tmp):
    b, terms, off = analyze_addr(addr)
    v = self.vars.get(b[1]) if b[0] in ('adr', 'v') else None
    if v is not None and v.rec is not None and not (b[0] == 'v' and v.isvar and off): self.withrec[tmp] = v.rec
    if b[0] == 'v' and v is not None and v.isvar and not terms and not off:                  # with par do (var-Parameter)
        r = self.vrecs.get(b[1]) or self.varrec(b[1])
        if r is not None:
            self.withrec[tmp] = r
            return v.name
    if b[0] == 'v' and b[1] in self.withtmps and len(terms) == 0 and off and getattr(self.withrec.get(b[1]), 'subrecs', {}).get(off) is not None:     # with outer.feld do (geschachtelter Record)
        return self.fieldname(self.withrec[b[1]], off)
    if b[0] == 'v' and v is not None and v.isvar and not terms and off:                                 # with par.feld do: Unterrecord eines var-Record-Parameters
        pr_ = self.vrecs.get(b[1])
        if pr_ is not None and off not in getattr(pr_, 'subrecs', {}) and self.withrec.get(tmp) is pr_:                                        # derselbe Record: with par do
            return v.name
        if pr_ is not None and off in getattr(pr_, 'subrecs', {}):
            self.withrec[tmp] = pr_.subrecs[off]
            return '%s.%s' % (v.name, self.fieldname(pr_, off))
    if tmp not in self.withrec and self.withacc.get(tmp):                                  # verschachteltes with / Zeiger ohne Record: Record aus den Feldzugriffen
        from pasgen import Rec
        r = Rec()
        for off, sz in self.withacc[tmp].items(): r.fields[off] = sz if sz else 1
        r.name = self.nm('rec'); self.recs.append(r); self.withrec[tmp] = r
        if v is not None and v.kind == 'int' and not terms and not off: v.rec = r; v.ptr = True
    if b[0] == 'v' and v is not None and v.ptr and v.rec is not None and not terms and not off:       # with p^ do (Zeiger auf Record)
        self.withrec[tmp] = v.rec
        return v.name + '^'
    self.nofield = True
    try:
        return self.lval(addr, 0)
    finally:
        self.nofield = False


Gen.lval_with = lval_with


# ============================================================ Deklarationen & Ausgabe
def tname(self, v):
    if v.kind == 'arr' and v.addr in {x.addr for x in getattr(self, 'arrpar', {}).values()} and not getattr(self, '_intname', False):    # Array als var-Parameter: benannter Typ
        self._intname = True
        try: raw = self.tname(v)
        finally: self._intname = False
        return self.strtypes.setdefault(raw, self.nm('type'))
    if v.addr in getattr(self, 'vartype', {}) and v.kind in ('fill', 'arr', 'b1', 'blob') and self.vartype[v.addr] == v.size:
        return self.strtypes.setdefault('array[0..%d] of byte' % (v.size - 1), self.nm('type'))       # gleicher benannter Typ wie der var-Parameter
    if v.addr in self.ptrvar and v.kind == 'int': return self.ptrvar[v.addr].ptrname
    if v.addr in getattr(self, 'bufptr', set()) and v.kind == 'int':
        if self.bufpar:                                                                                  # Zeiger auf denselben Puffertyp wie die var-Parameter
            return self.strtypes.setdefault('^' + self.strtypes.setdefault('array[0..32766] of byte', self.nm('type')), self.nm('type'))
        return self.strtypes.setdefault('^byte', self.nm('type'))      # Puffer-Zeiger (getmem mit variabler Groesse)
    if v.kind == 'recvar': return v.rec.name
    if v.ptr and v.rec is not None: return '^' + v.rec.name
    if v.kind == 'int': return 'integer'
    if v.kind == 'b1':
        return {'c': 'char', 'b': 'boolean'}.get(self.sub.get(v.addr), 'byte')
    if v.kind == 'str': return 'string[%d]' % v.maxlen
    if v.kind == 'arr' and v.dims is not None and len(v.dims) == 1 and v.ekind in ('b1', None) and v.dims[0][2] == 1 and v.addr in getattr(self, 'absarrdst', set()) and v.size > 2:
        return self.strtypes.setdefault('array[1..%d] of byte' % v.size, self.nm('type'))              # Ziel einer Blockkopie aus absolutem Array: gleicher benannter Typ
    if v.kind == 'fill' and v.size == 1 and self.sub.get(v.addr) in ('c', 'b'):                          # Einzelbyte, das als Zeichen (var-Parameter) benutzt wird
        return {'c': 'char', 'b': 'boolean'}[self.sub[v.addr]]
    if v.kind == 'fill':
        if any(w.addr == v.addr for ws in getattr(self, 'fioelems', {}).values() for w in ws) and v.size > 2 and ('array[1..%d] of byte' % v.size) in self.strtypes:
            return self.strtypes['array[1..%d] of byte' % v.size]                  # Element einer typisierten Datei: gleicher benannter Typ
        return 'array[1..%d] of byte' % v.size
    if v.kind == 'arr':
        if v.ekind == 'rec': et = v.rec.name
        elif v.ekind == 'str': et = 'string[%d]' % v.maxlen
        elif v.ekind == 'b1': et = {'c': 'char', 'b': 'boolean'}.get(self.sub.get(('e', v.addr, 0)), 'byte')
        elif getattr(v, 'esize', 2) > 2 and len(v.dims) == 1: et = self.strtypes.setdefault('array[1..%d] of %s' % (v.esize, 'char' if v.addr in getattr(self, 'elemchar', set()) else 'byte'), self.nm('type'))       # Elemente aus rohen Bytes
        else: et = 'integer'
        dims = ','.join('%d..%d' % (lo, lo + n - 1) for lo, n, st in v.dims)
        ts_ = 'array[%s] of %s' % (dims, et)
        rows = getattr(self, '_rowtypes', None)
        if rows is None:                                                                                   # Zeilen mehrdimensionaler Arrays, die auch als 1-dim. Variable vorkommen: benannter Zeilentyp
            rows = self._rowtypes = {}
            for w in self.vars.values():
                if w.kind == 'arr' and w.dims is not None and len(w.dims) == 2 and w.ekind in ('b1', None):
                    ety = {'c': 'char', 'b': 'boolean'}.get(self.sub.get(('e', w.addr, 0)), 'byte') if w.ekind == 'b1' else 'integer'
                    rows['array[%d..%d] of %s' % (w.dims[1][0], w.dims[1][0] + w.dims[1][1] - 1, ety)] = w.addr
        if len(v.dims) == 1 and ts_ in rows and any(w is not v and w.kind == 'arr' and w.dims is not None and len(w.dims) == 2 and w.dims[1][1] == v.dims[0][1] for w in self.vars.values()):
            return self.strtypes.setdefault(ts_, self.nm('type'))
        if len(v.dims) == 2 and ('array[%d..%d] of %s' % (v.dims[1][0], v.dims[1][0] + v.dims[1][1] - 1, et)) in rows and any(w is not v and w.kind == 'arr' and w.dims is not None and len(w.dims) == 1 and w.dims[0][1] == v.dims[1][1] for w in self.vars.values()):
            rt = self.strtypes.setdefault('array[%d..%d] of %s' % (v.dims[1][0], v.dims[1][0] + v.dims[1][1] - 1, et), self.nm('type'))
            return 'array[%d..%d] of %s' % (v.dims[0][0], v.dims[0][0] + v.dims[0][1] - 1, rt)
        if any(w.addr == v.addr for ws in getattr(self, 'fioelems', {}).values() for w in ws): return self.strtypes.setdefault(ts_, self.nm('type'))      # Element einer typisierten Datei: benannter Typ
        return ts_
    raise Fail('tname %s' % v.kind)


Gen.tname = tname


def declvars(self, items, pad):
    out = []
    for kind, x in items:
        if kind == 'var':
            out.append(pad + '%s: %s;' % (x.name, self.tname(x)))
        elif kind == 'fill':
            out.append(pad + '%s: array[1..%d] of byte;' % (self.nm('fill'), x))
    return out


Gen.declvars = declvars


Gen.strtypes = {}


def pproc(self, pr, ind):
    pad = '  ' * ind
    params = []
    for (a, s) in pr.params:
        v = self.vars[a]
        if v.kind in ('text', 'file', 'ofile') and a in getattr(self, 'fileparam', {}):
            ty = 'text' if v.kind == 'text' else self.strtypes.setdefault(self.tname(v) if v.kind == 'ofile' else 'file', self.nm('type'))
        elif v.isvar and a in getattr(self, 'scalarpar', {}):
            if isinstance(self.scalarpar[a], tuple):
                ty = self.strtypes.setdefault('array[0..%d] of byte' % (self.scalarpar[a][1] - 1), self.nm('type'))
            elif self.scalarpar[a] == 'str':
                ml = self.strfield.get(a, {}).get(0, 0)
                ml = ml if ml and ml > 0 else 255
                self.needv = True
                ty = self.strtypes.setdefault('string[%d]' % ml, self.nm('type'))
            else:
                ty = 'integer' if self.scalarpar[a] == 2 else {'c': 'char', 'b': 'boolean'}.get(self.sub.get(('vp', a)), 'byte')
                if self.scalarpar[a] == 'ptr': ty = self.strtypes.setdefault('^byte', self.nm('type'))
                if a in self.bufpar: ty = self.strtypes.setdefault('array[0..32766] of byte', self.nm('type'))       # Puffer-Parameter
        elif v.isvar and a in getattr(self, 'arrpar', {}):
            av = self.arrpar[a]
            ty = self.tname(av)
        elif v.isvar and a in self.vrecs:

            ty = self.vrecs[a].name

        elif v.kind == 'set' and not v.isvar:
            ty = self.strtypes.setdefault(self.tname(v), self.nm('type'))                   # Set-Wertparameter: benannter Typ
        else:
            if v.ptr and v.rec is not None and v.role == 'par':
                ty = self.strtypes.setdefault('^' + v.rec.name, self.nm('type'))              # Zeiger-Wertparameter: with p^ do
            else:
                ty = 'integer' if s == 2 and v.addr not in self.ptrvar else self.tname(v)
            if ty.startswith(('string[', 'array[')):
                nm = self.strtypes.get(ty)
                if nm is None: nm = self.strtypes[ty] = self.nm('type')
                ty = nm
        params.append('%s%s: %s' % ('var ' if v.isvar else '', v.name, ty))
    head = '%s %s%s' % ('function' if pr.isfunc else 'procedure', pr.name, '(%s)' % '; '.join(params) if params else '')
    if pr.isfunc:
        rv = self.vars.get(pr.resaddr)
        rt = 'real' if pr.isreal else 'integer' if pr.ressize == 2 else {'c': 'char', 'b': 'boolean'}.get(self.sub.get(pr.resaddr), 'byte')
        if pr.isstr:
            rt = self.strtypes.setdefault('string[%d]' % pr.strmax, self.nm('type'))
        head += ': ' + rt
    out = ['{$A-}' if pr.aminus else '{$A+}', pad + head + ';']
    if self.dc.ver.major >= 2 and self.res(pr) != getattr(self, 'curW', 8):                       # {$W n}: Reserve unter dem Kopf (2*n Byte), gilt bis zur naechsten Angabe
        self.curW = self.res(pr); out.insert(0, '{$W%d}' % (self.curW // 2))
    labels = self.labels_for(pr)
    lines = self.decl_body(pr, ind)
    out += lines
    return out


Gen.pproc = pproc


def labels_for(self, pr):
    ctx = pr.ctx if pr is not None else self.dc.main_ctx
    return ctx.labels


Gen.labels_for = labels_for


def _ownerroot(self, o):
    """Die Konstanten liegen im Code der aeusseren Prozedur (vor dem Rumpf, ueber JP uebersprungen): oberste Prozedur."""
    while o is not None and o.parent is not None: o = o.parent
    return o


Gen._ownerroot = _ownerroot


def decl_body(self, pr, ind):
    pad = '  ' * ind
    out = []
    ctx = pr.ctx if pr is not None else self.dc.main_ctx
    labs = sorted(ctx.labels)
    for a in labs: self.labname(a)
    exitlab = None
    if self.dc.ver.major < 3:                                                        # exit gibt es erst ab TP 3: Endmarke vorab bestimmen
        def uses_exit(n):
            if n[0] == 'exit': found.append(1)
        found = []
        walk(pr.stmts if pr is not None else self.dc.main_stmts, uses_exit)
        if found: exitlab = self.exitlabel(pr)
    if labs or exitlab:
        out.append(pad + 'label ' + ','.join([self.labmap[a] for a in labs] + ([exitlab] if exitlab else [])) + ';')
    items = self.decl.get(pr, [])
    # Vom Rumpf benutzte eingebettete Literale ("typisierte Konstanten"): im Block der ersten benutzenden Prozedur
    if pr is not None:
        mine = [(k, self.litconsts[k]) for k, o in self.littop.items() if o is pr]

        mine2 = [(sp, nm) for sp, nm in self.arrconsts.items() if self.idxtop.get(sp) is pr]
        if mine or mine2:
            out.append(pad + 'const')
            for (lo, hi), nm in mine2:
                lit = bytes(self.dc.m[lo:hi])
                out.append(pad + '  %s: array[0..%d] of char = %s;' % (nm, len(lit) - 1, pstr(lit)))
            for (a, n), (nm, lit) in mine: out.append(pad + '  %s: array[1..%d] of char = %s;' % (nm, len(lit), pstr(lit)))
    # Typen fuer Records
    vs = self.declvars([i for i in items if i[0] != 'proc'], pad + '  ')
    pieces = []
    cur = []
    done_tc = []
    for it in items:
        if it[0] == 'proc':
            if cur:
                pieces.append(('v', cur)); cur = []
            if pr is None:
                for lo_, ls_ in list(getattr(self, 'topconstlines', [])):
                    if lo_ < it[1].entry and (not pieces or True) and not any(l_ is ls_ for l_ in done_tc):
                        pieces.append(('c', ls_)); done_tc.append(ls_)
            pieces.append(('p', it[1]))
        else:
            cur.append(it)
    if cur: pieces.append(('v', cur))
    for kind, x in pieces:
        if kind == 'c':
            out += [pad + l_ for l_ in x]
        elif kind == 'v':
            out.append(pad + 'var')
            out += self.declvars(x, pad + '  ')
        else:
            out += self.pproc(x, ind)
    stmts = (pr.stmts if pr is not None else self.dc.main_stmts)
    if pr is not None and pr.isfunc:
        pass
    prev = self.curproc; self.curproc = pr
    body = self.ps(stmts, ind + 1, labs)
    self.curproc = prev
    if exitlab:
        body = body + [pad + '  ' + exitlab + ':']
    out.append(pad + 'begin')
    out += body
    out.append(pad + ('end;' if pr is not None else 'end.'))
    return out


Gen.decl_body = decl_body


def exitlabel(self, pr):
    if not hasattr(self, 'exitlabs'): self.exitlabs = {}
    if id(pr) not in self.exitlabs: self.exitlabs[id(pr)] = self.nm('lab')
    return self.exitlabs[id(pr)]


Gen.exitlabel = exitlabel
Gen.exitused = set()


# ============================================================ typisierte Konstanten
def cval(self, v, a, size, kind_hint=None):
    m = self.dc.m
    if v.kind == 'int': return str(S(m[a] | m[a + 1] << 8))
    if v.kind == 'b1':
        x = m[a]; s = self.sub.get(v.addr)
        if s == 'c': return pchar(x)
        if s == 'b': return 'true' if x else 'false'
        return str(x)
    if v.kind == 'str':
        n = m[a]; return pstr(bytes(m[a + 1:a + 1 + n]))
    if v.kind == 'fill' or v.kind == 'blob':
        return '(' + ','.join('0' for _ in range(size)) + ')'
    if v.kind == 'arr':
        dims = v.dims
        def rec(d, base):
            lo, cnt, stride = dims[d]
            parts = []
            for i in range(cnt):
                p = base + i * stride
                if d + 1 < len(dims): parts.append(rec(d + 1, p))
                elif v.ekind == 'int': parts.append(str(S(m[p] | m[p + 1] << 8)))
                elif v.ekind == 'str': parts.append(pstr(bytes(m[p + 1:p + 1 + m[p]])))
                else: parts.append(str(m[p]))
            return '(' + ','.join(parts) + ')'
        return rec(0, a)
    if kind_hint == 'raw': return '(' + ','.join(str(m[a + i]) for i in range(size)) + ')'
    raise Fail('cval')


Gen.cval = cval


def const_lines(self):
    dc = self.dc
    regions = ([(dc.constlo, dc.consthi)] if dc.constlo else []) + list(dc.topconst)
    out = []
    self.topconstlines = []
    for lo, hi in regions:
        if (lo, hi) in dc.topconst and dc.ver.major >= 3: out_main = out; out = []
        else: out_main = None
        cv = sorted((v for v in self.vars.values() if v.iscon and lo <= v.addr < hi), key=lambda v: v.addr)
        pos = lo
        for v in cv:
            if v.addr > pos:
                n = v.addr - pos
                out.append('  %s: array[1..%d] of byte = %s;' % (self.nm('con'), n, self.cval(Var(0), pos, n, 'raw')))
            v.name = v.name or self.nm('con')
            out.append('  %s: %s = %s;' % (v.name, self.tname(v), self.cval(v, v.addr, v.size)))
            pos = v.addr + v.size
        if pos < hi:
            n = hi - pos
            out.append('  %s: array[1..%d] of byte = %s;' % (self.nm('con'), n, self.cval(Var(0), pos, n, 'raw')))
        if out_main is not None:
            self.topconstlines.append((lo, ['const'] + out)); out = out_main
    return ['const'] + out if out else []


Gen.const_lines = const_lines


# ============================================================ Layout-Simulation (ersetzt Fruehfassung)
def layout_scope(self, owner, cursor):
    """Variablen und Prozeduren eines Bereichs in absteigender Adressreihenfolge (so legt TP 3 sie an)."""
    vs = sorted([v for v in self.byown.get(owner, []) if v.addr not in self.hidden], key=lambda v: -v.addr)
    items = []
    vi = 0

    def put_var():
        nonlocal vi, cursor
        v = vs[vi]; vi += 1
        if cursor > v.addr + v.size: items.append(('fill', cursor - (v.addr + v.size)))
        items.append(('var', v)); cursor = v.addr

    for pr in self.children[owner]:
        hdr = ([(pr.resaddr, pr.ressize)] if pr.isfunc else []) + list(pr.params)
        own = self.byown.get(pr, [])
        if hdr: high = max(a + s for a, s in hdr)
        elif own: high = max(v.addr + v.size for v in own) + self.res(pr)
        else: high = None
        if not hdr and own and high is not None and self.children[pr]:
            ch_ = [max(a + s for a, s in (([(c.resaddr, c.ressize)] if c.isfunc else []) + list(c.params))) for c in self.children[pr] if c.isfunc or c.params]
            if ch_ and max(ch_) > high and not any(high <= w.addr < max(ch_) for w in vs[vi:]): high = max(ch_)
        if high is not None:
            while vi < len(vs) and vs[vi].addr >= high: put_var()        # Variablen oberhalb dieser Prozedur
            if cursor > high: items.append(('fill', cursor - high))
            cursor = high
        else:
            # Prozedur ohne Daten: 8 Byte Reserve hinter dem Cursor. Variablen, die daran anschliessen oder in die Reserve
            # hineinragen wuerden, liegen davor.
            while vi < len(vs) and (vs[vi].addr + vs[vi].size == cursor or vs[vi].addr + vs[vi].size > cursor - self.res(pr)): put_var()
        if hdr: cursor = min(a for a, s in hdr)
        cursor -= (4 if (not hdr and not own and self.dc.ver.major < 3 and self.res(pr) == 8) else self.res(pr))
        self.decl[pr], cursor = self.layout_scope(pr, cursor)
        items.append(('proc', pr))
    while vi < len(vs): put_var()
    if owner is None and self.dc.ver.major < 3 and cursor > self.dc.datalo: items.append(('fill', cursor - self.dc.datalo)); cursor = self.dc.datalo
    return items, cursor


Gen.layout_scope = layout_scope


def build_decls2(self):
    self.top = self.dc.datahi - self.dc.topoff
    self.decl = {}
    self.decl[None], _ = self.layout_scope(None, self.top)


Gen.build_decls = build_decls2


# ============================================================ Dateien, Heap, Move
def fvar(self, e):
    """Dateivariable (Adresse) -> Name."""
    if e[0] == 'adr':
        v = self.vars.get(e[1])
        if v is not None and v.kind == 'recvar' and v.rec is not None and 0 in getattr(v.rec, 'filefields', ()):
            return '%s.%s' % (v.name, self.fieldname(v.rec, 0))               # Datei als erstes Feld des Puffer-Records
        return self.vname(e[1])
    return self.lval(e, 0)


Gen.fvar = fvar


_pstmt_old = Gen.pstmt


def pstmt2(self, s, ind, labels):
    pad = '  ' * ind
    k = s[0]
    if k == 'fcall':
        name, args, mode = s[2], s[3], s[4]
        if name in ('assign',):
            return [pad + 'assign(%s,%s);' % (self.fvar(args[0]), self.pe(args[1], 's'))]
        if name in ('reset', 'rewrite', 'close', 'erase'):
            return [pad + '%s(%s);' % (name, self.fvar(args[0]))]
        if name == 'rename':
            return [pad + 'rename(%s,%s);' % (self.fvar(args[0]), self.pe(args[1], 's'))]
        if name == 'seek':
            return [pad + 'seek(%s,%s);' % (self.fvar(args[0]), self.pe(args[1]))]
        if name in ('blockread', 'blockwrite'):
            rest = [self.pe(args[2])] if len(args) == 3 else [self.pe(args[2]), self.lval(args[3], 0)]
            return [pad + '%s(%s);' % (name, ','.join([self.fvar(args[0]), self.lval(args[1], 0)] + rest))]
        if name == 'move':
            src = args[0]
            b0, t0, o0 = analyze_addr(src)
            pr1 = len(t0) == 1 and t0[0][0] == 'pred' and t0[0][1] == ('k', 1)
            if b0[0] == 'adr' and self.dc.isspan(b0[1]) and (pr1 or not t0) and args[2][0] == 'k':      # typisierte Konstante im Code
                n = args[2][1]
                lit = bytes(self.dc.m[b0[1]:b0[1] + n])
                nm = self.litconsts.get((b0[1], n))
                if nm is None: nm = self.litconsts[(b0[1], n)] = (self.nm('lit'), lit)
                self.litowner[(b0[1], n)] = self.curproc
                return [pad + 'move(%s%s,%s,%s);' % (nm[0], '[1]' if pr1 else '', self.lval(args[1], 0), self.pe(args[2]))]
            def mv(x):
                if x[0] == 'add':                                                    # arr[i] + k  ->  arr[i].feld (Byte-Offset k-1 im Record)
                    b1, t1, o1 = analyze_addr(x)
                    ks = [t for t in t1 if t[0] == 'k']
                    if b1[0] == 'adr' and b1[1] in self.vars and self.vars[b1[1]].kind == 'arr' and self.vars[b1[1]].rec is not None                             and len(ks) == 1 and len(t1) == 2:
                        v1 = self.vars[b1[1]]
                        other = [t for t in t1 if t[0] != 'k'][0]
                        s0, ix = split_stride(other)
                        lo, ix2 = peel_adjust(ix)
                        off = ks[0][1] - 1 + o1
                        if off in v1.rec.fields: return '%s[%s].%s[1]' % (v1.name, self.pe(ix2, 'i'), self.fieldname(v1.rec, off))        # erstes Zeichen des String-Feldes
                if x[0] == 'v' and len(x) == 2 and x[1] in self.moveparam: return self.vname(x[1])               # var-Parameter als Ganzes
                return self.lval(x, 0)
            return [pad + 'move(%s,%s,%s);' % (mv(args[0]), mv(args[1]), self.pe(args[2]))]
        if name in ('getmem', 'freemem'):
            return [pad + '%s(%s,%s);' % (name, self.ptrtarget(args[0]), self.pe(args[1]))]
        if name in ('mark', 'release'):
            return [pad + '%s(%s);' % (name, self.lval(args[0], 0))]
        if name == 'delete':
            return [pad + 'delete(%s,%s,%s);' % (self.lval(args[0], 0), self.pe(args[1]), self.pe(args[2]))]
        raise Fail('fcall %s' % name)
    if k == 'fio':
        f = self.fvar(s[2])
        self.nofield = True
        try: vals = [self.lval(v, 0) for v in s[3]]
        finally: self.nofield = False
        return [pad + '%s(%s,%s);' % ('write' if s[4] else 'read', f, ','.join(vals))]
    return _pstmt_old(self, s, ind, labels)


Gen.pstmt = pstmt2


# ============================================================ Real, Set
_tname_old = Gen.tname


def tname2(self, v):
    if v.kind == 'real': return 'real'
    if v.kind == 'text': return 'text'
    if v.kind == 'file': return 'file'
    if v.kind == 'ofile': return 'file of %s' % self.ofiletype(v)
    if v.kind == 'set':
        # BC-Wert = Bytes: 32 -> set of char / 0..255; sonst 0..(8*n-1)
        n = v.size
        if n > 32: n = 32
        lo_ = getattr(self, 'setoff', {}).get(v.addr, 0) * 8
        if lo_ and self.setchar.get(v.addr): return "set of '%s'..'%s'" % (chr(lo_), chr(lo_ + 8 * n - 1))
        if lo_: return 'set of %d..%d' % (lo_, lo_ + 8 * n - 1)
        return 'set of char' if n == 32 and self.setchar.get(v.addr) else 'set of 0..%d' % (8 * n - 1)
    return _tname_old(self, v)


Gen.tname = tname2
Gen.setchar = {}

_pe_old = Gen.pe


def setexpr(self, e, w='i'):
    k = e[0]
    if k == 'setv': return self.lval(e[1], 0)
    if k == 'sset':
        parts = []
        for x in e[1]:
            if x[0] == 'e': parts.append(self.pe(x[1], w))
            else: parts.append('%s..%s' % (self.pe(x[1], w), self.pe(x[2], w)))
        return '[%s]' % ','.join(parts)
    if k == 'sbin':
        return '%s %s %s' % (self.setexpr(e[2], w), e[1], self.setexpr(e[3], w))
    raise Fail('setexpr %s' % (e,))


Gen.setexpr = setexpr


def rexpr(self, e, prec=0):
    k = e[0]
    if k == 'rv': return self.lval(e[1], 0)
    if k == 'rcall': return self.pe(('fn', e[1], e[2]))
    if k == 'rk':
        return self.realconst(e[1], e[2], e[3])
    if k == 'rfn':
        n, a = e[1], e[2]
        if n == 'int2real':
            t_ = self.pe(a[0], 'i', 1) if a[0][0] in ('ld1', 'b') else self.pe(a[0])
            return '(%s)' % t_ if a[0][0] == 'bin' and prec > 0 else t_                  # Ganzzahl-Ausdruck als Operand eines Real-Ausdrucks klammern
        if n == 'neg': return '-' + self.rexpr(a[0], 9)
        if n == 'random': return 'random'
        return '%s(%s)' % (n, self.rexpr(a[0]))
    if k == 'rbin':
        # e[2] = zuerst geladener (gesicherter) Operand = LINKER Operand im Quelltext, e[3] = zuletzt geladener = rechter Operand
        p = 5 if e[1] in '*/' else 4
        s = '%s %s %s' % (self.rexpr(e[2], p), e[1], self.rexpr(e[3], p + 1))
        return '(%s)' % s if prec > p else s
    raise Fail('rexpr %s' % (e,))


Gen.rexpr = rexpr


def rleftassoc(self, e):
    """Kette a + b + c: der Compiler sichert den rechten Operand (kurzer Ausdruck mit Konstante) und rechnet das linke Zwischenergebnis im Register:
    im Baum ist e[2] (Register) ein rbin gleicher Art, e[3] (gesichert) ein Produkt Konstante*Wert oder ein einfacher Operand."""
    return e[2][1] == e[1] or (e[2][1] in '+*' and e[1] == '+')


Gen.rleftassoc = rleftassoc


def real_decode(hl, de, bc):
    exp = hl & 0xFF
    if exp == 0: return 0.0
    m0 = (hl >> 8) & 0xFF
    mant = ((bc & 0x7FFF) << 24) | (de << 8) | m0
    val = (1 + mant / float(1 << 39)) * 2.0 ** (exp - 129)
    return -val if bc & 0x8000 else val


def real_encode(x):
    """Wert -> (hl, de, bc) wie der TP3-Compiler (Mantisse auf 39 Bit gerundet)."""
    if x == 0: return (0, 0, 0)
    neg = x < 0
    x = abs(x)
    import math
    e = math.floor(math.log2(x))
    f = x / 2.0 ** e
    if f >= 2.0: f /= 2; e += 1
    if f < 1.0: f *= 2; e -= 1
    mant = int((f - 1.0) * (1 << 39))
    if mant >= 1 << 39: mant = 0; e += 1
    exp = e + 129
    hl = ((mant & 0xFF) << 8) | exp
    de = (mant >> 8) & 0xFFFF
    bc = (mant >> 24) & 0x7FFF | (0x8000 if neg else 0)
    return (hl, de, bc)


def realconst(self, hl, de, bc):
    v = real_decode(hl, de, bc)
    if v == 0: return '0.0'
    # kuerzeste Darstellung, die dieselben Bytes liefert
    for digits in range(1, 18):
        s = '%.*e' % (digits - 1, v)
        if real_encode(float(s)) == (hl, de, bc):
            m, ex = s.split('e'); ex = int(ex)
            if '.' not in m: m += '.0'
            if -4 <= ex <= 9:
                f = '%.*f' % (max(0, digits - 1 - ex), v)
                if '.' not in f: f += '.0'
                if real_encode(float(f)) == (hl, de, bc): return f
            return '%se%d' % (m, ex)
    return '%r' % v


Gen.realconst = realconst


# ---- Einhaengen in pe / pstmt / tyof
_pe_prev = Gen.pe
_tyof_prev = Gen.tyof
_pstmt_prev = Gen.pstmt


def pe3(self, e, want='i', prec=0):
    k = e[0]
    if k in ('rv', 'rk', 'rfn', 'rbin'): return self.rexpr(e, prec)
    if k in ('setv', 'sset', 'sbin'): return self.setexpr(e)
    if k == 'bin' and e[1] == 'in':
        w = 'c' if self.tyof(e[2]) == 'c' else 'i'
        s = '%s in %s' % (self.pe(e[2], w, 4), self.setexpr(e[3], w))
        return '(%s)' % s if prec > 3 else s
    if k == 'bin' and e[1] in CMPOPS and (e[2][0] in ('rv', 'rk', 'rfn', 'rbin') or e[3][0] in ('rv', 'rk', 'rfn', 'rbin')):
        s = '%s %s %s' % (self.rexpr(e[2], 4), e[1], self.rexpr(e[3], 4))
        return '(%s)' % s if prec > 3 else s
    if k == 'bin' and e[1] in CMPOPS and (e[2][0] in ('setv', 'sset', 'sbin')):
        s = '%s %s %s' % (self.setexpr(e[2]), e[1], self.setexpr(e[3]))
        return '(%s)' % s if prec > 3 else s
    if k == 'fn' and e[1] in ('trunc', 'round'):
        return '%s(%s)' % (e[1], self.rexpr(e[2][0]))
    if k == 'fn' and e[1] in ('hi', 'swap'):
        return '%s(%s)' % (e[1], self.pe(e[2][0]))
    if k == 'fn' and e[1] in ('eof', 'eoln', 'seekeof', 'seekeoln', 'filepos', 'filesize'):
        return '%s(%s)' % (e[1], self.fvar(e[2][0]))
    if k == 'fn' and e[1] in ('bios', 'bdos', 'bdoshl', 'bioshl'):
        return e[1] + '(%s)' % ','.join(self.bdosarg(x, i) for i, x in enumerate(e[2]))
    if k == 'sfn' and e[1] == 'paramstr':
        return 'paramstr(%s)' % self.pe(e[2][0])
    return _pe_prev(self, e, want, prec)


Gen.pe = pe3


def tyof3(self, e):
    k = e[0]
    if k in ('rv', 'rk', 'rfn', 'rbin'): return 'r'
    if k == 'bin' and e[1] == 'in': return 'b'
    if k == 'fn' and e[1] in ('eof', 'eoln', 'seekeof', 'seekeoln'): return 'b'
    return _tyof_prev(self, e)


Gen.tyof = tyof3


def pstmt3(self, s, ind, labels):
    pad = '  ' * ind
    if s[0] == 'assign' and s[2][0] == 'real':
        return [pad + '%s := %s;' % (self.lval(s[2][1], 0), self.rexpr(s[3]))]
    if s[0] == 'assign' and s[2][0] == 'set':
        return [pad + '%s := %s;' % (self.lval(s[2][1], 0), self.setexpr(s[3], 'c' if (self.setchar.get(s[2][1]) or (isinstance(s[2][1], tuple) and len(s[2][1]) > 1 and self.setchar.get(s[2][1][1]))) else 'i'))]
    if s[0] == 'fcall' and s[2] == 'str':
        v, w = s[3][0], s[3][1]
        x = self.pe(v) + (':' + self.pe(w) if not (w[0] == 'k' and w[1] == 0) else '')
        return [pad + 'str(%s,%s);' % (x, self.lval(s[3][2], 0))]
    if s[0] == 'fcall' and s[2] == 'strr':
        v, w, d = s[3][0], s[3][1], s[3][2]
        return [pad + 'str(%s:%s:%s,%s);' % (self.rexpr(v), self.pe(w), self.pe(d), self.lval(s[3][3], 0))]
    if s[0] == 'fcall' and s[2] == 'val':
        return [pad + 'val(%s,%s,%s);' % (self.pe(s[3][0], 's'), self.lval(s[3][1], 0), self.lval(s[3][2], 0))]
    if s[0] == 'fcall' and s[2] == 'insert':
        return [pad + 'insert(%s,%s,%s);' % (self.pe(s[3][0], 's'), self.lval(s[3][1], 0), self.pe(s[3][2]))]
    if s[0] == 'fcall' and s[2] in ('bios', 'bdos'):
        return [pad + s[2] + '(%s);' % ','.join(self.bdosarg(x, i) for i, x in enumerate(s[3]))]
    if s[0] == 'write':
        pass
    return _pstmt_prev(self, s, ind, labels)


Gen.pstmt = pstmt3
CMPOPS = {'=', '<>', '<', '<=', '>', '>='}


_pstmt_prev2 = Gen.pstmt


def pstmt4(self, s, ind, labels):
    if s[0] == 'blockcopy':
        pad = '  ' * ind
        if s[2][0] == 'lit':
            lit = s[2][1]
            if s[4] == len(lit) and lit and lit[0] == len(lit) - 1:      # Pascal-String-Literal (Laengenbyte)
                return [pad + '%s := %s;' % (self.lval(s[3], 0), pstr(lit[1:]))]
            if s[3][0] == 'k':                                          # Ziel an absoluter Adresse: absolute-Variable (Char-Array)
                key = (s[3][1], -s[4])
                if key not in self.absvars: self.absvars[key] = self.nm('abs')
                return [pad + '%s := %s;' % (self.absvars[key], pstr(lit))]
            dst = self.lval(s[3], 0)
            return [pad + '%s := %s;' % (dst, pstr(lit))]                # Literal an Char-Array: gleiche Blockkopie
        d_b, d_t, d_o = analyze_addr(s[3])
        if s[2][0] == 'adr' and s[2][1] in self.vars and d_b[0] == 'k' and not self.ismem(d_b[1]) and s[4] > 2:        # Variable -> absolutes Array-Element (arr[i] := v)
            # Index: Terme pred(i) + 2*pred(i) = 3*pred(i):  Elementnummer aus dem ersten pred-Term
            idx_e = None
            for t0 in d_t:
                if t0[0] == 'pred': idx_e = t0; break
                sz0, ix0 = split_stride(t0)
                if ix0[0] == 'pred': idx_e = ix0; break
            if idx_e is not None:
                key = (d_b[1] + d_o, s[4])
                if key not in self.absarrs: self.absarrs[key] = self.nm('absarr')
                self.absarrdst.add(s[2][1])
                return [pad + '%s[%s] := %s;' % (self.absarrs[key], self.pe(idx_e[1], 'i'), self.vname(s[2][1]))]
        src = s[2]
        b_, t_, o_ = analyze_addr(src)
        if b_[0] == 'k' and len(t_) == 1 and not o_ and s[3][0] == 'adr':                    # Quelle = absolute Basis + Index*Groesse: absolutes Array von Elementen
            sz, ix = split_stride(t_[0])
            if sz == s[4] and s[3][1] in self.vars:
                lo, ix2 = peel_adjust(ix)
                key = (b_[1], sz)
                if key not in self.absarrs: self.absarrs[key] = self.nm('absarr')
                self.absarrdst.add(s[3][1])
                ixs = self.pe(ix, 'i') if False else self.pe(ix2, 'i')
                return [pad + '%s := %s[%s];' % (self.vname(s[3][1]), self.absarrs[key], ixs)]
        if s[2][0] == 'adr' and s[2][1] in self.vars and self.vars[s[2][1]].kind == 'str' and s[3][0] == 'add':        # String an Array-Element: Stringfeld des Elements
            dst = self.lval(s[3], 0)
            return [pad + '%s := %s;' % (dst, self.vname(s[2][1]))]
        self.nofield = True
        try: return [pad + '%s := %s;' % (self.lval(s[3], 0), self.lval(s[2], 0))]
        finally: self.nofield = False
    return _pstmt_prev2(self, s, ind, labels)


Gen.pstmt = pstmt4
Gen.absarrs = {}
Gen.carrlo = {}
Gen.absarrdst = set()


Gen.fioelems = {}


def ofiletype(self, v):
    info = self.fileinfo.get(v.addr, set())
    sizes = [m[1] for m in info if isinstance(m, tuple) and m[2] is not None and m[1] == 'O']
    for name, mode, sz in info:
        if sz is not None and sz[0] == 'k':
            n = sz[1]
            if n > 2:
                for w in self.fioelems.get(v.addr, []):                                  # Array als ganzes Dateielement: benannter Array-Typ
                    if w.kind == 'arr' and w.size == n and w.dims is not None: return self.tname(w)
                for w in self.fioelems.get(v.addr, []):
                    if w.rec is not None and w.size == n: return w.rec.name
                for w in self.fioelems.get(v.addr, []):
                    if w.kind == 'str' and w.size == n and w.maxlen == n - 1: return 'string[%d]' % w.maxlen
                for w in self.fioelems.get(v.addr, []):                                  # Variable um Fuellbytes laenger als das Dateielement
                    if w.rec is not None and w.size in (n, n + 1) and w.kind == 'recvar': return w.rec.name
                for w in self.vars.values():
                    if w.kind in ('recvar',) and w.rec is not None and w.size == n: return w.rec.name
                return self.strtypes.setdefault('array[1..%d] of byte' % n, self.nm('type'))      # benannter Typ: Dateielement und gelesene Variable muessen denselben Typ haben
            return {1: 'byte', 2: 'integer'}.get(n, 'integer')
    return 'integer'


Gen.ofiletype = ofiletype


def recfieldtype(self, r, off):
    """Typ eines Byte-Feldes: char/boolean, wenn ueber einen with-/var-Zugriff so benutzt."""
    for key, t in self.sub.items():
        if isinstance(key, tuple) and key[0] == 'w' and key[2] == off:
            rr = self.withrec.get(key[1]) or self.vrecs.get(key[1])
            if rr is r: return t
    return None


Gen.recfieldtype = recfieldtype


def rec_lines(self, r):
    out = ['  %s = record' % r.name]
    sf = getattr(r, 'sfields', {})
    offs = sorted(r.fields)
    pos = 0
    for i, off in enumerate(offs):
        if off > pos: out.append('    %s: array[1..%d] of byte;' % (self.nm('pad'), off - pos))
        sz = r.fields[off]
        fn = self.fieldname(r, off)
        nxt = offs[i + 1] if i + 1 < len(offs) else None
        if off in getattr(r, 'subrecs', {}):
            out.append('    %s: %s;' % (fn, r.subrecs[off].name)); sz = r.fields[off]
        elif off in getattr(r, 'filefields', ()):
            out.append('    %s: file;' % fn); sz = 48
        elif off in getattr(r, 'rawfields', {}):
            sz = r.rawfields[off]; out.append('    %s: array[0..%d] of byte;' % (fn, sz - 1))
        elif off in sf:
            ml = sf[off] if sf[off] > 0 else ((nxt - off - 1) if nxt else 20)
            ml = min(255, max(1, ml))
            out.append('    %s: string[%d];' % (fn, ml)); sz = ml + 1
        elif off in getattr(r, 'arrfields', {}):
            av = r.arrfields[off]; out.append('    %s: %s;' % (fn, self.tname(av))); sz = av.size
        elif off in getattr(r, 'ptrfields', {}): out.append('    %s: %s;' % (fn, r.ptrfields[off].ptrname))
        elif getattr(r, 'absarrlayout', False) and off in getattr(r, 'arrfieldoffs', ()) and (sz >= 2 or off in getattr(r, 'varidx', set())):
            ect2 = 'char' if (any(self.sub.get(k_) == 'c' for k_ in self.sub if isinstance(k_, tuple) and k_[0] == 'ae' and k_[2] == off)
                              or any(self.sub.get(('e', a_, 0)) == 'c' for a_ in getattr(r, 'srcaddrs', {}).get(off, ()))
                              or any(self.sub.get(('e', a_, 0)) == 'c' for o_, aa_ in getattr(r, 'srcaddrs', {}).items() if o_ <= off < o_ + max(1, r.fields.get(o_, 1)) for a_ in aa_)) else 'byte'
            out.append('    %s: array[1..%d] of %s;' % (fn, sz, ect2))
        elif sz == 2: out.append('    %s: integer;' % fn)
        elif sz == 1 and (off in getattr(r, 'charfields', ()) or getattr(r, 'overlay', {}).get(off, [''])[0] == 'chr'):
            out.append('    %s: char;' % fn)
        elif sz == 1:
            t = self.recfieldtype(r, off)
            out.append('    %s: %s;' % (fn, {'c': 'char', 'b': 'boolean'}.get(t, 'byte')))
        else:
            n = max(1, (nxt - off) if nxt else max(1, sz))
            if off in getattr(r, "chararrsz", {}): n = min(n, r.chararrsz[off])
            srcs_ = [a_ for o_, aa_ in getattr(r, 'srcaddrs', {}).items() if o_ <= off for a_ in aa_]
            ect = 'char' if any(self.sub.get(('e', a_, 0)) == 'c' for a_ in getattr(r, 'srcaddrs', {}).get(off, ())) or off in getattr(r, 'charfields', ())                 or (off - 1 in getattr(r, 'charfields', ()) and off not in getattr(r, 'srcaddrs', {})) else 'byte'
            out.append('    %s: array[1..%d] of %s;' % (fn, n, ect)); sz = n
        pos = off + sz
    if r.size and r.size > pos: out.append('    %s: array[1..%d] of byte;' % (self.nm('pad'), r.size - pos))
    ovl = getattr(r, 'overlay', None)
    if ovl:
        chars = [('char' if (o_ in r.charfields or 'c' in [self.sub.get(('e', a_, 0)) for a_ in r.srcaddrs.get(o_, ())]) else 'byte') for o_ in sorted(ovl)]
        body = out[1:]
        out = [out[0], '  case integer of', '  0: (']
        body[-1] = body[-1][:-1] + ');'
        out += body
        for (o_, d_), ct in zip(sorted(ovl.items()), chars):
            nm_ = self.ovname(r, o_)
            pre = ('%s: array[1..%d] of byte; ' % (self.nm('pad'), o_)) if o_ else ''
            out.append('  %d: (%s%s: array[1..%d] of %s);' % (1 + sorted(ovl).index(o_), pre, nm_, d_[1], 'integer' if d_[0] == 'int' else ct))
    out.append('  end;')
    return out


def ovname(self, r, o):
    if o not in r.ovnames: r.ovnames[o] = self.nm('ovl')
    return r.ovnames[o]


Gen.ovname = ovname


Gen.rec_lines = rec_lines
