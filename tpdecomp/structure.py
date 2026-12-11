# Erstellt mit Claude Sonnet (Anthropic).
"""Strukturierung: Items (machine.py) -> Pascal-Anweisungsbaum.

Jede Anweisung ist ein Tupel  (art, adresse, ...):
  ('assign', a, lhs, rhs)        lhs: ('var',adr,size) | ('ind',addrexpr,size) | ('str',addrexpr,maxlen)
  ('pcall', a, target, args)     ('call', a, name, args)     ('call0', a, name)
  ('write', a, file, args, ln)   args: [(kind, wert, breite)]
  ('read', a, file, args, ln)    args: [(kind, adresse, extra)]
  ('if', a, cond, then, else)    ('while', a, cond, body)    ('repeat', a, body, cond)
  ('for', a, var, von, bis, down, body)
  ('case', a, sel, arms[(labels, body)], else)
  ('goto', a, ziel)  ('exit', a)  ('halt', a)
"""
from machine import Fail


class Ctx:
    def __init__(self, exit_addr):
        self.exit_addr = exit_addr
        self.exits = {exit_addr}
        self.stubs = {}
        self.labels = set()

    def resolve(self, t):
        n = 0
        while t in self.stubs and n < 20:
            t = self.stubs[t]; n += 1
        return t


def build(items, ctx):
    ctx.stubs = {it[1]: it[4] for it in items if it[0] == 'stub'}
    items = [it for it in items if it[0] not in ('stub', 'ret', 'end')]
    ex = {ctx.exit_addr}
    # Ein Sprung auf einen Sprung (JP a -> JP b -> Ende) ist die Kette eines verschachtelten if/else, nicht ein exit: nur Spruenge, die direkt
    # auf das Ende zeigen, sind exits.  Der Zwischensprung zaehlt als Ende nur, wenn ein Sprung vom Ende des zugehoerigen Then-Zweigs darauf zeigt.
    jpaddr = {it[1] for it in items if it[0] == 'jp'}
    changed = True
    while changed:
        changed = False
        for it in items:
            if it[0] == 'jp' and ctx.resolve(it[3]) in ex and it[1] not in ex:
                t = ctx.resolve(it[3])
                # Sprung auf einen anderen Sprung (JP a -> JP b -> Ende): Kette eines verschachtelten if/else, kein exit
                if t != ctx.exit_addr and t in jpaddr: continue
                ex.add(it[1]); changed = True
    ctx.armends = set()
    caseaddr = {it[1] for it in items if it[0] == 'case'}
    caseaddr |= {ctx.resolve(it[6]) for it in items if it[0] == 'case' and it[5]}      # Ziel des JP NZ: naechster Test oder else-Teil
    for it in items:
        if it[0] == 'jp' and it[1] in ex and it[1] != ctx.exit_addr and it[2] in caseaddr:
            if ctx.resolve(it[3]) == ctx.exit_addr: ctx.armends.add(it[1])
    ex -= ctx.armends
    ctx.exits = ex
    while items and items[-1][0] == 'jp' and ctx.resolve(items[-1][3]) in ex:
        items = items[:-1]
    ctx.items = items
    ctx.endaddr = items[-1][2] if items else ctx.exit_addr
    ctx.idx = {it[1]: n for n, it in enumerate(items)}
    return seq(items, 0, len(items), ctx)


def target_index(t, j, ctx, items):
    """Index des Items, das bei Adresse t beginnt (len(items) fuer Ende)."""
    e = ctx.idx.get(t)
    if e is not None: return e
    if t == ctx.endaddr or t in ctx.exits: return len(items)
    raise Fail('Sprungziel %04X liegt nicht auf Item-Grenze' % t)


