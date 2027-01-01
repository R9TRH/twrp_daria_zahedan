#
# Copyright (C) 2024 The Android Open Source Project
#
# SPDX-License-Identifier: Apache-2.0
#

# Inherit from those products. Most specific first.
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)

# Inherit some common TWRP stuff.
$(call inherit-product, vendor/twrp/config/common.mk)

# Inherit from zahedan device
$(call inherit-product, device/daria/zahedan/device.mk)

PRODUCT_DEVICE := zahedan
PRODUCT_NAME := twrp_zahedan
PRODUCT_BRAND := Daria
PRODUCT_MODEL := DM-B50104
PRODUCT_MANUFACTURER := Daria

PRODUCT_GMS_CLIENTID_BASE := android-jimi

PRODUCT_BUILD_PROP_OVERRIDES += \
    PRIVATE_BUILD_DESC="zahedan-user 15 AP3A.241105.008 V6.7.2.0.BOND release-keys"

BUILD_FINGERPRINT := Daria/zahedan/zahedan:15/AP3A.241105.008/V6.7.2.0.BOND:user/release-keys
