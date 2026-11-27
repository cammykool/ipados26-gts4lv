#!/usr/bin/env python3
"""Apple Device Tree for the Samsung Galaxy Tab S5e (SM-T725, gts4lv, Qualcomm SDM670).

Reuses tools/mkadt.py (SWEET/flame) and only swaps what differs on this board.
Every address below was measured on the device (2026-11-27):
  - DRAM: TWRP /proc/iomem "b0200000-17e2bffff : System RAM" (above every no-map
    carve-out); FDT /memory = 0x80000000+2 GB, 0x100000000+0x7e2c0000.
  - XNU window 0xB2000000 + 0xCC000000 (3264 MB) booted HakiOS xnu-8796 to 3.2 GB free.
  - GIC-500: GICD 0x17a00000, GICR 0x17a60000 stride 0x20000 (same as SM8150/SM7150).
  - EL1 virtual timer = GIC PPI 3 = INTID 19, CNTFRQ 19.2 MHz.
  - Framebuffer: cont_splash_region 0x9c000000 (size 0x2300000), 2560x1600 x 32bpp, stride 10240.
  - Cores: MPIDR Aff1 0..7; cpu0-5 Cortex-A55, cpu6-7 Cortex-A75 (Kryo 360).

Dropped from the SWEET tree because they drive SM8150-only hardware: sweet-ufs (UFS host;
this tablet has eMMC on SDCC1), wlan, baseband. Kept: property-only nodes (buttons, backlight,
disp0 canvas) that userland reads.

Usage: mkadt_gts4lv.py OUT.adt [--dump] [--d22ap]
"""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adt      # noqa: E402
import mkadt    # noqa: E402

# --- gts4lv facts (see docstring) -------------------------------------------
mkadt.PHYS_BASE, mkadt.MEM_SIZE = 0xB2000000, 0xCC000000
mkadt.DRAM_BASE, mkadt.DRAM_SIZE = 0x80000000, 0x100000000          # 0x80000000..0x180000000
mkadt.GICD, mkadt.GICR = 0x17a00000, 0x17a60000
mkadt.TIMEBASE, mkadt.VTIMER_INTID = 19200000, 19
mkadt.FB, mkadt.FB_SIZE = 0x9c000000, 0x2300000
mkadt.FB_W, mkadt.FB_H, mkadt.FB_STRIDE = 2560, 1600, 2560 * 4
# Panic region outside XNU's window (window ends 0x17E000000, DRAM ends 0x17E2C0000).
mkadt.PANIC_LOG_PA, mkadt.PANIC_LOG_SIZE = 0x17E000000, 0x80000

DROP = {'sweet-ufs', 'wlan', 'baseband'}


def node_name(n):
    for k, _f, v in n.props:
        if k == 'name':
            return v.rstrip(b'\0').decode()
    return None


def prune(n):
    """Recursively remove nodes named in DROP (mkadt.node() -> adt.Node with .props/.children)."""
    n.children = [prune(c) for c in n.children if node_name(c) not in DROP]
    return n


def single_cpu(root):
    """Boot topology for cpus=1 (default until SMP is brought up with --smp).

    XNU's recount sizes its per-CPU-kind arrays from the CPUs that boot; with one booted 'E'
    core the array has one slot but is indexed with RCT_CPU_EFFICIENCY (1) -> 24-byte zone
    element overrun, panic "[recount_track_cpu_kind]: element modified after free"
    (PXL_20261127_152254294.jpg). mkadt.py's QEMU mode avoids it the same way: one 'P' cpu0.
    """
    for n in root.children:
        if node_name(n) != 'cpus':
            continue
        n.children = [c for c in n.children if node_name(c) == 'cpu0']
        cpu0 = n.children[0]
        cpu0.props = [(k, f, struct.pack('<I', ord('P')) if k == 'cluster-type' else v)
                      for k, f, v in cpu0.props]
    return root


def main():
    root = mkadt.build(d22ap='--d22ap' in sys.argv)
    root = prune(root)
    if '--smp' not in sys.argv:
        root = single_cpu(root)
    blob = adt.serialize(root)
    open(sys.argv[1], 'wb').write(blob)
    if '--dump' in sys.argv:
        adt.dump(adt.parse(blob)[0])
    print(f'{sys.argv[1]}: {len(blob)} bytes (gts4lv)', file=sys.stderr)


if __name__ == '__main__':
    main()
