# Erstellt mit Claude Sonnet (Anthropic).
"""Z80-Disassembler (Dokumentierte Befehle + DD/FD/ED/CB)."""

R8 = ['B', 'C', 'D', 'E', 'H', 'L', '(HL)', 'A']
RP = ['BC', 'DE', 'HL', 'SP']
RP2 = ['BC', 'DE', 'HL', 'AF']
CC = ['NZ', 'Z', 'NC', 'C', 'PO', 'PE', 'P', 'M']
ALU = ['ADD A,', 'ADC A,', 'SUB ', 'SBC A,', 'AND ', 'XOR ', 'OR ', 'CP ']
ROT = ['RLC', 'RRC', 'RL', 'RR', 'SLA', 'SRA', 'SLL', 'SRL']


def s8(b): return b - 256 if b > 127 else b


def dis(m, pc, ixname=None):
    """Liefert (laenge, text, ziel, art).  art: None|'jp'|'jr'|'call'|'ret'|'jpc'|'jrc'|'callc'|'retc'|'jphl'"""
    def b(i): return m[(pc + i) & 0xFFFF]
    def w(i): return b(i) | b(i + 1) << 8
    op = b(0)
    if op in (0xDD, 0xFD):
        ix = 'IX' if op == 0xDD else 'IY'
        o = b(1)
        if o == 0xCB:
            d = s8(b(2)); o2 = b(3)
            x = o2 >> 6; y = o2 >> 3 & 7
            mem = '(%s%+d)' % (ix, d)
            if x == 0: t = '%s %s' % (ROT[y], mem)
            elif x == 1: t = 'BIT %d,%s' % (y, mem)
            elif x == 2: t = 'RES %d,%s' % (y, mem)
            else: t = 'SET %d,%s' % (y, mem)
            return 4, t, None, None
        # Ersetze HL durch IX in der Basisdekodierung
        n, t, tg, k = dis_base(m, pc + 1, ix)
        return n + 1, t, tg, k
    if op == 0xED:
        o = b(1); x = o >> 6; y = o >> 3 & 7; z = o & 7; p = y >> 1; q = y & 1
        if x == 1:
            if z == 0: return 2, 'IN %s,(C)' % ('F' if y == 6 else R8[y]), None, None
            if z == 1: return 2, 'OUT (C),%s' % ('0' if y == 6 else R8[y]), None, None
            if z == 2: return 2, ('SBC HL,%s' if q == 0 else 'ADC HL,%s') % RP[p], None, None
            if z == 3:
                return 4, ('LD (%04XH),%s' % (w(2), RP[p])) if q == 0 else ('LD %s,(%04XH)' % (RP[p], w(2))), None, None
            if z == 4: return 2, 'NEG', None, None
            if z == 5: return 2, 'RETI' if y else 'RETN', None, 'ret'
            if z == 6: return 2, 'IM %d' % [0, 0, 1, 2, 0, 0, 1, 2][y], None, None
            if z == 7: return 2, ['LD I,A', 'LD R,A', 'LD A,I', 'LD A,R', 'RRD', 'RLD', 'NOP', 'NOP'][y], None, None
        if x == 2 and z < 4 and y >= 4:
            nm = [['LDI', 'CPI', 'INI', 'OUTI'], ['LDD', 'CPD', 'IND', 'OUTD'],
                  ['LDIR', 'CPIR', 'INIR', 'OTIR'], ['LDDR', 'CPDR', 'INDR', 'OTDR']][y - 4][z]
            return 2, nm, None, None
        return 2, 'DB 0EDH,%02XH' % o, None, None
    if op == 0xCB:
        o = b(1); x = o >> 6; y = o >> 3 & 7; r = R8[o & 7]
        if x == 0: t = '%s %s' % (ROT[y], r)
        elif x == 1: t = 'BIT %d,%s' % (y, r)
        elif x == 2: t = 'RES %d,%s' % (y, r)
        else: t = 'SET %d,%s' % (y, r)
        return 2, t, None, None
    return dis_base(m, pc, None)


