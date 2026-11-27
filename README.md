# ipados26-gts4lv

iPadOS 26 bring-up for the **Samsung Galaxy Tab S5e** (SM-T725, `gts4lv`, Qualcomm SDM670 / Kryo 360, ARMv8.2, no PAC).

Based on [IOS-26-Hot](https://github.com/nithinyadavamaraboina-online/IOS-26-Hot) (MIT; iOS 26.5.2 on Snapdragon 855),
itself built on [ios-sweet](https://github.com/dipa-studio/ios-sweet). Their README is kept as `README.IOS-26-Hot.md`,
credits in `CREDITS.md`. XNU is Apple's open-source release (APSL-2.0), fetched at build time.

**No Apple binaries, IPSWs, firmware or keys are stored in this repository.** iPadOS userland comes from an IPSW the owner obtains.

Status and plan: [PLAN.md](PLAN.md). Kernel CI: `.github/workflows/xnu.yml` (macOS runner, blacktop/darwin-xnu-build).
