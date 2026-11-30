# Inherit from those products. Most specific first.
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/aosp_base.mk)

# Inherit some common Omni stuff (Wajib untuk TWRP 9.0)
$(call inherit-product, vendor/omni/config/common.mk)

# Device identifier. This must come after all inclusions
PRODUCT_DEVICE := bbk6750_66_m
PRODUCT_NAME := omni_bbk6750_66_m
PRODUCT_BRAND := vivo
PRODUCT_MODEL := PD1612
PRODUCT_MANUFACTURER := vivo
