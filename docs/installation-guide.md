# GERTIE Installation Guide

## Overview
This guide provides step-by-step instructions for installing the complete GERTIE multi-camera control system, including optional hardware components.

## System Requirements

### Master Device (Control Hub)
- **Hardware**: Raspberry Pi 4B (recommended) or Pi 3B+
- **OS**: Raspberry Pi OS Lite or Desktop
- **Network**: Ethernet connection (recommended)
- **Audio**: HiFiBerry DAC (required for audio feedback)
- **Storage**: 16GB+ microSD card
- **Power**: Official Pi power supply

### Slave Devices (Camera Nodes)
- **Hardware**: Raspberry Pi 3B+ minimum, Pi 4B recommended
- **Camera**: Pi Camera Module v2 or newer
- **Network**: Ethernet connection (recommended)
- **Lighting**: LISIPAROI LED ring (optional)
- **Storage**: 8GB+ microSD card per device
- **Power**: Official Pi power supply

## Network Configuration

### IP Address Scheme
```
Master Device:  192.168.0.200
Slave Device 1: 192.168.0.201 (rep1)
Slave Device 2: 192.168.0.202 (rep2)
Slave Device 3: 192.168.0.203 (rep3)
Slave Device 4: 192.168.0.204 (rep4)
Slave Device 5: 192.168.0.205 (rep5)
Slave Device 6: 192.168.0.206 (rep6)
Slave Device 7: 192.168.0.207 (rep7)
```

### Network Setup
1. Configure router/switch for 192.168.0.0/24 subnet
2. Assign static IP addresses to all devices
3. Ensure all devices can communicate with each other
4. Test connectivity with ping commands

## Installation Process

### Step 1: Prepare All Devices

#### Base OS Installation
```bash
# Flash Raspberry Pi OS to microSD cards
# Enable SSH and configure WiFi if needed
# Boot each device and update system
sudo apt update && sudo apt upgrade -y
```

#### Network Configuration
```bash
# Configure static IP on each device
sudo nano /etc/dhcpcd.conf

# Add for master device:
interface eth0
static ip_address=192.168.0.200/24
static routers=192.168.0.1
static domain_name_servers=8.8.8.8

# Add for slave devices (adjust IP accordingly):
interface eth0
static ip_address=192.168.0.201/24
static routers=192.168.0.1
static domain_name_servers=8.8.8.8

# Reboot to apply changes
sudo reboot
```

### Step 2: Master Device Setup

#### Hardware Configuration
```bash
# Enable camera interface
sudo raspi-config
# Navigate to Interface Options → Camera → Enable

# Configure HiFiBerry DAC in /boot/firmware/config.txt
sudo nano /boot/firmware/config.txt

# Add these lines:
dtparam=audio=off
dtoverlay=hifiberry-dac
```

#### Software Installation
```bash
# Install required packages
sudo apt install -y python3-opencv python3-picamera2 libcamera-apps python3-tk python3-pil python3-pil.imagetk

# Clone/copy GERTIE repository
git clone <repository-url> gertie
cd gertie

# Run master installation script
cd camera_system_integrated_final
chmod +x install.sh
./install.sh

# Enable and start master service
sudo systemctl enable --now camera_master.service
```

### Step 3: Slave Device Setup

#### Hardware Configuration
```bash
# Enable camera interface on each slave
sudo raspi-config
# Navigate to Interface Options → Camera → Enable

# Test camera functionality
libcamera-hello --list-cameras
libcamera-still -o test.jpg
```

#### Software Installation
```bash
# Install required packages on each slave
sudo apt install -y python3-opencv python3-picamera2 libcamera-apps

# Copy GERTIE system to slave
scp -r camera_system_integrated_final pi@192.168.0.201:~

# On each slave device:
cd camera_system_integrated_final
chmod +x install_slave.sh
./install_slave.sh

# Enable and start slave service
sudo systemctl enable --now camera_slave.service
```

### Step 4: Optional LED Lighting Installation

#### Hardware Setup
```bash
# Connect LISIPAROI LED ring to slave device:
# Pin 8 (BCM 14) → LED Ring Control Input
# Pin 6 (GND)    → LED Ring Ground
# External Power → LED Ring Power (if required)
```

#### Software Installation
```bash
# Copy LED control files to slave device
sudo cp hardware/lisiparoi_startup.py /home/pi/
sudo cp hardware/lisiparoi.service /etc/systemd/system/

# Enable and start LED service
sudo systemctl daemon-reload
sudo systemctl enable --now lisiparoi.service

# Verify LED service status
sudo systemctl status lisiparoi.service
```

## System Validation

