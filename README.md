# UniXNU fuxi

Part of [UniXNU](https://github.com/UniXNU/UniXNU). Xiaomi 13 (`fuxi`, SM8550), built on [UniXNU-sm8550-common](https://github.com/UniXNU/UniXNU-sm8550-common) and [uefi-fuxi](https://github.com/UniXNU/uefi-fuxi).

Target: **iOS 27.0.1 (`24A446`, V57AP)** — 16 KiB CPU / 4 KiB GPU hybrid, `NativeMetal`, locked 120 Hz DPU 9.0 UBWC 4.0 scanout, pure-kernel audio/haptics/camera/sensors/baseband, and `AppleAuthStore`.

## Build & Boot

1. Run `.github/workflows/package.yml` on **your own GitHub fork** with `use_github_hosted=true` (`macos-26`, `ram=12gb`, `init_data=true`, `root_image=true` for the first install's `userdata-root-sparse.img`). Official HyperOS firmware inputs are extracted automatically. The default `data_size_gib` follows `board.toml` (`128` GiB for iOS).
2. First install (12+512 GB LUN 0 `userdata`, 128 GiB iOS Data; **this overwrites the whole Android `userdata` partition**):
   ```sh
   fastboot flash userdata userdata-root-sparse.img
   fastboot reboot bootloader
   ```
3. Boot:
   ```sh
   fastboot boot boot.img
   ```

Subsystem status and hardware verification records are maintained in [porting.toml](porting.toml).
