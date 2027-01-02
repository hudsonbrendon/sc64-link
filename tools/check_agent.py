#!/usr/bin/env python3
"""Check the menu's RetroAchievements agent without a console: where its code sits, and what it
does to the cartridge port and to the game's registers, in an emulated MIPS CPU.

    uv run --with unicorn tools/check_agent.py directory-with-the-menu's-build/ra_agent_?.bin

Some games read back instructions their IPL3 left in low RDRAM, to tell a copier, and sabotage
themselves when they are gone (issue #4: Banjo-Kazooie drew almost none of its 3D). The menu
puts the code 0x7C5800 further up for CIC x103 and x106 games, and short of 0x2E8 for the rest
(ra_agent.h, cheats.c). It checks the routine, not the console.
"""
import os
import struct
import sys
from unicorn import *
from unicorn.mips_const import *

HIGH = 0x7C5800
PARTS = {"a": (0x200, 0xE8), "b": (0x130, 0x50), "c": (0x190, 0x58), "d": (0x090, 0x70)}    # (0x1E8: the Link's pad.S)
WORDS = {0x1D0: (0x356BAAAE, "Banjo-Kazooie takes two moves away"), 0x1D8: (0xAC2B0010, "Banjo-Kazooie clips its 3D"),
         0x200: (0xAC290000, "Diddy Kong Racing mirrors its tracks"), 0x22C: (0x12600004, "Banjo-Kazooie's exit pads are dead"),
         0x238: (0x10000003, "Banjo-Kazooie's animations drag on"), 0x284: (0x240B17D7, "Diddy Kong Racing's balloons cannot be had"),
         0x2E8: (0xC86E2000, "the way out of Ocarina of Time's tower stays shut, Perfect Dark hangs"),
         0x164: (0x01EC6021, "Yoshi's Story runs out of objects"), 0x2B8: (0x8941680C, "Yoshi's Story, the same"),
         0x1BC: (0x8FBF001C, "Cruis'n World stops"), 0x234: (0xAD130004, "Cruis'n World stops")}
blobs = {p: open(os.path.join(sys.argv[1], "ra_agent_%s.bin" % p), "rb").read() for p in PARTS}
for p, (at, room) in PARTS.items():
    assert 0 < len(blobs[p]) <= room, "part %s: %d bytes, room for %d" % (p, len(blobs[p]), room)

def console(base):
    """RDRAM as a game finds it: what the IPL3 left, then the agent put there by the menu's patcher."""
    ram = bytearray(0x800000)
    for at, (word, _) in WORDS.items(): struct.pack_into(">I", ram, at, word)
    for p, (at, _) in PARTS.items(): ram[at + base:at + base + len(blobs[p])] = blobs[p]
    if base: struct.pack_into(">2I", ram, 0x130, 0x08000000 | (0x80000130 + base & 0x0FFFFFFF) >> 2, 0)    # j part B
    ram[0x10:0x80] = bytes(0x70)
    return ram
def spoiled(base): return [at for at, (word, _) in WORDS.items() if struct.unpack_from(">I", console(base), at)[0] != word]
assert not spoiled(HIGH), "x103, x106: " + ", ".join(WORDS[a][1] for a in spoiled(HIGH))
assert 0x2E8 not in spoiled(0), "x105: " + WORDS[0x2E8][1]
print("the words games check are left alone")

