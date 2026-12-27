# Simple-WSA Pure 64-Bit Oryon Linux Kernel (`GPL-2.0-only`)

In accordance with the GNU General Public License v2.0 (`GPL-2.0-only`), this directory provides the complete kernel configuration and C source modifications used to build `Tools/kernel` (`5.15.104-windows-subsystem-for-android-20230927+`, `28.0 MB` Clang ThinLTO ARM64 Image) shipped in Simple-WSA releases.

## Upstream Base

- **Repository**: `https://github.com/microsoft/WSA-Linux-Kernel.git`
- **Tag**: `android-lts/latte-2/5.15.104.4`
- **Toolchain**: Ubuntu LLVM / Clang / LLD `18.1.3` (`LLVM=1 LLVM_IAS=1`)

## Summary of Kernel Changes

1. **Pure 64-Bit Oryon Execution (`CONFIG_COMPAT=n`)**:
   - Disables 32-bit `AArch32` EL0 compatibility (`COMPAT`, `COMPAT_32BIT_TIME`, `SYSVIPC_COMPAT`) matching Snapdragon X Elite / Plus Oryon silicon, while exposing a read-only `/proc/sys/vm/mmap_rnd_compat_bits` sysctl stub (`mm/mmap.c`, `kernel/sysctl.c`) for Android 13 userspace compatibility.
   - Strips 26 legacy non-Snapdragon ARM64 CPU errata workarounds (Cortex-A53/A57/A72, Cavium ThunderX, HiSilicon, NVIDIA Carmel, Qualcomm Falkor) to eliminate redundant runtime barriers and timer-read retry loops.
2. **Whole-Kernel Clang ThinLTO & ARMv8.4-A / Crypto-CE / NEON Acceleration**:
   - Enables `CONFIG_LTO_CLANG_THIN=y` with `-march=armv8.4-a+crypto+dotprod+fp16+rcpc`, `CONFIG_ARM64_TLB_RANGE=y`, and `CONFIG_ARM64_CNP=y`.
   - Enables 16 hardware ARMv8 Cryptography Extensions & NEON vector engines (`AES-CE`, `SHA2-CE`, `SHA512-CE`, `GHASH-CE`, `POLYVAL-CE`, `ChaCha20-NEON`, `Poly1305-NEON`).
3. **Memory Management (`MGLRU`, `LZ4 zram`, `MADVISE` THP & Clean Mapped File Eviction)**:
   - Enables Multi-Gen LRU (`CONFIG_LRU_GEN=y`, `CONFIG_LRU_GEN_ENABLED=y`), `LZ4` default `zram` compression (`CONFIG_ZRAM_DEF_COMP="lz4"`), and `CONFIG_TRANSPARENT_HUGEPAGE_MADVISE=y`.
   - Updates `invalidate_inode_page()` in `mm/truncate.c` to unmap clean disk-backed file pages (`unmap_mapping_page`) during idle `drop_caches=3` reclamation while strictly skipping `PageDirty`, `PageWriteback`, `PageUnevictable`, `PageMlocked`, and `PageSwapBacked` (`zram0` / `tmpfs`) pages.
4. **Network Throughput (`TCP BBR` + `FQ`)**:
   - Enables `CONFIG_TCP_CONG_BBR=y` (`default`) and `CONFIG_NET_SCH_FQ=y`, expands default Virtio-Net TCP window limits (`256 KB` default / `16 MB` max in `net/ipv4/tcp.c`), sets `tcp_slow_start_after_idle = 0`, and enables `tcp_fastopen = 3` (`net/ipv4/tcp_ipv4.c`).

## Reproducing `Tools/kernel`

```bash
git clone --depth=1 --branch android-lts/latte-2/5.15.104.4 \
  https://github.com/microsoft/WSA-Linux-Kernel.git
cd WSA-Linux-Kernel

cp ../simple-wsa-oryon-arm64.config .config
python3 ../apply-oryon-patches.py

make LLVM=1 LLVM_IAS=1 ARCH=arm64 olddefconfig
make -j"$(nproc)" LLVM=1 LLVM_IAS=1 ARCH=arm64 \
  KCFLAGS="-march=armv8.4-a+crypto+dotprod+fp16+rcpc" Image
```
