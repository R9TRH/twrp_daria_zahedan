#
# Copyright (C) 2024 The Android Open Source Project
#
# SPDX-License-Identifier: Apache-2.0
#

LOCAL_PATH := device/daria/zahedan

# Dynamic partitions
PRODUCT_USE_DYNAMIC_PARTITIONS := true

# API
PRODUCT_SHIPPING_API_LEVEL := 33

# AOSP keymaster libs needed by keystore2/km_compat (built by synced AOSP system/keymaster)
TARGET_RECOVERY_DEVICE_MODULES += \
    libkeymaster4 \
    libkeymaster41 \
    libpuresoftkeymasterdevice

RECOVERY_LIBRARY_SOURCE_FILES += \
    $(TARGET_OUT_SHARED_LIBRARIES)/libkeymaster4.so \
    $(TARGET_OUT_SHARED_LIBRARIES)/libkeymaster41.so \
    $(TARGET_OUT_SHARED_LIBRARIES)/libpuresoftkeymasterdevice.so

# Copy stock OS 6 PLATFORM vendor_boot modules into vendor ramdisk fragment.
VENDOR_RAMDISK_MODULES := $(wildcard $(LOCAL_PATH)/prebuilt/vendor_ramdisk/lib/modules/*)
PRODUCT_COPY_FILES += $(foreach f,$(VENDOR_RAMDISK_MODULES),$(f):vendor_ramdisk/lib/modules/$(notdir $(f)))