REGS = [globals()["UC_MIPS_REG_%d" % i] for i in range(1, 32) if i not in (26, 27)]
def run(base, pi_status=0, due=1, ranges=(), overlay=0, rows=(), width=320, origin=0x300000, end=0x80000120, then=None):
    """One exception; then: go on from there after end. Returns what was written to the PI's registers, as (register, value)."""
    uc = Uc(UC_ARCH_MIPS, UC_MODE_MIPS64 | UC_MODE_BIG_ENDIAN)
    for at, size in ((0, 0x800000), (0x04300000, 0x1000), (0x04400000, 0x1000), (0x04600000, 0x1000), (0x13800000, 0x100000)):
        uc.mem_map(at, size)
    uc.mem_write(0, bytes(console(base)))
    w32 = lambda at, *v: uc.mem_write(at, struct.pack(">%dI" % len(v), *v))
    w32(0x30, due); w32(0x48, overlay if not due else 0)
    w32(0x04400000, 2, origin, width)                           # VI_STATUS, VI_ORIGIN, VI_WIDTH
    w32(0x04600000, 0x123450, 0x10ABCDE0, 0, 0, pi_status)      # the game's PI
    w32(0x13800400, *ranges, *[0xFFFFFFFF] * (256 - len(ranges)))
    w32(0x13800800, overlay, 320); w32(0x13800900, *[v for row in rows for v in row], 0xFFFFFFFF, 0)
    writes, last = [], []
    def on_pi(uc, access, at, size, value, data): writes.append((at & 0xFF, value & 0xFFFFFFFF))
    for top in (0, 0xFFFFFFFFA0000000): uc.hook_add(UC_HOOK_MEM_WRITE, on_pi, begin=top + 0x04600000, end=top + 0x046000FF)
    before = [0x1122334400000000 + i * 0x01010101 for i in range(len(REGS))]
    for r, v in zip(REGS, before): uc.reg_write(r, v)
    full = lambda at: 0xFFFFFFFF00000000 | at
    uc.emu_start(full(0x80000190 + base), full(end), count=20000)
    assert uc.reg_read(UC_MIPS_REG_PC) & 0xFFFFFFFF == end, "ended at %X" % (uc.reg_read(UC_MIPS_REG_PC) & 0xFFFFFFFF)
    if then:        # the Link's code, as pad.S leaves: k0 and k1 set, t0-t3 lost
        uc.reg_write(UC_MIPS_REG_K0, full(0x80000000)); uc.reg_write(UC_MIPS_REG_K1, full(0xA4600000))
        for r in (UC_MIPS_REG_T0, UC_MIPS_REG_T1, UC_MIPS_REG_T2, UC_MIPS_REG_T3): uc.reg_write(r, 0xDEAD)
        uc.emu_start(full(then), full(0x80000120), count=100)
        assert uc.reg_read(UC_MIPS_REG_PC) & 0xFFFFFFFF == 0x80000120
    if end == 0x80000120 or then: assert [uc.reg_read(r) for r in REGS] == before, "a register of the game's changed"
    return writes

BACK, CLEAR = [(0x00, 0x123450), (0x04, 0x10ABCDE0)], [(0x10, 2)]       # the game's addresses again; the interrupt is ours
for base in (0, HIGH):
    assert run(base) == BACK + CLEAR                                    # nothing wanted
    assert run(base, pi_status=8) == BACK                               # a completion the game has not seen: kept
    assert run(base, pi_status=1) == run(base, pi_status=2) == []       # the game's transfer: hands off
    assert run(base, due=0) == []
    assert run(base, ranges=[0x00000031, 0x00123450]) == \
        [(0, 0x30), (4, 0x13810000), (8, 31), (0, 0x123450), (4, 0x13810020), (8, 15)] + BACK + CLEAR
    assert run(base, ranges=[i << 4 for i in range(256)])[-3:] == BACK + CLEAR
    rows = [(0x1000 + i * 640, 255) for i in range(32)]                 # as many as there can be
    drawn = [w for i, (at, n) in enumerate(rows) for w in ((0, 0x300000 + at), (4, 0x13820000 + i * 256), (0xC, n))]
    assert run(base, due=0, overlay=0x900, rows=rows[:2]) == run(base, overlay=0x900, rows=rows[:2]) == drawn[:6] + BACK + CLEAR
    assert run(base, due=0, overlay=0x900, rows=rows) == drawn + BACK + CLEAR
    assert run(base, due=0, overlay=0x900, rows=rows, width=640) == BACK + CLEAR
    assert run(base, due=0, overlay=0x80030000, end=0xB3830000) == []   # leave: into the Link's code
    assert run(base, due=0, overlay=0x80040000, end=0xB3840000, then=0x80000130) == BACK + CLEAR    # and back from it (pad.S)
    print("the agent at 0x%08X: snapshot, overlay, leave and hand-back ok" % (0x80000090 + base))