### Step 1: Network Connectivity Test
```bash
# From master device, test connectivity to all slaves
ping 192.168.0.201
ping 192.168.0.202
# ... test all slave IPs
```

### Step 2: Service Status Check
```bash
# Check master service
sudo systemctl status camera_master.service

# Check slave services (on each slave)
sudo systemctl status camera_slave.service

# Check LED services (on slaves with lighting)
sudo systemctl status lisiparoi.service
```

### Step 3: Comprehensive System Test
```bash
# Run full system diagnostics
python3 camera_diagnostics.py

# Run focused video test
python3 simple_video_test.py

# Check configuration
python3 config_test.py
```

## Configuration Customization

### Network Settings
Edit `shared/config.py` to modify:
```python
MASTER_IP = "192.168.0.200"
CONTROL_PORT = 5001
VIDEO_PORT = 5002
STILL_PORT = 6000
HEARTBEAT_PORT = 5003
SLAVES = {
    "rep1": {"ip": "192.168.0.201"},
    "rep2": {"ip": "192.168.0.202"},
    # Add or modify slave configurations
}
```

### Camera Settings
Modify camera parameters in slave configuration files:
- Resolution settings
- Frame rate adjustments
- Exposure and white balance
- Image quality parameters

### Audio Configuration
Adjust HiFiBerry DAC settings:
```bash
# Test audio output
speaker-test -t wav -c 2

# Adjust volume levels
alsamixer
```

## Troubleshooting Installation

### Common Issues

#### Master Device Issues
```bash
# GUI not starting
sudo systemctl status camera_master.service
journalctl -u camera_master -f

# Audio not working
aplay /usr/share/sounds/alsa/Front_Right.wav
```

#### Slave Device Issues
```bash
# Camera not detected
libcamera-hello --list-cameras
dmesg | grep -i camera

# Network connectivity problems
ping 192.168.0.200
sudo systemctl status networking
```

#### LED Lighting Issues
```bash
# Check LED service
sudo systemctl status lisiparoi.service

# Test GPIO manually
python3 -c "
import RPi.GPIO as GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup(14, GPIO.OUT)
GPIO.output(14, GPIO.HIGH)
"
```

### Service Management
```bash
# Restart services
sudo systemctl restart camera_master.service
sudo systemctl restart camera_slave.service
sudo systemctl restart lisiparoi.service

# View logs
journalctl -u camera_master --since "1 hour ago"
journalctl -u camera_slave -f
journalctl -u lisiparoi -f
```

## Post-Installation Steps

### 1. System Validation
- Run complete diagnostic suite
- Test all camera functions
- Verify audio feedback
- Check LED lighting operation

### 2. Performance Optimization
```bash
# Enable GPU memory split for better performance
sudo raspi-config
# Advanced Options → Memory Split → 128

# Optimize network settings
echo 'net.core.rmem_max = 16777216' | sudo tee -a /etc/sysctl.conf
```

### 3. Backup Configuration
```bash
# Create system backup after successful installation
sudo dd if=/dev/mmcblk0 of=/path/to/backup.img bs=4M status=progress
```

### 4. Regular Maintenance
- Set up automated health checks
- Configure log rotation
- Schedule system updates
- Monitor performance metrics

## Security Considerations

### Network Security
```bash
# Configure firewall
sudo ufw enable
sudo ufw allow 22    # SSH
sudo ufw allow 5001  # Control port
sudo ufw allow 5002  # Video port
sudo ufw allow 5003  # Heartbeat port
sudo ufw allow 6000  # Still image port
```

### Access Control
```bash
# Change default passwords
passwd pi

# Configure SSH keys for secure access
ssh-keygen -t rsa -b 4096
ssh-copy-id pi@192.168.0.201
```

## Deployment Checklist

### Pre-Deployment
- [ ] All hardware components installed
- [ ] Network configuration completed
- [ ] Static IP addresses assigned
- [ ] Camera modules connected and tested
- [ ] HiFiBerry DAC installed on master
- [ ] LED rings installed on desired slaves

### Software Deployment
- [ ] Master device software installed
- [ ] Slave device software installed
- [ ] LED lighting services configured
- [ ] All systemd services enabled
- [ ] Configuration files customized

### System Testing
- [ ] Network connectivity verified
- [ ] All services running correctly
- [ ] Comprehensive diagnostics passed
- [ ] Video streaming functional
- [ ] Image capture working
- [ ] Audio feedback operational
- [ ] LED lighting functional

### Documentation
- [ ] Network diagram created
- [ ] Device inventory documented
- [ ] Configuration settings recorded
- [ ] Troubleshooting procedures documented

Your GERTIE system is now ready for operation! 🎉
