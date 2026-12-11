# Erstellt mit Claude Sonnet (Anthropic).
"""Zeigeranalyse: getmem-Variablen, verbundene Zeiger, Heap-Records (p^.feld), Zeigerfelder (verkettete Listen)."""
from pasgen import walk, Rec


def match(e):
    """('v',p) -> (p,0);  ('adjk',('v',p),off) -> (p,off)"""
    if e[0] == 'v' and len(e) == 2: return e[1], 0
    if e[0] == 'adjk' and e[1][0] == 'v' and len(e[1]) == 2: return e[1][1], e[2]
    return None


def analyse_ptrs(g):
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x

    def union(a, b): parent[find(a)] = find(b)

    seeds = {}                    # Variable -> Groesse des getmem
    gm = set()                    # Variablen, die per getmem belegt werden
    pf = []                       # (p, off, y): Zeiger y liegt im Feld off von p^
    stmts = [st for pr, st in g.blocks()]

    def visit(n):
        k = n[0]
        if k == 'fcall' and n[2] in ('getmem', 'freemem') and n[3][0][0] == 'adr':
            x = n[3][0][1]; find(x)
            if n[2] == 'getmem': gm.add(x); seeds[x] = n[3][1][1] if n[3][1][0] == 'k' else None                     # None: Groesse zur Laufzeit (Puffer)
        elif k == 'assign':
            lhs, rhs = n[2], n[3]
            if lhs[0] == 'var' and lhs[2] == 2:
                if rhs[0] == 'fn' and rhs[1] == 'bdoshl': find(lhs[1]); seeds.setdefault(lhs[1], None)       # Zeiger aus BDOS (z.B. DPB)
                if rhs[0] == 'v' and len(rhs) == 2: union(lhs[1], rhs[1])
                elif rhs[0] == 'ld2':
                    m = match(rhs[1])
                    if m: pf.append((m[0], m[1], lhs[1]))
            elif lhs[0] == 'ind' and lhs[2] == 2 and rhs[0] == 'v' and len(rhs) == 2:
                m = match(lhs[1])
                if m: pf.append((m[0], m[1], rhs[1]))
    for st in stmts: walk(st, visit)
    groups = {find(x) for x in seeds}
    members = {}
    for x in list(parent):
        if find(x) in groups: members.setdefault(find(x), set()).add(x)
    g.ptrvar = {}
    g.ptrfield = {}
    recs = {}
    for gr in groups:
        r = Rec()
        r.size = max([seeds[x] for x in members[gr] if seeds.get(x)] or [None])
        r.name = None; r.ptrname = None; r.ptrfields = {}
        recs[gr] = r
        for x in members[gr]: g.ptrvar[x] = r
    # Felder
    def acc(n):
        k = n[0]
        if k in ('ld1', 'ld2'):
            m = match(n[1]); sz = 1 if k == 'ld1' else 2
        elif k == 'ind':
            m = match(n[1]); sz = n[2]
        else: return
        if m and m[0] in g.ptrvar:
            f = g.ptrvar[m[0]].fields
            f[m[1]] = max(f.get(m[1], 0), sz)
    for st in stmts: walk(st, acc)
    for p, off, y in pf:
        if p in g.ptrvar and y in g.ptrvar:
            g.ptrvar[p].ptrfields[off] = g.ptrvar[y]
            g.ptrfield[(id(g.ptrvar[p]), off)] = g.ptrvar[y]
    # BDOS-Zeiger ohne Feldzugriffe (nur Index-Zugriffe wie mem[p + i]) bleiben integer
    g.bufptr = set()
    for gr in list(recs):
        r = recs[gr]
        if not r.fields and not any(seeds.get(x) for x in members[gr]):
            if members[gr] & gm: g.bufptr |= members[gr]
    for gr in list(recs):
        r = recs[gr]
        if not r.fields and not any(x in seeds and seeds[x] for x in members[gr]):
            for x in members[gr]: g.ptrvar.pop(x, None)
            del recs[gr]
    for r in recs.values():
        r.name = g.nm('rec'); r.ptrname = g.nm('ptr')
        g.recs.append(r)
    g.ptrrecs = list(recs.values())
