# Hardware Configuration

## Audio System - HiFiBerry DAC

### Configuration
The system is configured with a HiFiBerry DAC for high-quality audio output.

#### Settings in config.txt
```
dtparam=audio=off        # Disable built-in audio
dtoverlay=hifiberry-dac  # Enable HiFiBerry DAC overlay
```

### Compatible HiFiBerry Products
- HiFiBerry DAC+ Light
- HiFiBerry DAC+ Standard
- HiFiBerry DAC+ Pro
- HiFiBerry DAC2 HD
- HiFiBerry DAC+ DSP

### Installation Notes
1. The HiFiBerry DAC connects to the GPIO header
2. Standard audio is disabled to prevent conflicts
3. Audio output will be available through the DAC's analog outputs

## USB Configuration

### Compute Module Support
The configuration includes specific USB settings for Compute Modules:

#### CM4 Configuration
```
otg_mode=1  # Enable USB host mode on CM4
```

#### CM5 Configuration  
```
dtoverlay=dwc2,dr_mode=host  # USB DWC2 in host mode
dtoverlay=disable-wifi       # WiFi disabled on CM5
```

### USB Controller
- Uses built-in XHCI USB controller on BCM2711 (Pi 4/CM4)
- Host mode enabled for maximum compatibility

## Regional Settings

### Regulatory Domain
```
cfg80211.ieee80211_regdom=GB
```
- Configured for United Kingdom regulatory compliance
- Affects WiFi channel availability and power limits
- Modify for other regions as needed

## Performance Optimizations

### ARM Configuration
```
arm_64bit=1   # 64-bit mode for better performance
arm_boost=1   # Enable performance boost
```

### Graphics Acceleration
```
dtoverlay=vc4-kms-v3d    # Hardware-accelerated graphics
max_framebuffers=2       # Optimized framebuffer allocation
```
