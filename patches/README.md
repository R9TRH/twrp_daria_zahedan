# Patches for TeamWin android_bootable_recovery (android-14.1)

Apply from `bootable/recovery` in a TWRP AOSP manifest checkout:

```sh
patch -p1 < ../../device/daria/zahedan/patches/0001-bootctrl-aidl-slot-switch.patch
patch -p1 < ../../device/daria/zahedan/patches/0002-drop-hidl-boot-keystore-auth.patch
patch -p1 < ../../device/daria/zahedan/patches/0003-prebuilt-drop-hidl-boot-keystore.patch
```

## 0001-bootctrl-aidl-slot-switch.patch
Daria/MTK stock OS 6 exposes boot control as AIDL
`android.hardware.boot.IBootControl/default` (`boot-service.mtk_recovery`).
TWRP 14.1's `Set_Active_Slot()` used HIDL `android.hardware.boot@1.0::IBootControl`
via `hw_get_module("bootctrl")`, so slot switching failed on this device.
This switches to `libboot_control_client` (`BootControlClient::WaitForService()` /
`SetActiveBootSlot()` + `MarkBootSuccessful()`), matching the stock HAL.

## 0002-drop-hidl-boot-keystore-auth.patch
Remove HIDL `boot@1.x-service` from `TWRP_REQUIRED_MODULES` (we ship the stock
AIDL MTK bootctrl in the vendor ramdisk) and remove `keystore_auth` (not present
in the synced `system/security` tree; `keystore2` is used).

## 0003-prebuilt-drop-hidl-boot-keystore.patch
Drop relink/install of HIDL boot@1.x services and missing `keystore`/`keystore_auth`
binaries from `prebuilt/Android.mk`. Keeps `bootctl` and `update_engine_sideload`.

## external-guava/0001-guava-prebuilt.patch
Apply from `external/guava` in the TWRP AOSP checkout. Replaces the `guava`
`java_library` with a `java_import_host` backed by a prebuilt Guava jar
(downloaded by CI to `external/guava/guava.jar`), so `tools/platform-compat`
annotation processors build even when `external/guava` is not present in the
shallow repo sync.

## platform-compat/0001-add-jsr305.patch
Apply from `tools/platform-compat`. Adds `jsr305` to `compat-processor`'s
`static_libs` to provide `javax.annotation` (previously pulled in transitively
through the AOSP `guava` library).
