# Erstellt mit Claude Sonnet (Anthropic).
"""Kommandozeile:  python main.py PROG.COM [PROG.PAS]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decomp import Decompiler
from pasgen import Gen, walk, pstr, Rec
import pasgen_stmts  # noqa: registriert Methoden


def decompile(data, name='prog'):
    dc = Decompiler(data).run()
    g = Gen(dc)
    g.labmap = {}
    g.placed = set()
    g.withrec = {}
    g.strtypes = {}
    g.absvars = {}
    g.absscal = {}
    g.arrconsts = {}
    g.litconsts = {}
    g.resname = {}
    g.early_embedded = {}; g.early_hidden = set()
    g.structure_all()
    g.prepare()
    g.run_analysis()
    g.scalarpar = {}
    g.strargs = set()
    def svis(n):
        if n[0] in ('pcall', 'fn') and (isinstance(n[2], int) if n[0] == 'pcall' else isinstance(n[1], int)):
            pr = dc.procs[n[2] if n[0] == 'pcall' else n[1]]
            for (pa, ps), ar in zip(pr.params, n[3] if n[0] == 'pcall' else n[2]):
                if ar[0] == 'v' and len(ar) == 2 and ar[1] in g.vars and g.vars[ar[1]].kind == 'str': g.strargs.add(pa)
                if ar[0] == 'adr' and ar[1] in g.vars and g.vars[ar[1]].kind in ('str',): g.strargs.add(pa)
                if ar[0] == 'v' and len(ar) == 2 and ar[1] in g.withmap: g.strargs.add(pa)      # with-Temp: Record-Feld (String)
    for pr, st in g.blocks(): walk(st, svis)
    for a in list(g.varsz): g.varrec(a)
    g.infer_types()
    g.build_vars()
    if dc.ver.major >= 2:                                                       # {$W n} am Programmanfang: oberste globale Variable endet bei stackhi - 2*n
        ge_ = [v.addr + (v.size or 1) for v in g.vars.values() if v.owner is None and not v.iscon and v.role == 'var' and dc.datalo <= v.addr < dc.stackhi]
        if True:                                                             # auch Kopf der ersten Prozedur der obersten Ebene
            tp_ = [max(a + s for a, s in (([(p_.resaddr, p_.ressize)] if p_.isfunc else []) + list(p_.params))) for p_ in dc.proclist if p_.parent is None and (p_.isfunc or p_.params)]
            ge_ = ge_ + [max(tp_)] if tp_ and max(tp_) <= dc.stackhi else ge_
        if ge_ and (dc.stackhi - max(ge_)) in (0, 2, 4, 6, 8):
            dc.reserve = g.reserve = g.curW = dc.stackhi - max(ge_)
            g.firstW = g.reserve
    g.size_blobs()
    g.unify_copies()
    import ptrs; g.ptrrecs = []; ptrs.analyse_ptrs(g)
    # Blockkopie eines ganzen Array-Elements: Gegenseite bekommt denselben Record-Typ
    from pasgen import analyze_addr
    for src, dst, n in g.copies:
        for x, y in ((src, dst), (dst, src)):
            if x[0] == 'lit' or y[0] != 'adr': continue
            b, t, o = analyze_addr(x)
            av = g.vars.get(b[1]) if b[0] == 'adr' else None
            yv = g.vars.get(y[1])
            if av is not None and av.kind == 'arr' and av.rec is not None and t and not o and n == av.esize                     and yv is not None and yv.kind in ('fill', 'arr') and yv.size == n and yv.rec is None:
                yv.kind = 'recvar'; yv.rec = av.rec
    # Gepufferter Datei-Record: var-Parameter, dessen with-Record mit einer Dateivariablen beginnt (seek(par,..), blockread(par,..));
    # Aufrufer uebergeben die Adresse einer Datei-Variablen, die tatsaechlich den ganzen Record (Datei + Zaehler + Flag + Puffer) belegt
    from pasgen import FILEFNS
    bufpars = set()
    def bfv(n):
        x = None
        if n[0] == 'fcall' and n[2] in FILEFNS and n[3] and n[3][0][0] == 'v' and len(n[3][0]) == 2: x = n[3][0][1]
        if n[0] == 'fn' and n[1] in ('filesize', 'filepos', 'eof') and not isinstance(n[1], int) and n[2] and n[2][0][0] == 'v' and len(n[2][0]) == 2: x = n[2][0][1]
        if x is not None and x in g.withmap and g.withmap[x][0][0] == 'v' and len(g.withmap[x][0]) == 2:
            bufpars.add(g.withmap[x][0][1])
    for pr, st in g.blocks(): walk(st, bfv)
    parset = {a for pr in dc.proclist for a, s_ in pr.params}
    bufpars &= parset
    g.bufpars_set = bufpars
    chg = True
    while chg and bufpars:
        chg = False
        def bpv(n):
            nonlocal chg
            if n[0] == 'pcall':
                pr = dc.procs[n[2]]
                for (pa, ps), ar in zip(pr.params, n[3]):
                    if pa in bufpars and ar[0] == 'v' and len(ar) == 2 and ar[1] in parset and ar[1] not in bufpars: bufpars.add(ar[1]); chg = True
        for pr, st in g.blocks(): walk(st, bpv)
    bufargs = set()
    def bav(n):
        if n[0] == 'pcall':
            pr = dc.procs[n[2]]
            for (pa, ps), ar in zip(pr.params, n[3]):
                if pa in bufpars and ar[0] == 'adr' and ar[1] in g.vars: bufargs.add(ar[1])
    for pr, st in g.blocks(): walk(st, bav)
    # Parameter, an die ebenfalls diese Dateivariablen gehen (z.B. with p^ do ohne Dateiaufruf)
    def bav2(n):
        if n[0] == 'pcall':
            pr = dc.procs[n[2]]
            for (pa, ps), ar in zip(pr.params, n[3]):
                if ar[0] == 'adr' and ar[1] in bufargs and pa not in bufpars: bufpars.add(pa)
    for pr, st in g.blocks(): walk(st, bav2)
    if bufpars and bufargs:
        offs = {0: 48}
        tmps = {t for t, (ad, sc) in g.withmap.items() if ad[0] == 'v' and len(ad) == 2 and ad[1] in bufpars}
        for t in tmps:
            for off, sz in g.withacc.get(t, {}).items():
                if off: offs[off] = sz if sz else 1
        raws = set()
        def ov(n):
            if n[0] == 'adjk' and n[1][0] == 'v' and len(n[1]) == 2 and n[1][1] in tmps: raws.add(n[2])
        for pr, st in g.blocks(): walk(st, ov)
        for o in raws:
            if o not in offs: offs[o] = 0
        nxt = [w for w in sorted(g.vars) if w > min(bufargs)]
        total = (nxt[0] - min(bufargs)) if nxt else 48 + 131
        rec = Rec(); rec.name = g.nm('rec'); rec.size = total
        rec.fields = {o: (sz if sz else 1) for o, sz in offs.items()}
        rec.filefields = {0}
        rec.rawfields = {o: total - o for o, sz in offs.items() if o in raws and not sz and o > 0}
        for o, n_ in rec.rawfields.items(): rec.fields[o] = n_
        g.recs.append(rec)
        for a in bufpars:
            v = g.vars[a]; v.isvar = True; v.rec = rec; g.vrecs[a] = rec
        for a in bufargs:
            v = g.vars[a]; v.kind = 'recvar'; v.rec = rec; v.size = total
        g.bufrec = rec
        # with-Temporaere dieses Records (auch ueber Zeiger-Parameter): Feldtypen (char/boolean) allen Temporaeren gleich zuordnen
        alltmps = {t for t, (ad, sc) in g.withmap.items() if ad[0] == 'v' and len(ad) == 2 and (ad[1] in bufpars or g.vars.get(ad[1]) is not None and g.vars[ad[1]].rec is rec)}
        for t in alltmps: g.withrec[t] = rec
        ftype = {}
        for k2, t2 in list(g.sub.items()):
            if isinstance(k2, tuple) and k2[0] == 'w' and k2[1] in alltmps and t2 in ('c', 'b'): ftype[k2[2]] = t2
        for t in alltmps:
            for off, t2 in ftype.items(): g.sub.setdefault(('w', t, off), t2)
    # with p^ do: Record aus den Feldzugriffen der Zeigervariable
    for tmp, (addr, scope) in g.withmap.items():
        if addr[0] == 'v' and len(addr) == 2 and addr[1] in g.vars and g.withacc.get(tmp) and g.vars[addr[1]].rec is None:
            r = Rec()
            for off, sz in g.withacc[tmp].items(): r.fields[off] = sz if sz else 1
            r.sfields = {}
            offs_ = sorted(g.withacc[tmp])
            for o, m in g.withstr.get(tmp, {}).items():
                if g.withacc[tmp].get(o): continue
                if m is not None and m >= 0: r.sfields[o] = m if m > 0 else 255
                else:                                                                       # sv-Zugriff ohne bekannte Laenge: bis zum naechsten Feld
                    nx = [x for x in offs_ if x > o]
                    r.sfields[o] = min(255, (nx[0] - o - 1) if nx else 255) or 1
            r.name = g.nm('rec'); g.recs.append(r)
            g.vars[addr[1]].rec = r; g.vars[addr[1]].ptr = True
        elif addr[0] == 'adr' and addr[1] in g.vars and g.withacc.get(tmp) and g.vars[addr[1]].rec is None                 and g.vars[addr[1]].kind == 'fill':
            v = g.vars[addr[1]]
            r = Rec(); r.size = v.size
            for off, sz in g.withacc[tmp].items(): r.fields[off] = sz if sz else 1
            r.name = g.nm('rec'); g.recs.append(r)
            v.rec = r; v.kind = 'recvar'
    # Record-Wertparameter: innere Variablen werden Felder; Typ = Elementtyp eines passenden Arrays
    g.embedded = {}
    g.embedded.update(g.early_embedded)
    for pr in dc.proclist:
        for (a, sz) in pr.params:
            pv = g.vars.get(a)
            if sz <= 2 or pv is None or pv.isvar: continue
            arr = [w for w in g.vars.values() if w.kind == 'arr' and w.rec is not None and w.esize == sz]
            if not arr: continue
            r = arr[0].rec
            inner = sorted(w for w in g.vars if a < w < a + sz and g.vars[w].role == 'var' and g.vars[w].owner is pr)
            r.sfields = dict(getattr(r, 'sfields', {}))
            known = sorted(set(r.fields) | {0} | {w - a for w in inner})
            for o in known:
                if o not in r.fields: r.fields[o] = 0
            for i, o in enumerate(sorted(r.fields)):
                if r.fields[o] == 0 and o not in r.sfields:
                    nxt = [x for x in sorted(r.fields) if x > o]
                    r.sfields[o] = (nxt[0] if nxt else sz) - o - 1
            for w in inner:
                g.embedded[w] = (pv, w - a); del g.vars[w]
            pv.kind = 'recvar'; pv.rec = r
    for pr in dc.proclist:
        for a in pr.strparams:
            v = g.vars.get(a)
            if v is not None and v.kind in ('b1', 'blob', 'fill', 'arr'):
                v.kind = 'str'; v.maxlen = v.size - 1; v.dims = None
    # Ziele von Blockkopien aus 'fester Basis + Index*n' (absolutes Array): gleicher benannter Typ wie das absolute Array
    from pasgen import analyze_addr as _an0, split_stride as _ss0
    g.absarrdst = set()
    for src_, dst_, n_ in g.copies:
        if src_[0] not in ('lit', 'adr') and dst_[0] == 'adr' and dst_[1] in g.vars:
            b0_, t0_, o0_ = _an0(src_)
            if b0_[0] == 'k' and len(t0_) == 1 and not o0_ and _ss0(t0_[0])[0] == n_: g.absarrdst.add(dst_[1])
        if src_[0] == 'adr' and src_[1] in g.vars and dst_[0] == 'add' and n_ > 2:                      # Variable -> absolutes Array-Element
            b1_, t1_, o1_ = _an0(dst_)
            if b1_[0] == 'k' and t1_: g.absarrdst.add(src_[1])
    g.mergedrec = {}
    # Felder von Records, die ueber ein absolutes Array angesprochen werden: Zeichentyp aus der zugehoerigen Variable uebernehmen
    for k_, t_ in list(g.sub.items()):
        pass
    # Blockkopie Variable -> Array-Element (arr[i] := v), wobei v + folgende Variablen genau die Elementgroesse n fuellen: die Variablen bilden einen Record
    for src_, dst_, n_ in g.copies:
        if dst_[0] == 'add' and src_[0] == 'adr' and src_[1] in g.vars:
            b1, t1, o1 = analyze_addr(dst_)
            if not (b1[0] == 'adr' and b1[1] in g.vars and g.vars[b1[1]].kind == 'arr' and g.vars[b1[1]].rec is not None and len(t1) == 1): continue
            av = g.vars[b1[1]]; r = av.rec; base = src_[1]
            parts = sorted(a for a in g.vars if base <= a < base + n_ and a not in g.early_hidden)
            if len(parts) < 1 or any(g.vars[a].role != 'var' for a in parts): continue
            last = max(parts)
            if last + max(g.vars[last].size or 1, 1) > base + n_: continue                        # Variable ragt ueber das Element hinaus: kein Record
            if len(parts) == 1 and g.vars[base].kind != 'str': continue
            offs = {}
            for a in parts:
                v = g.vars[a]; off = a - base
                sz = max(v.size or 1, 1)
                if v.kind == 'str': r.fields[off] = sz; r.sfields = dict(getattr(r, 'sfields', {})); r.sfields[off] = sz - 1
                else: r.fields[off] = sz
            # Arrayelement hat jetzt die Felder; ueberzaehlige alte Felder (innerhalb belegter Bereiche) entfernen
            for o2 in sorted(r.fields):
                for o3 in list(r.fields):
                    if o3 > o2 and o3 < o2 + (r.fields[o2] if o2 not in getattr(r, 'sfields', {}) else r.sfields[o2] + 1) and o3 not in [a - base for a in parts]: pass
            r.size = n_
            if len(parts) > 1:
                r.srcaddrs = {a - base: (a,) for a in parts}
                g.elemsrc = getattr(g, 'elemsrc', {}); g.elemsrc[(base, n_)] = (r, parts)
                # Die Variablen bilden zusammen eine Variable vom Elementtyp (Record): erste Variable traegt den Record, die uebrigen sind Felder
                if base not in g.mergedrec:
                    for a in parts[1:]:
                        g.early_embedded[a] = (g.vars[base], a - base); g.early_hidden.add(a)
                        g.embedded[a] = (g.vars[base], a - base); g.hidden.add(a)
                    g.vars[base].kind = 'recvar'; g.vars[base].rec = r; g.vars[base].size = n_; g.vars[base].dims = None; g.vars[base].maxlen = None
                    g.mergedrec[base] = r
    # Blockkopie aus/in feste Basis + Index*n von/nach einer Variablen v der Groesse < n: die Variablen v .. v+n-1 sind ein Record (z.B. CP/M-Verzeichniseintrag)
    from pasgen import analyze_addr as _an, split_stride as _ss
    def _absarr(x):
        b0_, t0_, o0_ = _an(x)
        return b0_[0] == 'k' and len(t0_) >= 1 and _ss(t0_[0])[0] in (16, 32, 64, 128)
    for src_, dst_, n_ in g.copies:
        var_, other_ = (None, None)
        if src_[0] == 'adr' and src_[1] in g.vars and _absarr(dst_): var_ = src_[1]
        elif dst_[0] == 'adr' and dst_[1] in g.vars and src_[0] not in ('lit', 'adr') and _absarr(src_): var_ = dst_[1]
        if var_ is not None and n_ > 2:
            if True:
                base = var_
                dst_or_src_base = _an(dst_ if src_[0] == 'adr' else src_)[0][1]
                parts = sorted(a for a in g.vars if base <= a < base + n_ and a not in g.hidden)
                if len(parts) > 1 and all(g.vars[a].role == 'var' and g.vars[a].owner is g.vars[base].owner for a in parts):
                    r = Rec(); r.size = n_
                    for a in parts:
                        v = g.vars[a]; off = a - base
                        if v.kind == 'arr' and v.dims and len(v.dims) == 1 and v.ekind in ('b1', None): r.fields[off] = v.size
                        else: r.fields[off] = v.size
                    # Feldgrenzen aus den direkten Zugriffen auf das absolute Array nachziehen: Byte-Zugriff ohne Indexterm am Offset o ist ein eigenes Feld der Groesse 1
                    cuts = set()
                    for pr_, st_ in g.blocks():
                        def cf(x):
                            if x[0] in ('ld1', 'ind') and x[1][0] == 'add':
                                b2, t2, o2 = _an(x[1])
                                if b2[0] == 'k' and len(t2) == 1 and _ss(t2[0])[0] == n_ and x[0] == 'ld1': cuts.add(o2); cuts.add(o2 + 1)
                        walk(st_, cf)
                    single = set()
                    allow_single = False                                                              # Abtrennung zu unsicher (bricht Indexzugriffe auf dasselbe Feld), vorerst aus
                    for pr_, st_ in g.blocks():
                        def cf2(x):
                            if x[0] in ('ld1', 'ind') and x[1][0] == 'add':
                                b2, t2, o2 = _an(x[1])
                                if b2[0] == 'k' and len(t2) == 1 and _ss(t2[0])[0] == n_: single.add(o2)
                        walk(st_, cf2)
                    cuts = (set(single) | {o + 1 for o in single}) if allow_single else set()
                    cuts = {c_ for c_ in cuts if c_ in single or c_ - 1 in single}
                    for c_ in sorted(cuts):
                        if c_ not in r.fields:
                            under = max([o for o in r.fields if o < c_] or [None]) if any(o < c_ for o in r.fields) else None
                            if under is not None and under + r.fields[under] > c_:
                                tail = under + r.fields[under] - c_
                                r.fields[under] = c_ - under
                                if c_ in single: r.fields[c_] = 1
                                else: r.fields[c_] = tail
                                if c_ in single and tail > 1: r.fields[c_ + 1] = tail - 1
                                if r.fields[under] <= 0: del r.fields[under]
                            elif c_ in single: r.fields[c_] = 1
                    # Einzelbyte-Felder, die urspruenglich Teil eines Zeichen-Arrays waren (z.B. erstes Zeichen des Namens), bleiben Zeichen
                    r.charfields = set()
                    for a in parts:
                        v_ = g.vars[a]
                        if g.sub.get(('e', a, 0)) == 'c' or g.sub.get(a) == 'c':
                            for c_ in (a - base, a - base + 1):
                                if r.fields.get(c_) == 1 and any(o2 < c_ <= o2 for o2 in ()) is False and c_ - (a - base) < (v_.size or 1): r.charfields.add(c_)
                    # Direkte Zugriffe auf das absolute Array bestimmen das Feldlayout (CP/M-Eintrag: Byte 0, Name ab 1, Typ ab 9, ...):
                    # ohne weiteren Indexterm = Einzelbyte-Feld, mit Indexterm = Array ab diesem Offset bis zum naechsten Feldanfang
                    ab_single, ab_arr = set(), set()
                    for pr_, st_ in g.blocks():
                        def cf3(x):
                            if x[0] in ('ld1', 'ind') and x[1][0] == 'add':
                                b3, t3, o3 = _an(x[1])
                                if b3[0] == 'k' and t3 and _ss(t3[0])[0] == n_ and not g.ismem(b3[1]):
                                    (ab_single if len(t3) == 1 else ab_arr).add(o3)
                        walk(st_, cf3)
                    # Zugriffe auf die Variable selbst (var[i], var[i] am Offset o): ebenfalls Feldanfang eines Arrays
                    ab_var = set(); ab_vs = {}
                    for pr_, st_ in g.blocks():
                        def cf4(x):
                            if x[0] in ('ld1', 'ind', 'ld2') and x[1][0] in ('add', 'adr', 'adjk'):
                                b4, t4, o4 = _an(x[1])
                                if b4[0] == 'adr' and base <= b4[1] < base + n_ and t4: ab_var.add(b4[1] - base + o4); ab_vs[b4[1] - base + o4] = _ss(t4[0])[0]
                        walk(st_, cf4)
                    ab_arr = ab_arr | ab_var
                    if ab_single or ab_arr:
                        # Feldanfaenge = Anfaenge der Variablen (urspruengliches Layout) + Anfaenge aus den direkten Zugriffen.  Ein Einzelbyte-Zugriff
                        # ohne Index auf ein Feld, das an dieser Stelle auch ueber die Variable mit Index benutzt wird (ab_var), ist das erste Element des Arrays
                        # und trennt kein eigenes Feld ab.
                        ovl = {}
                        for o_ in sorted(ab_var):
                            oldsz = r.fields.get(o_) or max([r.fields[q] - (o_ - q) for q in r.fields if q <= o_ < q + r.fields[q]] or [1])
                            if ab_vs.get(o_) == 2 and oldsz >= 4: ovl[o_] = ['int', oldsz // 2]
                            elif o_ in ab_single and ab_vs.get(o_) == 1 and oldsz > 1: ovl[o_] = ['chr', oldsz]
                        single_cut = {o for o in ab_single if o not in ab_var or ovl.get(o, ['', 0])[0] == 'chr'}
                        starts = sorted(set(r.fields) | single_cut | {o + 1 for o in single_cut} | ab_arr | {o_ + z_ for o_, z_ in r.fields.items() if o_ + z_ < n_} | {0, n_})
                        lay = {}
                        for i_, o_ in enumerate(starts[:-1]):
                            lay[o_] = starts[i_ + 1] - o_
                        r.fields = lay
                        r.absarrlayout = True
                        r.arrfieldoffs = set(ab_arr) | {o for o in ab_var}; r.varidx = set(ab_var)
                        r.overlay = ovl; r.ovnames = {}
                        for o_, d_ in ovl.items():
                            if d_[0] == 'chr': r.varidx.discard(o_); r.arrfieldoffs.discard(o_)                                        # Felder, die ueber einen Index angesprochen werden: immer array (nie integer)
                    r.name = g.nm('rec'); g.recs.append(r)
                    r.srcaddrs = {a - base: (a,) for a in parts}                                   # Feld -> urspruengliche Variablenadresse (fuer Elementtypen)
                    for a in parts[1:]:
                        g.embedded[a] = (g.vars[base], a - base); g.hidden.add(a)
                        g.early_embedded[a] = (g.vars[base], a - base); g.early_hidden.add(a)
                    g.vars[base].kind = 'recvar'; g.vars[base].rec = r; g.vars[base].size = n_; g.vars[base].dims = None
                    g.mergedrec[base] = r
    # Literal-Blockkopien in ein Byte-Array: Elementtyp char, wenn alle Bytes druckbar sind
    for src, dst, n in g.copies:
        if src[0] == 'lit' and dst[0] == 'adr' and dst[1] in g.vars:
            dv = g.vars[dst[1]]
            if dv.kind in ('b1', 'fill', 'arr', 'blob') and all(32 <= b < 127 for b in src[1]):
                dv.kind = 'arr'; dv.ekind = 'b1'; dv.dims = [(1, n, 1)]; dv.esize = 1
                for i in range(n): g.sub[('e', dv.addr, i)] = 'c'
    # Mengen, die mit einem Zeichen als Element benutzt werden (x in s mit upcase/char/Zeichenliteral): set of char
    def sch(n):
        if n[0] == 'bin' and n[1] == 'in' and n[3][0] in ('setv', 'v') :
            sv = n[3]
            ad = sv[1] if sv[0] == 'setv' else None
            el = n[2]
            ischar = (el[0] == 'fn' and el[1] == 'upcase') or (el[0] == 'b' and g.sub.get(el[1]) == 'c') or (el[0] == 'ld1' and g.tyof(el) == 'c')
            if ischar and ad is not None and ad[0] == 'adr': g.setchar[ad[1]] = True
    for pr, st in g.blocks(): walk(st, sch)
    # Variablen, die als ganzer String ausgegeben/gelesen werden (write(sv ..)/read str): Byte-Feld ist string[size-1]
    def swv(n):
        if n[0] in ('write',):
            for kind, val, w in n[3]:
                if kind == 'str' and val[0] == 'sv' and val[1][0] == 'adr' and val[1][1] in g.vars:
                    v = g.vars[val[1][1]]
                    if v.kind in ('fill', 'blob', 'b1') and v.size and 2 < v.size <= 256: v.kind = 'str'; v.maxlen = v.size - 1; v.dims = None
    for pr, st in g.blocks(): walk(st, swv)
    # Byte-Felder, die als ganzes Array ausgegeben werden (LOADCHARARR + WRITESTRING): Array of char
    def cav(n):
        if n[0] in ('write',):
            for kind, val, w in n[3]:
                if kind == 'str' and val[0] == 'sv' and val[1][0] == 'adr' and val[1][1] in g.vars and len(val) > 2 and val[2] is not None:
                    v = g.vars[val[1][1]]
                    if v.kind == 'arr' and v.ekind == 'b1' and v.dims and len(v.dims) == 1: g.forcesub = getattr(g, 'forcesub', {}); g.forcesub[('e', v.addr, 0)] = 'c'
    g.elemchar = set()
    def cav2(n):
        if n[0] == 'write':
            for kind, val, w in n[3]:
                if kind == 'str' and val[0] == 'sv' and val[1][0] not in ('adr', 'v', 'k'):
                    b_, t_, o_ = analyze_addr(val[1])
                    if b_[0] == 'adr' and b_[1] in g.vars and g.vars[b_[1]].kind == 'arr' and getattr(g.vars[b_[1]], 'esize', 0) > 2: g.elemchar.add(b_[1])
    for pr, st in g.blocks(): walk(st, cav)
    for pr, st in g.blocks(): walk(st, cav2)
    if getattr(g, 'forcesub', None):
        g.infer_types()
        for pr, st in g.blocks(): walk(st, sch)
    # Parameter, der unveraendert an einen var-String-Parameter weitergegeben wird, ist selbst ein var-String-Parameter
    chg2 = True
    while chg2:
        chg2 = False
        def spv(n):
            nonlocal chg2
            if n[0] == 'pcall':
                pr = dc.procs[n[2]]
                for (pa, ps), ar in zip(pr.params, n[3]):
                    if ar[0] == 'v' and len(ar) == 2 and ar[1] in g.vars and g.vars[ar[1]].role == 'par' and not g.vars[ar[1]].isvar                             and g.vars[pa].isvar and (g.scalarpar.get(pa) == 'str' or pa in g.strargs):
                        g.vars[ar[1]].isvar = True; g.scalarpar[ar[1]] = 'str'; g.strargs.add(ar[1])
                        g.strfield.setdefault(ar[1], {})[0] = g.strfield.get(pa, {}).get(0, 255) if g.strfield.get(pa, {}).get(0, 0) else 255
                        chg2 = True
        for pr, st in g.blocks(): walk(st, spv)
    # move(textdatei, andere, 176): die andere Variable ist ebenfalls eine Textdatei (Kopie des Dateipuffers)
    def mvt(n):
        if n[0] == 'fcall' and n[2] == 'move' and n[3][2][0] == 'k' and n[3][2][1] in (176, 48):
            a, b_ = n[3][0], n[3][1]
            if a[0] == 'adr' and b_[0] == 'adr' and a[1] in g.vars and b_[1] in g.vars:
                va, vb = g.vars[a[1]], g.vars[b_[1]]
                for x, y in ((va, vb), (vb, va)):
                    if x.kind in ('text', 'file', 'ofile') and y.kind in ('arr', 'fill', 'blob', 'b1') and y.size in (176, 48):
                        y.kind = x.kind; y.dims = None; y.rec = None
    for pr, st in g.blocks(): walk(st, mvt)
    # Dateiparameter: Parameter, der als Dateivariable benutzt wird (write(p,..), read(p,..)) -> var p: text
    g.fileparam = {}
    def fvis(n):
        if n[0] in ('write', 'read') and n[2] is not None and n[2][0] == 'v' and len(n[2]) == 2: g.fileparam[n[2][1]] = 'text'
        if n[0] == 'fcall' and n[2] in ('seek', 'blockread', 'blockwrite', 'close', 'reset', 'rewrite', 'assign', 'erase') and n[3] and n[3][0][0] == 'v' and len(n[3][0]) == 2:
            g.fileparam[n[3][0][1]] = 'ofile' if (isinstance(n[4], tuple) and n[4][0] == 'O' and n[4][1][0] == 'k') or g.fileparam.get(n[3][0][1]) == 'ofile' else 'file'      # untypisierte (seek/blockread/...) oder typisierte Datei (reset(f) mit Elementgroesse)
        if n[0] == 'fn' and n[1] in ('filesize', 'filepos') and n[2] and n[2][0][0] == 'v' and len(n[2][0]) == 2:
            g.fileparam[n[2][0][1]] = g.fileparam.get(n[2][0][1]) or 'file'
    for pr, st in g.blocks(): walk(st, fvis)
    for pr in dc.proclist:
        for (a, sz) in pr.params:
            if a in g.fileparam and a in g.vars and a not in getattr(g, 'bufpars_set', ()):
                g.vars[a].isvar = True; g.vars[a].kind = {'text': 'text', 'ofile': 'ofile'}.get(g.fileparam[a], 'file')
                if g.fileparam[a] == 'ofile':
                    for pr2, st2 in g.blocks():
                        def fv2(n2, a=a):
                            if n2[0] == 'fcall' and n2[3] and n2[3][0] == ('v', a) and isinstance(n2[4], tuple) and n2[4][0] == 'O': g.fileinfo.setdefault(a, set()).add((n2[2], 'O', n2[4][1]))
                        walk(st2, fv2)
    g.fioelems = {}
    def evis(n):
        if n[0] == 'fio' and n[2][0] in ('adr', 'v'):
            for x in n[3]:
                if x[0] == 'adr' and x[1] in g.vars: g.fioelems.setdefault(n[2][1], []).append(g.vars[x[1]])
    for pr, st in g.blocks(): walk(st, evis)
    for fa_, ws_ in list(g.fioelems.items()):                                   # gelesene/geschriebene Variable kuerzer als das Dateielement: bis zur naechsten Variablen verlaengern
        fsz_ = [x_[2] for x_ in g.fileinfo.get(fa_, set()) if isinstance(x_, tuple) and x_[2] is not None and x_[2][0] == 'k']
        if not fsz_: continue
        n_ = fsz_[0][1]
        for w_ in ws_:
            if w_.kind in ('str', 'fill', 'blob', 'b1', 'arr') and w_.rec is None and n_ > 2:
                nxt_ = min([x_.addr for x_ in g.vars.values() if x_.addr > w_.addr] or [w_.addr + n_])
                if w_.size < n_ and w_.addr + n_ <= nxt_: w_.size = n_; w_.maxlen = n_ - 1; w_.dims = None if w_.kind != 'arr' else w_.dims
                other_ = [x_ for fa2_, ws2_ in g.fioelems.items() if fa2_ != fa_ for x_ in ws2_ if x_.rec is not None and x_.kind == 'recvar' and x_.size in (n_, n_ + 1)]
                if other_ and w_.size in (n_, n_ + 1) and w_ is not other_[0]: w_.kind = 'recvar'; w_.rec = other_[0].rec; w_.dims = None; w_.size = n_; (setattr(w_.rec, 'size', n_) if w_.rec.size in (n_, n_ + 1) else None)
    for fa_, ws_ in list(g.fioelems.items()):                                   # Record-Variable um ein Fuellbyte laenger als das Dateielement: Record bleibt Elementgroesse
        fsz_ = [x_[2] for x_ in g.fileinfo.get(fa_, set()) if isinstance(x_, tuple) and x_[2] is not None and x_[2][0] == 'k']
        for w_ in ws_:
            if fsz_ and w_.kind == 'recvar' and w_.rec is not None and w_.size == fsz_[0][1] + 1 and w_.rec.size in (fsz_[0][1], fsz_[0][1] + 1):
                w_.rec.size = fsz_[0][1]; w_.size = fsz_[0][1]
    for r in g.fioelems.values():
        for w in r:
            if w.kind in ('fill', 'blob', 'b1', 'arr') and w.rec is None:
                cands = [x.rec for x in g.vars.values() if x.kind == 'arr' and x.rec is not None and x.esize == w.size]
                if cands: w.kind = 'recvar'; w.rec = cands[0]
    # Arrays, die als Quelle von copy/length benutzt werden (sv ueber adr), sind Char-Arrays
    def cvis(n):
        if n[0] == 'sfn' and n[1] == 'copy' and n[2][0][0] == 'sv' and n[2][0][1][0] == 'adr':
            v = g.vars.get(n[2][0][1][1])
            if v is not None and v.kind == 'arr' and v.ekind == 'b1' and v.esize == 1:
                for i in range(v.dims[0][1]): g.sub[('e', v.addr, i)] = 'c'
                g.charsrc.add(v.addr)
    g.charsrc = set()
    # Disk-Puffer: bdos(26, adr+1) setzt die DMA-Adresse hinter ein Laengenbyte -> string[n]
    def dvis(n):
        if n[0] == 'fcall' and n[2] == 'bdos' and n[3][0] == ('k', 26) and n[3][1][0] == 'add' and n[3][1][1][0] == 'adr'                 and n[3][1][2] == ('k', 1):
            v = g.vars.get(n[3][1][1][1])
            if v is not None and v.kind in ('arr', 'fill', 'b1', 'blob', 'str') and v.size and v.size > 2:
                v.kind = 'str'; v.maxlen = v.size - 1; v.dims = None
    for pr, st in g.blocks(): walk(st, dvis)
    for pr, st in g.blocks(): walk(st, cvis)
    # Blobs, die an var-String-Parameter uebergeben werden, sind Strings (Laenge = Blobgroesse - 1)
    def bvis(n):
        if n[0] in ('pcall', 'fn') and (isinstance(n[2], int) if n[0] == 'pcall' else isinstance(n[1], int)):
            pr = dc.procs[n[2] if n[0] == 'pcall' else n[1]]
            for (pa, ps), ar in zip(pr.params, n[3] if n[0] == 'pcall' else n[2]):
                if ar[0] == 'adr' and ar[1] in g.vars and (pa in g.strargs or g.scalarpar.get(pa) == 'str'):
                    v = g.vars[ar[1]]
                    if v.kind in ('arr', 'fill', 'b1') and v.size and v.size > 2 and v.ekind in (None, 'b1'):
                        v.kind = 'str'; v.maxlen = v.size - 1; v.dims = None
    for pr, st in g.blocks(): walk(st, bvis)
    # Grosse Wertparameter (> 255 Byte): Record aus Feldern, die in der Prozedur ueber (Parameteradresse + Offset) benutzt werden
    g.bigpar = {}
    # blockread/blockwrite (untypisierte Datei) mit konstanter Satzanzahl k: die Variable ist 128*k Byte gross; die darin liegenden Variablen sind ihre Felder (ein Record)
    bsz = {}
    def bwis(n):
        if n[0] == 'fcall' and n[2] in ('blockread', 'blockwrite') and len(n[3]) == 3 and n[3][1][0] == 'adr' and n[3][2][0] == 'k' and n[3][1][1] in g.vars:
            bsz[n[3][1][1]] = 128 * n[3][2][1]
    for pr, st in g.blocks(): walk(st, bwis)
    def w_sz(w, a): return 0
    brec = {}
    for a, n_ in sorted(bsz.items()):
        parts = sorted(w for w in g.vars if a < w < a + n_ and w not in g.early_hidden and g.vars[w].role == 'var' and g.vars[w].owner is g.vars[a].owner)
        if not parts or g.vars[a].rec is not None or g.vars[a].kind not in ('fill', 'arr', 'blob', 'b1', 'int'): continue
        key = (n_, tuple(w - a for w in parts))
        if key not in brec:
            cands = [r_ for r_ in g.vrecs.values() if r_.size is None and r_.fields and max(r_.fields) < n_]
            r = cands[0] if cands else Rec()
            if not cands: r.name = g.nm('rec'); g.recs.append(r)
            r.size = n_
            r.sfields = dict(getattr(r, 'sfields', {}))
            r.fields.setdefault(0, g.vars[a].size or 1)
            for w in parts:
                v = g.vars[w]; off = w - a
                r.fields.setdefault(off, v.size or 1)
                if v.kind == 'str' and v.size and v.size > 1: r.sfields.setdefault(off, v.size - 1)
            for cs_, cd_, cn_ in g.copies:
                for ca_ in (cs_, cd_):
                    if ca_[0] == 'adr' and ca_[1] in parts and cn_ > 2 and w_sz(ca_[1], a) < cn_:
                        r.fields[ca_[1] - a] = cn_
            brec[key] = r
        r = brec[key]
        v0 = g.vars[a]
        v0.kind = 'recvar'; v0.rec = r; v0.size = n_; v0.dims = None; v0.maxlen = None
        for w in parts:
            g.early_embedded[w] = (v0, w - a); g.early_hidden.add(w); g.embedded[w] = (v0, w - a)
    g.hidden = set()
    g.hidden |= g.early_hidden
    for pr in dc.proclist:
        for (a, sz) in pr.params:
            if sz <= 255 or a not in g.vars: continue
            inner = [w for w in g.vars if a < w < a + sz]
            if not inner: continue
            rec = Rec(); rec.size = sz; rec.sfields = {}
            rec.fields[0] = 2
            members = sorted(inner)
            for w in members:
                v = g.vars[w]
                rec.fields[w - a] = v.size
                if v.kind == 'arr': rec.arrfields = getattr(rec, 'arrfields', {}); rec.arrfields[w - a] = v
            rec.name = g.nm('rec'); g.recs.append(rec)
            g.bigpar[a] = (rec, members)
            for w in members: g.embedded[w] = (g.vars[a], w - a)
            for w in members: g.hidden.add(w)
            # Globale Variable gleicher Groesse, die dem Parameter als Argument uebergeben wird, hat denselben Record-Typ
            g.bigarg = getattr(g, 'bigarg', {}); g.bigarg[pr] = (a, rec, sz)
            g.vars[a].kind = 'recvar'; g.vars[a].rec = rec
    # Globale Variable (2 Byte) unmittelbar vor einem Array, das als var-Parameter-Record benutzt wird (with p do field[idx]): ein Record
    # [Zaehler + Array of string]; die var-Parameter-Zugriffe zeigen es: with-Feld {0: 2, 2: 0}
    def rvis2(n):
        if n[0] == 'pcall':
            pr = dc.procs[n[2]]
            for (pa, ps), ar in zip(pr.params, n[3]):
                if ar[0] == 'adr' and pa in g.vars and g.vars[pa].isvar and ar[1] in g.vars and g.vars[ar[1]].kind == 'recvar':
                    nxt = [w for w in sorted(g.vars) if w > ar[1] and w < ar[1] + 4 and g.vars[w].kind == 'arr']
                    if not nxt: continue
                    arr = g.vars[nxt[0]]
                    v = g.vars[ar[1]]
                    if arr.addr - v.addr != 2 or arr.ekind not in ('str', 'b1', None) and arr.rec is None: continue
                    if arr.dims and len(arr.dims) == 2 and arr.dims[1][2] == 1:                  # [i,k] -> array of string[k]
                        arr.maxlen = arr.dims[1][1] - 1; arr.ekind = 'str'; arr.esize = arr.dims[0][2]; arr.dims = arr.dims[:1]
                    r = g.vrecs.get(pa) or v.rec
                    r.fields = {0: 2, 2: arr.size}; r.sfields = {}; r.arrfields = {2: arr}; r.size = 2 + arr.size
                    v.rec = r; v.kind = 'recvar'; v.size = r.size
                    g.embedded[arr.addr] = (v, 2); g.hidden.add(arr.addr)
                    g.vrecs[pa] = r
    for pr, st in g.blocks(): walk(st, rvis2)
    # var-Parameter, der unveraendert an move(par, ziel, n) / move(quelle, par, n) geht und beim Aufruf die Adresse einer Variablen bekommt: var par: array[1..n] of byte
    g.moveparam = {}
    def mvis(n):
        if n[0] == 'fcall' and n[2] == 'move' and n[3][2][0] == 'k':
            for x in n[3][:2]:
                if x[0] == 'v' and len(x) == 2 and x[1] in g.vars and g.vars[x[1]].role == 'par' and g.vars[x[1]].size == 2:
                    g.moveparam[x[1]] = n[3][2][1]
    for pr, st in g.blocks(): walk(st, mvis)
    for a, cnt in g.moveparam.items():
        g.vars[a].isvar = True
        g.scalarpar[a] = ('bytes', cnt)
    # Argumente (Adressen von Variablen), die an solche var-Parameter gehen: Variable wird auf den Parametertyp verkleinert, Rest = Fuellbytes
    g.vartype = {}
    def mpvis(n):
        if n[0] == 'pcall':
            pr = dc.procs[n[2]]
            for (pa, ps), ar in zip(pr.params, n[3]):
                if pa in g.moveparam and ar[0] == 'adr' and ar[1] in g.vars: g.vartype[ar[1]] = g.moveparam[pa]
    for pr, st in g.blocks(): walk(st, mpvis)
    for a, cnt in g.vartype.items():
        v = g.vars[a]
        if v.kind in ('fill', 'blob', 'b1', 'arr') and v.size and v.size < cnt:                    # kuerzer als der Typ: Variable reicht in die Luecke darueber
            gap = [w for w in g.vars if v.addr + v.size <= w < v.addr + cnt and g.vars[w].owner is v.owner]
            if not gap: v.size = cnt
        if v.kind in ('fill', 'blob', 'b1', 'arr') and v.size and v.size > cnt:
            g.vartail = getattr(g, 'vartail', {}); g.vartail[a] = v.size - cnt; v.size = cnt
    # move(arr[i] + k, ziel, n) / move(quelle, arr[i] + k, n): Feld ab Offset k mit n Byte (Zeichen eines Strings) im Record-Array
    from pasgen import analyze_addr as _aa
    def fvis2(n):
        if n[0] == 'fcall' and n[2] == 'move' and n[3][2][0] == 'k':
            for x in n[3][:2]:
                if x[0] == 'add':
                    b0, t0, o0 = _aa(x)
                    ks = [t for t in t0 if t[0] == 'k']
                    if b0[0] == 'adr' and b0[1] in g.vars and g.vars[b0[1]].kind == 'arr' and g.vars[b0[1]].rec is not None and ks and len(t0) == 2:
                        r = g.vars[b0[1]].rec
                        off = ks[0][1] - 1
                        r.fields.setdefault(off, n[3][2][1])
                        r.sfields = dict(getattr(r, 'sfields', {})); r.sfields.setdefault(off, n[3][2][1])
                        r.moveoff = getattr(r, 'moveoff', set()); r.moveoff.add(off)
    for pr, st in g.blocks(): walk(st, fvis2)
    # getmem/freemem verlangen Zeigervariablen (TP 3: Fehler 28): Ziel-Variablen bekommen einen Zeiger-Alias (absolute),
    # Parameter, die als Ziel dienen, werden var-Parameter mit Zeigertyp
    g.ptrparam = set(); g.ptralias = {}
    def ptr_target(x):
        b, t, o = analyze_addr(x)
        if b[0] != 'adr' or b[1] not in g.vars or b[1] in g.ptrvar or b[1] in g.bufptr: return
        v = g.vars[b[1]]
        if v.kind == 'int' and not t and not o: g.ptralias.setdefault(b[1], (g.nm('pv'), False))
        elif v.kind == 'arr' and v.ekind == 'int' and v.dims and len(v.dims) == 1: g.ptralias.setdefault(b[1], (g.nm('pv'), True))
    def gvis1(n):
        if n[0] == 'fcall' and n[2] in ('getmem', 'freemem'):
            a0 = n[3][0]
            if a0[0] == 'v' and len(a0) == 2 and a0[1] in g.vars and g.vars[a0[1]].role == 'par': g.ptrparam.add(a0[1])
            else: ptr_target(a0)
    for pr, st in g.blocks(): walk(st, gvis1)
    def gvis2(n):
        if n[0] in ('pcall', 'fn') and (isinstance(n[2], int) if n[0] == 'pcall' else isinstance(n[1], int)):
            pr = dc.procs[n[2] if n[0] == 'pcall' else n[1]]
            for (pa, ps), ar in zip(pr.params, n[3] if n[0] == 'pcall' else n[2]):
                if pa in g.ptrparam: ptr_target(ar)
    for pr, st in g.blocks(): walk(st, gvis2)
    for a in g.ptrparam:
        g.vars[a].isvar = True; g.scalarpar[a] = 'ptr'
    # var-Parameter, der innen als Array von Records benutzt wird (par[i].feld) und dem das ganze Array uebergeben wird
    g.arrpar = {}
    def avis(n):
        if n[0] == 'pcall':
            pr = dc.procs[n[2]]
            for (pa, ps), ar in zip(pr.params, n[3]):
                if ar[0] == 'adr' and ar[1] in g.vars and g.vars[ar[1]].kind == 'arr' and g.vars[ar[1]].rec is not None and pa in g.vars and g.vars[pa].isvar and pa in g.vrecs                         and g.vrecs[pa] is not g.vars[ar[1]].rec:
                    g.arrpar[pa] = g.vars[ar[1]]
    for pr, st in g.blocks(): walk(st, avis)
    for pa, av in g.arrpar.items():
        g.vrecs[pa] = av.rec
    # var-Parameter (1 Byte), der innen mit Index benutzt wird: Byte-Puffer
    g.bufpar = set()
    from pasgen import analyze_addr as _ab
    def pbv(n):
        if n[0] in ('ld1', 'ind'):
            b, t, o = _ab(n[1])
            if b[0] == 'v' and len(t) == 1 and not o and b[1] in g.vars and g.vars[b[1]].isvar and g.scalarpar.get(b[1]) == 1: g.bufpar.add(b[1])
    for pr, st in g.blocks(): walk(st, pbv)
    def bavis(n):
        if n[0] == 'pcall' and dc.procs[n[2]] in getattr(g, 'bigarg', {}):
            pa, rec, sz = g.bigarg[dc.procs[n[2]]]
            pr = dc.procs[n[2]]
            idx = [p for p, _ in pr.params].index(pa) if False else [x[0] for x in pr.params].index(pa)
            ar = n[3][idx]
            if ar[0] == 'adr' and ar[1] in g.vars:
                v = g.vars[ar[1]]
                span = [w for w in g.vars if ar[1] < w < ar[1] + sz]
                for w in span: g.embedded[w] = (v, w - ar[1]); g.hidden.add(w)
                v.kind = 'recvar'; v.rec = rec; v.size = sz
    for pr, st in g.blocks(): walk(st, bavis)
    # var-Parameter, dem die nun als Record typisierte Variable uebergeben wird: gleicher Record-Typ
    def pvis(n):
        if n[0] == 'pcall':
            pr = dc.procs[n[2]]
            for (pa, ps), ar in zip(pr.params, n[3]):
                if ar[0] == 'adr' and ar[1] in g.vars and g.vars[ar[1]].kind == 'recvar' and pa in g.vars and g.vars[pa].isvar and pa not in g.strargs:
                    g.vrecs[pa] = g.vars[ar[1]].rec
    mixed_ = {}
    def mvis(n):
        if n[0] == 'pcall':
            pr = dc.procs[n[2]]
            for (pa, ps), ar in zip(pr.params, n[3]):
                if ar[0] == 'adr' and ar[1] in g.vars: mixed_.setdefault(pa, set()).add(g.vars[ar[1]].kind)
    for pr, st in g.blocks(): walk(st, mvis)
    for pa_, ks_ in mixed_.items():
        if 'str' in ks_ and 'recvar' in ks_: g.strargs.add(pa_)
    for pr, st in g.blocks(): walk(st, pvis)
    used = set(id(r) for r in g.vrecs.values()) | set(id(v.rec) for v in g.vars.values() if v.rec is not None)
    g.recs[:] = [r for r in g.recs if id(r) in used or getattr(r, 'ptrname', None)]
    # Literale ("typisierte Konstanten") gehoeren zur aeusseren Prozedur, deren Code sie im Rumpf nutzt
    g.littop = {}
    g.idxtop = {}
    def lvis(n):
        if n[0] == 'fcall' and n[2] == 'move':
            b0, t0, o0 = pasgen.analyze_addr(n[3][0])
            if b0[0] == 'adr' and dc.isspan(b0[1]) and n[3][2][0] == 'k': g.curlit.append((b0[1], n[3][2][1]))
    import pasgen
    for pr in dc.proclist:
        g.curlit = []
        walk(pr.stmts, lvis)
        top = pr
        while top.parent is not None: top = top.parent
        for key in g.curlit:
            if key not in g.littop:
                g.littop[key] = top
                g.litconsts[key] = (g.nm('lit'), bytes(dc.m[key[0]:key[0] + key[1]]))
    # Indizierte Literale im Code (Hex-Ziffern-Tabelle): Konstante des umgebenden Spans, Block der aeusseren Prozedur, die sie benutzt
    def ivis(n):
        if n[0] in ('ld1', 'ld2'):
            b0, t0, o0 = pasgen.analyze_addr(n[1])
            if b0[0] == 'adr' and dc.isspan(b0[1]) and b0[1] not in g.vars and t0:
                sp = [(lo, hi) for lo, hi in dc.skipspans if lo <= b0[1] < hi][0]
                g.curidx.append(sp)
    import pasgen
    for pr in dc.proclist:
        g.curidx = []
        walk(pr.stmts, ivis)
        top = pr
        while top.parent is not None: top = top.parent
        for sp in g.curidx:
            if sp not in g.idxtop:
                g.idxtop[sp] = top
                g.arrconsts.setdefault(sp, g.nm('lit'))
    g.build_tree()
    g.infer_procres()
    g.build_decls()
    g.assign_names()
    for pr in dc.proclist:
        if pr.isfunc: g.resname[pr.resaddr] = pr.name
    for a in list(g.varsz): g.varrec(a)
    # var-Parameter, denen Array-Elemente (var_2[i]) uebergeben werden: Record-Typ des Arrays verwenden
    from pasgen import analyze_addr
    def uvis(n):
        if n[0] in ('pcall', 'fn') and (isinstance(n[2], int) if n[0] == 'pcall' else isinstance(n[1], int)):
            pr = dc.procs[n[2] if n[0] == 'pcall' else n[1]]
            args = n[3] if n[0] == 'pcall' else n[2]
            for (pa, ps), ar in zip(pr.params, args):
                if ar[0] in ('add', 'adr') and pa in g.vars and g.vars[pa].isvar:
                    b, t, o = analyze_addr(ar)
                    av = g.vars.get(b[1]) if b[0] == 'adr' else None
                    if av is not None and av.kind == 'arr' and av.rec is not None and not o:
                        g.vrecs[pa] = av.rec
    for pr, st in g.blocks(): walk(st, uvis)
    # Variable, die als var-Parameter mit Record-Typ uebergeben wird, hat selbst diesen Typ (Groesse = hoechstes Feld + Feldgroesse)
    def rvis(n):
        if n[0] == 'pcall' or (n[0] == 'fn' and isinstance(n[1], int)):
            pr = dc.procs[n[2] if n[0] == 'pcall' else n[1]]
            for (pa, ps), ar in zip(pr.params, n[3] if n[0] == 'pcall' else n[2]):
                if ar[0] == 'adr' and pa in g.vrecs and ar[1] in g.vars and g.vars[ar[1]].kind in ('int', 'fill', 'blob', 'b1'):
                    v = g.vars[ar[1]]; r = g.vrecs[pa]
                    sz = max((o + (r.sfields.get(o, 0) + 1 if o in getattr(r, 'sfields', {}) and r.sfields.get(o) else max(r.fields[o], 1))) for o in r.fields)
                    if getattr(r, 'subrecs', None):
                        sz = max(sz, max(o + (r.fields[o] or 1) for o in r.fields))
                    g.recvarsize[v.addr] = sz
                    v.kind = 'recvar'; v.rec = r
    g.recvarsize = {}
    for pr, st in g.blocks(): walk(st, rvis)
    for r in g.recs:
        if not r.name: r.name = g.nm('rec')
    for pr in dc.proclist:
        for (a, s) in pr.params:
            if a in g.vrecs and not g.vrecs[a].name: g.vrecs[a].name = g.nm('rec')
    for r in g.recs:
        if not r.name: r.name = g.nm('rec')
    for r in g.recs:
        if not r.name: r.name = g.nm('rec')
    # Zeiger-Wertparameter (with p^ do), dem die Adresse einer Record-Variablen uebergeben wird: gemeinsamer Record (Felder vereinigen)
    ptrunify = {}
    def pu(n):
        if n[0] == 'pcall':
            pr = dc.procs[n[2]]
            for (pa, ps), ar in zip(pr.params, n[3]):
                if ar[0] == 'adr' and ar[1] in g.vars and g.vars[ar[1]].kind in ('recvar', 'fill', 'blob') and pa in g.vars:
                    ptrunify.setdefault(pa, []).append(ar[1])
    for pr, st in g.blocks(): walk(st, pu)
    for pa, args in ptrunify.items():
        tmps = [t for t, (ad, sc) in g.withmap.items() if ad[0] == 'v' and len(ad) == 2 and ad[1] == pa]
        if not tmps or not g.withacc.get(tmps[0]): continue
        av = g.vars[args[0]]
        if av.kind == 'recvar' and av.rec is not None:
            r = av.rec
            for t in tmps:
                for off, sz in g.withacc[t].items():
                    if off not in r.fields: r.fields[off] = sz if sz else 1
                g.withrec[t] = r
            g.vars[pa].rec = r; g.vars[pa].ptr = False; g.vars[pa].isvar = True; g.vrecs[pa] = r; g.vars[pa].kind = 'int'
    clines = g.const_lines()
    body = g.decl_body(None, 0)
    # Nach dem Druck stehen die with-Records fest: Feldtypen (char/boolean) aus Zuweisungen Feld := Feld und gemeinsame Typen je Record bestimmen,
    # dann erneut drucken (Typen aendern nur die Ausgabe)
    def withrecof(t): return g.withrec.get(t) or g.vrecs.get(t)
    ch2 = False
    for k2, t2 in list(g.sub.items()):
        if isinstance(k2, tuple) and k2[0] == 'w' and t2 in ('c', 'b'):
            r_ = withrecof(k2[1])
            if r_ is None: continue
            for t_ in list(g.withrec) + list(g.vrecs):
                if withrecof(t_) is r_ and ('w', t_, k2[2]) not in g.sub: g.sub[('w', t_, k2[2])] = t2; ch2 = True
    def fk2(e):
        if e[0] in ('ld1', 'ind') and e[1][0] == 'adjk' and e[1][1][0] == 'v' and len(e[1][1]) == 2 and e[1][1][1] in g.withmap: return ('w', e[1][1][1], e[1][2])
        return None
    chg3 = True
    while chg3:
        chg3 = False
        def fv2(n):
            nonlocal chg3, ch2
            if n[0] == 'assign' and n[2][0] == 'ind' and n[2][2] == 1 and n[3][0] == 'ld1':
                kl, kr = fk2(('ind', n[2][1])), fk2(n[3])
                if kl is None or kr is None: return
                rl, rr = withrecof(kl[1]), withrecof(kr[1])
                for (ka, ra), (kb, rb) in (((kl, rl), (kr, rr)), ((kr, rr), (kl, rl))):
                    if ka in g.sub and g.sub[ka] in ('c', 'b') and kb not in g.sub:
                        g.sub[kb] = g.sub[ka]; chg3 = True; ch2 = True
                        for t_ in list(g.withrec) + list(g.vrecs):
                            if withrecof(t_) is rb and ('w', t_, kb[2]) not in g.sub: g.sub[('w', t_, kb[2])] = g.sub[ka]
        for pr, st in g.blocks(): walk(st, fv2)
    if ch2:
        g.cnt = dict(g.cnt0) if hasattr(g, 'cnt0') else g.cnt
        body = g.decl_body(None, 0)
    # with par.feld do (par ist var-Record-Parameter): Unterrecord des Parameter-Records an diesem Offset
    for tmp, (addr, scope) in g.withmap.items():
        if addr[0] == 'adjk' and addr[1][0] == 'v' and len(addr[1]) == 2 and addr[1][1] in g.vars and g.vars[addr[1][1]].isvar and g.withrec.get(tmp) is not None:
            pr_ = g.vrecs.get(addr[1][1]) or g.vars[addr[1][1]].rec
            if pr_ is None: pr_ = g.varrec(addr[1][1])
            sub = g.withrec[tmp]
            if pr_ is not None and pr_ is not sub:
                pr_.subrecs = getattr(pr_, 'subrecs', {}); pr_.subrecs[addr[2]] = sub
                pr_.fields[addr[2]] = max(sub.size or 0, (max(sub.fields) + (sub.fields[max(sub.fields)] or 1)) if sub.fields else 1)
                for o2 in [o for o in pr_.fields if addr[2] < o < addr[2] + pr_.fields[addr[2]]]: pr_.fields.pop(o2, None)
    # Geschachtelte with-Records: with outer.feld do ... -> Unterrecord des aeusseren Records
    for tmp, (addr, scope) in g.withmap.items():
        if addr[0] == 'adjk' and addr[1][0] == 'v' and len(addr[1]) == 2 and addr[1][1] in g.withmap and g.withrec.get(tmp) is not None and g.withrec.get(addr[1][1]) is not None:
            outer, inner = g.withrec[addr[1][1]], g.withrec[tmp]
            if outer is inner: continue
            outer.subrecs = getattr(outer, 'subrecs', {}); outer.subrecs[addr[2]] = inner
            outer.fields[addr[2]] = max(inner.size or 0, (max(inner.fields) + (inner.fields[max(inner.fields)] or 1)) if inner.fields else 1)
            for o2 in [o for o in outer.fields if addr[2] < o < addr[2] + outer.fields[addr[2]]]: outer.fields.pop(o2, None)
    # Feldtypen (char/boolean) gelten fuer alle with-Temporaeren desselben Records
    ftypes = {}
    for k2, t2 in list(g.sub.items()):
        if isinstance(k2, tuple) and k2[0] == 'w' and t2 in ('c', 'b'):
            r_ = g.withrec.get(k2[1]) or g.vrecs.get(k2[1])
            if r_ is not None: ftypes.setdefault(id(r_), {})[k2[2]] = (r_, t2)
    for t_, r_ in list(g.withrec.items()):
        for off_, (rr_, t2) in ftypes.get(id(r_), {}).items(): g.sub.setdefault(('w', t_, off_), t2)
    # Felder, die nur als Adresse ('adjk' auf with-Temporaere) benutzt werden: in withacc aufnehmen
    def adk(n):
        if n[0] == 'adjk' and n[1][0] == 'v' and len(n[1]) == 2 and n[1][1] in g.withmap:
            g.withacc.setdefault(n[1][1], {}).setdefault(n[2], 0)
    for pr, st in g.blocks(): walk(st, adk)
    # with-Felder, die dem Record fehlen (nur als Argument/Adresse benutzt): ergaenzen
    for tmp, (addr, scope) in g.withmap.items():
        r = g.withrec.get(tmp)
        if r is None: continue
        for o, sz in g.withacc.get(tmp, {}).items():
            if o not in r.fields and not any(o2 < o < o2 + (r.fields[o2] if r.fields[o2] else 1) for o2 in r.fields if o2 != o): r.fields[o] = sz if sz else 1
    # Char-Array-Felder (LOADCHARARR): Feldtyp array of char
    for ad_ in g.chararrs:
        if ad_[0] == 'v' and len(ad_) == 2 and ad_[1] in g.withrec: g.withrec[ad_[1]].charfields = getattr(g.withrec[ad_[1]], 'charfields', None) or set(); g.withrec[ad_[1]].charfields.add(0)
        if ad_[0] == 'adjk' and ad_[1][0] == 'v' and len(ad_[1]) == 2 and ad_[1][1] in g.withrec:
            r_ = g.withrec[ad_[1][1]]
            r_.chararrsz = getattr(r_, 'chararrsz', {}); r_.chararrsz[ad_[2]] = g.chararrs[ad_]
            if not hasattr(r_, 'charfields') or r_.charfields is None: r_.charfields = set()
            r_.charfields.add(ad_[2])
    # String-Felder (str/sv-Zugriffe) in with-Records, deren Record anderweitig entstanden ist
    for tmp, (addr, scope) in g.withmap.items():
        r = g.withrec.get(tmp)
        if r is None or not g.withstr.get(tmp): continue
        offs_ = sorted(r.fields)
        sf = dict(getattr(r, 'sfields', {}))
        for o, m in g.withstr[tmp].items():
            if o in sf and m is not None and 0 < m < sf[o] and o in getattr(r, 'sfields', {}) and not g.withacc.get(tmp, {}).get(o): sf[o] = m; continue
            if g.withacc.get(tmp, {}).get(o) or o in sf or o in getattr(r, 'arrfields', {}) or r.fields.get(o, 0) > 2: continue
            if m is not None and m >= 0: sf[o] = m if m > 0 else 255
            else:
                nx = [x for x in offs_ if x > o]
                sf[o] = min(255, (nx[0] - o - 1) if nx else 255) or 1
        if sf: r.sfields = sf
    absdecl = [('  %s: array[0..%d] of char absolute $%X;' % (nm, -ml - 1, ad)) if ml < 0 else ('  %s: string[%d] absolute $%X;' % (nm, ml, ad)) for (ad, ml), nm in g.absvars.items()]
    for (ad, sz), nm in g.absarrs.items():                                                       # absolutes Array aus Elementen der Groesse sz
        rr = [r_ for r_ in getattr(g, 'mergedrec', {}).values() if r_.size == sz]
        et = rr[0].name if rr else g.strtypes.setdefault('array[1..%d] of byte' % sz, g.nm('type'))
        absdecl.append('  %s: array[1..%d] of %s absolute $%X;' % (nm, max(1, 0x4000 // max(sz, 1)) if False else 255, et, ad))
    if g.ptralias:
        pty = g.strtypes.setdefault('^byte', g.nm('type'))
        for a, (nm, isarr) in g.ptralias.items():
            v = g.vars[a]
            absdecl.append(('  %s: array[%d..%d] of %s absolute $%X;' % (nm, v.dims[0][0], v.dims[0][0] + v.dims[0][1] - 1, pty, a)) if isarr else '  %s: %s absolute $%X;' % (nm, pty, a))
    for (a, t), nm in g.absscal.items():
        if t == 'carr': absdecl.append('  %s: array[%d..255] of char absolute $%X;' % (nm, g.carrlo.get(a, 0), a))
        elif t == 'iarr': absdecl.append('  %s: array[%d..%d] of integer absolute $%X;' % (nm, g.iarrlo.get(a, 0), 255, a))
        else: absdecl.append('  %s: %s absolute $%X;' % (nm, 'array[1..36] of char' if t == 'arr' else ('byte' if t == 'b' else 'integer'), a))
    recs = []
    def addrec(r, seen=()):                                    # Unterrecords vor ihren Aussen-Records
        if r in recs or r in seen: return
        for sub in getattr(r, 'subrecs', {}).values(): addrec(sub, seen + (r,))
        recs.append(r)
    for r in g.recs: addrec(r)
    from listing import VERSIONSNAMEN
    out = ['{ Turbo Pascal: %s (Kennung %s) }' % (VERSIONSNAMEN.get(dc.ver.name, dc.ver.name), dc.ver.name),
           '{ Speicherende (Datenende): $%04X, Stack-Obergrenze: $%04X }' % (dc.datahi, dc.stackhi),
           'program %s;' % 'prog_1']
    if dc.ver.major >= 2 and g.reserve != 8: out.append('{$W%d}' % (g.reserve // 2))
    if getattr(g, 'needv', False) and any(v.isvar and v.kind == 'str' or a in getattr(g, 'scalarpar', {}) and g.scalarpar[a] == 'str' for a, v in g.vars.items()): out.append('{$V-}')
    if recs:
        out.append('type')
        for r in getattr(g, 'ptrrecs', []): out.append('  %s = ^%s;' % (r.ptrname, r.name))
        for r in recs:
            out += g.rec_lines(r)
    if g.strtypes and 'type' not in out:
        out.append('type')
    for t, nm in g.strtypes.items(): out.append('  %s = %s;' % (nm, t))
    out += clines
    if absdecl: out.append('var'); out += absdecl
    out += body
    return '\n'.join(blank_sections(wrap_long(out))) + '\n', g


def blank_sections(lines):
    """Leerzeilen zwischen den Hauptabschnitten (type/const/var/label, Prozeduren, Funktionen, Hauptprogramm)."""
    res = []; inproc = False
    for ln in lines:
        top = bool(ln) and not ln[0].isspace()
        if top and not inproc:
            w = ln.split(None, 1)[0].lower().rstrip(';:') if ln.strip() else ''
            start = w in ('type', 'const', 'var', 'label', 'procedure', 'function', 'begin') or (ln.startswith('{$') and not (res and res[-1].startswith('{$')))
            if w in ('procedure', 'function'): inproc = True
            if start and res and res[-1] != '' and not res[-1].startswith(('{ ', '{$')): res.append('')
        elif top and ln.lower().startswith('end') and inproc:
            inproc = False
        res.append(ln)
    return res


def wrap_long(lines, limit=120):
    """TP 3 erlaubt maximal 127 Zeichen je Zeile: lange Zeilen an Operatoren/Kommas umbrechen (ausserhalb von Strings)."""
    res = []
    for ln in lines:
        while len(ln) > limit:
            ind = len(ln) - len(ln.lstrip()) + 4
            q = False; cut = None
            for i, c in enumerate(ln):
                if c == "'": q = not q
                if q or i < 40: continue
                if i >= limit: break
                if ln[i:i + 3] in (' + ', ' - ', ' * ') or ln[i:i + 4] == ' or ' or ln[i:i + 5] == ' and ' or c == ',' or c == ';' and i + 1 < len(ln):
                    cut = i if c not in ',;' else i + 1
            if cut is None: break
            res.append(ln[:cut].rstrip())
            ln = ' ' * ind + ln[cut:].lstrip()
        res.append(ln)
    return res


HILFE = """\
Turbo-Pascal-Decompiler (CP/M-80, Turbo Pascal 1.00 - 3.01)

