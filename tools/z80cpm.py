# Erstellt mit Claude Sonnet (Anthropic).
"""Kleiner Z80-Emulator mit CP/M-2.2-BDOS/BIOS-Emulation.

Dient dazu, TURBO.COM (Turbo Pascal 3.0) skriptgesteuert laufen zu lassen,
um Pascal-Quelltexte zu COM-Dateien zu uebersetzen (Roundtrip-Test).
"""
import os

PAR = [bin(i).count('1') % 2 == 0 for i in range(256)]
BIOS = 0xFF00          # BIOS-Sprungtabelle
BDOS = 0xFE06          # BDOS-Einsprung


class Z80:
    def __init__(s):
        s.m = bytearray(65536)
        s.a = s.f = s.b = s.c = s.d = s.e = s.h = s.l = 0
        s.a2 = s.f2 = s.b2 = s.c2 = s.d2 = s.e2 = s.h2 = s.l2 = 0
        s.ix = s.iy = 0
        s.sp = 0
        s.pc = 0
        s.i = s.r = 0
        s.halt = False

    # ---- Registerpaare
    def gbc(s): return s.b << 8 | s.c
    def gde(s): return s.d << 8 | s.e
    def ghl(s): return s.h << 8 | s.l
    def sbc(s, v): s.b = v >> 8 & 255; s.c = v & 255
    def sde(s, v): s.d = v >> 8 & 255; s.e = v & 255
    def shl(s, v): s.h = v >> 8 & 255; s.l = v & 255

    def rb(s, a): return s.m[a & 0xFFFF]
    def wb(s, a, v): s.m[a & 0xFFFF] = v & 255
    def rw(s, a): return s.m[a & 0xFFFF] | s.m[(a + 1) & 0xFFFF] << 8

    def ww(s, a, v):
        s.m[a & 0xFFFF] = v & 255
        s.m[(a + 1) & 0xFFFF] = v >> 8 & 255

    def fetch(s):
        v = s.m[s.pc]
        s.pc = (s.pc + 1) & 0xFFFF
        return v

    def fetch16(s):
        v = s.m[s.pc] | s.m[(s.pc + 1) & 0xFFFF] << 8
        s.pc = (s.pc + 2) & 0xFFFF
        return v

    def push(s, v):
        s.sp = (s.sp - 2) & 0xFFFF
        s.ww(s.sp, v)

    def pop(s):
        v = s.rw(s.sp)
        s.sp = (s.sp + 2) & 0xFFFF
        return v

    def getr(s, n):
        if n == 0: return s.b
        if n == 1: return s.c
        if n == 2: return s.d
        if n == 3: return s.e
        if n == 4: return s.h
        if n == 5: return s.l
        if n == 6: return s.rb(s.ghl())
        return s.a

    def setr(s, n, v):
        v &= 255
        if n == 0: s.b = v
        elif n == 1: s.c = v
        elif n == 2: s.d = v
        elif n == 3: s.e = v
        elif n == 4: s.h = v
        elif n == 5: s.l = v
        elif n == 6: s.wb(s.ghl(), v)
        else: s.a = v

    def alu(s, op, v):
        a = s.a
        if op in (0, 1):
            c = (s.f & 1) if op == 1 else 0
            r = a + v + c
            s.f = ((r & 0x80) | (0 if r & 255 else 0x40) | (((a & 15) + (v & 15) + c) & 0x10)
                   | ((((a ^ v ^ 0x80) & (a ^ r)) & 0x80) >> 5) | (r >> 8 & 1) | (r & 0x28))
            s.a = r & 255
        elif op in (2, 3, 7):
            c = (s.f & 1) if op == 3 else 0
            r = a - v - c
            f = ((r & 0x80) | (0 if r & 255 else 0x40) | (((a & 15) - (v & 15) - c) & 0x10)
                 | ((((a ^ v) & (a ^ r)) & 0x80) >> 5) | 2 | (1 if r < 0 else 0))
            if op == 7:
                f = (f & ~0x28) | (v & 0x28)
            else:
                f |= r & 0x28
                s.a = r & 255
            s.f = f
        else:
            if op == 4: r = a & v; h = 0x10
            elif op == 5: r = a ^ v; h = 0
            else: r = a | v; h = 0
            s.a = r
            s.f = (r & 0x80) | (0 if r else 0x40) | h | (0x04 if PAR[r] else 0) | (r & 0x28)

    def inc8(s, v):
        r = (v + 1) & 255
        s.f = (s.f & 1) | (r & 0xA8) | (0 if r else 0x40) | (0x10 if (v & 15) == 15 else 0) | (4 if v == 0x7f else 0)
        return r

    def dec8(s, v):
        r = (v - 1) & 255
        s.f = (s.f & 1) | (r & 0xA8) | (0 if r else 0x40) | (0x10 if (v & 15) == 0 else 0) | (4 if v == 0x80 else 0) | 2
        return r

    def cond(s, n):
        f = s.f
        return [not f & 0x40, bool(f & 0x40), not f & 1, bool(f & 1),
                not f & 4, bool(f & 4), not f & 0x80, bool(f & 0x80)][n]

    def rot(s, op, v):
        c = s.f & 1
        if op == 0: r = ((v << 1) | (v >> 7)) & 255; c = v >> 7
        elif op == 1: r = ((v >> 1) | (v << 7)) & 255; c = v & 1
        elif op == 2: r = ((v << 1) | c) & 255; c = v >> 7
        elif op == 3: r = ((v >> 1) | (c << 7)) & 255; c = v & 1
        elif op == 4: r = (v << 1) & 255; c = v >> 7
        elif op == 5: r = (v >> 1) | (v & 0x80); c = v & 1
        elif op == 6: r = ((v << 1) | 1) & 255; c = v >> 7
        else: r = v >> 1; c = v & 1
        s.f = (r & 0xA8) | (0 if r else 0x40) | (4 if PAR[r] else 0) | c
        return r

    def add16(s, a, b):
        r = a + b
        s.f = (s.f & 0xC4) | ((r >> 8) & 0x28) | ((((a & 0xFFF) + (b & 0xFFF)) >> 8) & 0x10) | (r >> 16 & 1)
        return r & 0xFFFF

    def adc16(s, a, b, sub=False):
        c = s.f & 1
        if sub:
            r = a - b - c
            ov = (((a ^ b) & (a ^ r)) & 0x8000) != 0
            h = ((a & 0xFFF) - (b & 0xFFF) - c) & 0x1000
            s.f = (((r >> 8) & 0xA8) | (0 if r & 0xFFFF else 0x40) | (0x10 if h else 0)
                   | (4 if ov else 0) | 2 | (1 if r < 0 else 0))
        else:
            r = a + b + c
            ov = (((a ^ b ^ 0x8000) & (a ^ r)) & 0x8000) != 0
            s.f = (((r >> 8) & 0xA8) | (0 if r & 0xFFFF else 0x40)
                   | ((((a & 0xFFF) + (b & 0xFFF) + c) >> 8) & 0x10) | (4 if ov else 0) | (r >> 16 & 1))
        return r & 0xFFFF

    def rp(s, n, ix=None):
        if n == 0: return s.gbc()
        if n == 1: return s.gde()
        if n == 2: return s.ghl() if ix is None else ix
        return s.sp

    def srp(s, n, v, ix=None):
        v &= 0xFFFF
        if n == 0: s.sbc(v)
        elif n == 1: s.sde(v)
        elif n == 2:
            if ix is None: s.shl(v)
            else: return v
        else: s.sp = v
        return None

    def step(s):
        op = s.fetch()
        if op == 0xDD or op == 0xFD:
            return s.step_ix(op)
        if op == 0xED:
            return s.step_ed()
        if op == 0xCB:
            o = s.fetch(); r = o & 7; v = s.getr(r)
            x = o >> 6; y = o >> 3 & 7
            if x == 0: s.setr(r, s.rot(y, v))
            elif x == 1:
                s.f = (s.f & 1) | 0x10 | (0 if v >> y & 1 else 0x44) | (v & 0x28) | (0x80 if (y == 7 and v & 0x80) else 0)
            elif x == 2: s.setr(r, v & ~(1 << y))
            else: s.setr(r, v | (1 << y))
            return
        s.base(op, None)

    def step_ix(s, pre):
        ix = s.ix if pre == 0xDD else s.iy
        op = s.fetch()
        if op == 0xCB:
            d = s.fetch(); d = d - 256 if d > 127 else d
            o = s.fetch(); a = (ix + d) & 0xFFFF; v = s.rb(a); x = o >> 6; y = o >> 3 & 7
            if x == 0:
                r = s.rot(y, v); s.wb(a, r)
                if (o & 7) != 6: s.setr(o & 7, r)
            elif x == 1:
                s.f = (s.f & 1) | 0x10 | (0 if v >> y & 1 else 0x44) | (0x80 if (y == 7 and v & 0x80) else 0)
            elif x == 2: s.wb(a, v & ~(1 << y))
            else: s.wb(a, v | (1 << y))
            return
        s.base(op, ix, pre)

    def base(s, op, ix, pre=0):
        def put(v):
            if pre == 0xDD: s.ix = v & 0xFFFF
            else: s.iy = v & 0xFFFF

        def disp():
            d = s.fetch(); return d - 256 if d > 127 else d

        def getrr(n):
            if ix is not None:
                if n == 4: return ix >> 8
                if n == 5: return ix & 255
            return s.getr(n)

        def setrr(n, v):
            v &= 255
            if ix is not None and n in (4, 5):
                put((ix & 0x00FF) | (v << 8) if n == 4 else (ix & 0xFF00) | v)
                return
            s.setr(n, v)

        def memaddr():
            return (ix + disp()) & 0xFFFF if ix is not None else s.ghl()

        x = op >> 6; y = op >> 3 & 7; z = op & 7; p = y >> 1; q = y & 1
        if x == 1:
            if op == 0x76: s.halt = True; return
            if y == 6 or z == 6:
                a = memaddr()
                if y == 6: s.wb(a, s.getr(z))
                else: s.setr(y, s.rb(a))
                return
            setrr(y, getrr(z)); return
        if x == 2:
            if z == 6: v = s.rb(memaddr())
            else: v = getrr(z)
            s.alu(y, v); return
        if x == 0:
            if z == 0:
                if y == 0: return
                if y == 1:
                    s.a, s.a2 = s.a2, s.a; s.f, s.f2 = s.f2, s.f; return
                d = s.fetch(); d = d - 256 if d > 127 else d
                if y == 2:
                    s.b = (s.b - 1) & 255
                    if s.b: s.pc = (s.pc + d) & 0xFFFF
                    return
                if y == 3 or s.cond(y - 4): s.pc = (s.pc + d) & 0xFFFF
                return
            if z == 1:
                if q == 0:
                    r = s.srp(p, s.fetch16(), ix)
                    if r is not None: put(r)
                else:
                    hl = s.ghl() if ix is None else ix
                    r = s.add16(hl, s.rp(p, ix))
                    if ix is None: s.shl(r)
                    else: put(r)
                return
            if z == 2:
                if y == 0: s.wb(s.gbc(), s.a)
                elif y == 1: s.a = s.rb(s.gbc())
                elif y == 2: s.wb(s.gde(), s.a)
                elif y == 3: s.a = s.rb(s.gde())
                elif y == 4:
                    n = s.fetch16(); s.ww(n, s.ghl() if ix is None else ix)
                elif y == 5:
                    n = s.fetch16()
                    if ix is None: s.shl(s.rw(n))
                    else: put(s.rw(n))
                elif y == 6: s.wb(s.fetch16(), s.a)
                else: s.a = s.rb(s.fetch16())
                return
            if z == 3:
                r = s.srp(p, (s.rp(p, ix) + (1 if q == 0 else -1)) & 0xFFFF, ix)
                if r is not None: put(r)
                return
            if z == 4 or z == 5:
                if y == 6:
                    a = memaddr()
                    s.wb(a, s.inc8(s.rb(a)) if z == 4 else s.dec8(s.rb(a)))
                else:
                    v = getrr(y)
                    setrr(y, s.inc8(v) if z == 4 else s.dec8(v))
                return
            if z == 6:
                if y == 6:
                    a = memaddr(); s.wb(a, s.fetch())
                else: setrr(y, s.fetch())
                return
            if z == 7:
                a = s.a
                if y == 0: c = a >> 7; s.a = ((a << 1) | c) & 255; s.f = (s.f & 0xC4) | c | (s.a & 0x28)
                elif y == 1: c = a & 1; s.a = ((a >> 1) | (c << 7)) & 255; s.f = (s.f & 0xC4) | c | (s.a & 0x28)
                elif y == 2: c = a >> 7; s.a = ((a << 1) | (s.f & 1)) & 255; s.f = (s.f & 0xC4) | c | (s.a & 0x28)
                elif y == 3: c = a & 1; s.a = ((a >> 1) | ((s.f & 1) << 7)) & 255; s.f = (s.f & 0xC4) | c | (s.a & 0x28)
                elif y == 4:
                    n = s.f & 2; c = s.f & 1; h = s.f & 0x10
                    adj = 0
                    if h or (a & 15) > 9: adj |= 6
                    if c or a > 0x99: adj |= 0x60; c = 1
                    if n: r = (a - adj) & 255; nh = 1 if (h and (a & 15) < 6) else 0
                    else: r = (a + adj) & 255; nh = 1 if (a & 15) > 9 else 0
                    s.a = r
                    s.f = (r & 0xA8) | (0 if r else 0x40) | (0x10 if nh else 0) | (4 if PAR[r] else 0) | n | c
                elif y == 5: s.a ^= 255; s.f = (s.f & 0xC5) | 0x12 | (s.a & 0x28)
                elif y == 6: s.f = (s.f & 0xC4) | 1 | (s.a & 0x28)
                else:
                    c = s.f & 1; s.f = (s.f & 0xC4) | (c << 4) | (0 if c else 1) | (s.a & 0x28)
                return
        # x == 3
        if z == 0:
            if s.cond(y): s.pc = s.pop()
            return
        if z == 1:
            if q == 0:
                v = s.pop()
                if p == 0: s.sbc(v)
                elif p == 1: s.sde(v)
                elif p == 2:
                    if ix is None: s.shl(v)
                    else: put(v)
                else: s.a = v >> 8; s.f = v & 255
            else:
                if p == 0: s.pc = s.pop()
                elif p == 1:
                    s.b, s.b2 = s.b2, s.b; s.c, s.c2 = s.c2, s.c; s.d, s.d2 = s.d2, s.d
                    s.e, s.e2 = s.e2, s.e; s.h, s.h2 = s.h2, s.h; s.l, s.l2 = s.l2, s.l
                elif p == 2: s.pc = s.ghl() if ix is None else ix
                else: s.sp = s.ghl() if ix is None else ix
            return
        if z == 2:
            n = s.fetch16()
            if s.cond(y): s.pc = n
            return
        if z == 3:
            if y == 0: s.pc = s.fetch16(); return
            if y == 4:
                v = s.rw(s.sp)
                if ix is None: s.ww(s.sp, s.ghl()); s.shl(v)
                else: s.ww(s.sp, ix); put(v)
                return
            if y == 5:
                h, l = s.h, s.l; s.h, s.l = s.d, s.e; s.d, s.e = h, l; return
            if y == 6 or y == 7: return
            if y == 2: s.port_out(s.fetch(), s.a); return
            if y == 3: s.a = s.port_in(s.fetch()); return
        if z == 4:
            n = s.fetch16()
            if s.cond(y): s.push(s.pc); s.pc = n
            return
        if z == 5:
            if q == 0:
                if p == 0: s.push(s.gbc())
                elif p == 1: s.push(s.gde())
                elif p == 2: s.push(s.ghl() if ix is None else ix)
                else: s.push(s.a << 8 | s.f)
            else:
                n = s.fetch16(); s.push(s.pc); s.pc = n
            return
        if z == 6: s.alu(y, s.fetch()); return
        if z == 7: s.push(s.pc); s.pc = y * 8; return
        raise Exception("unimpl %02x at %04x" % (op, s.pc - 1))

    def port_out(s, n, v): pass
    def port_in(s, n): return 0

    def step_ed(s):
        op = s.fetch(); x = op >> 6; y = op >> 3 & 7; z = op & 7; p = y >> 1; q = y & 1
        if x == 1:
            if z == 0:
                v = s.port_in(s.c)
                if y != 6: s.setr(y, v)
                s.f = (s.f & 1) | (v & 0xA8) | (0 if v else 0x40) | (4 if PAR[v] else 0)
                return
            if z == 1: s.port_out(s.c, 0 if y == 6 else s.getr(y)); return
            if z == 2:
                s.shl(s.adc16(s.ghl(), s.rp(p), sub=(q == 0))); return
            if z == 3:
                n = s.fetch16()
                if q == 0: s.ww(n, s.rp(p))
                else: s.srp(p, s.rw(n))
                return
            if z == 4:
                v = s.a; s.a = 0; s.alu(2, v); return
            if z == 5: s.pc = s.pop(); return
            if z == 6: return
            if z == 7:
                if y == 0: s.i = s.a
                elif y == 1: s.r = s.a
                elif y == 2: s.a = s.i; s.f = (s.f & 1) | (s.a & 0xA8) | (0 if s.a else 0x40)
                elif y == 3: s.a = s.r & 255; s.f = (s.f & 1) | (s.a & 0xA8) | (0 if s.a else 0x40)
                elif y == 4:
                    hl = s.ghl(); m = s.rb(hl); a = s.a
                    s.wb(hl, ((a & 15) << 4) | (m >> 4)); s.a = (a & 0xF0) | (m & 15)
                    s.f = (s.f & 1) | (s.a & 0xA8) | (0 if s.a else 0x40) | (4 if PAR[s.a] else 0)
                elif y == 5:
                    hl = s.ghl(); m = s.rb(hl); a = s.a
                    s.wb(hl, ((m & 15) << 4) | (a & 15)); s.a = (a & 0xF0) | (m >> 4)
                    s.f = (s.f & 1) | (s.a & 0xA8) | (0 if s.a else 0x40) | (4 if PAR[s.a] else 0)
                return
        if x == 2 and z < 4 and y >= 4:
            rep = y >= 6; dec = (y & 1) == 1; kind = z
            dlt = -1 if dec else 1
            while True:
                if kind == 0:
                    s.wb(s.gde(), s.rb(s.ghl()))
                    s.shl((s.ghl() + dlt) & 0xFFFF); s.sde((s.gde() + dlt) & 0xFFFF)
                    s.sbc((s.gbc() - 1) & 0xFFFF)
                    s.f = (s.f & 0xC1) | (4 if s.gbc() else 0)
                    if rep and s.gbc(): continue
                elif kind == 1:
                    v = s.rb(s.ghl()); r = (s.a - v) & 255
                    s.shl((s.ghl() + dlt) & 0xFFFF); s.sbc((s.gbc() - 1) & 0xFFFF)
                    s.f = (s.f & 1) | (r & 0x80) | (0 if r else 0x40) | (((s.a & 15) - (v & 15)) & 0x10) | (4 if s.gbc() else 0) | 2
                    if rep and s.gbc() and r: continue
                elif kind == 2:
                    s.wb(s.ghl(), s.port_in(s.c)); s.shl((s.ghl() + dlt) & 0xFFFF); s.b = (s.b - 1) & 255
                    s.f = (s.f & 0xBF) | (0x40 if s.b == 0 else 0) | 2
                    if rep and s.b: continue
                else:
                    s.port_out(s.c, s.rb(s.ghl())); s.shl((s.ghl() + dlt) & 0xFFFF); s.b = (s.b - 1) & 255
                    s.f = (s.f & 0xBF) | (0x40 if s.b == 0 else 0) | 2
                    if rep and s.b: continue
                break
            return
        raise Exception("unimpl ED %02x at %04x" % (op, s.pc - 2))


