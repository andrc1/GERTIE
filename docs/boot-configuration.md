# Boot Configuration Documentation

## Overview
This document details the boot configuration extracted from the GERTIE Raspberry Pi image.

## Configuration Analysis

### config.txt Analysis

#### Core Settings
```
arm_64bit=1              # Enable 64-bit ARM mode
disable_overscan=1       # Disable display overscan compensation
arm_boost=1             # Enable performance boost
```

#### Graphics Configuration
```
dtoverlay=vc4-kms-v3d   # Enable VC4 V3D graphics driver
max_framebuffers=2      # Limit framebuffers for performance
disable_fw_kms_setup=1  # Use kernel default video settings
```

#### Auto-Detection Features
```
camera_auto_detect=1    # Automatically detect camera modules
display_auto_detect=1   # Automatically detect DSI displays
auto_initramfs=1       # Automatically load initramfs files
```

#### Audio Configuration
```
dtparam=audio=off      # Disable default audio
dtoverlay=hifiberry-dac # Enable HiFiBerry DAC overlay
```

#### Model-Specific Settings

##### Compute Module 4 (CM4)
```
otg_mode=1             # Enable USB host mode
```

##### Compute Module 5 (CM5)
```
dtoverlay=dwc2,dr_mode=host  # USB host mode
dtoverlay=disable-wifi       # Disable WiFi
```

### cmdline.txt Analysis

#### Boot Parameters
```
console=serial0,115200           # Serial console at 115200 baud
console=tty1                     # Also enable TTY1 console
root=PARTUUID=31dbc4d7-02       # Root partition by PARTUUID
rootfstype=ext4                  # ext4 filesystem
fsck.repair=yes                  # Auto-repair filesystem
rootwait                         # Wait for root device
quiet splash                     # Minimal boot messages
plymouth.ignore-serial-consoles  # Ignore serial for Plymouth
cfg80211.ieee80211_regdom=GB    # UK regulatory domain
```