def dis_base(m, pc, ix):
    def b(i): return m[(pc + i) & 0xFFFF]
    def w(i): return b(i) | b(i + 1) << 8
    op = b(0); x = op >> 6; y = op >> 3 & 7; z = op & 7; p = y >> 1; q = y & 1
    HL = ix or 'HL'
    off = 0

    def r8(n):
        nonlocal off
        if n == 6:
            if ix:
                off = 1
                return '(%s%+d)' % (ix, s8(b(1)))
            return '(HL)'
        if ix and n == 4: return ix + 'H'
        if ix and n == 5: return ix + 'L'
        return R8[n]

    def rp(n): return HL if n == 2 else RP[n]
    def rp2(n): return HL if n == 2 else RP2[n]
    if x == 1:
        if op == 0x76: return 1, 'HALT', None, None
        if y == 6 or z == 6:
            # nur das (HL)-Operand wird zu (IX+d)
            if y == 6:
                d = r8(6); return 1 + off, 'LD %s,%s' % (d, R8[z]), None, None
            d = r8(6); return 1 + off, 'LD %s,%s' % (R8[y], d), None, None
        a = r8(y); c = r8(z)
        return 1, 'LD %s,%s' % (a, c), None, None
    if x == 2:
        c = r8(z)
        return 1 + off, ALU[y] + c, None, None
    if x == 0:
        if z == 0:
            if y == 0: return 1, 'NOP', None, None
            if y == 1: return 1, "EX AF,AF'", None, None
            t = pc + 2 + s8(b(1)) & 0xFFFF
            if y == 2: return 2, 'DJNZ', t, 'jrc'
            if y == 3: return 2, 'JR', t, 'jr'
            return 2, 'JR %s,' % CC[y - 4], t, 'jrc'
        if z == 1:
            if q == 0: return 3, 'LD %s,%04XH' % (rp(p), w(1)), None, None
            return 1, 'ADD %s,%s' % (HL, rp(p)), None, None
        if z == 2:
            if y == 0: return 1, 'LD (BC),A', None, None
            if y == 1: return 1, 'LD A,(BC)', None, None
            if y == 2: return 1, 'LD (DE),A', None, None
            if y == 3: return 1, 'LD A,(DE)', None, None
            if y == 4: return 3, 'LD (%04XH),%s' % (w(1), HL), None, None
            if y == 5: return 3, 'LD %s,(%04XH)' % (HL, w(1)), None, None
            if y == 6: return 3, 'LD (%04XH),A' % w(1), None, None
            return 3, 'LD A,(%04XH)' % w(1), None, None
        if z == 3: return 1, ('INC ' if q == 0 else 'DEC ') + rp(p), None, None
        if z == 4 or z == 5:
            c = r8(y)
            return 1 + off, ('INC ' if z == 4 else 'DEC ') + c, None, None
        if z == 6:
            c = r8(y)
            return 2 + off, 'LD %s,%02XH' % (c, b(1 + off)), None, None
        return 1, ['RLCA', 'RRCA', 'RLA', 'RRA', 'DAA', 'CPL', 'SCF', 'CCF'][y], None, None
    if z == 0: return 1, 'RET %s' % CC[y], None, 'retc'
    if z == 1:
        if q == 0: return 1, 'POP %s' % rp2(p), None, None
        if p == 0: return 1, 'RET', None, 'ret'
        if p == 1: return 1, 'EXX', None, None
        if p == 2: return 1, 'JP (%s)' % HL, None, 'jphl'
        return 1, 'LD SP,%s' % HL, None, None
    if z == 2: return 3, 'JP %s,' % CC[y], w(1), 'jpc'
    if z == 3:
        if y == 0: return 3, 'JP', w(1), 'jp'
        if y == 2: return 2, 'OUT (%02XH),A' % b(1), None, None
        if y == 3: return 2, 'IN A,(%02XH)' % b(1), None, None
        if y == 4: return 1, 'EX (SP),%s' % HL, None, None
        if y == 5: return 1, 'EX DE,HL', None, None
        if y == 6: return 1, 'DI', None, None
        if y == 7: return 1, 'EI', None, None
    if z == 4: return 3, 'CALL %s,' % CC[y], w(1), 'callc'
    if z == 5:
        if q == 0: return 1, 'PUSH %s' % rp2(p), None, None
        if p == 0: return 3, 'CALL', w(1), 'call'
        return 1, 'DB %02XH' % op, None, None
    if z == 6: return 2, ALU[y] + '%02XH' % b(1), None, None
    return 1, 'RST %02XH' % (y * 8), None, None


def fmt(m, pc, names=None):
    n, t, tg, k = dis(m, pc)
    if tg is not None:
        nm = names.get(tg) if names else None
        t = t + (' ' if not t.endswith(',') and t else '') + (nm if nm else '%04XH' % tg)
    return n, t, tg, k