class CPM(Z80):
    def __init__(s, folder, inp=b''):
        super().__init__()
        s.folder = folder
        s.inp = bytearray(inp)
        s.out = bytearray()
        s.files = {}
        s.dma = 0x80
        s.drive = 0
        s.user = 0
        s.dirl = []
        s.done = False

    def load_com(s, path, args=b''):
        d = open(path, 'rb').read()
        s.m[0x100:0x100 + len(d)] = d
        s.m[0:3] = bytes([0xC3, (BIOS + 3) & 255, (BIOS + 3) >> 8])  # JP Warmboot
        s.m[5:8] = bytes([0xC3, BDOS & 255, BDOS >> 8])
        s.m[BDOS] = 0xC9
        for i in range(17):
            s.m[BIOS + 3 * i] = 0xC9
        s.m[0x80] = len(args)
        s.m[0x81:0x81 + len(args)] = args
        s.m[0x5C:0x5C + 36] = bytes(36)
        parts = args.decode('latin1').split()
        for k, fa in enumerate(parts[:2]):
            nm, _, ex = fa.upper().partition('.')
            s.m[0x5C + 16 * k + 1:0x5C + 16 * k + 12] = (nm.ljust(8) + ex.ljust(3)).encode('latin1')
        s.sp = 0xFE00
        s.push(0)
        s.pc = 0x100
        s.done = False

    # --- Dateien
    def fcb_path(s, a):
        nm = bytes(x & 0x7f for x in s.m[a + 1:a + 9]).decode('latin1').strip()
        ex = bytes(x & 0x7f for x in s.m[a + 9:a + 12]).decode('latin1').strip()
        return os.path.join(s.folder, nm + ('.' + ex if ex else ''))

    def fkey(s, a):
        return os.path.normcase(s.find_case(s.fcb_path(a)))

    def getfile(s, a):
        k = s.fkey(a)
        f = s.files.get(k)
        if f is None and os.path.exists(k):                 # FCB wurde kopiert (CP/M kennt nur den Namen im FCB)
            f = s.files[k] = open(k, 'r+b')
        return f

    def find_case(s, p):
        d, n = os.path.split(p)
        for f in os.listdir(d):
            if f.lower() == n.lower():
                return os.path.join(d, f)
        return p

    def fsize(s, de):
        q = s.find_case(s.fcb_path(de))
        if os.path.exists(q):
            n = (os.path.getsize(q) + 127) // 128
            s.m[de + 33] = n & 255; s.m[de + 34] = n >> 8; s.m[de + 35] = 0; s.a = 0
        else:
            s.a = 0xFF

    def putch(s, ch):
        s.out.append(ch & 0xFF)

    quiet_status = False

    def getkey(s):
        return s.inp.pop(0) if s.inp else 0x1a

    def bdos(s):
        c = s.c; de = s.gde()
        s.a = 0
        if c == 0: s.done = True; return
        if c == 1: s.a = s.getkey(); s.putch(s.a); return
        if c == 2: s.putch(s.e); return
        if c == 6:
            if s.e == 0xFF: s.a = s.inp.pop(0) if s.inp else 0
            elif s.e == 0xFE: s.a = 0xFF if s.inp else 0
            else: s.putch(s.e)
            return
        if c == 9:
            a = de
            while s.m[a] != 0x24: s.putch(s.m[a]); a += 1
            return
        if c == 10:
            mx = s.m[de]; buf = bytearray()
            while s.inp:
                ch = s.inp.pop(0)
                if ch in (13, 10): break
                buf.append(ch)
            buf = buf[:mx]; s.m[de + 1] = len(buf); s.m[de + 2:de + 2 + len(buf)] = buf
            return
        if c == 11: s.a = 0xFF if s.inp else 0; return
        if c == 12: s.a = 0x22; s.b = 0; s.shl(0x0022); return
        if c == 13: return
        if c == 14: s.drive = s.e; return
        if c == 25: s.a = s.drive; return
        if c == 26: s.dma = de; return
        if c == 32:
            if s.e == 0xFF: s.a = s.user
            else: s.user = s.e
            return
        if c == 15 or c == 22:
            p = s.fcb_path(de)
            if c == 15:
                q = s.find_case(p)
                if os.path.exists(q):
                    s.files[s.fkey(de)] = open(q, 'r+b'); s.m[de + 12] = 0; s.m[de + 32] = 0
                    s.fsize(de); s.a = 0
                else:
                    s.a = 0xFF
            else:
                s.files[os.path.normcase(s.find_case(p))] = open(p, 'w+b'); s.a = 0; s.m[de + 12] = 0; s.m[de + 32] = 0
            s.shl(s.a); return
        if c == 16:
            f = s.files.pop(s.fkey(de), None)
            if f: f.close()
            s.a = 0; return
        if c == 19:
            q = s.find_case(s.fcb_path(de))
            if os.path.exists(q): os.remove(q); s.a = 0
            else: s.a = 0xFF
            return
        if c == 17 or c == 18:
            if c == 17:
                pat = bytes(x & 0x7f for x in s.m[de + 1:de + 12]).decode('latin1').upper()
                s.dirl = []
                for f in sorted(os.listdir(s.folder)):
                    if not os.path.isfile(os.path.join(s.folder, f)): continue
                    nm, _, ex = f.upper().partition('.')
                    if len(nm) > 8 or len(ex) > 3: continue
                    full = nm.ljust(8) + ex.ljust(3)
                    if all(pc == '?' or pc == fc for pc, fc in zip(pat, full)):
                        s.dirl.append((full, os.path.getsize(os.path.join(s.folder, f))))
            if s.dirl:
                full, sz = s.dirl.pop(0)
                e = bytearray(32); e[1:12] = full.encode('latin1')
                e[15] = min((sz + 127) // 128, 128)
                s.m[s.dma:s.dma + 32] = e; s.a = 0
            else:
                s.a = 0xFF
            s.shl(s.a); return
        if c in (20, 21, 33, 34):
            f = s.getfile(de)
            if not f: s.a = 1; return
            if c in (20, 21): cr = s.m[de + 32] + (s.m[de + 12] << 7)
            else: cr = s.m[de + 33] | s.m[de + 34] << 8
            f.seek(cr * 128)
            if c in (20, 33):
                data = f.read(128)
                if not data: s.a = 1; return
                s.m[s.dma:s.dma + 128] = data.ljust(128, b'\x1a')
            else:
                f.write(bytes(s.m[s.dma:s.dma + 128]))
            s.a = 0
            if c in (20, 21):
                cr += 1; s.m[de + 32] = cr & 127; s.m[de + 12] = cr >> 7
            return
        if c == 23:
            os.rename(s.find_case(s.fcb_path(de)), s.fcb_path(de + 16)); s.a = 0; return
        if c == 35: s.fsize(de); return
        if c == 36:
            cr = s.m[de + 32] + (s.m[de + 12] << 7)
            s.m[de + 33] = cr & 255; s.m[de + 34] = cr >> 8; s.m[de + 35] = 0; return
        if c in (27, 31): s.shl(0xF000); return
        if c in (28, 29, 30, 37, 40): return
        raise Exception("BDOS %d unimpl" % c)

    def bios(s, n):
        if n <= 1: s.done = True
        elif n == 2: s.a = 0xFF if (s.inp and not s.quiet_status) else 0
        elif n == 3: s.a = s.getkey()
        elif n == 4: s.putch(s.c)
        elif n == 5 or n == 6: pass
        elif n == 7 or n == 8: pass

    def run(s, maxsteps=200_000_000):
        n = 0
        while n < maxsteps and not s.done:
            pc = s.pc
            if pc == BDOS:
                s.bdos(); s.pc = s.pop(); n += 1; continue
            if BIOS <= pc < BIOS + 51 or pc == 0:
                idx = 0 if pc == 0 else (pc - BIOS) // 3
                s.bios(idx); s.pc = s.pop() if pc != 0 else 0
                if pc == 0 or idx <= 1: s.done = True
                n += 1; continue
            if s.halt: return 'halt'
            s.step(); n += 1
        return 'done' if s.done else 'limit'