Aufruf:
  python main.py [Optionen] PROG.COM [PROG.PAS]

Argumente:
  PROG.COM            mit Turbo Pascal erzeugte COM-Datei
  PROG.PAS            Ausgabedatei fuer den Pascal-Quelltext
                      (ohne Angabe: Ausgabe auf der Standardausgabe)

Optionen:
  -h, --help, -?      diese Hilfe anzeigen
  -a, --asm [DATEI]   zusaetzlich ein kommentiertes Z80-Assemblerlisting erzeugen.
                      Ohne DATEI wird PROG.ASM (neben PROG.PAS bzw. PROG.COM) geschrieben.
                      Das Listing enthaelt Kopfangaben: erkannte Turbo-Pascal-Version,
                      Dateigroesse, Code-/Konstanten-/Datenbereich, Codeende,
                      Datenende (Speicherende), Stack-Obergrenze, Prozeduren,
                      Variablentabelle (Adressen, Groesse, Name) und benutzte RTL-Routinen; Aufrufe der Runtime sind benannt.
  -A, --asm-only      nur das Assemblerlisting erzeugen (kein Pascal-Quelltext;
                      Ausgabe nach DATEI bzw. Standardausgabe)

Beispiele:
  python main.py SOLITAIR.COM SOLITAIR.PAS
  python main.py -a SOLITAIR.COM SOLITAIR.PAS        (erzeugt auch SOLITAIR.ASM)
  python main.py --asm out.asm SOLITAIR.COM SOLITAIR.PAS
  python main.py -A SOLITAIR.COM > SOLITAIR.ASM
