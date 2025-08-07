# Hardware Configuration

## Audio System - HiFiBerry DAC (Master Device Only)

### Configuration
The audio system is configured with a HiFiBerry DAC for high-quality audio feedback and is **exclusively connected to the master control device**.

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
1. The HiFiBerry DAC connects to the GPIO header on the **master device only**
2. Standard audio is disabled to prevent conflicts
3. Audio output will be available through the DAC's analog outputs
4. Audio feedback includes camera shutter sounds and system notifications

## LED Ring Lighting System (Optional - Slave Devices)

### LISIPAROI LED Ring Configuration
An optional LED ring lighting system can be installed on one or more slave devices to provide illumination for camera operations.

#### Hardware Setup
- **GPIO Pin**: BCM 14 (Physical pin 8)
- **Control**: Simple GPIO high/low control
- **Power**: LED ring powered at full brightness during operation
- **Installation**: Connect to slave Raspberry Pi devices

#### Software Components
- **`lisiparoi_startup.py`**: LED control script
- **`lisiparoi.service`**: Systemd service for auto-start

#### Installation on Slave Device
```bash
# Copy files to slave device
sudo cp hardware/lisiparoi_startup.py /home/pi/
sudo cp hardware/lisiparoi.service /etc/systemd/system/

# Enable and start the service
sudo systemctl daemon-reload
sudo systemctl enable lisiparoi.service
sudo systemctl start lisiparoi.service

# Check status
sudo systemctl status lisiparoi.service
```

#### LED Control Features
- **Auto-start**: Automatically activates on boot
- **Continuous operation**: LED remains on during device operation
- **GPIO control**: Simple high/low control via BCM pin 14
- **Graceful shutdown**: Proper GPIO cleanup on service stop

#### Wiring Connections
```
Raspberry Pi GPIO:
- Pin 8 (BCM 14) → LED Ring Control Input
- Pin 6 (GND)    → LED Ring Ground
- External Power → LED Ring Power (if required)
```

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

## System Architecture Summary

### Master Device (Control Hub)
- **Role**: Central control and GUI interface
- **Audio**: HiFiBerry DAC for system audio feedback
- **Network**: 192.168.0.200
- **Hardware**: Pi 4 recommended for GUI performance

### Slave Devices (Camera Nodes)
- **Role**: Camera capture and streaming
- **Lighting**: Optional LISIPAROI LED rings for illumination
- **Network**: 192.168.0.201-207 (7 devices)
- **Hardware**: Pi 3B+ minimum, Pi 4 recommended

### Network Infrastructure
- **Topology**: Star configuration with master as hub
- **Communication**: UDP (streaming) + TCP (images)
- **Bandwidth**: Ethernet recommended for stability
- **Ports**: 5001 (control), 5002 (video), 5003 (heartbeat), 6000 (images)

## Installation Workflow

### 1. Master Device Setup
```bash
# Audio configuration in /boot/firmware/config.txt
dtparam=audio=off
dtoverlay=hifiberry-dac

# Install camera system
cd camera_system_integrated_final
chmod +x install.sh
./install.sh
```

### 2. Slave Device Setup
```bash
# Install camera system
cd camera_system_integrated_final
chmod +x install_slave.sh
./install_slave.sh

# Optional: Install LED lighting
sudo cp hardware/lisiparoi_startup.py /home/pi/
sudo cp hardware/lisiparoi.service /etc/systemd/system/
sudo systemctl enable --now lisiparoi.service
```

### 3. System Validation
```bash
# Test complete system
python3 camera_diagnostics.py
python3 simple_video_test.py
```

This hardware configuration provides a complete multi-camera system with centralized audio feedback and optional slave device lighting for enhanced camera performance.
