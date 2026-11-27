# iPadOS 26 on Galaxy Tab S5e (gts4lv, SDM670) — strategy (2026-11-27)

## Why not HakiOS for the final target
HakiOS = xnu-8796 (iOS 16.5 userland). iPadOS 26 userland needs an xnu-12377 kernel (Darwin 25.x syscalls/ABI).
HakiOS stays the verified bring-up bench (`devices/samsung-gts4lv/`, HANDOFF §18–19).

## Proven pattern on non-PAC Snapdragon (ARMv8.2, like our Kryo 360 A75/A55)
ABL → bare-metal shim (= our DarwinBoot) → xnu-12377 + SWEET machine series (built on GitHub macOS runner via
blacktop/darwin-xnu-build, fake KDK, no Apple login) → arm64e userland de-PAC'd offline + kernel trap emulation
for missing v8.3+ instructions → HFSX root on device storage.
- Reference base (MIT): github.com/nithinyadavamaraboina-online/IOS-26-Hot (iOS 26.5.2 on SD855, self-reported
  Liquid Glass UI) — cloned at `ipados26/ref/IOS-26-Hot` (d249939). Origin: dipa-studio/ios-sweet (xnu-8796).
- Other refs: HouseOfBalance/ipados26-sapphire (iPadOS 26.1, iPad11,6 identity, ARMv8.0 SM6225),
  marnov999/ios26-sweet (SM7150/SM8150 plan), beyond2lte-ios (Exynos 9820, iOS 26.5, lock screen ~1.5 min),
  UniXNU (`ipados-26.5.2-23F84` profile; UEFI-based chain; community eMMC driver doc).

## Milestones
- M1  Private repo + CI builds IOS-26-Hot's DEVELOPMENT_ARM64_SWEET kernel unchanged (pipeline proof).
- M2  `GTS4LV` machine config: core series (0003–0029, 0059, 0065, 0129–0142) minus SM8150 board drivers;
      SDM670 facts: GIC-500 GICD 0x17a00000 / GICR 0x17a60000 stride 0x20000, vtimer INTID 19, 19.2 MHz,
      PSCI smc, fb 0x9C000000 2560x1600 stride 10240, DRAM window 0xB2000000+3.2 GB.
- M3  DarwinBoot: xnu-12377 boot_args (v3 layout) + ADT for SWEET platform expert; boot to kernel console,
      root = md0 APFS/HFS ramdisk (same RAM-root path verified on HakiOS).
- M4  Userland: iPadOS 26.5.2 IPSW (user-supplied) → de-PAC (ref tools/de-pac-arm64e.py) → launchd on RAM/
      storage root. Needs an eMMC (SDHCI-MSM SDCC1, soc/7c4000.sdhci) root driver for the full OS (~GBs).
- M5  Display (MDSS/DSI panel AMSA05RB01), touch, Adreno 615.
