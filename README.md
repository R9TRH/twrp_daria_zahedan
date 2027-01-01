# TWRP device tree for Daria Zahedan (DM-B50104 / `zahedan`)

TWRP (AOSP 14 / `twrp-14.1`) device tree for **Daria Bond / Daria Zahedan**
(MTK Dimensity 7050 / `MT6877`, A/B, dynamic partitions, FBEv2).

This tree is based on [Farzin's original tree](https://github.com/itisFarzin-Phone/twrp_daria_zahedan)
and updated for **stock DariaOS 6.0** (`V6.7.2.0.BOND`, Android 15 / GKI 6.6).

## What to flash

- **Flash only `vendor_boot.img`** (recovery lives in `vendor_boot` on this device).
- Flash to the **active slot's** `vendor_boot` partition (or both slots):
  ```sh
  fastboot flash vendor_boot_a vendor_boot-zahedan-os6.img
  fastboot flash vendor_boot_b vendor_boot-zahedan-os6.img
  # or: fastboot flash vendor_boot vendor_boot-zahedan-os6.img
  ```
- **Keep stock OS 6 `boot.img` and `init_boot.img` untouched.**
- **Do NOT flash `vbmeta` / do NOT disable verity** for this build. Stock vbmeta
  has verification/hashtree disabled; flashing a custom vbmeta can brick boot.

> `fastboot boot` is not supported for this recovery image (`TW_NO_FASTBOOT_BOOT`).

## Stock ROM target

- ROM: DariaOS 6.0 `V6.7.2.0.BOND` (Android 15, vendor security patch 2025-07-05)
- Firmware must match OS 6 (`boot`/`init_boot`/kernel 6.6.50). The tree packages
  OS 6 vendor_boot platform modules (GKI/UF S/touch) in the vendor ramdisk.

## What was fixed vs the original tree

- **Slot switching / boot control**: uses stock MTK AIDL boot HAL
  (`android.hardware.boot-service.mtk_recovery` + `libmtk_bsg.so`) via
  `BootControlClient` (AIDL) instead of HIDL `boot@1.x`/custom `bootctrl`.
- **FBE decryption**: OS 6 beanpod `keymaster@4.1` HIDL service +
  `gatekeeper@1.0` HIDL service, microtrust `teei_daemon` with OS 6 TAs, correct
  keystore2/vintf/permissions, and `/tmp/misc/keystore` prepared for TWRP/vold.
- **Mount/backup partitions**: real fstab v2 with dynamic (super) logical
  partitions (`system/vendor/product/system_ext/vendor_dlkm/system_dlkm`),
  metadata+userdata (F2FS, fileencryption v2+inlinecrypt_optimized), and the
  slotted boot/init_boot/vendor_boot/dtbo/vbmeta partitions.
- **USB**: configfs USB (musb-hdrc) with ADB/MTP/fastbootd handled by TWRP.
- **vendor_boot v4**: correct header/offsets/ramdisk table (platform + recovery
  fragments), gzip ramdisk, OS 6 DTB, AVB hash footer for `vendor_boot` only.
- **Broken/old stuff removed**: HIDL bootctrl/boot@1.2 services, fake
  `libSoftGatekeeper`, stale TAs/TEE blobs, stale `twrp.flags`/ueventd split,
  permissive cmdline hacks, prebuilt 6.1 kernel image.

## Build (GitHub Actions)

A workflow is provided: `.github/workflows/build.yml`.

It syncs the TWRP AOSP minimal manifest (`twrp-14.1`, Android 14 AOSP base),
applies `patches/` to `bootable/recovery`, builds `vendorbootimage`, verifies the
vendor_boot contents, and uploads `vendor_boot-zahedan-os6.img`.

Patches in `patches/` are applied to TeamWin `android_bootable_recovery` (android-14.1):
- `0001-bootctrl-aidl-slot-switch.patch` – AIDL bootctrl for slot switching
- `0002-drop-hidl-boot-keystore-auth.patch` – drop missing HIDL boot/keystore_auth modules
- `0003-prebuilt-drop-hidl-boot-keystore.patch` – drop relink of missing binaries

## Notes / risks

- This targets **OS 6 / GKI 6.6** firmware. Do not use on older DariaOS 5.x
  (different kernel/TEE/keymaster blobs).
- Only `vendor_boot` is built/flashed. Stock `boot`/`init_boot` must remain OS 6.
- Decryption depends on stock-matching beanpod/TEE blobs and TAs; if Daria
  changes TEE/keymaster in a future OTA, blobs may need updating.
- Build is CI-oriented (manifest sync is large). Local build needs ~80-100GB disk.

## Credits

- [Farzin (itisFarzin-Phone)](https://github.com/itisFarzin-Phone/twrp_daria_zahedan) – original Zahedan TWRP tree
- TeamWin Recovery Project