"""


def cli(argv):
    pos = []; asm = False; asmonly = False; asmfile = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ('-h', '--help', '-?', '/?'):
            sys.stdout.write(HILFE); return 0
        elif a in ('-a', '--asm'):
            asm = True
            if i + 1 < len(argv) and argv[i + 1].lower().endswith('.asm'): asmfile = argv[i + 1]; i += 1
        elif a in ('-A', '--asm-only'):
            asm = asmonly = True
            if i + 1 < len(argv) and argv[i + 1].lower().endswith('.asm'): asmfile = argv[i + 1]; i += 1
        elif a.startswith('-') and len(a) > 1:
            sys.stderr.write('Unbekannte Option: %s\n\n' % a); sys.stderr.write(HILFE); return 2
        else: pos.append(a)
        i += 1
    if not pos or len(pos) > 2:
        sys.stderr.write(HILFE); return 2
    com = pos[0]
    if not os.path.isfile(com):
        sys.stderr.write('Datei nicht gefunden: %s\n' % com); return 1
    d = open(com, 'rb').read()
    try:
        g = None
        if asmonly:
            try: src, g = decompile(d); dc = g.dc
            except Exception as e1:
                dc = Decompiler(d)
                try: dc.run()
                except Exception as e2:
                    sys.stderr.write('Hinweis: Dekompilierung unvollstaendig (%s); Listing ohne Prozedur-/Variablenangaben.' % e2 + chr(10))
                    pc = dc.first
                    dc.main_start = dc.w(pc + 1) if dc.m[pc] == 0xC3 else pc
                    dc.code_first = pc + 3 if dc.m[pc] == 0xC3 else pc
                    dc.procs = {}; dc.proclist = []
                    dc.find_consts(dc.code_first)
        else:
            src, g = decompile(d); dc = g.dc
    except Exception as e:
        sys.stderr.write('Fehler: %s\n' % e); return 1
    if not asmonly:
        if len(pos) > 1: open(pos[1], 'w', encoding='latin1', newline='\r\n').write(src)
        else: sys.stdout.buffer.write(src.encode('latin1', 'replace'))
    if asm:
        from listing import make_listing
        txt = make_listing(dc, len(d), os.path.basename(com), g)
        if asmfile is None and not (asmonly and len(pos) == 1):
            asmfile = os.path.splitext(pos[1] if len(pos) > 1 else com)[0] + '.asm'
        if asmonly and len(pos) == 2 and asmfile is None: asmfile = pos[1]
        if asmfile: open(asmfile, 'w', encoding='latin1').write(txt)
        else: sys.stdout.buffer.write(txt.encode('latin1', 'replace'))
    return 0


if __name__ == '__main__':
    sys.exit(cli(sys.argv[1:]))