def seq(items, i, j, ctx):
    out = []
    while i < j:
        it = items[i]
        k = it[0]
        a = it[1]
        if k == 'skip':
            i += 1; continue
        # Leere Schleife: bedingter Sprung auf sich selbst  (repeat until cond)
        if k == 'cj' and ctx.resolve(it[4]) == a:
            out.append(('repeat', a, [], it[3])); i += 1; continue
        # repeat-Schleife: spaeter bedingter Sprung zurueck auf diesen Anfang
        back = None
        for q in range(j - 1, i, -1):
            if items[q][0] == 'cj' and ctx.resolve(items[q][4]) == a:
                back = q; break
        if back is not None:
            body = seq(items, i, back, ctx)
            out.append(('repeat', a, body, items[back][3]))
            i = back + 1
            continue
        if k == 'cj':
            t = ctx.resolve(it[4])
            cond = it[3]
            e = target_index(t, j, ctx, items)
            if e < i or e > j:
                raise Fail('cj-Ziel %04X ausserhalb Block bei %04X' % (t, a))
            if e - 1 > i and items[e - 1][0] == 'jp' and ctx.resolve(items[e - 1][3]) == a:
                out.append(('while', a, cond, seq(items, i + 1, e - 1, ctx)))
                i = e
                continue
            last = items[e - 1] if e - 1 > i else None
            if last is not None and last[0] == 'jp':
                t2 = ctx.resolve(last[3])
                ee = ctx.idx.get(t2)
                if ee is None and (t2 == ctx.endaddr or t2 in ctx.exits):
                    ee = len(items)
                if ee is not None and e <= ee <= j and t2 > t and (t2 not in ctx.exits or (t2 in ctx.idx and items[ctx.idx[t2]][0] == 'jp' and t2 != ctx.exit_addr)):
                    th = seq(items, i + 1, e - 1, ctx)
                    el = seq(items, e, ee, ctx)
                    out.append(('if', a, cond, th, el))
                    i = ee
                    continue
            out.append(('if', a, cond, seq(items, i + 1, e, ctx), None))
            i = e
            continue
        if k == 'forhead':
            _, s, e_, var, frm, to, down, top, end = it
            q = None
            for r in range(i + 1, j):
                if items[r][0] == 'forend' and items[r][3] == top:
                    q = r
            if q is None: raise Fail('for ohne Ende bei %04X' % a)
            out.append(('for', a, var, frm, to, down, seq(items, i + 1, q, ctx)))
            i = q + 1
            continue
        if k == 'case':
            i = case_stmt(items, i, j, ctx, out)
            continue
        if k == 'assign':
            out.append(('assign', a, it[3], it[4])); i += 1; continue
        if k == 'pcall':
            out.append(('pcall', a, it[3], it[4])); i += 1; continue
        if k == 'call':
            out.append(('call', a, it[3], it[4])); i += 1; continue
        if k == 'blockcopy':
            out.append(('blockcopy', a, it[3], it[4], it[5])); i += 1; continue
        if k == 'fcall':
            i += 1
            chk = i < j and items[i][0] == 'iochk'
            if chk: i += 1
            out.append(('fcall', a, it[3], it[4], it[5], chk)); continue
        if k == 'call0':
            out.append(('call0', a, it[3])); i += 1; continue
        if k in ('wbegin', 'rbegin'):
            i = io_stmt(items, i, j, out); continue
        if k == 'fobegin':
            f = it[3]; i += 1; args = []; isw = False
            chk = False
            while i < j and items[i][0] in ('rarg', 'warg', 'iochk'):
                x = items[i]; i += 1
                if x[0] == 'iochk': chk = True; break
                if x[0] == 'warg': isw = True
                args.append(x[4])
            out.append(('fio', a, f, args, isw, chk)); continue
        if k == 'jp':
            t = ctx.resolve(it[3])
            if t in ctx.exits:
                out.append(('exit', a))
            else:
                ctx.labels.add(t)
                out.append(('goto', a, t))
            i += 1
            continue
        if k == 'halt':
            out.append(('halt', a)); i += 1; continue
        if k == 'raw':
            out.append(('raw', a, it[2])); i += 1; continue
        raise Fail('Item %s' % (it,))
    return out


def io_stmt(items, i, j, out):
    first = items[i]
    k = first[0]
    a = first[1]
    args = []
    ln = False
    chk = False
    i += 1
    while i < j:
        x = items[i]
        if x[0] == 'iochk':
            i += 1
            chk = True
            break
        if x[0] in ('wbegin', 'rbegin', 'fobegin'): break          # naechste E/A-Anweisung (ohne CHKIORES unter {$I-})
        if k == 'wbegin':
            if x[0] == 'warg': args.append((x[3], x[4], x[5]))
            elif x[0] == 'wline': ln = True
            else: break
        else:
            if x[0] == 'rline': ln = True
            elif x[0] == 'rarg': args.append((x[3], x[4], x[5] if len(x) > 5 else None))
            else: break
        i += 1
    if k == 'rbegin' and first[3] == 'fo':
        out.append(('read', a, first[5], [(x[0], x[1], x[2]) for x in args], False))
        return i
    if k == 'rbegin' and first[3] == 'raw':
        out.append(('raw', a, items[i - 1][2]))
        return i
    if k == 'wbegin':
        out.append(('write', a, first[4] if first[3] == 'file' else None, args, ln, chk))
    else:
        out.append(('read', a, first[5] if first[3] == 'file' else None, args, first[4] or ln, chk))
    return i


def case_stmt(items, i, j, ctx, out):
    a0 = items[i][1]
    sel = items[i][3]
    arms = []
    tend = None
    q = i
    while True:
        labels = []
        while True:
            c = items[q]
            if c[0] != 'case': raise Fail('case-Test erwartet bei %04X' % c[1])
            labels.append(c[4])
            q += 1
            if c[5]:                   # JP NZ -> naechste Alternative
                nxt = ctx.resolve(c[6]); break
        bodyend = target_index(nxt, j, ctx, items)
        b_end = bodyend
        last = items[b_end - 1] if b_end > q else None
        if last is not None and last[0] == 'jp' and ctx.resolve(last[3]) >= nxt and \
                (tend is None or ctx.resolve(last[3]) == tend) and (ctx.resolve(last[3]) not in ctx.exits or last[1] in getattr(ctx, 'armends', ())):
            tend = ctx.resolve(last[3])
            b_end -= 1
        arms.append((labels, seq(items, q, b_end, ctx)))
        q = bodyend
        if q < j and items[q][0] == 'case' and items[q][7]:
            continue
        break
    el = None
    if tend is not None:
        ee = ctx.idx.get(tend, len(items))
        if ee > j: ee = j
        if ee > q:
            el = seq(items, q, ee, ctx)
        q = ee
    out.append(('case', a0, sel, arms, el))
    return q
